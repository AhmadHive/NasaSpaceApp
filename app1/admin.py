from django.contrib import admin
from .models import (
    MaterialGroup, Source, Material, MaterialInventory,
    ProcessingMethod, CityComponent, ComponentMaterial,
    EventLog
)

@admin.register(MaterialGroup)
class MaterialGroupAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'description')
    search_fields = ('name',)

@admin.register(Source)
class SourceAdmin(admin.ModelAdmin):
    list_display = ('id', 'name')
    search_fields = ('name',)

@admin.register(Material)
class MaterialAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'group', 'source')
    search_fields = ('name',)
    list_filter = ('group', 'source')

@admin.register(MaterialInventory)
class MaterialInventoryAdmin(admin.ModelAdmin):
    list_display = ('id', 'material', 'quantity', 'status', 'last_updated')
    search_fields = ('material__name',)
    list_filter = ('status',)

@admin.register(ProcessingMethod)
class ProcessingMethodAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'output_material')
    filter_horizontal = ('materials_applicable',)

@admin.register(CityComponent)
class CityComponentAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'status')
    search_fields = ('name',)

@admin.register(ComponentMaterial)
class ComponentMaterialAdmin(admin.ModelAdmin):
    list_display = ('id', 'component', 'material', 'required_qty')
    search_fields = ('component__name', 'material__name')

@admin.register(EventLog)
class EventLogAdmin(admin.ModelAdmin):
    list_display = ('id', 'material', 'action', 'quantity', 'timestamp', 'component', 'crew')
    search_fields = ('material__name', 'component__name', 'crew')
    list_filter = ('action', 'timestamp')



