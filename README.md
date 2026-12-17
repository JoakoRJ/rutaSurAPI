# RutaSur Fleet & Service API

API REST hecha con Django, Django REST Framework y MySQL para administrar clientes, categorías de servicio, vehículos y órdenes de trabajo. Todo se envía y se recibe en JSON.

> No incluye la parte de autenticación con JWT.

## Instalación

1. Instalar las librerías:
   ```bash
   pip install -r requirements.txt
   ```
2. Encender MySQL (por ejemplo, desde XAMPP).
3. Importar la base de datos: en phpMyAdmin, pestaña **Importar**, elegir `database/rutasur_db.sql`. El archivo crea la base `rutasur_db` con las tablas y los datos de prueba.
4. (Opcional) Copiar `.env.example` como `.env` y cambiar los datos si MySQL tiene otra contraseña. Si no se crea el `.env`, se usa `root` sin contraseña.
5. Ejecutar:
   ```bash
   python manage.py runserver
   ```

Para volver a dejar los datos como al principio, basta con importar otra vez el `.sql`.

También se puede crear la base vacía con `CREATE DATABASE rutasur_db;` y ejecutar `python manage.py migrate`, pero en ese caso queda sin datos.

## Datos de prueba

- **3 clientes:** Transportes Andes Ltda., María José Fuentes y Logística Sur SpA.
- **3 categorías:** Mantención Preventiva y Frenos (activas), y Diagnóstico Electrónico (**inactiva**).
- **4 vehículos:** KDTR45, HJKL23, BBCD12 y PXRT78.
- **6 órdenes:** OT-0001 a OT-0006, dos en cada estado (INGRESADA, EN_REPARACION y FINALIZADA).

## Endpoints

| Ruta | Métodos |
|---|---|
| `/api/clientes/` | GET, POST |
| `/api/clientes/<id>/` | GET, PUT, PATCH, DELETE |
| `/api/categorias/` | GET, POST (filtro opcional `?activa=true` o `?activa=false`) |
| `/api/categorias/<id>/` | GET, PUT, PATCH, DELETE |
| `/api/vehiculos/` | GET, POST |
| `/api/vehiculos/<id>/` | GET, PUT, PATCH, DELETE |
| `/api/ordenes/` | GET, POST |
| `/api/ordenes/<id>/` | GET, PUT, PATCH, DELETE |

Códigos de respuesta:

| Código | Cuándo |
|---|---|
| **200** | Se consultó o se actualizó |
| **201** | Se creó |
| **204** | Se eliminó |
| **400** | Los datos no son válidos |
| **404** | El ID no existe |
| **409** | No se puede eliminar porque tiene órdenes asociadas |

### Ejemplos de payload

POST `/api/clientes/`
```json
{ "rut": "20.111.222-2", "nombre": "Constructora Bío Bío", "correo": "compras@constructorabiobio.cl", "telefono": "+56411234567" }
```

POST `/api/categorias/`
```json
{ "nombre": "Alineación y Balanceo", "descripcion": "Alineación computarizada y balanceo.", "activa": true }
```

POST `/api/vehiculos/`. En `propietario` va el ID del cliente.
```json
{ "patente": "rtsz-91", "marca": "Ford", "modelo": "Ranger", "anio": 2022, "propietario": 4 }
```
La respuesta muestra la patente normalizada y el nombre del dueño:
```json
{ "id": 5, "patente": "RTSZ91", "marca": "Ford", "modelo": "Ranger", "anio": 2022, "propietario": 4, "propietario_nombre": "Constructora Bío Bío" }
```

POST `/api/ordenes/`. Si no se envía `estado`, queda en INGRESADA.
```json
{ "folio": "OT-0100", "vehiculo": 5, "categoria": 2, "diagnostico": "Vibración al frenar a alta velocidad.", "costo_total": "98000.00" }
```
Respuesta:
```json
{ "id": 7, "folio": "OT-0100", "vehiculo": 5, "vehiculo_patente": "RTSZ91", "categoria": 2, "categoria_nombre": "Frenos",
  "diagnostico": "Vibración al frenar a alta velocidad.", "costo_total": "98000.00", "estado": "INGRESADA",
  "fecha_creacion": "2026-12-16T22:15:30.123456-03:00" }
```

## Validaciones (serializers.py)

| Campo / regla | Validación | Método |
|---|---|---|
| RUT | Sin espacios y con guion. Se guarda sin puntos y con K mayúscula. No se puede repetir. | `validate_rut` |
| Patente | Se pasa a mayúsculas, solo letras y números, mínimo 6 caracteres. No se puede repetir. | `validate_patente` |
| Año | Entre 1960 y 2027 | `validate_anio` |
| Costo | Mayor a 0 | `validate_costo_total` |
| Categoría | No se puede usar una categoría inactiva | `validate_categoria` |
| Cierre de orden | FINALIZADA solo con un diagnóstico de 15 caracteres o más | `validate` (usa dos campos) |

Ejemplo de error:
```json
{ "diagnostico": ["Para dejar la orden FINALIZADA el diagnóstico debe tener al menos 15 caracteres."] }
```

## Relaciones

- `Vehiculo.propietario` → Cliente con **CASCADE**: si se borra un cliente, se borran sus vehículos.
- `OrdenTrabajo.vehiculo` y `OrdenTrabajo.categoria` con **PROTECT**: no se puede borrar un vehículo ni una categoría que tenga órdenes. La API responde 409 con un mensaje.

## Pruebas

En la carpeta `pruebas/` está la colección para **Thunder Client** (`RutaSur_API.thunder_collection.json`) y para **Postman** (`RutaSur_API.postman_collection.json`). Tiene 62 casos:

- CRUD correcto en las 4 tablas.
- Un error 400 por cada validación.
- Consultas a IDs que no existen (404).
- Eliminaciones bloqueadas por PROTECT (409).

Hay que ejecutarla en orden y con la base recién importada, porque usa los IDs de los datos de prueba.
