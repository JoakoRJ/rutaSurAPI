from django.db.models import ProtectedError

from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from taller.models import Cliente, CategoriaServicio, Vehiculo, OrdenTrabajo
from taller.serializers import (
    ClienteSerializer,
    CategoriaServicioSerializer,
    VehiculoSerializer,
    OrdenTrabajoSerializer,
)

# Mensaje cuando se intenta borrar algo que tiene órdenes asociadas (on_delete=PROTECT)
MENSAJE_PROTEGIDO = 'No se puede eliminar porque tiene órdenes de trabajo asociadas.'


# =====================================================================
# CLIENTES
# =====================================================================
@api_view(['GET', 'POST'])
def cliente_list(request):
    # Obtener todos los clientes
    if request.method == 'GET':
        clientes = Cliente.objects.all()
        serializer = ClienteSerializer(clientes, many=True)
        return Response(serializer.data)

    # Crear un cliente nuevo
    elif request.method == 'POST':
        serializer = ClienteSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET', 'PUT', 'PATCH', 'DELETE'])
def cliente_detail(request, pk):
    # Buscar el cliente, si no existe se responde 404
    try:
        cliente = Cliente.objects.get(pk=pk)
    except Cliente.DoesNotExist:
        return Response({'error': 'Cliente no encontrado.'}, status=status.HTTP_404_NOT_FOUND)

    if request.method == 'GET':
        serializer = ClienteSerializer(cliente)
        return Response(serializer.data)

    # PUT actualiza todos los campos, PATCH solo los que se envían (partial=True)
    elif request.method in ['PUT', 'PATCH']:
        serializer = ClienteSerializer(cliente, data=request.data, partial=request.method == 'PATCH')
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    elif request.method == 'DELETE':
        # Al borrar el cliente se borran sus vehículos (CASCADE), pero si algún
        # vehículo tiene órdenes, PROTECT lo impide
        try:
            cliente.delete()
        except ProtectedError:
            return Response({'error': MENSAJE_PROTEGIDO}, status=status.HTTP_409_CONFLICT)
        return Response(status=status.HTTP_204_NO_CONTENT)


# =====================================================================
# CATEGORÍAS DE SERVICIO
# =====================================================================
@api_view(['GET', 'POST'])
def categoria_list(request):
    if request.method == 'GET':
        categorias = CategoriaServicio.objects.all()

        # Filtro opcional por estado: /api/categorias/?activa=true  o  ?activa=false
        activa = request.query_params.get('activa')
        if activa is not None:
            if activa.lower() == 'true':
                categorias = categorias.filter(activa=True)
            elif activa.lower() == 'false':
                categorias = categorias.filter(activa=False)
            else:
                return Response({'activa': 'Use true o false.'}, status=status.HTTP_400_BAD_REQUEST)

        serializer = CategoriaServicioSerializer(categorias, many=True)
        return Response(serializer.data)

    elif request.method == 'POST':
        serializer = CategoriaServicioSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET', 'PUT', 'PATCH', 'DELETE'])
def categoria_detail(request, pk):
    try:
        categoria = CategoriaServicio.objects.get(pk=pk)
    except CategoriaServicio.DoesNotExist:
        return Response({'error': 'Categoría no encontrada.'}, status=status.HTTP_404_NOT_FOUND)

    if request.method == 'GET':
        serializer = CategoriaServicioSerializer(categoria)
        return Response(serializer.data)

    elif request.method in ['PUT', 'PATCH']:
        serializer = CategoriaServicioSerializer(categoria, data=request.data, partial=request.method == 'PATCH')
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    elif request.method == 'DELETE':
        try:
            categoria.delete()
        except ProtectedError:
            return Response({'error': MENSAJE_PROTEGIDO}, status=status.HTTP_409_CONFLICT)
        return Response(status=status.HTTP_204_NO_CONTENT)


# =====================================================================
# VEHÍCULOS
# =====================================================================
@api_view(['GET', 'POST'])
def vehiculo_list(request):
    if request.method == 'GET':
        vehiculos = Vehiculo.objects.all()
        serializer = VehiculoSerializer(vehiculos, many=True)
        return Response(serializer.data)

    elif request.method == 'POST':
        serializer = VehiculoSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET', 'PUT', 'PATCH', 'DELETE'])
def vehiculo_detail(request, pk):
    try:
        vehiculo = Vehiculo.objects.get(pk=pk)
    except Vehiculo.DoesNotExist:
        return Response({'error': 'Vehículo no encontrado.'}, status=status.HTTP_404_NOT_FOUND)

    if request.method == 'GET':
        serializer = VehiculoSerializer(vehiculo)
        return Response(serializer.data)

    elif request.method in ['PUT', 'PATCH']:
        serializer = VehiculoSerializer(vehiculo, data=request.data, partial=request.method == 'PATCH')
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    elif request.method == 'DELETE':
        try:
            vehiculo.delete()
        except ProtectedError:
            return Response({'error': MENSAJE_PROTEGIDO}, status=status.HTTP_409_CONFLICT)
        return Response(status=status.HTTP_204_NO_CONTENT)


# =====================================================================
# ÓRDENES DE TRABAJO
# =====================================================================
@api_view(['GET', 'POST'])
def orden_list(request):
    if request.method == 'GET':
        ordenes = OrdenTrabajo.objects.all()
        serializer = OrdenTrabajoSerializer(ordenes, many=True)
        return Response(serializer.data)

    elif request.method == 'POST':
        serializer = OrdenTrabajoSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET', 'PUT', 'PATCH', 'DELETE'])
def orden_detail(request, pk):
    try:
        orden = OrdenTrabajo.objects.get(pk=pk)
    except OrdenTrabajo.DoesNotExist:
        return Response({'error': 'Orden de trabajo no encontrada.'}, status=status.HTTP_404_NOT_FOUND)

    if request.method == 'GET':
        serializer = OrdenTrabajoSerializer(orden)
        return Response(serializer.data)

    elif request.method in ['PUT', 'PATCH']:
        serializer = OrdenTrabajoSerializer(orden, data=request.data, partial=request.method == 'PATCH')
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    elif request.method == 'DELETE':
        orden.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
