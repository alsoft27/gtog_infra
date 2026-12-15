# Contratos de despliegue

## Fuentes y alcance

| Componente | Revisión documental consultada | Fuentes en el repositorio de origen |
| --- | --- | --- |
| Backend · `alsoft27/gtog` | `c5cf75c6a957610de019423ac6c566daf2bb5424` | `docs/despliegue-backend.md`, `docs/pipeline-backend.md`, `docs/plan-iteracion-1.md`, contrastados con el Dockerfile, POM, configuración y `.github/workflows/backend-image.yml`. |
| Frontend · `alsoft27/gtog_app` | `7e43877b0026c771535156201fc23b1e0a66b1ab` | `docs/despliegue-frontend.md`, `docs/pipeline-frontend.md`, `docs/plan-implementacion.md`, `docs/seguimiento-implementacion.md`, contrastados con el Dockerfile, lockfile, NGINX y `.github/workflows/frontend-image.yml`. |

Los contratos de aplicación rigen cada componente. Las revisiones documentales son posteriores a las publicadas y sus commits de cierre no corresponden a nuevas imágenes. La [matriz](deployment-validation.md) distingue lo validado en CI de lo pendiente en infraestructura.

## Evidencia de publicación en GHCR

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
| Backend · construcción | `eclipse-temurin:25.0.5_8-jdk-noble` | Pendiente de recuperar de la evidencia de Buildx de la ejecución #8, si se registró. |
| Backend · ejecución | `eclipse-temurin:25.0.5_8-jre-noble` | Pendiente de recuperar de la evidencia de Buildx de la ejecución #8, si se registró. |
| Frontend · construcción | `node:26.13.1-bookworm-slim` | `sha256:73e3e6644c0430f42dc7bfc621ebce8e67d6c4eba9ffaf71f9cffca39e3d04e8` |
| Frontend · ejecución | `ghcr.io/nginx/nginx-unprivileged:1.30.9-alpine-slim` | `sha256:2f4941bde3c236817a85477f838e0a327cca4f221a20d01bcd49d5b34153636f` |

Los digests de bases del frontend son los registrados por Buildx en la ejecución #2. La documentación backend describe la captura de procedencia cuando Buildx la proporciona, sin consignar los valores efectivos de la ejecución #8. Consultar la etiqueta actual no reconstruye esa evidencia histórica. La fijación de las bases por digest queda pendiente de revisar manifiestos y aprobar cómo actualizar cada base. La referencia de NGINX `sha256:82588f87a1acd25da9027aeb66b3e5d04a1f905713bb1090fcd3b0e8530f22db` documentada en origen se usó para diagnosticar el inventario APK. La evidencia de construcción se toma de Buildx.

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

### Variables y controles obligatorios

| Variable | Uso en el despliegue |
| --- | --- |
| `GTOG_REQUIRE_EXTERNAL_CONFIG`, `TZ` | Conservar los valores de la imagen, `true` y `UTC`. |
| `SPRING_PROFILES_ACTIVE`, `SPRING_CONFIG_ADDITIONAL_LOCATION` | Obligatorias con los valores indicados en el contrato de imagen y montaje. |
| `MONGODB_URI`, `PUBLIC_BASE_URL`, `APP_CORS_ALLOWED_ORIGIN` | Obligatorias con los marcadores del fichero propuesto por el contrato de origen. Se requieren los valores efectivos de URI, URL pública y origen CORS. La URL pública y el origen usan HTTPS en `prod`. El origen CORS excluye la ruta y la barra final. |
| `MAIL_FROM`, `MAILJET_API_KEY`, `MAILJET_SECRET_KEY` | Obligatorias con los marcadores en `prod` y opcionales en `dev`. Proporcionan `app.mail.from` (remitente verificado), `spring.mail.username` y `spring.mail.password`. |
| `JAVA_TOOL_OPTIONS` | Opcional. Propuesta inicial de `-XX:MaxRAMPercentage=65.0` con límite de 3 GiB. La CPU del backend queda por dimensionar. |
| `APP_INVITATIONS_AUTOMATIC_THREADS`, `APP_INVITATIONS_AUTOMATIC_QUEUECAPACITY`, `APP_INVITATIONS_AUTOMATIC_SHUTDOWNSECONDS` | Opcionales. Valores comunes de 1 hilo, 50 trabajos de cola y 30 s de espera de apagado. |

El backend aplica y protege en `prod` los controles de [cookies y cabeceras reenviadas](security.md#integración-con-caddy), el apagado ordenado y la exposición exclusiva de salud en Actuator, sin componentes ni detalles. Deshabilita Swagger UI, OpenAPI generado, JMX, el indicador estándar de MongoDB y la comprobación de salud SMTP. Las respuestas de error excluyen traza, excepción, mensaje y errores de binding. Se exige autenticación SMTP y STARTTLS, con depuración SMTP y prueba de conexión al arranque desactivadas. El servidor común es `in-v3.mailjet.com:587` y los tiempos de conexión, lectura y escritura son 5, 10 y 10 s respectivamente.

### Salud y reinicio

`GET /actuator/health` es interno. Un ping correcto a la base del perfil devuelve `200` con el campo raíz `status: "UP"`. Un fallo devuelve `503` con `status: "DOWN"` cuando termina la comprobación. Actuator puede incluir `groups`. SMTP queda fuera de la sonda. La salud mide **disponibilidad funcional**. La salida del proceso indica la pérdida de ejecución. La salud del backend puede emitir una cookie CSRF.

Para Compose se proponen 60 s de periodo inicial, 30 s de intervalo y 5 s de timeout. Los smoke tests de ambos perfiles consultaron la salud desde el contenedor con Bash y `/dev/tcp` y validaron el JSON con `jq` en el runner. Quedan por decidir el mecanismo y los reintentos de Compose y verificar los umbrales con Atlas real.

El objetivo operativo es recuperar automáticamente los servicios tras un reinicio del VPS o una salida inesperada. Un `DOWN` causado por Atlas con Java aún en ejecución no debe activar reinicios. Durante el arranque, la creación de índices requiere Atlas y puede terminar el proceso antes de que exista la sonda. En 8.3.4 se evaluará `restart: unless-stopped` como propuesta inicial, junto con la detección de fallos de arranque y el procedimiento de intervención. Se debe distinguir la salida inesperada de un fallo persistente de configuración o de Atlas al inicializar, detectar repeticiones, evitar ciclos de reinicio sin control y definir cómo recuperar el servicio tras corregir la causa. La configuración debe seguir fallando de forma temprana y visible cuando sea incorrecta.

### Parada y estado en memoria

El backend recibe `SIGTERM` mediante el proceso Java en formato exec. CI verificó el cierre ordenado de Tomcat con un plazo máximo de 90 s en ambos perfiles. Para Compose se proponen `spring.lifecycle.timeout-per-shutdown-phase=30s` y una gracia de parada de 90 s. Queda por medir el drenaje bajo carga en el VPS. El ejecutor de invitaciones cierra la admisión y espera hasta 30 s por defecto para drenar su cola. Si vence la espera, interrumpe los trabajos y registra los pendientes abandonados. El correo de autenticación tiene un ejecutor y ciclo de cierre propios, también sin cola persistente.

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

CI verificó el applet `busybox wget` y las dos lecturas con el montaje sintético. Se propone ejecutarlas dentro del contenedor mediante `busybox wget -q -O /dev/null`, con intervalo de 30 s, timeout de 3 s, periodo inicial de 10 s y 3 reintentos. Queda por verificar el comportamiento de Compose con los montajes reales. Las sondas no dependen de backend, Atlas, Mailjet ni Mapbox. Los límites iniciales propuestos para una instancia son 256 MiB y 0,5 vCPU.

## Integración con Caddy

Conservar el path de `/api` y sus subrutas hacia el backend y encaminar el tráfico de aplicación restante al frontend por el mismo origen. Mantener `/config/mapbox.json` accesible al público con su MIME y `no-store`. Bloquear externamente las rutas técnicas reservadas, incluidas `/actuator`, `/healthz`, `/v3/api-docs` y `/swagger-ui` con sus subrutas, además de `/swagger-ui.html`. `/actuator/health` y `/healthz` quedan disponibles para sondas internas. Comprobar que el bloqueo ocurre antes del fallback de Angular y no entrega `index.html`. El frontend carece de dependencias de Actuator y Swagger. Las comprobaciones de proxy, privacidad y sesión son requisitos de [seguridad](security.md#integración-con-caddy).

## Correcciones documentales pendientes en origen

- En `gtog_app/AGENTS.md`, alinear el requisito de referente con `strict-origin` en el documento y Mapbox, y con `no-referrer` o `noreferrer` en las solicitudes y enlaces que aplican esa protección específica.
- En `gtog_app/AGENTS.md`, precisar que la exención CSRF del backend para mutaciones de invitaciones corresponde únicamente a peticiones anónimas. El interceptor Angular intenta obtener el token y lo envía cuando está disponible.
- En los roadmaps de `gtog` y `gtog_app`, actualizar las referencias desfasadas a los bloques de infraestructura. Mantener el cierre de las implementaciones separado de las validaciones Docker y de producción.
- El contrato frontend remite a 8.3.4.1.3 para fijar las bases. En infraestructura, este cierre registra su procedencia y deja la decisión de fijación y actualización en 8.3.8. Los Dockerfiles de origen conservan sus etiquetas.

Estas correcciones quedan pendientes en los repositorios de origen. Esta consolidación recoge los comportamientos implementados y las decisiones aprobadas para infraestructura.
