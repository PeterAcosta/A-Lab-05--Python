# Django REST Framework

Complementa las [reglas generales](../AGENTS.md) para el desarrollo de APIs.

## Diseño de la API

- Seguir las convenciones de Django REST Framework. Mantener las aplicaciones en
  `apps/` y separar las configuraciones `base`, `dev` y `prod`.
- Usar el modelo de usuario configurado en Django. Validar las entradas con
  serializers y declarar explícitamente los campos expuestos y los de solo lectura.
- Mantener coherentes las rutas, los métodos HTTP, los códigos de estado y las
  respuestas de error. Documentar los cambios que afecten a los clientes.

## Permisos y pruebas

- Limitar las consultas a los datos que puede ver cada usuario. Comprobar permisos
  sobre cada objeto al consultar, modificar o eliminar un recurso.
- Evitar que el cliente asigne campos privilegiados sin autorización.
- Probar los endpoints afectados con datos válidos e inválidos. Cuando haya
  restricciones, cubrir usuarios anónimos, propietarios y terceros según corresponda.
- Ante cambios de modelos o esquema, comprobar las migraciones además de las
  pruebas correspondientes. Aplicar las reglas generales para la suite completa.
