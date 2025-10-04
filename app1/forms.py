from django import forms
from django.forms import inlineformset_factory
from .models import (
    Material, MaterialGroup, EventLog, CityComponent,
    MaterialInventory, ProcessingMethod, Source,
    ComponentMaterial,volve_Ta3res
)

# -----------------------------
# Material Forms
# -----------------------------
class MaterialForm(forms.ModelForm):
    class Meta:
        model = Material
        fields = '__all__'

class MaterialGroupForm(forms.ModelForm):
    class Meta:
        model = MaterialGroup
        fields = '__all__'

class SourceForm(forms.ModelForm):
    class Meta:
        model = Source
        fields = '__all__'

class MaterialInventoryForm(forms.ModelForm):
    class Meta:
        model = MaterialInventory
        fields = '__all__'

class ProcessingMethodForm(forms.ModelForm):
    class Meta:
        model = ProcessingMethod
        fields = '__all__'


class CityComponentForm(forms.ModelForm):
    class Meta:
        model = CityComponent
        fields = ['name', 'status','img','description']


ComponentMaterialFormSet = inlineformset_factory(
    CityComponent, ComponentMaterial,
    fields=('material','required_qty'),
    extra=1,
    can_delete=True
)

class EventLogForm(forms.ModelForm):
    class Meta:
        model = EventLog
        fields = '__all__'


class ImageUploadForm(forms.Form):
    image = forms.ImageField(label="img")

class volve_ta3res(forms.ModelForm):
    Air = forms.FloatField(
        label='Air',
        widget=forms.NumberInput(attrs={
            'type': 'range',
            'min': '800',
            'max': '1000',
            'step': '10',
            'class': 'form-range',
            'id': 'airSlider',
            'oninput': 'updateAirValue(this.value)'
        })
    )
    
    class Meta:
        model = volve_Ta3res
        fields = '__all__'
        widgets = {
            'volve': forms.HiddenInput(),
            'moxi': forms.HiddenInput(),
        }