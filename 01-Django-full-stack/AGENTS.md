# Django full-stack

Complementa las [reglas generales](../AGENTS.md) en este proyecto.

## Django

- Mantener las aplicaciones en `mysite/apps/` y las configuraciones `base`, `dev`
  y `prod` separadas en `mysite/config/settings/`.
- Respetar el modelo personalizado `users.User` y las convenciones de Django.
- Centralizar los permisos del directorio en `mysite/apps/users/permissions.py`.
  Usar las mismas reglas en las vistas y en los controles visibles de la interfaz.

## Interfaz

- Mantener los textos de la interfaz en inglés y un diseño sencillo, moderno y sutil.
- Reutilizar los componentes de `mysite/templates/components/`, las variables CSS
  y los estilos existentes. Cuidar la coherencia de iconos, alineación y espaciado.
- Evitar controles duplicados. Conservar la accesibilidad, el diseño adaptable
  y los modos claro y oscuro.

## Verificación según el cambio

Ejecutar los comandos desde `01-Django-full-stack/`. Si se combinan varios tipos
de cambio, cubrir los riesgos relevantes sin repetir pruebas ya incluidas.

| Cambio | Comprobación |
| --- | --- |
| Solo colores, tamaños o espaciado | Revisar el resultado visual cuando sea posible, en ambos temas y en anchos de escritorio y móvil. |
| Plantillas HTML | Usar djLint en los archivos modificados y comprobar las vistas afectadas con pruebas específicas. |
| Formularios, vistas o lógica local | Ejecutar los casos relacionados, incluidos los errores de validación pertinentes. |
| Autenticación o permisos | Probar accesos permitidos y denegados por rol, tanto en la interfaz como mediante solicitudes directas. Ejecutar la suite completa. |
| Modelos, migraciones o configuración que afecte al esquema | Ejecutar las pruebas relacionadas y las dos comprobaciones de migraciones. |
| Refactorización importante | Ejecutar la suite completa. |

Para una prueba puntual, usar `uv run python mysite/manage.py test` seguido del
módulo, clase o método correspondiente. Para la suite completa actual, usar
`uv run python mysite/manage.py test apps.accounts apps.users apps.faker`.

Comprobar cambios de esquema y migraciones pendientes, cuando corresponda,
con `uv run python mysite/manage.py makemigrations --check --dry-run` y
`uv run python mysite/manage.py migrate --check`.
