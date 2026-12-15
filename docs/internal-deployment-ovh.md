# Primer despliegue interno en OVH

El propietario ejecutó el despliegue del bloque **8.3.4.5** el **15 de diciembre de 2026** en `gtog-prod`. Este registro recoge los resultados observados en las salidas comunicadas e identifica las comprobaciones confirmadas por el propietario sin salida detallada. El estado del host figura en la [guía del servidor](server-setup.md#7-estado-durante-el-primer-despliegue-interno). Las verificaciones que quedan abiertas se siguen en la [matriz](deployment-validation.md).

## Transferencia y configuración efectiva

El propietario transfirió cinco archivos versionados con `git archive` y SSH a `/opt/gtog`. Las SHA-256 coincidieron exactamente entre el Mac y el VPS. La revisión local de este cierre también obtuvo las mismas sumas.

| Archivo | SHA-256 |
| --- | --- |
| `compose.yaml` | `8680af8c24e001c49d23cc0551901d8cdd9103159575412061d9b5e5a7aa1489` |
| `versions.env` | `07e9e825738cea9e7fa28f8a6dd0c3bfaa2ac18a2133d1619b066b1d32f4079e` |
| `caddy/Caddyfile` | `136c73a31d9dc6170b349b990adc49d52ae6c3966ff40fd3e5465eff26434249` |
| `config/backend/application.properties.example` | `51f1d6a5d22048e4933dd27103db6721af50260210bb60844ccd91df8341fcb3` |
| `config/frontend/runtime.json.example` | `609b0270c380969286ce2be72aad387758e8169c221f93c3bb14a4b352c5e65c` |

Durante la extracción, `tar` sobrescribió los modos de los directorios de configuración. Se restablecieron a `root:root` y `0700`. La [transferencia prevista para futuras operaciones](configuration.md#transferencia-de-los-archivos-versionados) preserva y comprueba esos permisos.

| Fichero efectivo en el VPS | Propietario y modo | Configuración |
| --- | --- | --- |
| `config/backend/application.properties` | `0:10001`, `0440` | Perfil `prod`, base `gtog_prod`, URL pública y CORS en `https://app.gtog.es`, SMTP sintético en `127.0.0.1:587` y marcadores sustituidos. |
| `config/frontend/runtime.json` | `0:101`, `0440` | `schemaVersion: 1` y Mapbox desactivado. |

Los ficheros efectivos se crearon exclusivamente en el VPS. El propietario confirmó que ambos usuarios de servicio pudieron leer su fichero, sin permiso de escritura.

## GHCR, imágenes y Compose

El login del VPS con PAT clásico dedicado de alcance `read:packages` y `--password-stdin` devolvió `Login Succeeded`. Se verificaron `/root/.docker` como `root:root` con modo `0700` y `/root/.docker/config.json` como `root:root` con modo `0600`. La descarga autenticada fue satisfactoria. El propietario confirmó la denegación de descarga anónima para ambos paquetes privados. La credencial carece de permisos de escritura y eliminación. Su [renovación y revocación](security.md#acceso-privado-a-ghcr) siguen siendo tareas operativas.

Se descargaron las tres imágenes `linux/amd64` de [versions.env](../versions.env) y se comprobó la coincidencia exacta de los digests. Se reportaron 590 MB para backend, 33 MB para frontend y 91,7 MB para Caddy. `docker system df` reportó 702 MB de almacenamiento total de imágenes, incluido `hello-world`. El VPS utilizó las imágenes publicadas previamente sin reconstrucciones ni nuevas publicaciones.

`docker compose config --quiet` fue satisfactorio con el perfil `public` incluido. Se crearon `gtog_internal`, `gtog_egress`, `gtog_caddy_data` y `gtog_caddy_config`. El propietario confirmó la inicialización de los permisos de ambos volúmenes y `caddy validate`, así como la lectura del Caddyfile y el acceso de escritura de `10002:10002` a los volúmenes mediante contenedores auxiliares. La validación no publicó puertos. El servicio Caddy quedó detenido.

## Atlas

Se creó `gtog_prod_app` con autenticación SCRAM y `readWrite` únicamente sobre `gtog_prod`, restringido al clúster `Cluster0`. La IP del VPS ya estaba autorizada. El backend usa `mongodb+srv` con TLS, `retryWrites=true`, `w=majority` y `authSource=admin`.

Los logs del backend acreditan Microsoft Azure en `EUROPE_NORTH`, descubrimiento de tres nodos con un primario y dos secundarios conectados, TLS y validación de hostname activos, y MongoDB Java Driver 5.8.1. El propietario confirmó la creación de `gtog_prod`. Sigue pendiente comprobar las colecciones, los índices y las transacciones requeridos en producción.

## Arranque y recursos

Se arrancaron únicamente backend y frontend con `--no-build` y `--pull never`, sin habilitar el perfil `public`. La [guía de configuración](configuration.md#primer-despliegue-interno-en-ovh) recoge el procedimiento para reproducirlo.

| Evidencia | Backend | Frontend |
| --- | --- | --- |
| Versiones | Spring Boot 4.1.3, Temurin 25.0.5+8, Tomcat 11.0.30 | NGINX 1.30.9 |
| Configuración observada | Perfil `prod`, `MaxRAMPercentage=65.0`, Spring Boot arrancó en 9,468 s | El entrypoint informó de que no pudo modificar `default.conf`. El servicio y las sondas funcionaron. |
| Puerto y salud | `8080` interno, `healthy`. Sin errores de conectividad ni autenticación observados. | `8080` interno, `healthy`. Sondas HTTP 200 cada 30 s. |
| UID:GID | `10001:10001` | `101:101` |
| Memoria máxima | 3221225472 bytes | 268435456 bytes |
| NanoCPUs | 2000000000 | 500000000 |
| Muestra de memoria y CPU en reposo | 270,1 MiB y 0,17 % | 6,258 MiB y 0,00 % |
| Reinicios automáticos antes de la prueba de rearranque | 0 | 0 |

Ambos contenedores usaron `unless-stopped` y el driver de logs `local`, sin publicar puertos. La muestra combinada de memoria fue de aproximadamente 276,36 MiB. Son mediciones en reposo. La capacidad bajo carga queda pendiente de medir.

## Red e integración HTTP interna

`gtog_internal` era bridge con `Internal=true` y tenía conectados backend y frontend. `gtog_egress` era bridge con `Internal=false` y tenía conectado únicamente el backend.

| Prueba directa contra NGINX | Resultado |
| --- | --- |
| `/healthz`, `/`, `/events`, `/verify-email`, `/config/mapbox.json` | HTTP 200 |
| `/api/auth/me`, `/actuator/health`, `/swagger-ui.html` | HTTP 404 |

Desde frontend, el nombre de servicio `backend` resolvió en la red interna. La petición a `http://backend:8080/actuator/health` devolvió `{"groups":["liveness","readiness"],"status":"UP"}` sin detalles de componentes. La evidencia se limita a HTTP directo entre contenedores. El enrutamiento por Caddy y la navegación en navegador quedan pendientes.

## Rearranque y estado final

El propietario confirmó el rearranque de ambos servicios tras detenerlos y volverlos a iniciar. Siguen pendientes los códigos de salida, los tiempos de parada, los indicadores de OOM y los logs de apagado ordenado.

Al finalizar, backend y frontend operaban internamente y Caddy permanecía detenido. UFW seguía activo y SSH fue la única escucha externa observada. Los puertos de aplicación siguieron sin publicarse, DNS conservó su configuración, SMTP seguía en modo sintético y Mapbox estaba desactivado.

## Validación de integración interna

El propietario dio por cerrado **8.3.4.6** el **15 de diciembre de 2026**, con alcance limitado a las comprobaciones imprescindibles y apoyado en las pruebas automatizadas y las evidencias del primer despliegue.

El propietario confirmó las cinco colecciones esperadas en `gtog_prod`.

- `events`
- `responses`
- `event_comments`
- `users`
- `auth_tokens`

Codex Backend identificó el inventario de índices en el código y su inicialización con `MongoTemplate` al recibir `ApplicationReadyEvent`. La verificación individual de los índices efectivos en Atlas queda pendiente.

| Petición sin autenticación desde `gtog-frontend-1` hacia `backend:8080` | Resultado |
| --- | --- |
| `GET /api/auth/me` | HTTP 401 |
| `GET /api/events` | HTTP 401 |
| `GET /api/participations` | HTTP 401 |

Las tres respuestas acreditan disponibilidad de la API, comunicación interna y rechazo del acceso anónimo a esas rutas. No se crearon datos funcionales de prueba ni se enviaron correos. La [matriz](deployment-validation.md) conserva los ensayos diferidos.

Backend y frontend siguen operativos internamente en OVH con las imágenes originales. Caddy permanece detenido, los puertos de aplicación siguen sin publicarse y DNS conserva su configuración. SMTP continúa en modo sintético y Mapbox está desactivado.
