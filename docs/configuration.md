# Configuración y secretos por entorno

Cada despliegue combina los digests aprobados con la configuración del entorno. Las plantillas se versionan y los ficheros efectivos solo se preparan en el VPS. Las claves y los comportamientos de arranque se recogen en el [contrato de cada aplicación](deployment-contracts.md).

## Entradas del despliegue

| Entrada | Gestión prevista |
| --- | --- |
| Backend | [Plantilla de producción](../config/backend/application.properties.example). Completar en el fichero efectivo las propiedades de base de datos, URL, origen, remitente y credenciales. La URI de Atlas y las credenciales SMTP se escriben directamente en el fichero, sin pasarlas como variables del contenedor. |
| Frontend | [Plantilla runtime](../config/frontend/runtime.json.example). El fichero efectivo es público por diseño. El JSON mínimo arranca Angular con la cartografía desactivada. |
| Entorno | Compose selecciona `prod`. Alinear base de datos, usuario de Atlas, URL, origen CORS, correo y JSON con producción. Mantener separados datos, credenciales y permisos de otros entornos. |
| Imágenes | [versions.env](../versions.env) selecciona las dos imágenes por digest. La etiqueta de revisión forma parte de la evidencia de publicación. Promover el mismo digest validado entre entornos. |
| GHCR | Credencial de lectura dedicada al VPS y custodiada por el [cliente Docker](security.md#acceso-privado-a-ghcr). Queda separada de los ficheros de aplicación. |

## Montajes de Compose

Los archivos de origen son relativos a `compose.yaml` y quedan excluidos de Git.

| Servicio | Archivo en el VPS | Destino de solo lectura | Propietario y modo |
| --- | --- | --- | --- |
| Backend | `./config/backend/application.properties` | `/etc/gtog/config/application.properties` | `root:10001`, `0440` |
| Frontend | `./config/frontend/runtime.json` | `/etc/gtog/config/runtime.json` | `root:101`, `0440` |

Los directorios `config`, `config/backend` y `config/frontend` son `root:root` con modo `0700` en el VPS. Instalar o actualizar las plantillas en la copia de despliegue requiere acceso administrativo a esos directorios. Docker Engine accede a los orígenes con privilegios administrativos y monta archivos individuales. Dentro del contenedor, el GID del proceso permite leer el archivo montado. Falta confirmar esa lectura en ambos contenedores en el VPS. Los montajes usan `create_host_path: false`, de modo que un origen ausente impide iniciar el servicio sin crear un directorio en su lugar.

## Preparación en el VPS

Ejecutar desde la raíz de la copia de despliegue autorizada. La copia inicial aborta si ya existe un destino. Para cambios posteriores usar el procedimiento de rotación.

```sh
sudo install -d -o root -g root -m 0700 -- config config/backend config/frontend
sudo sh -ec '
  umask 077
  test ! -e config/backend/application.properties && test ! -L config/backend/application.properties || exit 1
  test ! -e config/frontend/runtime.json && test ! -L config/frontend/runtime.json || exit 1
  install -T -o root -g 10001 -m 0440 -- config/backend/application.properties.example config/backend/application.properties
  install -T -o root -g 101 -m 0440 -- config/frontend/runtime.json.example config/frontend/runtime.json
'
```

Completar los marcadores del backend mediante un editor administrativo con copias, intercambio e historial desactivados. Escribir los valores de `.properties` sin comillas envolventes. Si un valor incluye una barra inversa o una secuencia de placeholder literal, comprobar el escapado de `.properties` y de Spring antes de aplicarlo. Si Vim ya está disponible, se puede usar esta invocación. Usar `:w!` si el editor advierte de que el archivo es de solo lectura.

```sh
sudo -H sh -c 'umask 077; exec vim -Nu NONE -i NONE -n -c "set nobackup nowritebackup noundofile" -- "$@"' sh config/backend/application.properties
```

Mantener el JSON mínimo del frontend hasta habilitar Mapbox. Tras cualquier edición, restaurar y verificar propietario y modo sin imprimir el contenido.

```sh
sudo chown root:10001 -- config/backend/application.properties
sudo chown root:101 -- config/frontend/runtime.json
sudo chmod 0440 -- config/backend/application.properties config/frontend/runtime.json
sudo stat -c '%U:%g %a %n' -- config config/backend config/frontend \
  config/backend/application.properties config/frontend/runtime.json
```

Introducir los secretos solo en el editor administrativo. Evitar argumentos, historial, variables de entorno de contenedores, logs, salidas de diagnóstico, Git, artefactos de CI y conversaciones con asistentes de IA. El fichero del backend conserva los secretos en texto plano. Los permisos limitan el acceso ordinario. Root y quienes controlen Docker o tengan privilegios equivalentes pueden leerlo.

## Servicios externos

- **MongoDB Atlas.** Usar `gtog_prod` y un usuario exclusivo de producción con permisos limitados a esa base y a las operaciones de lectura, escritura e índices que usa GTog. Comprobar transacciones con esos permisos. Limitar el acceso en Atlas a la IP de salida del VPS y mantener TLS. Si la URI incluye una base, debe ser `gtog_prod`. Aplicar codificación porcentual a los caracteres reservados del usuario o contraseña dentro de la URI, sin codificar toda la cadena. [Formato de URI de MongoDB](https://www.mongodb.com/docs/manual/reference/connection-string-formats/)
- **Mailjet.** Usar las credenciales SMTP, un remitente autorizado y el STARTTLS obligatorio ya configurado en la aplicación. Validar SPF, DKIM y DMARC en el entorno definitivo. El backend solicita a Mailjet desactivar el seguimiento de clics y aperturas mediante `X-Mailjet-TrackClick: 0` y `X-Mailjet-TrackOpen: 0`. La prueba posterior deberá confirmar que los enlaces sensibles llegan sin reescritura.
- **Mapbox.** El JSON mínimo arranca con la cartografía desactivada. Para habilitarla, añadir únicamente la propiedad opcional `publicToken` con el token público de Mapbox y mantener `schemaVersion: 1`. El valor se sirve al navegador. Limitar sus permisos a los servicios necesarios y restringir por URL al dominio aprobado. Validar Search Box y Static Images desde ese dominio.

```json
{
  "schemaVersion": 1,
  "publicToken": "<TOKEN_PUBLICO_MAPBOX>"
}
```

El marcador es deliberadamente inválido como token. Los secretos del backend y las credenciales privadas de Mapbox quedan fuera del JSON.

## Actualización y rotación

1. Identificar el servicio y la credencial afectados. Preparar el valor sustituto con los mismos permisos mínimos según el procedimiento autorizado del proveedor. Mantener el anterior solo durante la transición controlada cuando sea seguro.
2. Editar el fichero efectivo con el procedimiento administrativo y verificar modos y propietarios. Si se opta por sustituirlo atómicamente, preparar el reemplazo en el mismo directorio protegido, con permisos restrictivos desde su creación, y moverlo al destino con su propietario y modo finales.
3. Recrear el servicio afectado con sus mismos digests aprobados. Spring lee la configuración al arrancar. La sustitución atómica puede dejar al bind mount apuntando al archivo anterior hasta recrear el contenedor. Angular carga el runtime al abrir o recargar la página. Evitar depender de una recarga automática.
4. Verificar salud y acceso al servicio sin mostrar valores, revocar la credencial anterior y registrar el cambio por fecha, servicio y referencia de despliegue. Si hay sospecha de exposición, revocar primero el valor anterior. Véase la [recuperación de configuración](disaster-recovery.md#recuperación-de-configuración-y-credenciales).

## Selección y cambio de versiones

`versions.env` es un fichero versionado con dos asignaciones, `BACKEND_IMAGE` y `FRONTEND_IMAGE`. Los valores son referencias completas `ghcr.io/…@sha256:…`. El fichero acepta únicamente esas referencias, sin etiquetas mutables, credenciales ni configuración de aplicación. Caddy tendrá su propia selección en el bloque correspondiente. La interpolación requiere ambas variables con un valor no vacío. Las variables del entorno del proceso pueden prevalecer sobre `--env-file versions.env`. [Precedencia de la interpolación en Compose](https://docs.docker.com/compose/how-tos/environment-variables/variable-interpolation/#ways-to-set-variables-with-interpolation)

1. Partir de una imagen validada y publicada por su repositorio de aplicación.
2. Revisar la ejecución, el recibo, la revisión, el digest y los resultados de seguridad.
3. Confirmar con el propietario que el paquete es privado.
4. Comprobar la compatibilidad con la otra imagen y con los datos y la configuración del entorno.
5. Actualizar la referencia correspondiente en `versions.env`.
6. Registrar en Git la combinación y la evidencia que justifica el cambio.
7. Desplegar explícitamente la combinación aprobada en el bloque y entorno autorizados.

Para descargar las imágenes, aplicar el [acceso privado a GHCR](security.md#acceso-privado-a-ghcr). El [procedimiento de rollback](disaster-recovery.md#rollback-de-la-combinación-de-imágenes) usa el historial de Git.

## Validación y arranque previstos

En un entorno autorizado y desde la raíz del repositorio, resolver primero el modelo con el mismo contexto que se usará para arrancar los servicios.

```sh
sudo -H docker --config /root/.docker --context default compose --env-file versions.env config --quiet
sudo -H docker --config /root/.docker --context default compose --env-file versions.env config --images
```

Comprobar que las dos referencias efectivas coinciden con `versions.env` y que el entorno del proceso carece de valores que las sustituyan. Antes de arrancar, preparar ambos ficheros, comprobar sus permisos para los UID de servicio y validar el acceso de lectura a GHCR. La configuración actual todavía requiere esos elementos y Caddy para constituir un despliegue completo de producción.

```sh
sudo -H docker --config /root/.docker --context default compose --env-file versions.env up -d
```

La [matriz](deployment-validation.md) sigue las verificaciones reales de Compose y Docker Engine en el VPS.

## Primer acceso privado

El perfil `prod` exige URL pública y origen CORS HTTPS y conserva las cookies seguras y CSRF. En 8.3.4.4 se decidirán la URL, el nombre usado por el navegador y la estrategia TLS de Caddy para acceder mediante túnel SSH. El recorrido debe respetar el mismo origen, HTTPS y las políticas de producción de sesión y CSRF.

Las invitaciones automáticas y otros correos pueden incluir la URL configurada y llegar a destinatarios reales. Antes de habilitar recorridos que envíen correo, acordar cómo evitar enlaces temporales y envíos involuntarios. Mantener los envíos fuera de las primeras pruebas hasta disponer de una estrategia controlada.
