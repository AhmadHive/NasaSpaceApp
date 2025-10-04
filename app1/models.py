from django.db import models


class MaterialGroup(models.Model):
    name = models.CharField(max_length=50)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name

class Source(models.Model):
    name = models.CharField(default='IDK', max_length=100)

    def __str__(self):
        return self.name

class Material(models.Model):
    name = models.CharField(max_length=100)
    group = models.ForeignKey(MaterialGroup, on_delete=models.CASCADE, related_name='materials')
    source = models.ForeignKey(Source, on_delete=models.CASCADE, related_name='materials')
    properties = models.JSONField(blank=True, null=True)
    usage = models.TextField(blank=True)

    def __str__(self):
        return self.name


class MaterialInventory(models.Model):
    material = models.ForeignKey(Material, on_delete=models.CASCADE, related_name='inventories')
    quantity = models.FloatField(default=0)  
    status = models.CharField(max_length=50, default="collected")
    last_updated = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.material.name} — {self.quantity} kg"

class ProcessingMethod(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    materials_applicable = models.ManyToManyField(Material, related_name='processing_methods')
    output_material = models.ForeignKey(Material, on_delete=models.SET_NULL, null=True, blank=True, related_name='produced_by')

    def __str__(self):
        return self.name


class CityComponent(models.Model):
    name = models.CharField(max_length=100)
    status = models.CharField(max_length=50, default="pending")
    img=models.ImageField(blank=True)
    description=models.CharField(blank=True)

    def __str__(self):
        return self.name

class ComponentMaterial(models.Model):
    component = models.ForeignKey(CityComponent, on_delete=models.CASCADE, related_name='component_materials')
    material = models.ForeignKey(Material, on_delete=models.CASCADE)
    required_qty = models.FloatField(default=0) 

    class Meta:
        unique_together = ('component','material')

    def __str__(self):
        return f"{self.component.name} <- {self.material.name} ({self.required_qty} kg)"


class EventLog(models.Model):
    material = models.ForeignKey(Material, on_delete=models.CASCADE)
    action = models.CharField(max_length=50)
    quantity = models.FloatField()
    timestamp = models.DateTimeField(auto_now_add=True)
    component = models.ForeignKey(CityComponent, on_delete=models.SET_NULL, null=True, blank=True)
    crew = models.CharField(max_length=100, blank=True)
    notes = models.TextField(blank=True)

    def __str__(self):
        return f"{self.action} {self.quantity}kg {self.material.name} @ {self.timestamp}"






class volve_Ta3res(models.Model):
    Air=models.FloatField()
    volve=models.BooleanField(default=False)
    moxi=models.BooleanField(default=False)

