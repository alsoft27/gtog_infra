# Arquitectura de producción

Este documento recoge las decisiones aprobadas en 8.3.1 y los contratos consolidados en 8.3.3.3. El VPS está preparado. La topología de aplicación es el objetivo de 8.3.4 y su despliegue está pendiente.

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

Docker Compose gestionará tres contenedores. Caddy será el único punto de entrada público de las aplicaciones y el único que publique los puertos HTTP y HTTPS del host. Terminará TLS, gestionará los certificados y redirigirá HTTP a HTTPS. Habrá una instancia de NGINX con Angular y una de Spring Boot, ambas en `8080/tcp` interno y sin puertos publicados en el host. Se conserva el acceso SSH administrativo y la base de [preparación del VPS](server-setup.md).

El navegador usará un único origen. Caddy enviará `/api` y sus subrutas al backend conservando el path y las demás rutas de aplicación al frontend, incluida `/config/mapbox.json`. `/actuator/health` y `/healthz` serán internos. Caddy rechazará las peticiones públicas a rutas técnicas reservadas antes de aplicar el enrutamiento de Angular. Swagger y OpenAPI generado estarán deshabilitados en producción. Véanse el [contrato de integración](deployment-contracts.md#integración-con-caddy) y los [controles de exposición](security.md).

```mermaid
flowchart LR
    Browser["Navegador"]
    Mapbox["Mapbox"]
    Atlas["MongoDB Atlas"]
    Mailjet["Mailjet"]
    subgraph VPS["VPS gtog-prod · Docker Compose"]
        Caddy["Caddy · HTTP/HTTPS"]
        Frontend["NGINX · Angular · 8080 interno"]
        Backend["Spring Boot · Java · 8080 interno"]
        Caddy -->|"Rutas web y JSON público"| Frontend
        Caddy -->|"/api y subrutas · path conservado"| Backend
    end
    Browser -->|"Un único origen"| Caddy
    Browser -->|"Cartografía opcional"| Mapbox
    Backend -->|"Persistencia"| Atlas
    Backend -->|"SMTP con STARTTLS"| Mailjet
```

OVH gestiona el dominio y los buzones de correo existentes. El VPS ejecutará Docker y Compose. MongoDB se ofrecerá mediante Atlas y Java se incluirá en la imagen del backend. MongoDB, Java, Maven, Node.js y Angular CLI quedan fuera de las instalaciones directas en el VPS.

## Disponibilidad

La primera versión utilizará una única instancia del backend con sesiones HTTP en memoria, sin Redis, balanceo entre réplicas ni Kubernetes. Se acepta la interrupción temporal durante los despliegues y la pérdida de sesiones activas al reiniciar el backend.

Los despliegues deberán permitir el apagado ordenado y contemplar el impacto sobre las colas de correo en memoria. La supervisión distinguirá la salida del proceso de la disponibilidad funcional del backend. Los criterios de recuperación tras reinicios del VPS y fallos de arranque se detallan en el [contrato de operación](deployment-contracts.md#salud-y-reinicio). Las sesiones distribuidas, el escalado horizontal, los despliegues sin interrupción y Kubernetes se reservan para una evolución futura.

## Construcción y despliegue

El principio **build once, deploy anywhere** establece una única imagen por aplicación, versión y arquitectura. Se promueve el mismo artefacto por digest entre entornos. Las imágenes son independientes del entorno y del proveedor de infraestructura. Los cambios de configuración, dominio o credenciales se aplican sin recompilar ni reconstruir la imagen.

La configuración específica de cada entorno se monta en solo lectura, se valida al arrancar y se mantiene separada de los secretos. Los secretos quedan fuera de Git y de las imágenes. Los procesos se ejecutarán con usuarios no privilegiados siempre que sea posible y con exposición pública mínima. La [gestión de configuración](configuration.md) detalla cómo aplicar estos principios. GitHub Actions y GHCR se usarán para automatizar la publicación de imágenes privadas y su despliegue, con comprobaciones posteriores y rollback.

## Responsabilidades por repositorio

| Repositorio | Implementado o disponible | Pendiente |
| --- | --- | --- |
| `gtog` | Código backend, configuración común, local y de pruebas, Dockerfile, validación de configuración, controles de seguridad de aplicación ya implementados y contrato backend. | Validación en imagen y controles de aplicación previstos en 8.3.6. |
| `gtog_app` | Código Angular, configuración local y visual, Dockerfile, configuración común de NGINX, carga y validación runtime y contrato frontend. | Validación en imagen y comprobaciones integradas con Caddy y servicios externos. |
| `gtog_infra` | Documentación de arquitectura, VPS, operación y contratos consolidados. | Configuración de cada entorno, referencias por digest, Compose, Caddy, redes, montajes, inyección de secretos, límites, automatización, monitorización, recuperación y validaciones de infraestructura. |
