from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard_view, name='dashboard'),

    
    path('material_group/add/', views.material_group_create, name='material_group_add'),
    path('material/add/', views.material_create_view, name='material_add'),
    path('source/add/', views.source_create, name='source_add'),
    path('material_inventory/add/', views.material_inventory_create, name='material_inventory_add'),
    path('processing_method/add/', views.processing_method_create, name='processing_method_add'),
    path('city_component/add/', views.city_component_create, name='city_component_add'),
    path('event_log/add/', views.event_log_create, name='event_log_add'),
    path('dashboard/export_excel/', views.export_dashboard_excel, name='export_dashboard_excel'),
    path("analyze_image/", views.analyze_image, name="analyze_image"),
    path('city_component/blog/', views.city_component_blog, name='city_component_blog'),
    path('city_component/<int:pk>/', views.city_component_detail, name='city_component_detail'),
    path('releave_volve/', views.releave_volve, name='releave_volve'),
]

    


