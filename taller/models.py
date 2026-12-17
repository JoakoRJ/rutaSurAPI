from django.db import models


class Cliente(models.Model):
    rut = models.CharField(max_length=12, unique=True)
    nombre = models.CharField(max_length=100)
    correo = models.EmailField(unique=True)
    telefono = models.CharField(max_length=20)

    def __str__(self):
        return f"{self.rut} - {self.nombre}"


class CategoriaServicio(models.Model):
    nombre = models.CharField(max_length=100, unique=True)
    descripcion = models.TextField()
    activa = models.BooleanField(default=True)

    def __str__(self):
        return self.nombre


class Vehiculo(models.Model):
    patente = models.CharField(max_length=10, unique=True)
    marca = models.CharField(max_length=50)
    modelo = models.CharField(max_length=50)
    anio = models.IntegerField()
    # Si se elimina el cliente, se eliminan sus vehículos
    propietario = models.ForeignKey(
        Cliente,
        on_delete=models.CASCADE,
        related_name="vehiculos",
    )

    def __str__(self):
        return f"{self.patente} - {self.marca} {self.modelo}"


class OrdenTrabajo(models.Model):
    ESTADOS = [
        ("INGRESADA", "Ingresada"),
        ("EN_REPARACION", "En reparación"),
        ("FINALIZADA", "Finalizada"),
    ]

    folio = models.CharField(max_length=20, unique=True)
    # PROTECT: no deja borrar un vehículo o una categoría que tenga órdenes
    vehiculo = models.ForeignKey(
        Vehiculo,
        on_delete=models.PROTECT,
        related_name="ordenes",
    )
    categoria = models.ForeignKey(
        CategoriaServicio,
        on_delete=models.PROTECT,
        related_name="ordenes",
    )
    diagnostico = models.TextField()
    costo_total = models.DecimalField(max_digits=10, decimal_places=2)
    estado = models.CharField(max_length=15, choices=ESTADOS, default="INGRESADA")
    fecha_creacion = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.folio} ({self.vehiculo.patente})"
