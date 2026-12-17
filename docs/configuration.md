# Configuración y secretos por entorno

Cada despliegue combina los digests aprobados con la configuración del entorno. Las plantillas se versionan y los ficheros efectivos solo se preparan en el VPS. Las claves y los comportamientos de arranque se recogen en el [contrato de cada aplicación](deployment-contracts.md).

## Entradas del despliegue

| Entrada | Gestión prevista |
| --- | --- |
| Backend | [Plantilla de producción](../config/backend/application.properties.example). Completar en el fichero efectivo las propiedades de base de datos, URL, origen, remitente y credenciales. La URI de Atlas, las credenciales SMTP y, cuando se habiliten alertas, el token y el ID del chat de Telegram se escriben en el fichero efectivo. [Integración de Telegram](operational-security-validation.md#redespliegue-interno-en-ovh). |
| Frontend | [Plantilla runtime](../config/frontend/runtime.json.example). El fichero efectivo es público por diseño. El JSON mínimo arranca Angular con la cartografía desactivada. |
| Entorno | Compose selecciona `prod`. Alinear base de datos, usuario de Atlas, URL, origen CORS, correo y JSON con producción. Mantener separados datos, credenciales y permisos de otros entornos. |
| Imágenes | [versions.env](../versions.env) selecciona por digest las imágenes de aplicación y Caddy. Promover los mismos digests validados entre entornos. |
| GHCR | Credencial de lectura dedicada al VPS y custodiada por el [cliente Docker](security.md#acceso-privado-a-ghcr). Queda separada de los ficheros de aplicación. |

## Montajes de Compose

Los archivos de origen son relativos a `compose.yaml` y quedan excluidos de Git.

| Servicio | Archivo en el VPS | Destino de solo lectura | Propietario y modo |
| --- | --- | --- | --- |
| Backend | `./config/backend/application.properties` | `/etc/gtog/config/application.properties` | `root:10001`, `0440` |
| Frontend | `./config/frontend/runtime.json` | `/etc/gtog/config/runtime.json` | `root:101`, `0440` |

Los directorios `config`, `config/backend` y `config/frontend` son `root:root` con modo `0700` en el VPS. Instalar o actualizar las plantillas en la copia de despliegue requiere acceso administrativo a esos directorios. Docker Engine accede a los orígenes con privilegios administrativos y monta archivos individuales. Dentro del contenedor, el GID del proceso permite leer el archivo montado. Falta confirmar esa lectura en ambos contenedores en el VPS. Los montajes usan `create_host_path: false`, de modo que un origen ausente impide iniciar el servicio sin crear un directorio en su lugar.

## Preparación en el VPS

Ejecutar desde `/opt/gtog`, el directorio de despliegue del VPS. La copia inicial aborta si ya existe un destino. Para cambios posteriores usar el procedimiento de rotación.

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

`versions.env` contiene `BACKEND_IMAGE` y `FRONTEND_IMAGE` de GHCR y `CADDY_IMAGE` de Docker Hub, todas referencias por digest. El fichero queda reservado a esas referencias. La imagen de Caddy se contrasta con la plataforma y el registro oficial. Las variables del entorno del proceso pueden prevalecer sobre `--env-file versions.env`. Verificar los valores efectivos con el mismo contexto que se usará para operar. [Precedencia de la interpolación en Compose](https://docs.docker.com/compose/how-tos/environment-variables/variable-interpolation/#ways-to-set-variables-with-interpolation)

1. Partir de una imagen validada y publicada por su repositorio de aplicación.
2. Revisar la ejecución, el recibo, la revisión, el digest y los resultados de seguridad.
3. Confirmar con el propietario que el paquete es privado.
4. Comprobar la compatibilidad con la otra imagen y con los datos y la configuración del entorno.
5. Actualizar la referencia correspondiente en `versions.env`.
6. Registrar en Git la combinación y la evidencia que justifica el cambio.
7. Desplegar explícitamente la combinación aprobada en el bloque y entorno autorizados.

Para descargar las imágenes, aplicar el [acceso privado a GHCR](security.md#acceso-privado-a-ghcr). El [procedimiento de rollback](disaster-recovery.md#rollback-de-la-combinación-de-imágenes) usa el historial de Git.

## Transferencia de los archivos versionados

La transferencia manual mediante SCP de los archivos de una revisión aprobada sigue vigente hasta implantar el [despliegue directo desde GitHub](architecture.md#despliegue-directo-desde-github) en 8.3.8.

En el [primer despliegue](internal-deployment-ovh.md#transferencia-y-configuración-efectiva) se transfirieron mediante `git archive` y SSH solo los cinco archivos versionados necesarios. Para futuras transferencias, preparar el directorio de destino y los directorios de configuración con los modos del [montaje](#montajes-de-compose). Desde el repositorio local, usar la revisión aprobada y conservar los metadatos de los directorios existentes al extraer.

```sh
git archive --format=tar '<REVISION_INFRA_APROBADA>' -- compose.yaml versions.env \
  caddy/Caddyfile config/backend/application.properties.example config/frontend/runtime.json.example |
  ssh 'debian@<IP_VPS>' 'sudo tar -xf - -C /opt/gtog --no-overwrite-dir --no-same-owner'
```

Comparar las SHA-256 de los cinco archivos en ambos extremos. Comprobar propietarios y modos tras extraer y restablecer `root:root` y `0700` en los directorios de configuración si fuera necesario. En el primer despliegue, `tar` sobrescribió los modos iniciales y hubo que corregirlos. Los ficheros efectivos, la configuración privada del cliente Docker y los volúmenes quedan fuera del archivo de transferencia.

## Primer despliegue interno en OVH

Procedimiento aplicado en 8.3.4.5, desde `/opt/gtog`. Preparar los ficheros efectivos con `prod`, URL y origen `https://app.gtog.es`, y el runtime mínimo del frontend. Verificar acceso autenticado a Atlas con TLS, la IP de salida autorizada y permisos sobre `gtog_prod`. Mantener Caddy detenido y las aplicaciones sin puertos publicados.

Para impedir envíos SMTP reales en las primeras pruebas, usar los siguientes valores en el fichero efectivo del backend. El smoke test del backend publicado ya usó el host loopback y valores sintéticos no vacíos con `prod`. El contenedor debe carecer de un servicio SMTP en su propio loopback. Mantener los controles de autenticación y STARTTLS de la imagen.

```properties
spring.mail.host=127.0.0.1
app.mail.from=fixture@example.invalid
spring.mail.username=fixture-user
spring.mail.password=fixture-password
```

Evitar acciones de registro, recuperación o invitaciones que intenten enviar mensajes. Antes de pasar a Mailjet, retirar la sobrescritura de host, suministrar credenciales autorizadas y revisar los flujos que generan correos, incluidos los trabajos de invitación pendientes. Conservar la URL definitiva desde la primera prueba.

Verificar acceso privado a GHCR y descarga por digest. Resolver Compose con el perfil inactivo y revisar el modelo completo por separado sin activar contenedores.

```sh
sudo -H docker --config /root/.docker --context default compose --env-file versions.env config --quiet
sudo -H docker --config /root/.docker --context default compose --env-file versions.env config --images
sudo -H docker --config /root/.docker --context default compose --env-file versions.env --profile public config --quiet
sudo -H docker --config /root/.docker --context default compose --env-file versions.env --profile public config --images
```

Comparar las referencias resueltas con `versions.env`. Tras descargar y verificar los digests y preparar ambos montajes, arrancar solo los servicios de aplicación. Los flags usados en el VPS impiden construir imágenes o descargar otras durante el arranque.

```sh
sudo -H docker --config /root/.docker --context default compose --env-file versions.env up -d --no-build --pull never backend frontend
```

Comprobar directamente desde el VPS que Caddy sigue detenido y que los contenedores de aplicación carecen de publicaciones. Revisar lectura de montajes sin exponer contenido, estados y sondas, DNS interno y salida del backend hacia Atlas. Usar peticiones HTTP desde los contenedores, por ejemplo a `/healthz` en loopback del frontend y a `backend:8080/actuator/health` desde la red interna. Registrar recursos observados y revisar los logs. El propietario comprobó el rearranque mediante `stop` y `start` de ambos servicios. El [registro](internal-deployment-ovh.md) recoge los resultados, y la [matriz](deployment-validation.md) mantiene pendientes el detalle del apagado ordenado y la validación en navegador, entre otras comprobaciones.

## Persistencia y verificación de Caddy

Caddy se ejecuta como `10002:10002`, con 256 MiB, 0,5 vCPU, `unless-stopped` y 30 s de parada. El Caddyfile se monta en `/etc/caddy/Caddyfile` en solo lectura y con `create_host_path: false`. Mantenerlo legible, por ejemplo con modo `0644`. La imagen oficial usa `XDG_DATA_HOME=/data`, `XDG_CONFIG_HOME=/config` y trae `cap_net_bind_service=+p` en el binario. Docker Engine en Linux habilita normalmente los puertos bajos dentro de su red bridge. Compose conserva el usuario no privilegiado y no añade `NET_BIND_SERVICE` ni ajustes de red del núcleo. Verificar la escucha efectiva al activar. [Dockerfile oficial](https://github.com/caddyserver/caddy-docker/blob/d322e6686bbce5622d98a04c84fadd43b5eb8c58/2.11/alpine/Dockerfile), [implementación OCI de Docker Engine](https://github.com/moby/moby/blob/master/daemon/oci_linux.go)

El proyecto `gtog` crea los volúmenes `caddy_data` y `caddy_config`, con nombres efectivos `gtog_caddy_data` y `gtog_caddy_config`. `/data` conserva certificados, claves privadas y estado ACME. `/config` conserva el estado de configuración que Caddy pueda persistir. Antes del primer uso, inicializar como administrador la propiedad y modo de las raíces de ambos volúmenes nuevos. En una restauración, verificar también propietarios y permisos del contenido. [Rutas de Caddy](https://caddyserver.com/docs/conventions#file-locations)

```sh
sudo -H docker --config /root/.docker --context default compose --env-file versions.env run --rm --no-deps --user 0:0 --entrypoint /bin/sh caddy -ec '
  chown 10002:10002 /data /config
  chmod 0700 /data /config
'
sudo -H docker --config /root/.docker --context default compose --env-file versions.env run --rm --no-deps --entrypoint /bin/sh caddy -ec '
  test -r /etc/caddy/Caddyfile
  test -w /data
  test -w /config
  exec caddy validate --config /etc/caddy/Caddyfile --adapter caddyfile
'
```

Estos contenedores de una sola ejecución usan la imagen fijada y no publican puertos. El primero solo fija permisos. El segundo conserva el UID de servicio y valida el fichero sin arrancar el proxy. [Puertos de `compose run`](https://docs.docker.com/reference/cli/docker/compose/run/), [comando `caddy validate`](https://caddyserver.com/docs/command-line#caddy-validate)

## Activación pública

El perfil `public` previene arranques ordinarios accidentales. Seleccionar explícitamente `caddy` por nombre también activa su perfil, por lo que un `up caddy` publicaría los puertos. Un contenedor Caddy previamente activado también puede recuperarse por `unless-stopped`. Mantenerlo detenido hasta superar los [requisitos de exposición](security.md#requisitos-antes-de-activar-caddy) y obtener autorización expresa. [Selección explícita de servicios con perfil](https://docs.docker.com/compose/how-tos/profiles/#auto-starting-profiles-and-dependency-resolution)

Comando futuro de activación, reservado al bloque autorizado.

```sh
sudo -H docker --config /root/.docker --context default compose --env-file versions.env --profile public up -d
```

Conservar los volúmenes al recrear contenedores. El [procedimiento de recuperación](disaster-recovery.md#persistencia-de-caddy) distingue su restauración del rollback de imágenes.
