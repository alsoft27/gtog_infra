# Contratos de despliegue

## Fuentes y alcance

| Componente | Revisión documental consultada | Fuentes en el repositorio de origen |
| --- | --- | --- |
| Backend · `alsoft27/gtog` | `c5cf75c6a957610de019423ac6c566daf2bb5424` | `docs/despliegue-backend.md`, `docs/pipeline-backend.md`, `docs/plan-iteracion-1.md`, contrastados con el Dockerfile, POM, configuración y `.github/workflows/backend-image.yml`. |
| Frontend · `alsoft27/gtog_app` | `7e43877b0026c771535156201fc23b1e0a66b1ab` | `docs/despliegue-frontend.md`, `docs/pipeline-frontend.md`, `docs/plan-implementacion.md`, `docs/seguimiento-implementacion.md`, contrastados con el Dockerfile, lockfile, NGINX y `.github/workflows/frontend-image.yml`. |

Los contratos de aplicación rigen cada componente. La tabla identifica las fuentes consultadas para la publicación inicial. Las revisiones de imagen seleccionadas figuran en la evidencia de publicación. La [matriz](deployment-validation.md) distingue lo validado en CI de lo pendiente en infraestructura.

## Evidencia de publicación en GHCR

### Imágenes seleccionadas para el redespliegue interno

El propietario comunicó la finalización satisfactoria de ambos pipelines y sus recibos de publicación. Las referencias siguientes coinciden con [versions.env](../versions.env). La descarga y ejecución de estos digests en OVH siguen pendientes.

| Dato | Backend | Frontend |
| --- | --- | --- |
| Revisión publicada | `2e928883a07211749acc89c024ad98fbd4f40762` | `d888ae6d9a1487107442534e0aa9169e83f2634e` |
| Digest del manifiesto GHCR | `sha256:5c0e659b306a9c3afcfe50d0db8a8684c9758a3a746eb1e0f9f8d05f6bb6310d` | `sha256:fb31ea8bbad1b5236fbd14b5d79403b381323eb14455c4ba1d427b7763078b7a` |
| Ejecución | [GitHub Actions 50020256512](https://github.com/alsoft27/gtog/actions/runs/50020256512) | [GitHub Actions 50013740011](https://github.com/alsoft27/gtog_app/actions/runs/50013740011) |
| Pruebas locales | 1.502 Maven | 275 Vitest |
| Cambios | Protección operativa, alertas Telegram y corrección de `login` y `passwd` en Ubuntu Noble. | Integración de controles operativos y CSS crítico inline desactivado para una compilación compatible con `script-src 'self'`. |

El backend incorpora una excepción temporal para CVE-2026-150246 con caducidad el **20 de diciembre de 2026 a las 00:00 UTC**. La evidencia disponible acredita que la excepción está implementada. Su aplicación en esta ejecución queda sin confirmar hasta revisar el informe. Revisar el resultado y la política vigente antes de autorizar la exposición.

### Publicación inicial y combinación anterior para rollback

La tabla siguiente conserva los digests anteriores. El archivo `versions.env` del commit de infraestructura `e38e07f30cff95e2a134687390c4594ceddc910e` recoge esta combinación completa. La referencia de Caddy se conserva en ambas revisiones. [Procedimiento de rollback](disaster-recovery.md#rollback-de-la-combinación-de-imágenes)

| Dato | Backend | Frontend |
| --- | --- | --- |
| Imagen | `ghcr.io/alsoft27/gtog-backend` | `ghcr.io/alsoft27/gtog-frontend` |
| Revisión publicada | `b8df7a493dc550cdd267e4a2346df47fd562199c` | `44d26913822be7e65fd0a7e67e54e1af00265946` |
| Etiqueta | `sha-b8df7a493dc550cdd267e4a2346df47fd562199c` | `sha-44d26913822be7e65fd0a7e67e54e1af00265946` |
| Digest del manifiesto GHCR | `sha256:07fce92843b1653eb099ec756ad597ce3a3ac03034607383514ece831e8901fb` | `sha256:9fd2f664c9183723bd81c1822ab775a7eb80a71968d5f7e96a227ca4639b13a2` |
| Ejecución | [Imagen del backend #8](https://github.com/alsoft27/gtog/actions/runs/49499332394) | [Imagen del frontend #2](https://github.com/alsoft27/gtog_app/actions/runs/49541941732) |
| Fecha, duración y plataforma | 15 de diciembre de 2026, 5 min 55 s, `linux/amd64` | 15 de diciembre de 2026, 1 min 52 s, `linux/amd64` |
| Privacidad | Privada, confirmada por el propietario tras cambiar la visibilidad inicial pública. El cambio conservó el digest y no requirió republicación. | Privada, confirmada por el propietario. |
| Pruebas | 1.464 Maven y 27 pruebas locales del pipeline. Siete rechazos de arranque y smoke tests `dev` y `prod` satisfactorios en CI. | 259 Vitest, tres comprobaciones TypeScript y 15 pruebas locales del pipeline. Smoke tests NGINX y HTTP satisfactorios en CI. |
| Seguridad de la imagen | Trivy 0.77.0, Ubuntu y Java. 0 CRITICAL, 0 HIGH, 76 MEDIUM, 5 LOW, 0 UNKNOWN y 0 secretos. | Trivy 0.77.0, Alpine y NGINX. 0 CRITICAL, 0 HIGH, 1 MEDIUM, 0 LOW, 0 UNKNOWN y 0 secretos. |
| Seguridad de dependencias npm | — | Trivy 0.77.0, 423 pares nombre/versión inventariados, 250 requeridos y 0 condicionales ausentes. 0 CRITICAL, 0 HIGH, 3 MEDIUM, 0 LOW, 0 UNKNOWN y 0 secretos. |

Ambos pipelines superaron sus políticas de seguridad. En el backend se verificó la actualización de `libc6`, `libc-bin` y `locales` a `2.39-0ubuntu8.13` en Ubuntu Noble. El frontend actualizó `busybox`, `busybox-binsh` y `ssl_client` en Alpine 3.24 para corregir CVE-2026-140044. El Dockerfile exige como mínimo `1.37.0-r32`. El cierre confirma la corrección sin consignar el número efectivo final de esos tres paquetes.

### Procedencia e identidad

| Componente y etapa | Base declarada | Digest efectivo de la base |
| --- | --- | --- |
| Backend · construcción | `eclipse-temurin:25.0.5_8-jdk-noble` | `sha256:3c35c595580ae3342eb34e5832e8e516ded8e767efa4a5fe61b8644d44847b8e` |
| Backend · ejecución | `eclipse-temurin:25.0.5_8-jre-noble` | `sha256:23481dc33a759b79d62814ceb1ec27a0d1a84da9d7aab0609577427176fbb1b7` |
| Frontend · construcción | `node:26.13.1-bookworm-slim` | `sha256:73e3e6644c0430f42dc7bfc621ebce8e67d6c4eba9ffaf71f9cffca39e3d04e8` |
| Frontend · ejecución | `ghcr.io/nginx/nginx-unprivileged:1.30.9-alpine-slim` | `sha256:2f4941bde3c236817a85477f838e0a327cca4f221a20d01bcd49d5b34153636f` |

Los digests de Temurin corresponden a los materiales de construcción `linux/amd64` registrados por Buildx en el Summary de [Imagen del backend #8](https://github.com/alsoft27/gtog/actions/runs/49499332394) del 15 de diciembre de 2026, comunicado por el propietario. Los digests de las bases frontend provienen de Buildx en la ejecución #2. La referencia de NGINX `sha256:82588f87a1acd25da9027aeb66b3e5d04a1f905713bb1090fcd3b0e8530f22db` se usó para diagnosticar el inventario APK. La fijación de las bases por digest sigue pendiente de revisión y aprobación.

| Identificador | Qué identifica |
| --- | --- |
| Digest de base | Referencia de una entrada de la construcción. |
| ID de configuración de imagen | Configuración de la imagen final, contrastada antes y después de publicar. |
| SHA-256 del archivo exportado | Bytes del archivo transferido de `validate` a `publish`, verificados antes de cargarlo. |
| Digest del manifiesto publicado | Manifiesto recuperado de GHCR. Identifica el artefacto seleccionado en [versions.env](../versions.env). |

Cada pipeline construyó una vez, verificó la integridad del archivo, publicó la imagen validada y volvió a descargar por digest en CI. El job de publicación contrastó el ID de configuración y las capas con el artefacto original, las etiquetas OCI de origen y revisión y el manifiesto con la etiqueta publicada. Los cierres acreditan la comprobación mediante el recibo de publicación. Los valores del ID de configuración y el SHA-256 del archivo no figuran en los cierres consultados. La descarga verificada en CI corresponde a la credencial del workflow. El acceso desde el VPS se valida por separado.

## Backend

### Imagen y configuración

| Elemento | Contrato |
| --- | --- |
| Construcción | Java Temurin 25.0.5+8, Spring Boot `4.1.3`, Tomcat `11.0.30`, Maven Wrapper `3.3.4` con Maven `3.9.16`. El Dockerfile empaqueta el JAR y el pipeline ejecuta las pruebas por separado. |
| Ejecución | Ubuntu Noble con Temurin 25, `linux/amd64`, UID:GID `10001:10001`, UTC, `8080/tcp` interno. Java ejecuta `/app/gtog.jar` como proceso principal con entrada en formato exec. |
| Perfil y guarda | La imagen fija `GTOG_REQUIRE_EXTERNAL_CONFIG=true`. Proporcionar `SPRING_PROFILES_ACTIVE=dev` o `prod` como único perfil. La guarda rechaza la ausencia de perfil explícito, `local`, `test` y cualquier combinación. Fuera del contenedor el JAR usa `dev` por defecto. `local` habilita Swagger para desarrollo, `test` pertenece al entorno de pruebas y `prod` exige fichero externo también fuera de la imagen. |
| Montaje | Montar en solo lectura `/etc/gtog/config/application.properties` y fijar `SPRING_CONFIG_ADDITIONAL_LOCATION=file:/etc/gtog/config/application.properties`. Es la ruta acordada para infraestructura. El validador admite un único fichero absoluto `.properties` obligatorio y comprueba su carga y el origen de las declaraciones. |
| Propiedades obligatorias en el fichero | `spring.mongodb.database`, `spring.mongodb.uri`, `app.public-base-url` y `app.cors.allowed-origin`. Las cuatro deben declararse en el fichero aunque su valor efectivo se aporte por otra fuente. |
| Precedencia | De menor a mayor, configuración empaquetada, fichero externo, variables de entorno, propiedades JVM, `SPRING_APPLICATION_JSON` y argumentos de línea de comandos. Se validan los valores efectivos antes de inicializar clientes. Una ubicación ausente, opcional o no cargada, una declaración obligatoria que falte o un valor incompatible impiden arrancar. Los diagnósticos del validador identifican la propiedad sin incluir su valor. |
| Aislamiento | `dev` usa `gtog_dev`, `prod` usa `gtog_prod` y las pruebas usan `gtog_test`. La URI Mongo puede omitir la base o indicar la del perfil. `authSource` puede diferir porque identifica la base de autenticación. Limitar los permisos Atlas a la base del entorno y verificar índices y transacciones. |

El JAR incluye configuración común y de desarrollo local, con cuotas, ejecutores, plantillas y valores base de SMTP, Actuator y apagado. Los ficheros de pruebas se limitan al classpath de pruebas y la configuración de producción se aporta externamente.

### Valores de producción

La [plantilla de producción](../config/backend/application.properties.example) declara directamente las propiedades que consume el backend. Las seis variables de los ejemplos de origen suministran valores porque esos ejemplos las referencian mediante placeholders de Spring. El validador de la revisión publicada no exige que existan como variables de entorno.

| Variable usada en ejemplos de origen | Propiedad que se declara directamente en el fichero efectivo |
| --- | --- |
| `MONGODB_URI` | `spring.mongodb.uri`. Usar la URI de producción y declarar también `spring.mongodb.database=gtog_prod`. |
| `PUBLIC_BASE_URL` | `app.public-base-url`. URL HTTPS que se usa en los enlaces de la aplicación. |
| `APP_CORS_ALLOWED_ORIGIN` | `app.cors.allowed-origin`. Origen HTTPS sin ruta ni barra final. |
| `MAIL_FROM` | `app.mail.from`. Remitente autorizado. |
| `MAILJET_API_KEY` | `spring.mail.username`. Usuario SMTP. |
| `MAILJET_SECRET_KEY` | `spring.mail.password`. Contraseña SMTP. |

`DeploymentEnvironmentValidator` se ejecuta después de cargar ConfigData. Comprueba con `TextResourceOrigin` que las cuatro propiedades de base de datos, URI, URL y origen provengan del fichero montado como declaraciones no vacías. Después valida con `Binder` los valores efectivos, incluida la presencia del remitente y las credenciales SMTP en `prod`. Spring resuelve `${nombre}` solo cuando el valor contiene esa sintaxis. La plantilla usa marcadores literales que deben sustituirse en el VPS y evita el paso por variables sensibles del contenedor. [Placeholders de configuración de Spring Boot](https://docs.spring.io/spring-boot/reference/features/external-config.html#features.external-config.files.property-placeholders)

### Imagen, Compose y controles de producción

| Variable o ajuste | Uso en el despliegue |
| --- | --- |
| `GTOG_REQUIRE_EXTERNAL_CONFIG`, `TZ` | Conservar los valores de la imagen, `true` y `UTC`. |
| `SPRING_PROFILES_ACTIVE`, `SPRING_CONFIG_ADDITIONAL_LOCATION` | Obligatorias con los valores indicados en el contrato de imagen y montaje. |
| `JAVA_TOOL_OPTIONS` | Compose fija `-XX:MaxRAMPercentage=65.0` con un límite inicial de 3 GiB y 2 vCPU. |
| `app.invitations.automatic.threads`, `app.invitations.automatic.queue-capacity`, `app.invitations.automatic.shutdown-seconds` | Opcionales. La plantilla deja comentados los valores comunes de 1 hilo, 50 trabajos de cola y 30 s de espera de apagado. |

El backend aplica y protege en `prod` los controles de [cookies y cabeceras reenviadas](security.md#integración-con-caddy), el apagado ordenado y la exposición exclusiva de salud en Actuator, sin componentes ni detalles. Deshabilita Swagger UI, OpenAPI generado, JMX, el indicador estándar de MongoDB y la comprobación de salud SMTP. Las respuestas de error excluyen traza, excepción, mensaje y errores de binding. Se exige autenticación SMTP y STARTTLS, con depuración SMTP y prueba de conexión al arranque desactivadas. El servidor común es `in-v3.mailjet.com:587` y los tiempos de conexión, lectura y escritura son 5, 10 y 10 s respectivamente.

### Salud y reinicio

`GET /actuator/health` es interno. Un ping correcto a la base del perfil devuelve `200` con el campo raíz `status: "UP"`. Un fallo devuelve `503` con `status: "DOWN"` cuando termina la comprobación. Actuator puede incluir `groups`. SMTP queda fuera de la sonda. La salud mide **disponibilidad funcional**. La salida del proceso indica la pérdida de ejecución. La salud del backend puede emitir una cookie CSRF.

Los smoke tests de ambos perfiles consultaron la salud desde el contenedor con Bash y `/dev/tcp` y validaron el JSON con `jq` en el runner. La [sonda operativa de Compose](#salud-de-compose) comprueba el código HTTP dentro del contenedor.

El objetivo operativo es recuperar automáticamente los servicios tras un reinicio del VPS o una salida inesperada. Un estado `unhealthy`, por ejemplo por un `DOWN` de Atlas con Java aún en ejecución, no provoca reinicios por sí mismo. La creación de índices durante el arranque requiere Atlas y un fallo de conectividad o de configuración puede terminar el proceso y provocar reinicios repetidos con `unless-stopped`. Ante un fallo persistente, el operador debe intervenir, corregir la causa y comprobar la recuperación. La recuperación automática avanzada queda fuera de 8.3.4.2.

### Parada y estado en memoria

El backend recibe `SIGTERM` mediante el proceso Java en formato exec. CI verificó el cierre ordenado de Tomcat con un plazo máximo de 90 s en ambos perfiles. Compose concede 90 s de parada. El contrato de configuración externa propone `spring.lifecycle.timeout-per-shutdown-phase=30s`. Queda por medir el drenaje bajo carga en el VPS. El ejecutor de invitaciones cierra la admisión y espera hasta 30 s por defecto para drenar su cola. Si vence la espera, interrumpe los trabajos y registra los pendientes abandonados. El correo de autenticación tiene un ejecutor y ciclo de cierre propios, también sin cola persistente.

Un reinicio pierde las sesiones activas y puede perder trabajos pendientes. La recuperación de invitaciones omitidas es manual y está sujeta a cuotas. Se mantiene una instancia y se acepta una interrupción temporal durante los despliegues.

## Frontend

### Imagen y fichero runtime

| Elemento | Contrato |
| --- | --- |
| Construcción | `node:26.13.1-bookworm-slim`, Node.js `26.13.1`, npm `11.20.0` según el contrato y Angular `22.3.0` en el lockfile. `npm ci` y compilación Angular de producción con bundles con hash e Inter local. |
| Ejecución | NGINX `1.30.9`, Alpine `3.24`, `linux/amd64`, UID:GID `101:101`, `8080/tcp` interno. NGINX en primer plano, con `/etc/nginx/conf.d/default.conf` y recursos en `/usr/share/nginx/html`. CI verificó la señal heredada `SIGQUIT` y la parada en el runner. |
| Montaje y URL | Fichero `/etc/gtog/config/runtime.json` de solo lectura y legible por `101:101`, con acceso de búsqueda a los directorios pertinentes. NGINX lo sirve públicamente en `/config/mapbox.json` con `application/json` y `Cache-Control: no-store`. |
| Esquema | Objeto JSON con `schemaVersion` obligatoria, valor entero `1`. `publicToken` es opcional, con prefijo `pk.` y formato válido. Un token ausente, vacío o inválido desactiva el mapa. El contenido completo es público y queda reservado a información publicable sin secretos. |
| Arranque | Angular exige HTTP `200`, MIME JSON, objeto y esquema compatible antes de inicializarse. Solicita el fichero en el mismo origen, con 5 s de límite, `no-store`, sin cookies ni referente y con redirecciones rechazadas. NGINX devuelve `404` si falta el fichero. Sin respuesta válida se muestra un error en castellano y Angular queda sin inicializar. No hay fichero de respaldo. |
| Uso del runtime | Cada apertura o recarga aplica la configuración en memoria. Search Box y Static Images se consultan desde el navegador al pulsar «Ver mapa». La dirección e indicaciones siguen disponibles con la cartografía desactivada o indisponible. El desarrollo local conserva lectura bajo demanda y admite el formato anterior con `publicToken`. La configuración visual conserva una entrada independiente. |

### Rutas, caché y logs

Angular consume `/api` con rutas relativas. Las recargas de rutas Angular válidas, incluidas `/events`, `/participations/{id}`, `/r/{token}`, `/j/{joinToken}`, `/verify-email` y `/reset-password`, reciben `index.html` mediante resolución interna. La URL del navegador conserva parámetros y fragmentos. NGINX devuelve `404` para rutas API o técnicas reservadas fuera de sus ubicaciones exactas, ficheros ocultos y recursos ausentes sin servir la SPA.

| Recurso | Caché |
| --- | --- |
| `index.html`, navegación SPA y otros recursos sin regla específica | `no-cache`, con revalidación. |
| Configuración y salud | `no-store`, incluidos los errores. |
| JS y CSS con hash que coinciden con la regla de NGINX | `public, max-age=31536000, immutable` en respuestas `200`, `206` o `304`. |
| Imágenes y fuentes estables contempladas por NGINX | `public, max-age=3600` en respuestas `200`, `206` o `304`. |

El log de acceso de NGINX envía a stdout hora, estado, tamaño y duración. Omite URL, parámetros, tokens, cookies, referente, IP y agente de usuario. Los diagnósticos de arranque y ciclo de vida conservan stderr y se descarta el registro nativo de errores HTTP que puede incluir la petición. NGINX y el documento aplican `Referrer-Policy: strict-origin`. Se mantienen las protecciones específicas descritas en [seguridad](security.md#integración-con-caddy).

### Salud y recursos

| Comprobación | Qué acredita |
| --- | --- |
| `GET http://127.0.0.1:8080/healthz` | Disponibilidad de NGINX y presencia de `index.html`. Devuelve `200` con `ok` si existe o `503` si falta. Endpoint exclusivamente interno. |
| `GET http://127.0.0.1:8080/config/mapbox.json` | Disponibilidad HTTP del fichero runtime. Un `404` hace fallar esta comprobación aun cuando `/healthz` devuelva `200`. |
| Validación de Angular | Comprueba efectivamente el contenido JSON y el esquema antes de arrancar. Un fichero inválido puede pasar las dos lecturas HTTP. |

CI verificó el applet `busybox wget` y las dos lecturas con el montaje sintético. La [sonda operativa de Compose](#salud-de-compose) comprueba solo `/healthz`. La disponibilidad y la validez del runtime se comprueban por separado. Estas comprobaciones son independientes de backend, Atlas, Mailjet y Mapbox.

## Recursos y parada en Compose

| Servicio | Memoria máxima | CPU máxima | Reinicio | Señal | Gracia de parada |
| --- | --- | --- | --- | --- | --- |
| `backend` | 3 GiB | 2 vCPU | `unless-stopped` | `SIGTERM` | 90 s |
| `frontend` | 256 MiB | 0,5 vCPU | `unless-stopped` | `SIGQUIT` | 30 s |

Los límites se aplican mediante `mem_limit` y `cpus`. Son valores iniciales, ajustables según las métricas reales. Los servicios heredan la política de logs del [motor Docker](server-setup.md#4-docker), con driver `local`, rotación de 20 MB y un máximo de cinco archivos.

## Salud de Compose

Los health checks operativos están definidos explícitamente en [compose.yaml](../compose.yaml). Los Dockerfiles de las revisiones publicadas carecen de una sonda de aplicación y los smoke tests ejecutaron sus propias comprobaciones.

| Servicio | Comprobación operativa | Intervalo | Timeout | Reintentos | Periodo inicial |
| --- | --- | --- | --- | --- | --- |
| `backend` | Bash y `/dev/tcp` envían una petición HTTP sencilla a `127.0.0.1:8080/actuator/health`. Se exige HTTP 200 y se ignora el cuerpo. | 30 s | 5 s | 3 | 60 s |
| `frontend` | `busybox wget` requiere una respuesta HTTP satisfactoria de `127.0.0.1:8080/healthz`. | 30 s | 3 s | 3 | 10 s |

Compose convierte `$$` en un dólar literal para que Bash expanda sus variables dentro del contenedor. El [primer despliegue interno](internal-deployment-ovh.md#arranque-y-recursos) observó ambos contenedores `healthy`. Quedan por comprobar las sondas ante fallos de dependencias y montajes. `unless-stopped` responde a la salida del proceso y no añade reinicios por estado `unhealthy`.

## Imagen de Caddy

Se selecciona la imagen oficial `caddy:2.11.9-alpine`, versión estable con publicación de Caddy el 5 de noviembre de 2026. La API pública de Docker Hub registra el manifiesto `linux/amd64` publicado el 5 de noviembre de 2026 a las 20:52 UTC y actualizado el índice de la etiqueta el 13 de noviembre. La referencia de [versions.env](../versions.env) fija el manifiesto de plataforma `sha256:fc9cbc100585871d18d4e451cca7021785c90a7006087427ae5ceb3e4efe6424`. Docker Hub devuelve por separado el índice multiplataforma `sha256:003a97808e781aa9f7e75cc2f43d34d461099031faf5e20faefb9f61126836f0`. La comprobación usó solo metadatos HTTPS. [Release v2.11.9](https://github.com/caddyserver/caddy/releases/tag/v2.11.9), [imagen oficial](https://hub.docker.com/_/caddy), [metadatos de la etiqueta](https://hub.docker.com/v2/repositories/library/caddy/tags/2.11.9-alpine/)

La versión incluye correcciones del proyecto sobre FastCGI, combinación de políticas TLS y `go-jose`. La configuración usa módulos estándar y carece de FastCGI y de un servidor de archivos de Caddy. Queda pendiente escanear el digest seleccionado y revisar las dependencias y paquetes de la imagen antes de la exposición pública. [Avisos de seguridad de Caddy](https://github.com/caddyserver/caddy/security/advisories), [notas de seguridad de v2.11.9](https://github.com/caddyserver/caddy/releases/tag/v2.11.9#security-fixes)

## Integración con Caddy

[Caddyfile](../caddy/Caddyfile) conserva ruta y consulta para `/api` y sus subrutas hacia `backend:8080`. El resto del tráfico permitido llega a `frontend:8080`, que conserva navegación, cabeceras, MIME y caché de `/config/mapbox.json`. Las rutas de Actuator, salud de NGINX, Swagger y OpenAPI generado devuelven 404 tanto en HTTP como en HTTPS antes de cualquier redirección o proxy. Se usan el matcher normalizado de Caddy y un matcher adicional para sufijos de segmento con punto y coma y separadores ambiguos. La cobertura real de normalización y la precedencia quedan pendientes de comprobar. Actuator y la salud de NGINX siguen siendo accesibles a las sondas en el loopback de sus contenedores. [Match de paths](https://caddyserver.com/docs/caddyfile/matchers#path), [reverse proxy](https://caddyserver.com/docs/caddyfile/directives/reverse_proxy)

Caddy usa el dominio definitivo, gestión automática de certificados públicos y TLS 1.2–1.3. La redirección HTTP se declara de forma explícita para aplicar el 404 antes del 308. La API administrativa queda deshabilitada y los protocolos HTTP se limitan a HTTP/1.1 y HTTP/2. [HTTPS automático](https://caddyserver.com/docs/automatic-https), [opciones globales](https://caddyserver.com/docs/caddyfile/options)

El servicio prescinde de una sonda Docker para Caddy. Con la API administrativa deshabilitada, una sonda HTTP de disponibilidad requeriría una ruta artificial o dependería de TLS público o de los upstreams. El propietario confirmó que `caddy validate` pasó en el VPS para la revisión de 8.3.4.5 sin publicar puertos. Siguen pendientes la validación del Caddyfile actualizado, el arranque del proxy y su enrutamiento HTTPS. [Controles de cabeceras y logs](security.md#integración-con-caddy)

## Correcciones documentales pendientes en origen

- En `gtog_app/AGENTS.md`, alinear el requisito de referente con `strict-origin` en el documento y Mapbox, y con `no-referrer` o `noreferrer` en las solicitudes y enlaces que aplican esa protección específica.
- En `gtog_app/AGENTS.md`, precisar que la exención CSRF del backend para mutaciones de invitaciones corresponde únicamente a peticiones anónimas. El interceptor Angular intenta obtener el token y lo envía cuando está disponible.
- En los roadmaps de `gtog` y `gtog_app`, actualizar las referencias desfasadas a los bloques de infraestructura. Mantener el cierre de las implementaciones separado de las validaciones Docker y de producción.
- El contrato frontend remite a 8.3.4.1.3 para fijar las bases. En infraestructura, este cierre registra su procedencia y deja la decisión de fijación y actualización en 8.3.8. Los Dockerfiles de origen conservan sus etiquetas.

Estas correcciones quedan pendientes en los repositorios de origen. Esta consolidación recoge los comportamientos implementados y las decisiones aprobadas para infraestructura.
