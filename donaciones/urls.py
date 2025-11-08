from django.urls import path
from . import views

urlpatterns = [
    path('', views.inicio, name='inicio'),
    path('donantes/', views.lista_donantes, name='lista_donantes'),
    path('donantes/<int:id>/', views.detalle_donante, name='detalle_donante'),
    path('inventario/', views.inventario, name='inventario'),
    path('hospitales/', views.hospitales, name='hospitales'),
    path('solicitudes/', views.solicitudes, name='solicitudes'),
]