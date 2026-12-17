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
| **8.3.3 — Dockerización de backend y frontend** | Cerrado en cuanto a su implementación | Dockerfiles, configuración externa y contratos consolidados. Las imágenes se validaron en CI y arrancaron internamente en el VPS en 8.3.4.5. |
| **8.3.4 — Integración de infraestructura** | Cerrado el 15 de diciembre de 2026 con el alcance aprobado | Backend y frontend operativos internamente, Caddy detenido y comprobaciones imprescindibles de integración registradas. Las validaciones diferidas siguen en la [matriz](deployment-validation.md). |
| **8.3.5 — Seguridad y preparación de exposición pública** | En curso. 8.3.5.1 cerrado. 8.3.5.2.4 y 8.3.5.3 pendientes de validación | Completar los [subbloques aprobados](#subbloques-de-835) y acreditar los [requisitos previos a la activación](security.md#requisitos-antes-de-activar-caddy). |
| **8.3.6 — Configuración de servicios externos** | Pendiente | Contrastar el inventario efectivo de índices de Atlas y probar transacciones de lectura y escritura, commit y rollback transaccionales. Configurar Mailjet, SPF, DKIM y DMARC, y Mapbox si se habilita. Mantener los envíos bajo una estrategia de validación controlada. |
| **8.3.7 — DNS, HTTPS y validación pública** | Pendiente | Tras la autorización, configurar el DNS de `app.gtog.es`, activar Caddy y verificar resolución, TLS, redirección, exposición y flujos funcionales completos. Conservar la landing de OVH. |
| **8.3.8 — Automatización del despliegue y rollback** | Pendiente de apertura | Diseñar e implementar la [estrategia aprobada de despliegue directo desde GitHub](architecture.md#despliegue-directo-desde-github). Obtener evidencia detallada del apagado ordenado, ensayar el rollback y consolidar la política de actualización de bases y promoción. |
| **8.3.9 — Monitorización y recuperación** | Pendiente | Definir monitorización técnica y operativa de infraestructura y copias, determinar el alcance del backup de OVH y ensayar la [recuperación](disaster-recovery.md), incluida la reversión del firewall. |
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
| **8.3.4.2 — Docker Compose, redes y recursos** | Cerrado en su implementación | La resolución de Compose, el arranque interno, las sondas iniciales y los límites efectivos se observaron en 8.3.4.5. |
| **8.3.4.3 — Configuración externa y secretos** | Cerrado en su preparación | El propietario creó los ficheros efectivos y confirmó sus permisos de lectura en 8.3.4.5. |
| **8.3.4.4 — Configuración definitiva de Caddy** | Cerrado en su implementación | Caddyfile validado en OVH sin publicar puertos. Quedan pendientes el arranque del proxy y las pruebas públicas. |
| **8.3.4.5 — Despliegue y pruebas internas en OVH** | Cerrado el 15 de diciembre de 2026 | [Evidencias](internal-deployment-ovh.md) del arranque en `/opt/gtog`, Atlas, GHCR, Compose, Caddyfile y HTTP directo entre contenedores. |
| **8.3.4.6 — Validación de integración interna** | Cerrado el 15 de diciembre de 2026 con alcance reducido aprobado | [Cinco colecciones en `gtog_prod` y tres respuestas HTTP 401](internal-deployment-ovh.md#validación-de-integración-interna) desde el frontend hacia el backend. Las pruebas diferidas conservan su estado pendiente o parcial. |

### Subbloques de 8.3.5

| Bloque | Estado | Responsable y criterio de cierre |
| --- | --- | --- |
| **8.3.5.1 — Firewall y aislamiento Docker** | Cerrado y aprobado el 16 de diciembre de 2026 | El propietario [validó la política cerrada](docker-firewall.md#validación-en-ovh-del-16-de-diciembre-de-2026) en IPv4 e IPv6, la continuidad de SSH y la persistencia tras recargar UFW y reiniciar Docker y el VPS. Backend y frontend quedaron saludables sin puertos publicados y Caddy siguió detenido. |
| **8.3.5.2 — Monitorización y protección de casos de uso** | Implementación en las aplicaciones consolidada. Integración pendiente | Motor, controles y alertas en el backend. El frontend trata los rechazos operativos y los envíos parciales. |
| **8.3.5.2.4 — Integración de controles operativos** | Cambios de infraestructura implementados. Validación en OVH pendiente | Catálogo cargado y bot privado probado desde el VPS según el propietario. Falta incorporar las credenciales al fichero efectivo, realizar el [redespliegue interno](operational-security-validation.md#redespliegue-interno-en-ovh) y comprobar suspensión, reactivación y alertas emitidas por las aplicaciones. |
| **8.3.5.3 — Seguridad HTTP, aplicación y privacidad** | Caddyfile actualizado. Validaciones pendientes | Comprobar cabeceras, límites HTTP, rutas reservadas, cookies, CSRF, CORS, cabeceras reenviadas y privacidad. Probar CSP en modo Report-Only y completar el [ensayo HTTPS](operational-security-validation.md#con-https-real-en-837) en 8.3.7. |
| **8.3.5.4 — Escaneo y revisión previa a la exposición** | Pendiente de apertura | `gtog_infra`. Escanear los digests seleccionados, revisar hallazgos, verificar la exposición externa en IPv4 e IPv6 y probar el bloqueo de una publicación accidental en un entorno aislado. La apertura pública se reserva para 8.3.7. |

La apertura de los subbloques restantes y de los bloques posteriores requiere aprobación expresa del propietario. Las [validaciones pendientes](deployment-validation.md) mantienen separados los resultados acreditados y las comprobaciones diferidas.
