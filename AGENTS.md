# Instrucciones de trabajo para gtog_infra

Este repositorio contiene la documentación, la configuración, la seguridad, el despliegue y la operación de GTog. El código de aplicación y sus Dockerfiles corresponden a `gtog` (backend) y `gtog_app` (frontend). El propietario ejecuta manualmente las operaciones necesarias sobre el servidor.

## Alcance y autorización

- Trabajar únicamente en las tareas y repositorios autorizados. Consultar `gtog` y `gtog_app` en modo lectura solo si es necesario y se ha autorizado. Preservar el trabajo existente.
- Mantener la numeración del [plan de producción](docs/roadmap.md). Solicitar aprobación expresa antes de abrir un bloque nuevo o ampliar el alcance acordado. La inicialización de `gtog_infra` es documental y termina con la revisión del propietario.
- Requerir autorización expresa para commits, push, despliegues y cambios en GitHub. No conectarse al VPS, ejecutar comandos remotos ni acceder a servicios externos en una actividad documental.
- Mantener intacta la configuración del Mac corporativo, incluido el sistema operativo, SSH, VPN, red, IDE y herramientas. No instalar ni actualizar herramientas, dependencias o paquetes, ni ejecutar navegadores, Playwright o servidores locales.
- Mantener los secretos fuera de Git y de los ejemplos. No buscar ni inspeccionar archivos personales de claves SSH. Usar marcadores para valores sensibles o desconocidos.

## Método de trabajo

- Redactar en castellano y usar enlaces relativos a los documentos de referencia. Registrar cada cambio operativo con su alcance y las verificaciones realizadas.
- Distinguir las decisiones aprobadas, las operaciones con validación manual comunicada, las propuestas pendientes de aprobación, las validaciones pendientes y los riesgos conocidos.
- Informar al propietario de las inconsistencias e incertidumbres que requieran una decisión. Mantener como pendientes los datos o resultados que no se hayan confirmado.
- Tratar los comandos de los procedimientos como referencias para el propietario. En una actividad documental, limitar la verificación a archivos locales y al estado del repositorio. Entregar los cambios para revisión al terminar el alcance autorizado.

## Principios de despliegue

- Aplicar **build once, deploy anywhere**. Construir una imagen por aplicación, versión y arquitectura y promover ese mismo artefacto inmutable entre entornos, identificado por digest.
- Mantener las imágenes independientes del entorno y del proveedor de infraestructura. Externalizar la configuración del despliegue y montar sus ficheros en solo lectura. Cambiar configuraciones, credenciales, dominios o entornos sin recompilar la aplicación ni reconstruir la imagen.
- Separar configuración y secretos. Validar temprano la configuración obligatoria. Mantener los secretos fuera de Git, imágenes, documentación, logs y recursos que recibe el navegador.
- Ejecutar las imágenes con usuarios no privilegiados siempre que sea posible y limitar la exposición pública a los servicios imprescindibles.
- Mantener en `versions.env` únicamente las referencias por digest aprobadas de las aplicaciones y de Caddy. Contrastar las imágenes de aplicación con el cierre del pipeline y su visibilidad privada, y la de Caddy con el registro oficial y su plataforma.
- Resolver Compose con `--env-file versions.env` y contrastar las imágenes efectivas con las referencias aprobadas. Mantener los ficheros efectivos de configuración fuera de Git y los puertos de aplicación sin publicar directamente.
- Versionar solo las plantillas de configuración. Preparar los ficheros efectivos exclusivamente en el VPS y mantener los secretos del backend en su fichero montado, fuera del entorno del contenedor. Mantener la credencial GHCR separada en la configuración privada del cliente Docker del VPS.
- Usar `https://app.gtog.es` como origen de producción. Reservar la activación del servicio Caddy con puertos publicados para después de verificar las condiciones de exposición y obtener autorización expresa. En pruebas internas, arrancar únicamente los dos servicios de aplicación.
