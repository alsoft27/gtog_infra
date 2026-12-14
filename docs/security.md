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

## Propuesta pendiente de aprobación

La distribución estándar de Caddy carece de limitación de peticiones nativa. Se ha propuesto aplicar la protección de operaciones sensibles en el backend y mantener Caddy sin plugins personalizados. Quedan pendientes la aprobación y la definición de la implementación concreta. El [plan de producción](roadmap.md) asigna su validación al bloque de seguridad de las aplicaciones.
