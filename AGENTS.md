# Instrucciones del repositorio

Estas reglas se aplican a todo el repositorio. Antes de trabajar en un proyecto,
consultar también su `AGENTS.md`. Las instrucciones locales precisan las generales
y tienen prioridad dentro de su directorio.

- [Django full-stack](01-Django-full-stack/AGENTS.md)
- [Django REST Framework](02-Django-REST-framework/AGENTS.md)

## Comunicación y aprendizaje

- Responder en español, de forma breve y clara. Escribir código y comentarios en inglés.
- Priorizar soluciones sencillas, didácticas y mantenibles. Respetar la estructura
  existente y evitar abstracciones o dependencias innecesarias.
- Explicar brevemente las decisiones técnicas importantes y advertir sobre riesgos
  concretos de seguridad o mantenimiento.

## Eficiencia y verificación

- Leer solo los archivos relevantes y aprovechar el contexto ya verificado.
- Resolver las tareas sencillas sin subagentes. Evitar repetir análisis o pruebas sin motivo.
- Elegir las comprobaciones según el alcance y el riesgo del cambio.
  Si se modifica el comportamiento, ejecutar las pruebas relacionadas.
- Ejecutar la suite completa del proyecto ante cambios de autenticación, permisos
  o refactorizaciones importantes. Para cambios exclusivamente de documentación,
  revisar el contenido, los enlaces y el diff.
- Informar qué se verificó, los errores encontrados y las comprobaciones pendientes.

## Python y seguridad

- Gestionar las dependencias con `uv`, respetar PEP 8 y usar autopep8 y Pylint
  en los archivos Python modificados.
- Aplicar los controles de autenticación y permisos en el servidor.
- Mantener las credenciales fuera del código y separar desarrollo y producción.
- Utilizar Docker Compose cuando el proyecto lo requiera.

## Git

- Respetar los cambios del desarrollador y limitar las modificaciones a la tarea.
- No realizar commits ni push sin autorización.
