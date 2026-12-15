# GTog · Infraestructura y operaciones

Repositorio de infraestructura, configuración de producción, seguridad, despliegue y operación de GTog, una aplicación de organización de eventos. El MVP funcional está cerrado y validado. El propietario aprobó el cierre del bloque 8.3.2 el 14 de diciembre de 2026 y el cierre documental de 8.3.3.3.

El bloque 8.3.3 está cerrado en cuanto a su implementación. Los pipelines construyeron, validaron y publicaron ambas imágenes privadas en GHCR. El bloque 8.3.4.1 queda cerrado con su consolidación documental. El siguiente bloque es **8.3.4.2 — Docker Compose, redes y recursos**. La descarga e integración en el VPS siguen pendientes.

La arquitectura objetivo utiliza el VPS de OVHcloud con Debian y desplegará Caddy, NGINX con Angular y el backend Java con Spring Boot mediante Docker Compose. MongoDB Atlas, Mailjet y Mapbox proporcionarán servicios externos. Las referencias de aplicación seleccionadas están en [versions.env](versions.env).

El backend se mantiene en `gtog` y el frontend en `gtog_app`. Las referencias consolidadas y el estado de la publicación se recogen en el [plan de producción](docs/roadmap.md).

## Documentación

| Archivo | Contenido |
| --- | --- |
| [AGENTS.md](AGENTS.md) | Alcance del repositorio, autorizaciones y método de trabajo. |
| [docs/architecture.md](docs/architecture.md) | Arquitectura aprobada, servicios y límites de disponibilidad. |
| [docs/deployment-contracts.md](docs/deployment-contracts.md) | Contratos de las aplicaciones y evidencia de publicación en GHCR. |
| [docs/configuration.md](docs/configuration.md) | Configuración por entorno, secretos, permisos y promoción por digest. |
| [docs/deployment-validation.md](docs/deployment-validation.md) | Validaciones pendientes, evidencia y requisitos de publicación. |
| [docs/server-setup.md](docs/server-setup.md) | Preparación del VPS y verificaciones comunicadas. |
| [docs/disaster-recovery.md](docs/disaster-recovery.md) | Recuperación de acceso y estrategia de restauración pendiente de validar. |
| [docs/security.md](docs/security.md) | Controles aplicados, riesgos y requisitos de producción. |
| [docs/roadmap.md](docs/roadmap.md) | Estado, tareas pendientes y criterios de cierre por bloque. |
| [.gitignore](.gitignore) | Exclusiones preventivas para secretos y archivos locales. |
