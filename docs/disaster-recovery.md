# Recuperación

## Acceso SSH disponible

El propietario configuró dos claves ED25519 independientes y autorizó sus claves públicas en `~/.ssh/authorized_keys` de `debian`. La habitual se identifica como `gtog_ovh_ed25519`. La de recuperación se identifica como `gtog_recovery_ed25519`, está respaldada externamente en almacenamiento seguro y sus copias locales se eliminaron del Mac corporativo. Se verificó la configuración efectiva de SSH tras reiniciar. El uso de la copia externa para un ensayo completo de recuperación no consta como validado.

## Recuperar el acceso con la clave de respaldo

El propietario podrá usar esta secuencia en el ensayo de recuperación pendiente.

1. Recuperar la clave privada de respaldo en un equipo autorizado, con acceso local limitado a su propietario. Mantener la copia bajo custodia durante la intervención.
2. Conectar como `debian` y comprobar la identidad del servidor contra una referencia de confianza. Si la identidad del host ha cambiado, verificar el motivo mediante un canal de administración antes de aceptarla.

   ```bash
   ssh -o IdentitiesOnly=yes -i '<RUTA_CLAVE_RECUPERACION>' -p 22 'debian@<IP_VPS>'
   ```

3. Confirmar que el acceso administrativo funciona con `sudo -l`. Mantener la sesión abierta mientras se sustituye o revoca una clave.
4. Finalizada la intervención, custodiar de nuevo el respaldo y retirar las copias temporales según el procedimiento de custodia del propietario.

## Sustituir y revocar claves

Procedimiento pendiente de ensayo. Aplicarlo desde una sesión administrativa de confianza, ya sea con la otra clave autorizada o mediante la consola si se ha recuperado acceso local.

1. Identificar la clave que se debe retirar mediante su huella pública. Listar las huellas autorizadas con `ssh-keygen -lf ~/.ssh/authorized_keys` mientras se opera como `debian`.
2. Si hay indicios de compromiso, revocar de inmediato la clave afectada retirando su línea de `authorized_keys` desde el acceso de confianza. Revisar sesiones abiertas y los registros de SSH. La revocación impide nuevas autenticaciones con esa clave, pero las sesiones ya establecidas requieren revisión aparte. Si es una rotación planificada, verificar el acceso con la nueva clave antes de retirar la anterior.
3. Generar una clave ED25519 independiente en un equipo autorizado y añadir solo su clave pública a `/home/debian/.ssh/authorized_keys`. Conservar la propiedad de `debian` y los permisos restrictivos del directorio y del archivo.
4. Abrir una sesión nueva con la clave sustituta, comprobar sudo y verificar que la huella retirada ya no figura en el archivo. Conservar un segundo medio de acceso funcional antes de cerrar la sesión de trabajo.
5. Si se rotó la clave de recuperación, actualizar el respaldo externo y comprobar el acceso con la nueva clave.

## Consola KVM de OVH

El 16 de diciembre de 2026 el propietario confirmó que pudo iniciar sesión en la consola KVM del VPS `gtog-prod` con el usuario `debian` y obtener acceso administrativo, independientemente de SSH. Si fallan las dos claves o SSH deja de estar disponible, localizar el VPS en el panel autorizado de OVHcloud y abrir su consola KVM.

La consola permite comprobar el arranque y la conectividad del huésped. Con acceso local autorizado, revisar `authorized_keys`, los permisos o la configuración de SSH según el incidente. Después de una reparación, validar la configuración con `sshd -t` y comprobar una sesión por clave desde el exterior antes de cerrar la consola.

Si la consola no permite iniciar sesión, comprobar en OVHcloud la disponibilidad del modo de rescate y sus requisitos. El procedimiento específico para arrancar en rescate, identificar y montar el sistema de archivos correcto, reparar el acceso de `debian` y volver al arranque normal deberá validarse antes de darlo por disponible. El [estado de SSH](server-setup.md#1-acceso-ssh) corresponde al servicio de red.

## Recuperación del servicio

El VPS incluye el backup automático estándar de OVH. Quedan pendientes el alcance, la retención, la disponibilidad de las copias y una prueba de restauración. El backup del VPS y la recuperación de datos en Atlas requieren comprobaciones independientes.

En el bloque 8.3.9 se definirá qué recuperar, dónde se custodiarán los secretos necesarios, qué objetivos de tiempo y pérdida de datos se aceptarán y cómo se verificará la restauración. El ensayo futuro deberá cubrir la reconstrucción del VPS, el despliegue de una versión identificable, la recuperación de datos cuando corresponda y las comprobaciones de servicio. El rollback de versiones previsto en 8.3.8 se validará por separado de la restauración de infraestructura o datos. Véase el [plan de producción](roadmap.md).

En 8.3.9 queda pendiente el ensayo operativo de [reversión y recuperación del firewall](docker-firewall.md#reversión). La comprobación de acceso administrativo por KVM proporciona una vía de recuperación para ese ensayo. El modo de rescate y la recuperación completa con la clave de respaldo siguen pendientes.

## Rollback de la combinación de imágenes

Recuperar del historial de Git una combinación anterior validada de [versions.env](../versions.env). Confirmar que ambos digests siguen disponibles en GHCR y que sus imágenes son compatibles con la configuración, los contratos entre aplicaciones y los datos actuales. Recuperar la revisión de configuración compatible cuando proceda. Volver a desplegar explícitamente la combinación aprobada, comprobar salud y funcionamiento y registrar el resultado.

Para el redespliegue de controles operativos, usar como referencia la [combinación anterior registrada](deployment-contracts.md#publicación-inicial-y-combinación-anterior-para-rollback). Las imágenes anteriores preceden a los controles operativos y a las alertas de Telegram. Al volver a ellas, mantener el SMTP sintético hasta validar Mailjet.

Recuperar un digest por sí solo no garantiza un rollback funcional. Si cambió de forma incompatible el esquema, el contenido de los datos o el contrato de alguna aplicación, evaluar la recuperación de datos y configuración antes de desplegar. Conservar en GHCR las imágenes necesarias para las combinaciones de rollback. El procedimiento quedará sujeto a ensayo en 8.3.8.

## Recuperación de configuración y credenciales

Git permite recuperar las plantillas y las referencias de imagen, pero los ficheros efectivos solo existen en el VPS. Una recuperación debe recrearlos desde las plantillas y restaurar valores desde una copia segura o regenerar credenciales con cada proveedor. Mantener el acceso a la recuperación limitado a operadores autorizados. Las copias que contengan secretos deben estar cifradas, protegidas y fuera del repositorio. El backup estándar de OVH debe evaluarse por alcance, confidencialidad y restauración antes de contar con él para este procedimiento.

Restaurar los [propietarios y modos](configuration.md#montajes-de-compose) y aplicar la [rotación o revocación](configuration.md#actualización-y-rotación) si hay dudas sobre el origen de una copia. Recuperar el acceso a GHCR con una credencial de lectura dedicada según el [procedimiento de autenticación](security.md#acceso-privado-a-ghcr). Comprobar la lectura de los montajes, el funcionamiento de los servicios y la posibilidad de revocar y regenerar credenciales durante el ensayo de recuperación de 8.3.9.

El [rearranque confirmado en 8.3.4.5](internal-deployment-ovh.md#rearranque-y-estado-final) cubre los dos servicios existentes. Los ensayos de restauración y rollback siguen pendientes.

## Persistencia de Caddy

Conservar los volúmenes `caddy_data` y `caddy_config` durante las recreaciones y los rollbacks ordinarios. `docker compose down -v` los elimina y puede obligar a reemitir certificados, perder estado de ACME y topar con límites de la CA. Si se respaldan, cifrar las copias y restringir el acceso, en especial a `caddy_data`, que contiene claves privadas.

Verificar que los volúmenes restaurados corresponden al despliegue y que Caddy puede leerlos y escribirlos como `10002:10002`. Si se pierde el estado o se sospecha que una clave quedó expuesta, revisar revocación y reemisión antes de reactivar el proxy. Mantener las claves fuera de Git y verificar la restauración en 8.3.9.
