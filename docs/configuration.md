# Configuración y secretos por entorno

Cada despliegue combina una referencia a la imagen por digest con la configuración de su entorno. Las rutas, los campos requeridos y los identificadores de variables son los del [contrato de cada aplicación](deployment-contracts.md). Los valores efectivos, los ficheros de despliegue y el mecanismo de custodia quedan pendientes de los bloques correspondientes.

## Entradas del despliegue

| Entrada | Gestión prevista |
| --- | --- |
| Configuración no confidencial del backend | Mantener por entorno las propiedades de base de datos, URL pública, origen CORS, remitente y ajustes operativos que corresponda sobreescribir. El fichero de propiedades declara las claves obligatorias y usa referencias a variables para los valores sensibles. Montarlo como fichero de solo lectura y conservar la guarda de la imagen. |
| Configuración pública del frontend | Preparar un JSON por entorno con `schemaVersion: 1` y, si se habilita Mapbox, un token público restringido al dominio del entorno. Montarlo en solo lectura. El navegador recibe todo el fichero, incluidas las propiedades que Angular ignore. Mantener el despliegue operativo con un JSON válido sin token cuando se desactive la cartografía. |
| Secretos del backend | Suministrar la URI de MongoDB y las credenciales SMTP mediante los nombres de variables que recoge el contrato. Custodiar los valores fuera de Git y de las imágenes, con acceso limitado al proceso y a operadores autorizados. Si se usa un fichero privado para aportar el entorno, debe quedar fuera del repositorio y con permisos restrictivos. Evitar imprimir el entorno efectivo, valores expandidos o URLs con credenciales en registros y diagnósticos. El mecanismo concreto de custodia e inyección se decidirá en los bloques de despliegue y automatización. |
| Identidad del entorno | Seleccionar explícitamente `dev` o `prod` para el backend. Alinear base de datos, credenciales de Atlas, URL, origen CORS, correo y configuración runtime. Mantener separados los datos y permisos de cada entorno. El perfil `test` pertenece al repositorio de aplicación. |
| Imágenes | [versions.env](../versions.env) selecciona las dos imágenes por digest. La etiqueta de revisión forma parte de la evidencia de publicación. Promover el mismo digest validado entre entornos. |
| Recursos | Mantener los límites y parámetros operativos junto a la configuración del entorno. Los valores iniciales del contrato quedan sujetos a medir consumo, tiempos de arranque y parada y comportamiento bajo carga. |

Ejemplos de referencias sin valores efectivos.

```text
spring.mongodb.uri=${MONGODB_URI:}
<REGISTRO>/<REPOSITORIO>@sha256:<DIGEST_VALIDADO>
```

Los secretos quedan fuera de documentación, logs y recursos del navegador. La configuración pública del frontend admite un token público de Mapbox. Las credenciales privadas o administrativas de Mapbox quedan fuera de ese fichero.

## Permisos y cambios de configuración

1. Preparar y revisar los ficheros no confidenciales en el entorno previsto. Conceder lectura al UID:GID efectivo, `10001:10001` para el backend y `101:101` para el frontend, y permiso de búsqueda en los directorios que corresponda. Mantener el montaje de solo lectura y proteger los ficheros y sus directorios de cambios por usuarios no autorizados.
2. Registrar el digest, perfil y revisión de configuración que forman cada despliegue. Antes de activar un cambio, comprobar el origen de la configuración, los permisos, el fichero disponible y sus valores públicos. Los valores secretos se referencian mediante su mecanismo de custodia.
3. Aplicar cambios de configuración sin reconstruir la imagen. El backend relee la configuración al iniciar. El frontend aplica el JSON al abrir o recargar la página. Si una sustitución del fichero deja un bind mount apuntando al anterior, recrear el contenedor con el mismo digest y comprobar la configuración servida.
4. Conservar la revisión anterior de los ficheros no confidenciales y su correspondencia con los digests. Ante rollback, restaurar una combinación compatible de imagen y configuración, verificar los montajes y repetir las comprobaciones de servicio del entorno. Revisar la compatibilidad con los secretos vigentes y mantener el acceso a valores anteriores sujeto a la política de rotación y revocación. El [plan de recuperación](disaster-recovery.md) cubre los ensayos de restauración.

## Estructura futura propuesta

La estructura es ilustrativa. El bloque 8.3.4 definirá las rutas efectivas.

```text
gtog_infra/
├── environments/
│   └── <entorno>/
│   │   ├── <configuración-no-confidencial-backend>
│   │   ├── <configuración-pública-frontend>
│   │   └── <referencias-por-digest-y-límites>
├── compose/
│   └── <definición-de-servicios-y-redes>
└── caddy/
    └── <enrutamiento-y-política-HTTP>
```

El material secreto se custodiará en una ubicación externa al árbol. Las decisiones y pruebas pendientes se siguen en la [matriz de validación](deployment-validation.md).

## Selección y cambio de versiones

`versions.env` es un fichero versionado con dos asignaciones, `BACKEND_IMAGE` y `FRONTEND_IMAGE`. Los valores son referencias completas `ghcr.io/…@sha256:…`. El fichero acepta únicamente esas referencias, sin etiquetas mutables, credenciales ni configuración de aplicación. Caddy tendrá su propia selección en el bloque correspondiente. En 8.3.4.2, Docker Compose consumirá las dos variables mediante `--env-file versions.env`. La revisión de la configuración resuelta deberá confirmar que el entorno del operador no sobreescribe las referencias aprobadas.

1. Partir de una imagen validada y publicada por su repositorio de aplicación.
2. Revisar la ejecución, el recibo, la revisión, el digest y los resultados de seguridad.
3. Confirmar con el propietario que el paquete es privado.
4. Comprobar la compatibilidad con la otra imagen y con los datos y la configuración del entorno.
5. Actualizar la referencia correspondiente en `versions.env`.
6. Registrar en Git la combinación y la evidencia que justifica el cambio.
7. Desplegar explícitamente la combinación aprobada en el bloque y entorno autorizados.

Para descargar las imágenes, aplicar el [acceso privado a GHCR](security.md#acceso-privado-a-ghcr). El [procedimiento de rollback](disaster-recovery.md#rollback-de-la-combinación-de-imágenes) usa el historial de Git.
