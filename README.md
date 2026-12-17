# GTog · Infraestructura y operaciones

Repositorio de infraestructura, configuración de producción, seguridad, despliegue y operación de GTog, una aplicación de organización de eventos. El MVP funcional está cerrado y validado. El propietario aprobó el cierre del bloque 8.3.2 el 14 de diciembre de 2026 y el cierre documental de 8.3.3.3.

El [despliegue y la integración interna en OVH](docs/internal-deployment-ovh.md#validación-de-integración-interna) quedaron cerrados el 15 de diciembre de 2026 con el alcance aprobado. El propietario aprobó el cierre de **8.3.5.1 — Firewall y aislamiento Docker** el 16 de diciembre de 2026 tras [verificar la política cerrada](docs/docker-firewall.md#validación-en-ovh-del-16-de-diciembre-de-2026). Backend y frontend operan en `/opt/gtog` sin puertos publicados y Caddy sigue detenido. Los cambios de infraestructura de **8.3.5.2.4** y **8.3.5.3** están implementados. Quedan pendientes el [redespliegue interno y las pruebas de seguridad HTTP](docs/operational-security-validation.md).

La aplicación se alojará en el VPS de OVHcloud. `gtog.es` y `www.gtog.es` conservan la landing del alojamiento web. Las tres imágenes están fijadas por digest en [versions.env](versions.env) y el proxy está definido en [caddy/Caddyfile](caddy/Caddyfile).

Compose y Caddyfile ya se validaron en el VPS, este último sin arrancar el proxy. Las comprobaciones funcionales internas y las condiciones para la exposición pública siguen en la [matriz de validación](docs/deployment-validation.md).

El backend se mantiene en `gtog` y el frontend en `gtog_app`. Las referencias consolidadas y el estado de la publicación se recogen en el [plan de producción](docs/roadmap.md).

## Documentación

| Archivo | Contenido |
| --- | --- |
| [AGENTS.md](AGENTS.md) | Alcance del repositorio, autorizaciones y método de trabajo. |
| [docs/architecture.md](docs/architecture.md) | Arquitectura aprobada, servicios y límites de disponibilidad. |
| [docs/deployment-contracts.md](docs/deployment-contracts.md) | Contratos de las aplicaciones y evidencia de publicación en GHCR. |
| [docs/configuration.md](docs/configuration.md) | Plantillas, preparación en el VPS, permisos y rotación. |
| [docs/deployment-validation.md](docs/deployment-validation.md) | Validaciones pendientes, evidencia y requisitos de publicación. |
| [docs/internal-deployment-ovh.md](docs/internal-deployment-ovh.md) | Evidencias y estado final del primer despliegue interno. |
| [docs/server-setup.md](docs/server-setup.md) | Preparación del VPS y verificaciones comunicadas. |
| [docs/disaster-recovery.md](docs/disaster-recovery.md) | Recuperación de acceso y estrategia de restauración pendiente de validar. |
| [docs/security.md](docs/security.md) | Controles aplicados, riesgos y requisitos de producción. |
| [docs/roadmap.md](docs/roadmap.md) | Estado, tareas pendientes y criterios de cierre por bloque. |
| [.gitignore](.gitignore) | Exclusiones preventivas para secretos y archivos locales. |
