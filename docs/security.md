# Seguridad de producción

## Controles aplicados

El propietario verificó el acceso SSH mediante claves ED25519, la deshabilitación del acceso directo de root y de las autenticaciones por contraseña y teclado interactivo, las actualizaciones automáticas de seguridad sin reinicios automáticos y LLMNR deshabilitado. Al finalizar el [primer despliegue interno](internal-deployment-ovh.md#rearranque-y-estado-final), UFW seguía activo para IPv4 e IPv6 y SSH fue la única escucha externa observada. Caddy permaneció detenido y las aplicaciones carecían de puertos publicados.

Docker se administra con sudo, sin acceso remoto al daemon y con rotación local de logs. Se conserva el sudo sin contraseña de la imagen cloud para `debian`. La pérdida de control de una clave administrativa autorizada comprometería el control del VPS. La [preparación del VPS](server-setup.md) recoge los valores efectivos y la [guía de recuperación](disaster-recovery.md) cubre el respaldo y la revocación. El propietario confirmó que la [política cerrada del firewall de Docker](docker-firewall.md#validación-en-ovh-del-16-de-diciembre-de-2026) funciona en IPv4 e IPv6 y persiste tras recargar UFW, reiniciar Docker y reiniciar el VPS.

## Riesgos y validaciones abiertas

| Riesgo u observación | Validación pendiente |
| --- | --- |
| Docker puede publicar puertos eludiendo determinadas reglas de UFW. Un puerto publicado puede ser accesible por IP aunque falte el registro DNS. | En 8.3.5.4 quedan pendientes la verificación externa IPv4 e IPv6 y la prueba de bloqueo de una publicación accidental en un entorno aislado. Mantener Caddy detenido y los puertos 80 y 443 cerrados hasta la apertura autorizada en 8.3.7. |
| Atlas ya conecta desde el backend, con acceso limitado a `gtog_prod`. Mailjet sigue en modo sintético en el contenedor. | Comprobar colecciones, índices y transacciones en Atlas. Validar la autenticación y el envío controlado con Mailjet en su bloque. |
| El acceso administrativo por KVM está confirmado. Quedan pendientes el ensayo completo con la clave SSH de respaldo, el modo de rescate y la restauración del backup. | Ensayar la [recuperación](disaster-recovery.md), incluida la reversión operativa del firewall en 8.3.9. |
| La entrada del hostname original de OVH aparece duplicada en `/etc/hosts`. | Mantener la observación abierta. El origen sigue sin confirmar y el propietario la considera no bloqueante. |

## Requisitos pendientes de implementación y validación

| Área | Requisitos |
| --- | --- |
| Transporte y proxy | HTTPS obligatorio, cabeceras de seguridad HTTP y validación del descarte de cabeceras reenviadas aportadas por el cliente. La interpretación global en Spring permanece desactivada. |
| Sesiones y navegador | Cookies y sesiones seguras, configuración de CSRF y CORS acorde con el origen único, y política de referrer adecuada para los enlaces privados de invitación. |
| Abuso y límites | Limitar peticiones en operaciones sensibles y el tamaño de las peticiones. Proteger el registro, la autenticación y las invitaciones públicas frente al abuso. |
| Superficie técnica | Restringir Actuator y los endpoints técnicos. Ejecutar los contenedores con privilegios mínimos. |
| Secretos, logs y datos | Gestionar secretos fuera de Git, proteger tokens y datos personales en los logs y revisar privacidad y protección de datos. |
| Servicios externos | Restringir el acceso a Atlas, configurar SPF, DKIM y DMARC, y limitar el token público de Mapbox al dominio correspondiente. |

## Integración con Caddy

Compose mantiene los puertos 8080 dentro de los contenedores. Solo Caddy declara publicaciones, `80/tcp` y `443/tcp` bajo el perfil `public`. El perfil es una protección operativa frente a arranques accidentales. La frontera de seguridad depende del filtrado efectivo de Docker y de la exposición observada desde fuera del VPS. SSH se conserva para administración. La red de salida carece de control por destino.

- **TLS y cabeceras reenviadas.** Caddy añade `X-Content-Type-Options: nosniff`. El Caddyfile elimina las cabeceras de identificación indicadas por el cliente, incluidas `Forwarded`, `X-Forwarded-*` y varias alternativas de IP. `reverse_proxy` conserva `Host` y construye `X-Forwarded-For`, `X-Forwarded-Proto` y `X-Forwarded-Host`. El perfil `prod` conserva `server.forward-headers-strategy=none` y la válvula Tomcat de forwarded desactivada. La URL pública y las cookies seguras se fijan en la aplicación. Verificar que las cabeceras aportadas por clientes no afectan al comportamiento del backend. [Cabeceras del proxy de Caddy](https://caddyserver.com/docs/caddyfile/directives/reverse_proxy#headers)
- **Sesión y CSRF.** Preservar el origen único, `Set-Cookie` y el recorrido de `GET /api/auth/me` que inicializa CSRF. En `prod`, `JSESSIONID` y `gtog_join_…` usan `Secure`, `HttpOnly` y `SameSite=Lax`. La cookie de join se limita a `/api/invitations/join`. `XSRF-TOKEN` usa `Secure` y `SameSite=Lax` y es legible por Angular para enviar `X-XSRF-TOKEN`. El backend exime de CSRF únicamente las mutaciones de invitaciones con sesión anónima. Comprobar CORS con el origen HTTPS declarado y conservar la protección en las mutaciones autenticadas.
- **Rutas técnicas y recursos públicos.** Restringir `/actuator/health` y `/healthz` a comprobaciones internas. Bloquear las rutas técnicas reservadas antes del fallback SPA. Swagger y OpenAPI generado quedan deshabilitados en producción. Mantener pública `/config/mapbox.json` con `no-store`, exclusivamente para datos públicos. Véase el [contrato de integración](deployment-contracts.md#integración-con-caddy).
- **Referente y cartografía.** Preservar `Referrer-Policy: strict-origin` de NGINX y la política de caché por recurso. Los fetch de Mapbox usan `strict-origin` para enviar como máximo el origen. La descarga runtime usa `no-referrer` y los enlaces sensibles externos conservan `no-referrer` o `noreferrer`. Validar Search Box y Static Images con token público restringido al dominio cuando se habiliten.
- **Privacidad de petición y errores.** Caddy deja deshabilitados los access logs. El log operativo usa JSON en stderr, nivel WARN, exclusión de los namespaces de error HTTP y reverse proxy y eliminación de campos estructurados de petición, cabeceras y URI. El filtro estándar no puede borrar el campo fundamental `msg`. Algunos errores pueden incorporar información de petición en texto libre o en otras rutas de logging. Antes de activar, comprobar con marcadores sintéticos en rutas, consultas, cookies, autorización y referentes que respuestas correctas, redirecciones, errores y fallos de conexión a upstreams no exponen esos valores en los registros. Incluir Caddy, NGINX y backend. [Filtrado de logs de Caddy](https://caddyserver.com/docs/caddyfile/directives/log#filter), [opciones del log operativo](https://caddyserver.com/docs/caddyfile/options#log)

La política definitiva de CSP, HSTS, limitación de peticiones, tamaño de peticiones, protección frente a abuso y validación de forwarded headers corresponde a 8.3.5. Caddy preserva las cabeceras de NGINX y los mecanismos de referente de enlaces sensibles. CORS, cookies y CSRF siguen bajo el contrato de las aplicaciones de origen único.

## Requisitos antes de activar Caddy

En 8.3.5 se deben acreditar todos los controles siguientes antes de activar Caddy con puertos publicados.

- Política cerrada compatible con Docker, validada en OVH. Antes de activar, completar en 8.3.5.4 la verificación externa en IPv4 e IPv6 y la prueba aislada de bloqueo. Backend y frontend carecen de puertos publicados.
- Rutas técnicas bloqueadas antes de la redirección y los proxies. Comprobar cabeceras reenviadas y revisar la configuración de sesión y CSRF. Verificar los recorridos HTTPS en navegador en 8.3.7.
- Secretos y volúmenes protegidos. Registros contrastados con marcadores sintéticos, incluidos errores de upstream.
- Protección dinámica por caso de uso, límites de tamaño y tiempos HTTP, y plan controlado para flujos que generan correos.
- Escaneo y revisión de vulnerabilidades de los tres digests seleccionados.

El propietario debe autorizar expresamente la activación. Completar las verificaciones internas sin exposición pública y reservar la comprobación externa con DNS y certificados para 8.3.7. El [perfil de activación](configuration.md#activación-pública) y la [matriz](deployment-validation.md) recogen el procedimiento y la evidencia pendiente.

## Monitorización y protección de casos de uso

La arquitectura está aprobada. El diseño detallado y la implementación quedan para 8.3.5.2 en `gtog`. La instrumentación usará Micrometer y contadores temporales acotados en memoria. MongoDB Atlas alojará la configuración dinámica, con umbrales de advertencia y nivel crítico por caso de uso. La administración inicial se hará mediante Atlas Data Explorer, con desactivación y reactivación manual sin reinicio ni redespliegue. Los umbrales podrán activar límites temporales. Un bot privado de Telegram enviará alertas deduplicadas y avisos de recuperación. Se conservan las cuotas de negocio existentes y la instancia única, sin Redis, plugins de Caddy ni servicios adicionales de infraestructura. La monitorización técnica y operativa de infraestructura pertenece a 8.3.9.

La identificación de IP real, los límites por IP, una IP fija de Caddy para establecer confianza y `ClientIpResolver` se posponen hasta después del MVP. Los límites agregados por operación pueden afectar a usuarios legítimos durante un pico de abuso y los contadores en memoria se reinician con el proceso. El diseño de 8.3.5.2 deberá abordar ambos riesgos y el efecto de una indisponibilidad de Atlas o Telegram.

## Acceso privado a GHCR

Usar un **PAT clásico de GitHub** dedicado al VPS, con fecha de caducidad registrada y solo el alcance `read:packages`. Dejar sin seleccionar `repo`, `write:packages` y `delete:packages`. La identidad necesita permiso de lectura en `gtog-backend` y `gtog-frontend`. El alcance `read:packages` permite leer los paquetes accesibles a esa identidad y por sí mismo no restringe el token a los dos paquetes GTog. Aplicar los permisos mínimos a la identidad y revisar sus accesos efectivos. [Autenticación en GHCR](https://docs.github.com/en/packages/working-with-a-github-packages-registry/working-with-the-container-registry#authenticating-to-the-container-registry), [permisos de GitHub Packages](https://docs.github.com/en/packages/learn-github-packages/about-permissions-for-github-packages#about-scopes-and-permissions-for-package-registries)

En una sesión administrativa autorizada en el VPS, usar `/root/.docker` como configuración privada y el contexto `default` del motor local para login, descarga y Compose. La opción `--config` fija el directorio aunque exista `DOCKER_CONFIG`. Desde Bash, introducir el PAT con eco desactivado. La variable es local al subshell, se pasa por entrada estándar y desaparece al salir. [Configuración del cliente Docker](https://docs.docker.com/reference/cli/docker/#change-the-docker-directory)

```bash
sudo install -d -o root -g root -m 0700 /root/.docker
sudo -v
(
  set +x
  unset gtog_ghcr_pat
  IFS= read -r -s -p 'PAT de lectura de GHCR: ' gtog_ghcr_pat </dev/tty || exit 1
  printf '\n' >/dev/tty
  test -n "$gtog_ghcr_pat" || exit 1
  printf '%s\n' "$gtog_ghcr_pat" |
    sudo -n -H sh -c 'umask 077; exec docker --config /root/.docker --context default login ghcr.io --username "$1" --password-stdin' sh '<USUARIO_GITHUB>'
)
```

Si existe `/root/.docker/config.json`, asegurar propietario `root:root` y modo `0600`. Comprobar solo metadatos. Sin un credential helper, Docker puede guardar el PAT codificado en Base64 en ese fichero. Tratarlo como secreto en reposo, ya que Base64 no cifra. [Almacenamiento de credenciales de Docker](https://docs.docker.com/reference/cli/docker/login/#credential-stores)

```sh
sudo stat -c '%U:%g %a %n' /root/.docker
if sudo test -f /root/.docker/config.json; then
  sudo chown root:root /root/.docker/config.json
  sudo chmod 0600 /root/.docker/config.json
  sudo stat -c '%U:%g %a %n' /root/.docker/config.json
fi
```

Para comprobar la descarga autenticada, usar las referencias completas de backend y frontend de [versions.env](../versions.env). Los comandos de [Compose](configuration.md#primer-despliegue-interno-en-ovh) usan el mismo contexto.

```sh
sudo -H docker --config /root/.docker --context default pull '<REFERENCIA_BACKEND_POR_DIGEST>'
sudo -H docker --config /root/.docker --context default pull '<REFERENCIA_FRONTEND_POR_DIGEST>'
```

Para renovar, emitir un reemplazo con alcance y caducidad definidos, repetir el login, comprobar ambas descargas por digest y revocar el PAT anterior en GitHub. Ante sospecha de exposición, revocar de inmediato y retirar la credencial del cliente Docker antes de volver a autenticar. Para retirar el acceso del cliente, ejecutar `sudo -H docker --config /root/.docker --context default logout ghcr.io`. El cierre de sesión local y la revocación en GitHub son acciones independientes.

En 8.3.4.5 se verificaron el login, los permisos locales de Docker y la descarga autenticada por digest. El propietario confirmó la denegación anónima para ambos paquetes. El HTTP 404 de la página web anónima del backend era una evidencia distinta. Conservar como tareas operativas la renovación y la revocación del PAT. Véase el [registro del despliegue](internal-deployment-ovh.md#ghcr-imágenes-y-compose).
