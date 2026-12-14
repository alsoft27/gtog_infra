# GTog · Infraestructura y operaciones

Repositorio de infraestructura, configuración de producción, seguridad, despliegue y operación de GTog, una aplicación de organización de eventos. El MVP funcional está cerrado y validado. El propietario aprobó el cierre del bloque 8.3.2, preparación y securización del VPS, el 14 de diciembre de 2026. El bloque 8.3.3 sigue pendiente de apertura.

La arquitectura aprobada utiliza un VPS de OVHcloud con Debian y Docker Compose. Caddy recibe el tráfico público, NGINX sirve el frontend Angular y Spring Boot ejecuta el backend Java. MongoDB Atlas, Mailjet y Mapbox proporcionan servicios externos. La automatización prevista utiliza GitHub Actions y GHCR.

El backend se mantiene en `gtog` y el frontend en `gtog_app`. Las referencias consolidadas y el estado de la publicación se recogen en el [plan de producción](docs/roadmap.md).

## Documentación

| Archivo | Contenido |
| --- | --- |
| [AGENTS.md](AGENTS.md) | Alcance del repositorio, autorizaciones y método de trabajo. |
| [docs/architecture.md](docs/architecture.md) | Arquitectura aprobada, servicios y límites de disponibilidad. |
| [docs/server-setup.md](docs/server-setup.md) | Preparación del VPS y verificaciones comunicadas. |
| [docs/disaster-recovery.md](docs/disaster-recovery.md) | Recuperación de acceso y estrategia de restauración pendiente de validar. |
| [docs/security.md](docs/security.md) | Controles aplicados, riesgos y requisitos de producción. |
| [docs/roadmap.md](docs/roadmap.md) | Estado, tareas pendientes y criterios de cierre por bloque. |
| [.gitignore](.gitignore) | Exclusiones preventivas para secretos y archivos locales. |
