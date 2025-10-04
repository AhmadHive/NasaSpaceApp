from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse, HttpResponse
from django.db.models import Sum
import csv
import json
import time 
from django.views.decorators.csrf import csrf_exempt


from .forms import (
    MaterialGroupForm, SourceForm, MaterialForm, MaterialInventoryForm,
    ProcessingMethodForm, CityComponentForm, EventLogForm,
    CityComponentForm,
    ComponentMaterialFormSet,volve_ta3res
)
from .models import (
    MaterialGroup, Source, Material, MaterialInventory, ProcessingMethod,
    CityComponent, ComponentMaterial, EventLog,volve_Ta3res

)
import pandas as pd
import base64
import google.generativeai as genai
from django.shortcuts import render
from .forms import ImageUploadForm

def material_group_create(request):
    if request.method == 'POST':
        form = MaterialGroupForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('dashboard')
    else:
        form = MaterialGroupForm()
    return render(request, 'form_template.html', {'form': form, 'title': 'Add Material Group'})

def source_create(request):
    if request.method == 'POST':
        form = SourceForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('dashboard')
    else:
        form = SourceForm()
    return render(request, 'form_template.html', {'form': form, 'title': 'Add Source'})

def material_create_view(request):
    if request.method == 'POST':
        form = MaterialForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('dashboard')
    else:
        form = MaterialForm()
    return render(request, 'form_template.html', {'form': form, 'title': 'Add Material'})

def material_inventory_create(request):
    if request.method == 'POST':
        form = MaterialInventoryForm(request.POST)
        if form.is_valid():
            material = form.cleaned_data['material']
            quantity = form.cleaned_data['quantity']

            inventory, created = MaterialInventory.objects.get_or_create(
                material=material,
                defaults={'quantity': 0}
            )
            inventory.quantity += quantity
            inventory.save()

            return redirect('dashboard')
    else:
        form = MaterialInventoryForm()

    return render(request, 'form_template.html', {'form': form, 'title': 'Add Material Inventory'})

def processing_method_create(request):
    if request.method == 'POST':
        form = ProcessingMethodForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('dashboard')
    else:
        form = ProcessingMethodForm()
    return render(request, 'form_template.html', {'form': form, 'title': 'Add Processing Method'})

def event_log_create(request):
    if request.method == 'POST':
        form = EventLogForm(request.POST)
        if form.is_valid():
            ev = form.save()

            inv, _ = MaterialInventory.objects.get_or_create(material=ev.material)
            if ev.action == 'collected':
                inv.quantity += ev.quantity
            elif ev.action == 'used':
                inv.quantity -= ev.quantity
                if inv.quantity < 0:
                    inv.quantity = 0
            inv.save()

            return redirect('dashboard')
    else:
        form = EventLogForm()
    return render(request, 'form_template.html', {'form': form, 'title': 'Add Event Log'})

def city_component_create(request):
    if request.method == 'POST':
        form = CityComponentForm(request.POST)
        if form.is_valid():
            comp = form.save()
            formset = ComponentMaterialFormSet(request.POST, instance=comp)
            if formset.is_valid():
                formset.save()
                return redirect('dashboard')
    else:
        form = CityComponentForm()
        formset = ComponentMaterialFormSet()

    return render(request, 'component_form.html', {'form': form, 'formset': formset, 'title': 'Add City Component'})



def dashboard_view(request):
    components = CityComponent.objects.all()
    inventory_qs = MaterialInventory.objects.select_related('material').all()

    
    inventory_dict = {inv.material.id: inv.quantity for inv in inventory_qs}

    
    inventory_labels = [inv.material.name for inv in inventory_qs]
    inventory_data = [inv.quantity for inv in inventory_qs]

    component_progress = []
    component_labels = []
    component_data = []

    for comp in components:
        rows = ComponentMaterial.objects.filter(component=comp).select_related('material')
        total_required = sum(r.required_qty for r in rows)
        total_available = sum(min(r.required_qty, inventory_dict.get(r.material.id, 0)) for r in rows)
        percentage = (total_available / total_required * 100) if total_required > 0 else 0

        breakdown = []
        for r in rows:
            qty_in_inventory = inventory_dict.get(r.material.id, 0)
            breakdown.append({
                'material': r.material.name,
                'required': r.required_qty,
                'available': qty_in_inventory,
                'used': min(r.required_qty, qty_in_inventory)
            })

        component_progress.append({
            'id': comp.id,
            'name': comp.name,
            'status': comp.status,
            'percentage': round(percentage, 2),
            'breakdown': breakdown
        })

        component_labels.append(comp.name)
        component_data.append(round(percentage, 2))

    context = {
        'components': component_progress,
        'component_labels': component_labels,
        'component_data': component_data,
        'inventory_labels': inventory_labels,
        'inventory_data': inventory_data,
    }

    return render(request, 'dashboard.html', context)



def simulate_add_resource(request):
    if request.method != 'POST':
        return JsonResponse({'error':'POST required'}, status=405)

    try:
        payload = json.loads(request.body.decode('utf-8'))
    except Exception:
        payload = request.POST

    mat_name = payload.get('material')
    add_qty = float(payload.get('add_qty', 0))
    comp_id = int(payload.get('component_id')) if payload.get('component_id') else None

    try:
        mat = Material.objects.get(name=mat_name)
    except Material.DoesNotExist:
        return JsonResponse({'error':'material not found'}, status=400)

    inv, _ = MaterialInventory.objects.get_or_create(material=mat)
    current_qty = inv.quantity
    new_qty = current_qty + add_qty

    result = {'material': mat_name, 'current_qty': current_qty, 'new_qty': new_qty}

    if comp_id:
        comp = get_object_or_404(CityComponent, id=comp_id)
        rows = ComponentMaterial.objects.filter(component=comp).select_related('material')
        total_required = sum(r.required_qty for r in rows) if rows else 0

        new_total_available = 0
        for r in rows:
            if r.material == mat:
                new_total_available += min(r.required_qty, inv.quantity + add_qty)
            else:
                new_total_available += min(r.required_qty, MaterialInventory.objects.filter(material=r.material).first().quantity if MaterialInventory.objects.filter(material=r.material).exists() else 0)

        new_percentage = (new_total_available / total_required * 100) if total_required > 0 else 0
        result['component_id'] = comp_id
        result['new_component_percentage'] = round(new_percentage, 2)

    return JsonResponse(result)



def export_inventory_csv(request):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="inventory_report.csv"'
    writer = csv.writer(response)
    writer.writerow(['Material', 'Quantity_kg', 'Status', 'LastUpdated'])

    for inv in MaterialInventory.objects.select_related('material').all():
        writer.writerow([inv.material.name, inv.quantity, inv.status, inv.last_updated])

    return response



def export_dashboard_excel(request):

    inventory_qs = MaterialInventory.objects.select_related('material').all()
    inventory_dict = {inv.material.id: inv.quantity for inv in inventory_qs}

    rows = []

    
    components = CityComponent.objects.all()
    for comp in components:
        comp_materials = ComponentMaterial.objects.filter(component=comp).select_related('material')
        for cm in comp_materials:
            available = inventory_dict.get(cm.material.id, 0)
            used = min(cm.required_qty, available)
            rows.append({
                'Type': 'Component',
                'Component/Material': comp.name,
                'Material Name': cm.material.name,
                'Required Qty': cm.required_qty,
                'Available Qty': available,
                'Used Qty': used,
                'Status': comp.status
            })

    
    for inv in inventory_qs:
        rows.append({
            'Type': 'Inventory',
            'Component/Material': '',
            'Material Name': inv.material.name,
            'Required Qty': '',
            'Available Qty': inv.quantity,
            'Used Qty': '',
            'Status': inv.status
        })

    df = pd.DataFrame(rows)


    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = 'attachment; filename=dashboard.xlsx'
    with pd.ExcelWriter(response, engine='openpyxl') as writer:
        df.to_excel(writer, index=False, sheet_name='Dashboard')
    return response


def analyze_image(request):
    result = None
    if request.method == 'POST':
        form = ImageUploadForm(request.POST, request.FILES)
        if form.is_valid():
            try:
                image_file = form.cleaned_data['image']
                image_data = base64.b64encode(image_file.read()).decode('utf-8')

                
                genai.configure(api_key="AIzaSyCMfwuDkGr0gQc8_j1-onRsSmlq6r6CS1Q")
                
                
                model = genai.GenerativeModel("models/gemini-2.0-flash")

                prompt = """
                Analyze this image of waste on Mars captured by drones and provide a comprehensive analysis:

                QUANTITATIVE MARTIAN WASTE ANALYSIS:

                1. OBJECT IDENTIFICATION & CLASSIFICATION:
                   - Primary object type and specific subtype
                   - Key visual characteristics and features
                   - Estimated dimensions and mass calculation

                2. MATERIAL COMPOSITION ANALYSIS:
                   - Extractable materials with estimated percentages
                   - Quantity estimates for each material (kg)
                   - Material purity and quality assessment

                3. EXTRACTION PROCESS RECOMMENDATIONS:
                   - Most efficient extraction methods for Mars
                   - Expected yield percentages for each material
                   - Resource requirements (energy, water, time)

                4. CONSTRUCTION UTILIZATION PLAN:
                   - Specific building types that can use these materials
                   - Quantity requirements for each construction application
                   - Material allocation strategy

                5. MARTIAN ENVIRONMENTAL ANALYSIS:
                   - How Mars conditions (0.38g gravity, thin atmosphere) affect extraction
                   - Temperature extremes impact on processes
                   - Dust storm considerations

                6. EFFICIENCY METRICS:
                   - Overall extraction efficiency estimate
                   - Processing time requirements
                   - Cost-benefit analysis for Mars operations

                Provide specific numbers, percentages, and quantitative estimates for all aspects.
                Use realistic Mars-based calculations.
                """

                response = model.generate_content([
                    {"mime_type": "image/jpeg", "data": image_data},
                    prompt
                ])

                result = response.text

            except Exception as e:
                result = f"Error processing image: {str(e)}"
    else:
        form = ImageUploadForm()

    return render(request, "analyze_image.html", {"form": form, "result": result})

def city_component_blog(request):

    components = CityComponent.objects.all().order_by('-id') 
    return render(request, 'city_component_blog.html', {'components': components})

def city_component_detail(request, pk):
    
    component = get_object_or_404(CityComponent, pk=pk)
    
    
    component_materials = ComponentMaterial.objects.filter(component=component).select_related('material')
    
    
    inventory_dict = {inv.material.id: inv.quantity for inv in MaterialInventory.objects.all()}


    materials_info = []
    for cm in component_materials:
        available_qty = inventory_dict.get(cm.material.id, 0)
        materials_info.append({
            'material_name': cm.material.name,
            'required_qty': cm.required_qty,
            'available_qty': available_qty,
        })

    context = {
        'component': component,
        'materials_info': materials_info,
    }
    return render(request, 'city_component_detail.html', context)


def releave_volve(request):
    if request.method == 'POST':
        form = volve_ta3res(request.POST)
        if form.is_valid():
        
            air_value = form.cleaned_data['Air']
            
            
            if air_value > 900:
                volve_status = True
                moxi_status = False
            elif air_value < 900:
                volve_status = False
                moxi_status = True
            else:
                volve_status = False
                moxi_status = False
            
            
            instance = form.save(commit=False)
            instance.volve = volve_status
            instance.moxi = moxi_status
            instance.save()
            
            return redirect('releave_volve')
    else:
        form = volve_ta3res()
    
    
    last_record = volve_Ta3res.objects.last()
    
    context = {
        'form': form,
        'last_record': last_record
    }
    return render(request, 'releave_volve.html', context)

