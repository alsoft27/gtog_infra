# Plan de puesta en producción

## Estado funcional consolidado

Los bloques funcionales **8.1**, **8.2** y **8.4** están cerrados. El propietario completó la validación funcional manual del MVP. Solo se contemplan correcciones imprescindibles para producción antes de publicar.

| Componente | Referencia comunicada | Pruebas superadas |
| --- | --- | ---: |
| Backend · `gtog` | `b164710142c0f75613b891773cb002bf76faa367` | 1.392 |
| Frontend · `gtog_app` | `f9ce31a0b3d082c6191bb80c6f1af3c56bb6d8ff` | 240 |

Estas referencias corresponden al cierre funcional comunicado. Las revisiones locales con la dockerización consolidada y la evidencia posterior figuran en los [contratos de despliegue](deployment-contracts.md) y la [matriz de validación](deployment-validation.md). La publicación remota de las referencias funcionales queda sin confirmar.

## Bloques de producción

Los criterios de cierre de los bloques pendientes sirven para la revisión del propietario. Las decisiones de implementación se tomarán al abrir cada bloque.

| Bloque | Estado | Tareas y criterio de cierre |
| --- | --- | --- |
| **8.3.1 — Diseño de infraestructura** | Cerrado | El propietario aprobó la topología, los servicios y los límites de disponibilidad recogidos en la [arquitectura](architecture.md). |
| **8.3.2 — Preparación y securización del VPS** | Cerrado y aprobado por el propietario el 14 de diciembre de 2026. | Ejecución técnica validada y [preparación del VPS](server-setup.md) consolidada. Siguen vigentes las observaciones, los riesgos y las [validaciones pendientes](security.md#riesgos-y-validaciones-abiertas). |
| **8.3.3 — Dockerización de backend y frontend** | Cerrado en cuanto a su implementación | Dockerfiles, configuración externa y contratos consolidados. Las imágenes se construyeron y validaron en CI en 8.3.4.1. La integración en el VPS sigue pendiente. |
| **8.3.4 — Docker Compose e infraestructura con Caddy** | En curso. Preparación completada hasta 8.3.4.3 | Los pipelines y los contratos de publicación están consolidados. Compose y las plantillas están preparados. Quedan pendientes la configuración efectiva, la validación en el VPS y la integración con Caddy. |
| **8.3.5 — Dominio, DNS y HTTPS** | Pendiente | Configurar el dominio, DNS y HTTPS. Cerrar tras verificar resolución, certificados, redirección HTTP a HTTPS y acceso por el dominio de producción. |
| **8.3.6 — Seguridad de las aplicaciones** | Pendiente | Aprobar la protección frente al abuso e implementar los controles aplicables de la [lista de seguridad](security.md). Cerrar con validación de sesiones, proxy, límites, superficie técnica y tratamiento de datos. |
| **8.3.7 — Servicios externos de producción** | Pendiente | Configurar Atlas, Mailjet y Mapbox. Cerrar al validar autenticación y funcionamiento de Atlas y Mailjet desde el backend, las restricciones de Atlas y Mapbox, y SPF, DKIM y DMARC. |
| **8.3.8 — CI/CD con GitHub Actions y GHCR** | Pendiente | Partir de la construcción y publicación de 8.3.4.1. Pendientes la política de fijación y actualización de bases, la promoción, la automatización del despliegue, las comprobaciones posteriores y el rollback. |
| **8.3.9 — Monitorización, backups y recuperación** | Pendiente | Definir monitorización y copias, determinar el alcance del backup de OVH y ensayar la [recuperación](disaster-recovery.md). Cerrar con comprobaciones documentadas de monitorización, restauración y recuperación de acceso. |
| **8.3.10 — Validación productiva y publicación de la beta** | Pendiente | Ejecutar la validación funcional en producción y las pruebas externas de exposición antes de publicar. Cerrar con la aprobación del propietario y la publicación de la beta. |

### Subbloques de 8.3.3

| Bloque | Estado | Alcance y siguiente validación |
| --- | --- | --- |
| **8.3.3.1 — Dockerización del backend y externalización de la configuración** | Implementación cerrada | Dockerfile, perfiles, configuración externa y validación de arranque implementados. Evidencia CI en 8.3.4.1.1. |
| **8.3.3.2 — Dockerización del frontend y externalización de la configuración runtime** | Implementación cerrada | Dockerfile, NGINX y validación de configuración pública implementados. Evidencia CI en 8.3.4.1.2. |
| **8.3.3.3 — Consolidación de contratos de despliegue** | Cerrado y aprobado por el propietario | Consolidación de los [contratos](deployment-contracts.md), [configuración](configuration.md), [seguridad](security.md) y [matriz de validación](deployment-validation.md). |

### Subbloques de 8.3.4

| Bloque | Estado | Alcance |
| --- | --- | --- |
| **8.3.4.1.1 — Pipeline backend** | Cerrado | Construcción, pruebas, análisis de seguridad y publicación privada verificados el 15 de diciembre de 2026. |
| **8.3.4.1.2 — Pipeline frontend** | Cerrado | Construcción, pruebas, análisis de seguridad y publicación privada verificados el 15 de diciembre de 2026. |
| **8.3.4.1.3 — Consolidación de contratos de publicación** | Cerrado | Evidencia y contratos consolidados. Referencias seleccionadas por digest en [versions.env](../versions.env). |
| **8.3.4.2 — Docker Compose, redes y recursos** | Configuración completada y validada estáticamente | Servicios, redes, montajes, recursos, política de reinicio y [sondas explícitas](deployment-contracts.md#salud-de-compose) definidos. Pendientes las pruebas con Compose, GHCR y Docker Engine en el VPS. |
| **8.3.4.3 — Configuración externa y secretos** | Preparación completada y validada estáticamente | Plantillas, permisos, gestión de credenciales de aplicación y acceso GHCR documentados. Los ficheros efectivos y las comprobaciones en el VPS siguen pendientes. |
| **8.3.4.4 — Configuración de Caddy** | Siguiente bloque, pendiente de apertura | Decidir la URL y TLS del acceso privado mediante túnel SSH. Validar con HTTPS y el comportamiento de cookies y CSRF de `prod`. |

La apertura de 8.3.4.4 y de los bloques posteriores requiere aprobación expresa del propietario. Las [validaciones de integración y despliegue](deployment-validation.md) siguen pendientes.
