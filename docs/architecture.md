# Arquitectura de producción

Este documento recoge las decisiones aprobadas en 8.3.1 y los contratos consolidados en 8.3.3.3. El [primer despliegue interno](internal-deployment-ovh.md) dejó backend y frontend operativos. La exposición pública sigue pendiente.

## Infraestructura

| Elemento | Decisión o dato verificado |
| --- | --- |
| Proveedor y ubicación | OVHcloud, Londres, Reino Unido |
| Servidor | VPS-3 2027, hostname `gtog-prod` |
| Capacidad contratada | 6 vCores, 12 GB de RAM, 100 GB NVMe |
| Arquitectura y sistema | `linux/amd64`, Debian GNU/Linux 13.8 (Trixie) observado el 15 de diciembre de 2026. |
| Kernel verificado | `6.12.121+deb13-cloud-amd64` |
| Reloj | UTC, NTP activo |
| Backup del proveedor | Backup automático estándar incluido. Alcance y recuperación pendientes de verificar. |

La Raspberry Pi queda descartada como servidor de producción en esta fase.

## Topología de Compose

[compose.yaml](../compose.yaml) define el proyecto `gtog`, desplegado internamente en `/opt/gtog`. Backend y frontend escuchan en `8080/tcp` en sus contenedores. El primer despliegue verificó la resolución de `backend` desde el frontend en `gtog_internal`. El frontend arranca con independencia del backend. Caddy pertenece al perfil `public` y permanece detenido.

| Red bridge | Servicios en el despliegue interno | Alcance previsto |
| --- | --- | --- |
| `gtog_internal` | `backend`, `frontend` | Red interna sin salida directa a Internet. Caddy se conecta al activarse. |
| `gtog_egress` | `backend` | Salida para Atlas y Mailjet desde backend y para la gestión de certificados desde Caddy al activarse. La red carece de una lista de destinos permitidos propia. |

`gw_priority: 1` selecciona la puerta de enlace de `gtog_egress`. La opción está soportada desde Compose 2.33.1 con Docker Engine 28.0 y el VPS tiene registradas versiones posteriores. Queda por comprobar la ruta efectiva. Mapbox se utiliza desde el navegador del usuario. [Referencia de la opción](https://docs.docker.com/reference/compose-file/container-spec/#gw_priority), [notas de Compose 2.33.1](https://github.com/docker/compose/releases/tag/v2.33.1)

## Arquitectura objetivo con Caddy

Docker Compose define una instancia de cada servicio. Al activarse, Caddy será el único punto de entrada público de las aplicaciones y publicará `80/tcp` y `443/tcp`. Terminará TLS, gestionará los certificados públicos y redirigirá el tráfico HTTP permitido a HTTPS. El origen definitivo es `https://app.gtog.es`. La landing permanece en el alojamiento OVH de `gtog.es` y `www.gtog.es`. Se conserva el acceso SSH administrativo y la base de [preparación del VPS](server-setup.md).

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

La configuración específica de cada entorno se monta en solo lectura, se valida al arrancar y se mantiene separada de los secretos. Los secretos quedan fuera de Git y de las imágenes. Los procesos se ejecutarán con usuarios no privilegiados siempre que sea posible y con exposición pública mínima. GitHub Actions ya construye, comprueba y publica imágenes privadas en GHCR. Docker Compose usa [versions.env](../versions.env) como fuente de referencias aprobadas. La [gestión de configuración](configuration.md) define el traspaso entre publicación y despliegue.

### Despliegue directo desde GitHub

En 8.3.8 se eliminará la dependencia del ordenador del desarrollador para transferir archivos al VPS. El VPS descargará directamente desde GitHub las revisiones aprobadas del repositorio privado `gtog_infra` mediante una Deploy Key SSH dedicada de solo lectura. La autenticación en GHCR seguirá siendo independiente y usará el PAT de lectura existente. Las imágenes se seguirán desplegando por digest.

La copia Git quedará separada del despliegue efectivo en `/opt/gtog`. Las configuraciones sensibles y los secretos seguirán exclusivamente en el VPS y se preservarán sus permisos. La automatización cubrirá las validaciones, la actualización de servicios, las comprobaciones de salud, el rollback y las notificaciones mediante Telegram. Las modificaciones privilegiadas del firewall y de systemd requerirán autorización independiente. Se contemplará posteriormente el lanzamiento del despliegue desde GitHub Actions.

El diseño detallado se hará al abrir 8.3.8. Hasta entonces se mantiene la transferencia manual mediante SCP desde una revisión aprobada. [Transferencia vigente](configuration.md#transferencia-de-los-archivos-versionados)

## Responsabilidades por repositorio

| Repositorio | Implementado o disponible | Pendiente |
| --- | --- | --- |
| `gtog` | Código backend, configuración común, local y de pruebas, Dockerfile, validación de configuración, controles de seguridad de aplicación, contrato y pipeline de publicación validado. | Integración y controles de seguridad previstos en 8.3.5. |
| `gtog_app` | Código Angular, configuración local y visual, Dockerfile, configuración común de NGINX, carga y validación runtime, contrato y pipeline de publicación validado. | Comprobaciones integradas con Caddy y servicios externos. |
| `gtog_infra` | Documentación de arquitectura, VPS y operación, contratos, referencias por digest, Compose y Caddyfile. | Configuración efectiva, secretos, automatización, monitorización, recuperación y validaciones en el VPS. |
