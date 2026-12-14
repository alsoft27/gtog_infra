# Plan de puesta en producción

## Estado funcional consolidado

Los bloques funcionales **8.1**, **8.2** y **8.4** están cerrados. El propietario completó la validación funcional manual del MVP. Solo se contemplan correcciones imprescindibles para producción antes de publicar.

| Componente | Referencia comunicada | Pruebas superadas |
| --- | --- | ---: |
| Backend · `gtog` | `b164710142c0f75613b891773cb002bf76faa367` | 1.392 |
| Frontend · `gtog_app` | `f9ce31a0b3d082c6191bb80c6f1af3c56bb6d8ff` | 240 |

Los commits corresponden al último estado consolidado comunicado. Su publicación en los repositorios remotos queda sin confirmar.

## Bloques de producción

Los criterios de cierre de los bloques pendientes sirven para la revisión del propietario. Las decisiones de implementación se tomarán al abrir cada bloque.

| Bloque | Estado | Tareas y criterio de cierre |
| --- | --- | --- |
| **8.3.1 — Diseño de infraestructura** | Cerrado | El propietario aprobó la topología, los servicios y los límites de disponibilidad recogidos en la [arquitectura](architecture.md). |
| **8.3.2 — Preparación y securización del VPS** | Cerrado y aprobado por el propietario el 14 de diciembre de 2026. | Ejecución técnica validada y [preparación del VPS](server-setup.md) consolidada. Siguen vigentes las observaciones, los riesgos y las [validaciones pendientes](security.md#riesgos-y-validaciones-abiertas). |
| **8.3.3 — Dockerización de backend y frontend** | Pendiente de apertura | Crear los Dockerfiles en sus respectivos repositorios. Cerrar tras construir y verificar el arranque y funcionamiento de las imágenes de ambos componentes. |
| **8.3.4 — Docker Compose e infraestructura con Caddy** | Pendiente | Definir los tres servicios, el enrutamiento y el acceso a endpoints técnicos. Cerrar tras comprobar el origen único, la conservación del path en `/api` y el filtrado efectivo, con solo Caddy publicando los puertos web. |
| **8.3.5 — Dominio, DNS y HTTPS** | Pendiente | Configurar el dominio, DNS y HTTPS. Cerrar tras verificar resolución, certificados, redirección HTTP a HTTPS y acceso por el dominio de producción. |
| **8.3.6 — Seguridad de las aplicaciones** | Pendiente | Aprobar la protección frente al abuso e implementar los controles aplicables de la [lista de seguridad](security.md). Cerrar con validación de sesiones, proxy, límites, superficie técnica y tratamiento de datos. |
| **8.3.7 — Servicios externos de producción** | Pendiente | Configurar Atlas, Mailjet y Mapbox. Cerrar al validar autenticación y funcionamiento de Atlas y Mailjet desde el backend, las restricciones de Atlas y Mapbox, y SPF, DKIM y DMARC. |
| **8.3.8 — CI/CD con GitHub Actions y GHCR** | Pendiente | Automatizar la construcción, el registro de imágenes privadas, versionadas e inmutables, y el despliegue por Compose. Cerrar tras verificar el apagado ordenado, el impacto sobre invitaciones pendientes, las comprobaciones de salud y el rollback automatizado. |
| **8.3.9 — Monitorización, backups y recuperación** | Pendiente | Definir monitorización y copias, determinar el alcance del backup de OVH y ensayar la [recuperación](disaster-recovery.md). Cerrar con comprobaciones documentadas de monitorización, restauración y recuperación de acceso. |
| **8.3.10 — Validación productiva y publicación de la beta** | Pendiente | Ejecutar la validación funcional en producción y las pruebas externas de exposición antes de publicar. Cerrar con la aprobación del propietario y la publicación de la beta. |

La apertura del bloque 8.3.3 y de cualquier bloque posterior requiere aprobación expresa del propietario.
