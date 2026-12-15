# Seguridad de producción

## Controles aplicados

El propietario verificó el acceso SSH mediante claves ED25519, la deshabilitación del acceso directo de root y de las autenticaciones por contraseña y teclado interactivo, las actualizaciones automáticas de seguridad sin reinicios automáticos y LLMNR deshabilitado. UFW está activo para IPv4 e IPv6 y la única escucha TCP pública comunicada es SSH.

Docker se administra con sudo, sin acceso remoto al daemon y con rotación local de logs. Se conserva el sudo sin contraseña de la imagen cloud para `debian`. La pérdida de control de una clave administrativa autorizada comprometería el control del VPS. La [preparación del VPS](server-setup.md) recoge los valores efectivos y la [guía de recuperación](disaster-recovery.md) cubre el respaldo y la revocación.

## Riesgos y validaciones abiertas

| Riesgo u observación | Validación pendiente |
| --- | --- |
| Docker puede publicar puertos eludiendo determinadas reglas de UFW. | En 8.3.4, verificar los puertos publicados y el filtrado de contenedores en IPv4 e IPv6. Comprobar la exposición desde fuera del VPS antes de publicar. |
| Las comprobaciones de Atlas y Mailjet solo cubren DNS o conectividad y TLS desde el host, según el servicio. | Probar desde el backend en contenedor la autenticación real y el funcionamiento de ambos servicios. |
| La recuperación mediante respaldo SSH, KVM y backup del VPS carece de ensayo completo comunicado. | Validar los procedimientos de [recuperación](disaster-recovery.md). |
| La entrada del hostname original de OVH aparece duplicada en `/etc/hosts`. | Mantener la observación abierta. El origen sigue sin confirmar y el propietario la considera no bloqueante. |

## Requisitos pendientes de implementación y validación

| Área | Requisitos |
| --- | --- |
| Transporte y proxy | HTTPS obligatorio, cabeceras de seguridad HTTP, tratamiento seguro de cabeceras forwarded y delimitación de la confianza en el proxy. |
| Sesiones y navegador | Cookies y sesiones seguras, configuración de CSRF y CORS acorde con el origen único, y política de referrer adecuada para los enlaces privados de invitación. |
| Abuso y límites | Limitar peticiones en operaciones sensibles y el tamaño de las peticiones. Proteger el registro, la autenticación y las invitaciones públicas frente al abuso. |
| Superficie técnica | Restringir Actuator y los endpoints técnicos. Ejecutar los contenedores con privilegios mínimos. |
| Secretos, logs y datos | Gestionar secretos fuera de Git, proteger tokens y datos personales en los logs y revisar privacidad y protección de datos. |
| Servicios externos | Restringir el acceso a Atlas, configurar SPF, DKIM y DMARC, y limitar el token público de Mapbox al dominio correspondiente. |

## Integración con Caddy

El Compose de 8.3.4.2 mantiene ambos puertos 8080 en los contenedores, sin publicarlos en el host. Actuator y los endpoints internos de NGINX carecen de exposición pública por Compose. El acceso SSH administrativo se mantiene. Caddy será el único servicio que publique HTTP y HTTPS para las aplicaciones y el acceso de prueba mediante túnel SSH se abordará al incorporarlo. Verificar en IPv4 e IPv6 el aislamiento entre redes, la salida del backend hacia Atlas y Mailjet y el filtrado efectivo. La red de salida por sí sola carece de control por destino. UFW por sí solo no garantiza el aislamiento de puertos publicados por Docker.

- **TLS y proxy.** Caddy termina TLS y redirige HTTP a HTTPS. Mantener `server.forward-headers-strategy=none` en el backend `prod`, sin habilitar la válvula Tomcat para cabeceras forwarded. Verificar el tratamiento de cabeceras en el proxy y que los valores de origen aportados por un cliente no se acepten como confiables para generar URLs o aplicar controles.
- **Sesión y CSRF.** Preservar el origen único, `Set-Cookie` y el recorrido de `GET /api/auth/me` que inicializa CSRF. En `prod`, `JSESSIONID` y `gtog_join_…` usan `Secure`, `HttpOnly` y `SameSite=Lax`. La cookie de join se limita a `/api/invitations/join`. `XSRF-TOKEN` usa `Secure` y `SameSite=Lax` y es legible por Angular para enviar `X-XSRF-TOKEN`. El backend exime de CSRF únicamente las mutaciones de invitaciones con sesión anónima. Comprobar CORS con el origen HTTPS declarado y conservar la protección en las mutaciones autenticadas.
- **Rutas técnicas y recursos públicos.** Restringir `/actuator/health` y `/healthz` a comprobaciones internas. Bloquear las rutas técnicas reservadas antes del fallback SPA. Swagger y OpenAPI generado quedan deshabilitados en producción. Mantener pública `/config/mapbox.json` con `no-store`, exclusivamente para datos públicos. Véase el [contrato de integración](deployment-contracts.md#integración-con-caddy).
- **Referente y cartografía.** Preservar `Referrer-Policy: strict-origin` de NGINX y la política de caché por recurso. Los fetch de Mapbox usan `strict-origin` para enviar como máximo el origen. La descarga runtime usa `no-referrer` y los enlaces sensibles externos conservan `no-referrer` o `noreferrer`. Validar Search Box y Static Images con token público restringido al dominio cuando se habiliten.
- **Privacidad de petición y errores.** Minimizar los logs de acceso y error de Caddy, incluidos errores de proxy, redirecciones y peticiones a la API. Evitar URL, parámetros, tokens, cookies, referentes y datos personales, también en logs del backend y trazas. Verificar con valores sintéticos las rutas de invitación, join, activación y recuperación. Tomar como referencia la minimización del [log de NGINX](deployment-contracts.md#rutas-caché-y-logs).

La política definitiva de límites de petición, protección frente a abuso, seguridad de las aplicaciones y privacidad se sigue en 8.3.6. Las pruebas de exposición y filtrado corresponden a 8.3.4 y se repetirán desde el exterior antes de publicar, según la [matriz](deployment-validation.md).

## Propuesta pendiente de aprobación

La distribución estándar de Caddy carece de limitación de peticiones nativa. Se ha propuesto aplicar la protección de operaciones sensibles en el backend y mantener Caddy sin plugins personalizados. Quedan pendientes la aprobación y la definición de la implementación concreta. El [plan de producción](roadmap.md) asigna su validación al bloque de seguridad de las aplicaciones.

## Acceso privado a GHCR

En el VPS, usar un **PAT clásico de GitHub** con alcance `read:packages` y una identidad con acceso de lectura a `gtog-backend` y `gtog-frontend`. Limitar el alcance efectivo mediante los permisos de ambos paquetes. La credencial de despliegue carecerá de `write:packages` y `delete:packages`. El `GITHUB_TOKEN` de publicación pertenece al contexto del workflow. [Autenticación en GitHub Container Registry](https://docs.github.com/en/packages/working-with-a-github-packages-registry/working-with-the-container-registry#authenticating-to-the-container-registry)

El propietario iniciará sesión como el usuario efectivo de Docker que descargará las imágenes. Con la administración actual por sudo, comprobar que el login y Compose usan la misma configuración Docker del usuario efectivo. Entregar el PAT por entrada estándar desde custodia autorizada. Este ejemplo usa un marcador para la fuente privada.

```sh
sudo docker login ghcr.io --username '<USUARIO_GITHUB>' --password-stdin < '<FUENTE_PRIVADA_PAT>'
```

Evitar el token en argumentos, historial, trazas, variables persistentes, Git y `versions.env`. Proteger el directorio de configuración Docker del usuario efectivo con permisos restrictivos y limitar su acceso a operadores autorizados. Usar un almacén de credenciales si está disponible. Si Docker usa `config.json` como respaldo, restringir el fichero a su propietario y tratar su contenido como secreto, dado que base64 no cifra las credenciales. [Almacenamiento de credenciales de Docker](https://docs.docker.com/reference/cli/docker/login/#credential-stores)

Para renovar, el propietario emitirá un reemplazo de alcance equivalente, actualizará la credencial en el contexto Docker de despliegue, comprobará ambos pulls por digest y revocará el PAT anterior en GitHub. Ante sospecha de exposición, revocarlo de inmediato y retirar la credencial anterior del contexto Docker, mediante `docker logout ghcr.io` cuando corresponda. Renovar y volver a verificar las dos descargas.

En 8.3.4.2 queda pendiente comprobar el acceso autenticado desde el VPS y el rechazo de la descarga anónima para ambos digests con un contexto sin credenciales. Verificar resolución DNS y salida HTTPS del VPS hacia GHCR y los servicios que utilice la descarga. El HTTP 404 observado en la página web anónima del paquete backend acredita solo esa consulta web. La prueba de registro deberá distinguir una denegación de acceso de problemas de conectividad o referencias incorrectas.
