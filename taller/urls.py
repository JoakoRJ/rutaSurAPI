from django.urls import path

from taller.views import (
    cliente_list, cliente_detail,
    categoria_list, categoria_detail,
    vehiculo_list, vehiculo_detail,
    orden_list, orden_detail,
)

urlpatterns = [
    path('clientes/', cliente_list, name='cliente_list'),
    path('clientes/<int:pk>/', cliente_detail, name='cliente_detail'),

    path('categorias/', categoria_list, name='categoria_list'),
    path('categorias/<int:pk>/', categoria_detail, name='categoria_detail'),

    path('vehiculos/', vehiculo_list, name='vehiculo_list'),
    path('vehiculos/<int:pk>/', vehiculo_detail, name='vehiculo_detail'),

    path('ordenes/', orden_list, name='orden_list'),
    path('ordenes/<int:pk>/', orden_detail, name='orden_detail'),
]
