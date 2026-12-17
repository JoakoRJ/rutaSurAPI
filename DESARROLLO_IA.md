# Registro de uso de IA

## Herramienta

Se usó **Claude (Anthropic)** como apoyo en el desarrollo.

## Cómo se usó

1. Le entregué el enunciado de la evaluación y la rúbrica, y le pedí desarrollar la API sin la parte de JWT.
2. Le entregué la transcripción de las clases y el proyecto que hicimos en clases (`apiProject`), para que siguiera la misma forma de trabajar: vistas con `@api_view`, `ModelSerializer` y conexión a MySQL con PyMySQL.
3. Le entregué la transcripción del video que pidió el profesor sobre validaciones en serializers, para hacer las validaciones con `validate_<campo>` y `validate()`.

## Qué se ajustó

- La primera versión usaba `ModelViewSet` y otros extras que no vimos en clases. Pedí cambiar las vistas a funciones con `@api_view`, como el ejemplo `Empleado_List` del profesor, y quitar lo que no pedía la evaluación.
- Siguiendo el video, las validaciones de un solo campo quedaron en `validate_<campo>` (retornando siempre el valor) y la regla que usa dos campos (estado y diagnóstico) quedó en `validate()`. El error se asocia al campo `diagnostico` para que no quede como `non_field_errors`.
- El `.env` quedó opcional, para que el proyecto se pueda ejecutar sin configurar nada extra.

## Cómo se comprobó

- Se ejecutaron las migraciones en MySQL y se importó el respaldo `.sql`.
- Se probaron todos los endpoints con la colección de pruebas (62 casos): CRUD, errores 400 de cada validación, 404 y 409.
