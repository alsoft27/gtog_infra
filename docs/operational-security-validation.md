# Integración de controles operativos y seguridad HTTP

## Evidencia y alcance

El backend `98c9cd5` incorpora el motor, los 20 controles y las alertas de Telegram. El repositorio acredita 1.502 pruebas. El frontend `b9165cd` incorpora el tratamiento de `429`, `503` y envíos parciales, con OpenAPI sincronizado y 275 pruebas. El ajuste de `inlineCritical` del frontend está en curso. La validación en OVH utilizará los digests candidatos aprobados de ambos repositorios, incluido el ajuste del frontend una vez consolidado.

El propietario confirma que `gtog_prod.operational_controls` contiene los 20 documentos, que `OUTBOUND_EMAIL` está suspendido y que ese control y `POLL_NOTICES` tienen notificaciones habilitadas. También confirma que el bot privado se probó desde el VPS. Quedan pendientes la incorporación de sus credenciales al fichero efectivo, la lectura de los controles por la imagen candidata y la entrega de alertas emitidas por el backend.

## Redespliegue interno en OVH

1. **Verificar Atlas.** En Data Explorer, cotejar los 20 `_id` y los campos obligatorios con `docs/operational-controls.initial.json` del backend en `98c9cd5`. El catálogo ya está cargado. Si falta un documento, insertar solo ese ID con la política aprobada. Conservar los cambios de producción, en particular `OUTBOUND_EMAIL.enabled=false` y las notificaciones de ambos interruptores. El permiso objetivo de la aplicación es `find` sobre esta colección. El rol actual `readWrite` sobre `gtog_prod` también permite escribir en ella. Revisar por separado un rol granular y los permisos de inicialización de índices y de ejecución en el resto de las colecciones.
2. **Preparar la revisión candidata.** Con el firewall en `closed` y Caddy detenido, transferir los archivos versionados aprobados mediante el [procedimiento vigente](configuration.md#transferencia-de-los-archivos-versionados), cotejar su integridad y conservar la revisión anterior y los digests recuperables. Mantener el respaldo de cualquier fichero efectivo exclusivamente en el VPS y con permisos restrictivos. Seleccionar explícitamente los nuevos digests aprobados antes de usar los comandos siguientes. Las referencias actuales corresponden a las imágenes anteriores.
3. **Configurar Telegram.** Editar solo el `application.properties` efectivo, con permisos `0440` y propietario `root:10001`. Añadir el token y el ID del chat privado mediante `app.operational.telegram.token` y `app.operational.telegram.chat-id`, y establecer `app.operational.telegram.enabled=true`. No duplicar las propiedades. Comprobar DNS y salida HTTPS a `api.telegram.org:443`. Mantener desactivadas las trazas HTTP que puedan registrar el token de la URL. Conservar SMTP sintético y la suspensión global del correo hasta validar Mailjet.
4. **Validar y recrear solo las aplicaciones.** Usar el mismo cliente Docker que para la descarga autenticada. Comparar las imágenes resueltas con la combinación aprobada y confirmar que solo Caddy declara publicaciones en el modelo completo. El comando de validación de Caddy usa un contenedor de una sola ejecución sin puertos y termina sin arrancar el proxy.

   ```sh
   cd /opt/gtog
   gtog_compose() {
     sudo -H docker --config /root/.docker --context default compose --env-file versions.env "$@"
   }
   gtog_compose --profile public config --quiet
   gtog_compose --profile public config --images
   gtog_compose pull backend frontend
   gtog_compose run --rm --no-deps --pull never --entrypoint caddy caddy \
     validate --config /etc/caddy/Caddyfile --adapter caddyfile
   gtog_compose up -d --no-build --pull never --force-recreate backend frontend
   gtog_compose --profile public ps -a
   sudo /usr/local/sbin/gtog-docker-firewall verify closed
   ```

   Ejecutar la recreación solo si pasaron las comprobaciones anteriores. Confirmar montajes en solo lectura, ambos servicios saludables, respuestas internas de NGINX y backend, ausencia de publicaciones y Caddy detenido. Conservar las salidas sin volcar propiedades, variables, URLs de Telegram ni cuerpos sensibles. Recuperar la combinación anterior si falla la comprobación de salud o la admisión de operaciones por falta de políticas válidas.
5. **Ejercitar el control.** Usar una cuenta de prueba ya activa y un control sin correo, como `EVENT_CREATION`. Conservar el documento original, cambiar `enabled` a `false` y esperar el siguiente refresco válido, normalmente 30 s más la lectura. Confirmar `503 OPERATION_DISABLED`, `no-store` y el aviso en el chat. Reactivar, comprobar que la operación vuelve a admitirse y recibir el aviso correspondiente. Ensayar un límite bajo y temporal en un entorno autorizado, confirmar `429 OPERATION_RATE_LIMITED`, `Retry-After` cuando el plazo se conozca y aviso de recuperación. Restaurar el documento original. La primera política válida establece la referencia y el inicio no envía mensaje de prueba. Hacer las pruebas de envío parcial con transporte simulado o, en 8.3.6, con correo controlado. Mantener `OUTBOUND_EMAIL` suspendido hasta entonces.

## Comprobaciones de Caddy y del navegador

### Antes de la exposición

- Validar el Caddyfile con la imagen fijada. En un entorno autorizado y aislado, comprobar `404` para rutas técnicas y variantes de normalización, y que el proxy conserva la ruta de `/api` y su consulta. Verificar que las cabeceras reenviadas aportadas por el cliente no cambian el esquema o la identidad que usa la aplicación.
- Confirmar un lote legítimo de 100 altas de invitados, el envío manual dentro del máximo de 20 destinatarios y el rechazo de cuerpos superiores a 256 KiB con y sin `Content-Length`. La cota deja margen para el lote de 100 contactos: un ejemplo local de nombres de 100 caracteres Unicode suplementarios serializados con escapes, más sus campos de contacto, ocupó aproximadamente 125 KiB. Es una muestra, ya que el contrato no acota en bytes todos los campos de texto. Comprobar `413`, lectura lenta y que una respuesta legítima de envío no se corta. Los límites de lectura son 5 s para cabeceras, 20 s para cuerpo y 60 s de inactividad. El proxy conserva el tiempo de conexión predeterminado de 3 s y carece de un plazo global de espera de cabeceras del upstream. [Límite de cuerpo de Caddy](https://caddyserver.com/docs/caddyfile/directives/request_body) · [Transporte HTTP](https://caddyserver.com/docs/caddyfile/directives/reverse_proxy#the-http-transport)
- Con marcadores sintéticos distintos en ruta, consulta, cookie, autorización y referente, probar éxitos, redirecciones, errores de aplicación y un upstream deliberadamente inaccesible en el entorno aislado. Verificar que el cuerpo de error de Caddy es genérico y no se almacena en caché, y que los marcadores están ausentes de los tres logs, incluido el texto libre. No provocar el fallo deteniendo servicios de producción. Confirmar que las respuestas `ProblemDetail` que sí llegan desde Spring conservan estado, cuerpo y `Retry-After`.

### Con HTTPS real en 8.3.7

- Verificar certificado y redirección, una única cabecera efectiva de cada política, caché de assets y `no-store` para documentos de invitación, activación y recuperación. Revisar en el navegador login, logout, origen permitido y ajeno, atributos de cookies y CSRF de las mutaciones autenticadas y anónimas. Verificar los mensajes `429` y `503`, la preservación de formularios y los reintentos manuales.
- Revisar la CSP Report-Only en las herramientas del navegador, sin receptor de informes. Recorrer Angular, rutas diferidas, estilos, fuentes locales y calendario. Con Mapbox habilitado y un token público restringido, comprobar Search Box, Static Images y la carga desde `blob:`, con referente de solo origen. Si Mapbox queda desactivado, posponer esa comprobación hasta habilitarlo.
- Tras confirmar los recorridos y resolver las infracciones, cambiar en Caddy únicamente `Content-Security-Policy-Report-Only` a `Content-Security-Policy`. Validar el fichero, aplicar la revisión autorizada y repetir los recorridos. Si aparecen regresiones, volver a Report-Only mientras se corrige la política. Añadir HSTS únicamente en el sitio HTTPS de `app.gtog.es`, tras confirmar HTTPS, sin extenderlo a otros hosts.

El redespliegue interno no sustituye la revisión externa y el escaneo de 8.3.5.4 ni la autorización de apertura. [Estado de las validaciones](deployment-validation.md)
