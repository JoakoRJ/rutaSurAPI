from rest_framework import serializers

from .models import Cliente, CategoriaServicio, Vehiculo, OrdenTrabajo


# ---------------------------------------------------------------
# Cliente
# ---------------------------------------------------------------
class ClienteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Cliente
        fields = ['id', 'rut', 'nombre', 'correo', 'telefono']

    # Validación de un solo campo: validate_<nombre del campo>
    def validate_rut(self, value):
        if ' ' in value:
            raise serializers.ValidationError('El RUT no debe contener espacios.')
        if '-' not in value:
            raise serializers.ValidationError('El RUT debe tener guion antes del dígito verificador (ej: 12345678-5).')

        # Normalizar: sin puntos y con K mayúscula -> 12.345.678-k queda 12345678-K
        rut = value.replace('.', '').upper()

        cuerpo, dv = rut.split('-', 1)
        if not cuerpo.isdigit() or len(cuerpo) < 7 or len(cuerpo) > 8 or len(dv) != 1 or dv not in '0123456789K':
            raise serializers.ValidationError('Formato de RUT inválido (ej: 12345678-5).')

        # Como el RUT se normaliza, se revisa aquí que no esté repetido
        repetidos = Cliente.objects.filter(rut=rut)
        if self.instance:
            repetidos = repetidos.exclude(pk=self.instance.pk)
        if repetidos.exists():
            raise serializers.ValidationError('Ya existe un cliente con este RUT.')

        return rut  # siempre retornar el valor


# ---------------------------------------------------------------
# Categoría de servicio
# ---------------------------------------------------------------
class CategoriaServicioSerializer(serializers.ModelSerializer):
    class Meta:
        model = CategoriaServicio
        fields = ['id', 'nombre', 'descripcion', 'activa']


# ---------------------------------------------------------------
# Vehículo
# ---------------------------------------------------------------
class VehiculoSerializer(serializers.ModelSerializer):
    # Dato legible del dueño (solo lectura). Para crear se envía el ID en "propietario"
    propietario_nombre = serializers.CharField(source='propietario.nombre', read_only=True)

    class Meta:
        model = Vehiculo
        fields = ['id', 'patente', 'marca', 'modelo', 'anio', 'propietario', 'propietario_nombre']

    def validate_patente(self, value):
        # Normalizar: mayúsculas y sin guiones ni espacios -> "ab-cd 12" queda "ABCD12"
        patente = value.upper().replace('-', '').replace(' ', '')

        if not patente.isalnum():
            raise serializers.ValidationError('La patente solo puede tener letras y números.')
        if len(patente) < 6:
            raise serializers.ValidationError('La patente debe tener al menos 6 caracteres alfanuméricos.')

        repetidos = Vehiculo.objects.filter(patente=patente)
        if self.instance:
            repetidos = repetidos.exclude(pk=self.instance.pk)
        if repetidos.exists():
            raise serializers.ValidationError('Ya existe un vehículo con esta patente.')

        return patente

    def validate_anio(self, value):
        if value < 1960 or value > 2027:
            raise serializers.ValidationError('El año debe estar entre 1960 y 2027.')
        return value


# ---------------------------------------------------------------
# Orden de trabajo
# ---------------------------------------------------------------
class OrdenTrabajoSerializer(serializers.ModelSerializer):
    # Datos legibles de las claves foráneas (solo lectura)
    vehiculo_patente = serializers.CharField(source='vehiculo.patente', read_only=True)
    categoria_nombre = serializers.CharField(source='categoria.nombre', read_only=True)

    class Meta:
        model = OrdenTrabajo
        fields = [
            'id', 'folio',
            'vehiculo', 'vehiculo_patente',
            'categoria', 'categoria_nombre',
            'diagnostico', 'costo_total', 'estado', 'fecha_creacion',
        ]

    def validate_costo_total(self, value):
        if value <= 0:
            raise serializers.ValidationError('El costo_total debe ser mayor a 0.')
        return value

    def validate_categoria(self, value):
        # value es el objeto CategoriaServicio que se envió por su ID
        if not value.activa:
            raise serializers.ValidationError(
                f'La categoría "{value.nombre}" está inactiva, no se pueden crear ni actualizar órdenes con ella.'
            )
        return value

    # Validación general: aquí llegan todos los campos juntos en "data".
    # Sirve para reglas que dependen de más de un campo (estado + diagnostico).
    def validate(self, data):
        # En un PATCH pueden no venir todos los campos; en ese caso
        # se usan los que ya tiene guardados la orden (self.instance)
        if self.instance:
            estado = data.get('estado', self.instance.estado)
            diagnostico = data.get('diagnostico', self.instance.diagnostico)
        else:
            estado = data.get('estado', 'INGRESADA')
            diagnostico = data.get('diagnostico', '')

        # Regla de cierre: FINALIZADA necesita diagnóstico de al menos 15 caracteres.
        # Se usa un diccionario para que el error quede asociado al campo "diagnostico"
        # y no como non_field_errors (así el frontend sabe en qué campo mostrarlo).
        if estado == 'FINALIZADA' and len(diagnostico.strip()) < 15:
            raise serializers.ValidationError({
                'diagnostico': 'Para dejar la orden FINALIZADA el diagnóstico debe tener al menos 15 caracteres.'
            })

        # Si en un PATCH no se envía categoría, igual se revisa la que ya tiene la orden
        if self.instance and 'categoria' not in data and not self.instance.categoria.activa:
            raise serializers.ValidationError({
                'categoria': 'La categoría de esta orden está inactiva, no se puede actualizar.'
            })

        return data
