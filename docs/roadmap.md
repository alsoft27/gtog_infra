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
| **8.3.4 — Docker Compose e infraestructura con Caddy** | En curso. Implementación completada hasta 8.3.4.4 | Pipelines, Compose, plantillas y Caddyfile preparados. Quedan pendientes el primer despliegue y las pruebas de integración internas. |
| **8.3.5 — Seguridad y preparación de exposición pública** | Pendiente | Implementar y acreditar los [requisitos previos a la activación](security.md#requisitos-antes-de-activar-caddy), incluido firewall compatible con Docker, privacidad, medidas contra abuso y escaneo de imágenes. |
| **8.3.6 — Configuración de servicios externos** | Pendiente | Completar Atlas a partir de la validación imprescindible de 8.3.4.5. Configurar Mailjet, SPF, DKIM y DMARC, y Mapbox si se habilita. Mantener los envíos bajo una estrategia de validación controlada. |
| **8.3.7 — DNS, HTTPS y validación pública** | Pendiente | Tras la autorización, configurar el DNS de `app.gtog.es`, activar Caddy y verificar resolución, TLS, redirección, exposición y recorridos públicos. Conservar la landing de OVH. |
| **8.3.8 — Automatización del despliegue y rollback** | Pendiente | Partir de la publicación de 8.3.4.1. Automatizar despliegue, comprobaciones y rollback. Consolidar la política de actualización de bases y promoción. |
| **8.3.9 — Monitorización y recuperación** | Pendiente | Definir monitorización y copias, determinar el alcance del backup de OVH y ensayar la [recuperación](disaster-recovery.md). |
| **8.3.10 — Publicación de GTog** | Pendiente | Completar la validación integral y obtener la aprobación del propietario para publicar. |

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
| **8.3.4.4 — Configuración definitiva de Caddy** | Implementación completada y validada estáticamente | Dominio definitivo, imagen oficial fijada por manifiesto `linux/amd64`, perfil de activación, proxy y persistencia definidos. Queda pendiente la validación en Docker. |
| **8.3.4.5 — Despliegue y pruebas internas en OVH** | Siguiente bloque, pendiente de apertura | Preparar los ficheros efectivos, resolver GHCR y el acceso de producción a Atlas, y arrancar backend y frontend con SMTP sintético y Caddy detenido. Validar Caddyfile sin publicar puertos. |
| **8.3.4.6 — Validación de integración interna** | Pendiente | Verificar HTTP interno, DNS de servicio, salud, límites, registros y parada ordenada. Reservar HTTPS público y pruebas de navegador para sus bloques. |

La apertura de 8.3.4.5 y de los bloques posteriores requiere aprobación expresa del propietario. Las [validaciones de integración y despliegue](deployment-validation.md) siguen pendientes.
