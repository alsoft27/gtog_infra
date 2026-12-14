# Arquitectura de producción

Este documento recoge las decisiones aprobadas en el bloque 8.3.1. El [estado de ejecución](roadmap.md) distingue la preparación del servidor de la infraestructura de aplicación pendiente.

## Infraestructura

| Elemento | Decisión o dato verificado |
| --- | --- |
| Proveedor y ubicación | OVHcloud, Londres, Reino Unido |
| Servidor | VPS-3 2027, hostname `gtog-prod` |
| Capacidad contratada | 6 vCores, 12 GB de RAM, 100 GB NVMe |
| Arquitectura y sistema | AMD64, Debian GNU/Linux 13.6 (Trixie) |
| Kernel verificado | `6.12.121+deb13-cloud-amd64` |
| Reloj | UTC, NTP activo |
| Backup del proveedor | Backup automático estándar incluido. Alcance y recuperación pendientes de verificar. |

La Raspberry Pi queda descartada como servidor de producción en esta fase.

## Componentes y tráfico

Docker Compose gestionará tres contenedores. Caddy será el único que publique los puertos HTTP y HTTPS del host. Terminará TLS, gestionará automáticamente los certificados y redirigirá HTTP a HTTPS. NGINX servirá el frontend Angular compilado y Spring Boot ejecutará el backend Java. Frontend y backend quedarán accesibles internamente sin publicar puertos en el host.

El navegador utilizará un único origen para el frontend y la API. Caddy dirigirá `/api` y sus subrutas al backend conservando el path. La configuración definitiva del enrutamiento y el acceso a los endpoints técnicos quedan pendientes.

```mermaid
flowchart LR
    Browser["Navegador"]
    Mapbox["Mapbox"]
    Atlas["MongoDB Atlas"]
    Mailjet["Mailjet"]
    subgraph VPS["VPS gtog-prod · Docker Compose"]
        Caddy["Caddy · HTTP/HTTPS"]
        Frontend["NGINX · Angular"]
        Backend["Spring Boot · Java"]
        Caddy -->|"Frontend"| Frontend
        Caddy -->|"/api y subrutas · path conservado"| Backend
    end
    Browser -->|"Un único origen"| Caddy
    Browser -->|"Cartografía"| Mapbox
    Backend -->|"Persistencia"| Atlas
    Backend -->|"SMTP con STARTTLS"| Mailjet
```

OVH gestiona el dominio y los buzones de correo existentes. El VPS ejecutará Docker y Compose. MongoDB se ofrecerá mediante Atlas y Java se incluirá en la imagen del backend. MongoDB, Java, Maven, Node.js y Angular CLI quedan fuera de las instalaciones directas en el VPS.

## Disponibilidad

La primera versión utilizará una única instancia del backend con sesiones HTTP en memoria, sin Redis, balanceo entre réplicas ni Kubernetes. Se acepta la interrupción temporal durante los despliegues y la pérdida de sesiones activas al reiniciar el backend.

Los despliegues deberán permitir el apagado ordenado y contemplar el impacto sobre los envíos de invitaciones pendientes en memoria. Las sesiones distribuidas, el escalado horizontal, los despliegues sin interrupción y Kubernetes se reservan para una evolución futura.

## Construcción y despliegue

GitHub Actions y GHCR gestionarán la automatización y las imágenes privadas, versionadas e inmutables. Docker Compose desplegará las versiones. Se contemplan comprobaciones de salud posteriores al despliegue y rollback automatizado.

Cada repositorio de aplicación alojará su Dockerfile. `gtog_infra` alojará la configuración de producción y los procedimientos de despliegue. Los secretos se mantendrán fuera de Git.
