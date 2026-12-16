# Firewall y aislamiento Docker

## Evidencia del diagnóstico en OVH

El propietario confirmó Debian 13.8, Docker Engine 29.10.2 y Compose 5.8.1. `ens3` tiene IPv4 e IPv6 públicas. Docker usa el backend iptables con `iptables` e `ip6tables` 1.8.11 sobre `nf_tables`. UFW y Docker están habilitados al arranque y `nftables.service` está deshabilitado. UFW permite solo SSH TCP/22 de entrada, deniega el resto de entrada y el tráfico enrutado, y permite la salida.

En ambas familias, `INPUT` y `FORWARD` tienen política `DROP`. `FORWARD` salta primero a `DOCKER-USER`, después a `DOCKER-FORWARD` y luego a las cadenas de UFW. `DOCKER-USER` estaba vacía y la cadena `DOCKER` de NAT carecía de reglas de publicación. Las redes de GTog son IPv4, con frontend solo en `gtog_internal` y backend también en `gtog_egress`. Ambos estaban saludables, con Caddy detenido y sin puertos de aplicación publicados. El forwarding observado fue IPv4=1 e IPv6=0.

## Validación en OVH del 16 de diciembre de 2026

El propietario instaló el script corregido y el drop-in, y verificó su integridad mediante SHA-256. Confirmó la aplicación correcta de la política cerrada en IPv4 e IPv6, la idempotencia mediante doble aplicación y las reglas efectivas en el orden esperado.

UFW quedó activo con únicamente SSH autorizado. Se mantuvo la sesión SSH existente y se pudieron abrir conexiones nuevas. Se comprobó la comunicación interna entre contenedores, el estado `UP` del backend y de MongoDB Atlas y la respuesta `ok` del frontend. Ambos contenedores quedaron `healthy`, sin puertos de aplicación publicados. Caddy permaneció detenido y no se observaron servicios fallidos.

La política persistió tras ejecutar `ufw reload`, reiniciar `docker.service` y reiniciar completamente el VPS. El propietario comunicó estos resultados del arranque en frío:

| Comprobación | Finalización UTC | Resultado |
| --- | --- | --- |
| `ExecStartPre` | 13:14:59 | `apply closed` correcto en IPv4 e IPv6, `status=0`. |
| `ExecStartPost` | 13:15:01 | `verify closed` correcto en IPv4 e IPv6, `status=0`. |
| `docker.service` | — | `Result=success` y `ActiveState=active`. |

Backend y frontend se recuperaron automáticamente y estaban saludables en la comprobación realizada aproximadamente un minuto después del arranque. El propietario aprobó el cierre de 8.3.5.1 con este alcance.

## Política cerrada

UFW controla `INPUT`. La cadena `GTOG-INGRESS` se ejecuta al inicio de `DOCKER-USER` y devuelve al recorrido normal las conexiones establecidas y relacionadas. Descarta el resto del tráfico reenviado que entra por `ens3` y devuelve al recorrido normal el tráfico de las demás interfaces. Se mantienen SSH, las comunicaciones internas y la salida iniciada por los contenedores. El script no cambia el forwarding y no depende de las IP de los contenedores.

Cada familia se actualiza con una transacción `iptables-restore --noflush` que reemplaza solo `GTOG-INGRESS` y añade los saltos que falten en la misma operación. En un arranque en frío, el script puede preparar `DOCKER-USER` y su salto normal desde `FORWARD` antes de que Docker restaure contenedores. Deja los saltos correctos existentes en su sitio y rechaza saltos duplicados o desplazados. La retirada elimina solo `GTOG-INGRESS` y sus saltos directos. Docker conserva sus cadenas y su anclaje en `FORWARD`. Las transacciones son independientes por familia. Si una falla, se conservan las confirmadas y se devuelve un error. No ejecutar cambios de política o recargas de otros gestores de firewall en paralelo con una aplicación o retirada manual. [Docker con iptables](https://docs.docker.com/engine/network/firewall-iptables/) · [Restauración de reglas en Debian](https://manpages.debian.org/trixie/iptables/iptables-restore.8.en.html)

### Fallos de arranque

El [drop-in](../ops/firewall/docker.service.d/gtog-firewall.conf) requiere UFW y ejecuta `apply closed` antes del arranque. Un error crítico aquí impide iniciar el daemon. `verify closed` vuelve a verificar las reglas y el orden tras el arranque. Un error crítico en esa fase hace fallar el inicio y systemd detiene el servicio. La política de reinicio de la unidad puede intentar arrancarlo de nuevo. Son críticos los fallos de lectura o aplicación, la ausencia de `ens3`, el estado inesperado de UFW o de sus autorizaciones de entrada, y los saltos o las reglas distintos de los esperados. [Arranque de servicios systemd](https://www.freedesktop.org/software/systemd/man/latest/systemd.service.html)

Antes de arrancar Docker, UFW puede mostrar `disabled (routed)` aun con `DEFAULT_FORWARD_POLICY="DROP"`. El script admite ese resumen únicamente cuando `net.ipv4.ip_forward`, `net.ipv6.conf.default.forwarding` y `net.ipv6.conf.all.forwarding` leen `0`. Si alguno está activo, exige `deny (routed)`. En ambos casos requiere UFW activo, las políticas configuradas y efectivas `INPUT DROP`, `FORWARD DROP` y `OUTPUT ACCEPT`, y las autorizaciones de entrada limitadas a SSH en `ufw-user-input` y `ufw6-user-input`. Un fallo de lectura del forwarding impide acreditar la coherencia. Una diferencia respecto al diagnóstico inicial solo genera un aviso si el resumen y las reglas siguen siendo coherentes. El script no escribe valores de sysctl. [Cálculo de la política routed en UFW de Debian](https://sources.debian.org/src/ufw/0.36.2-9/src/backend.py/#L134)

Usar `ufw reload` para la prueba de recarga. Una parada o un reinicio explícito de `ufw.service` puede detener Docker por la dependencia entre ambas unidades.

La actualización del script es atómica por familia. Docker puede recolocar su salto al gestionar redes y ese recorrido pertenece al motor. La verificación posterior confirma el orden efectivo. Mantener el despliegue sin publicaciones durante las pruebas de reinicio de este bloque.

Si hay un error crítico, consultar `sudo journalctl -u docker.service -b -n 80` desde la sesión SSH que quedó abierta. Mantener Caddy detenido. Corregir la causa, repetir `apply closed` y `verify closed` y, si systemd alcanzó el límite de intentos, ejecutar `sudo systemctl reset-failed docker.service` antes de iniciar Docker. Si no se puede recuperar, usar la reversión descrita abajo.

## Instalación manual y comprobaciones en OVH

Realizar en una ventana autorizada. Mantener abierta una sesión SSH, confirmar una segunda sesión y tener disponible el acceso de recuperación de OVH. Comprobar que Caddy sigue detenido y que el proyecto no publica puertos.

1. Comprobar `sudo ufw status verbose` y `sudo grep '^MANAGE_BUILTINS=' /etc/default/ufw`. Este procedimiento requiere `MANAGE_BUILTINS=no` para probar la conservación de los saltos durante una recarga. Si el valor difiere o hay un drop-in local con el mismo nombre, detener la instalación y revisar el caso. [Recargas de UFW](https://manpages.debian.org/trixie/ufw/ufw-framework.8.en.html)
2. Desde una copia verificada de los dos archivos versionados en el VPS, comprobar la sintaxis e instalarlos con propietario root. Usar las rutas siguientes desde la raíz de la copia.

   ```sh
   sh -n ops/firewall/gtog-docker-firewall.sh
   sudo install -o root -g root -m 0755 ops/firewall/gtog-docker-firewall.sh /usr/local/sbin/gtog-docker-firewall
   sudo install -d -o root -g root -m 0755 /etc/systemd/system/docker.service.d
   sudo install -o root -g root -m 0644 ops/firewall/docker.service.d/gtog-firewall.conf /etc/systemd/system/docker.service.d/gtog-firewall.conf
   ```

3. Aplicar primero en vivo, sin reiniciar Docker. Comprobar que la segunda aplicación y la verificación también pasan. Si un paso falla, detener la secuencia y revisar ambas familias antes de activar la integración con systemd.

   ```sh
   sudo /usr/local/sbin/gtog-docker-firewall apply closed
   sudo /usr/local/sbin/gtog-docker-firewall apply closed
   sudo /usr/local/sbin/gtog-docker-firewall verify closed
   sudo systemctl daemon-reload
   sudo systemctl show docker.service -p ExecStartPre -p ExecStartPost
   ```

4. Confirmar una conexión SSH nueva, ausencia de puertos de aplicación publicados, salud de backend y frontend, comunicación interna y acceso del backend a Atlas.
5. Repetir `verify closed` y las comprobaciones operativas después de cada hito, primero `sudo ufw reload`, después un reinicio autorizado de Docker y por último un reinicio autorizado del VPS. Comprobar antes de continuar que SSH, el orden de los saltos y la salud de los servicios se mantienen. Si UFW elimina algún salto, mantener cerrada la exposición y revisar la integración. No usar `ufw disable` ni acciones de vaciado de reglas para estas pruebas.

## Reversión

Con Caddy detenido y sin puertos de aplicación publicados, retirar exclusivamente el drop-in de GTog, recargar systemd y retirar las reglas de GTog. Si la retirada falla en una familia, conservar el script para diagnosticar y repetirla. Solo después de comprobar el resultado puede retirarse el script.

```sh
sudo rm /etc/systemd/system/docker.service.d/gtog-firewall.conf
sudo systemctl daemon-reload
sudo /usr/local/sbin/gtog-docker-firewall remove closed
```

Si Docker está detenido tras un fallo de arranque, revisar el diario, restablecer el contador de fallos si procede e iniciarlo. Confirmar UFW activo, SSH disponible, ausencia de publicaciones y salud interna. Conservar el filtrado y las políticas de UFW y Docker. No restaurar un volcado completo del firewall.

## Actualización con el drop-in deshabilitado

Si la instalación anterior dejó `gtog-firewall.conf.disabled`, conservarlo deshabilitado hasta verificar el script nuevo en vivo. Transferir únicamente el script desde el commit aprobado y cotejar su SHA-256. Desde la copia verificada en el VPS:

```sh
sh -n ops/firewall/gtog-docker-firewall.sh &&
sudo install -o root -g root -m 0755 ops/firewall/gtog-docker-firewall.sh /usr/local/sbin/gtog-docker-firewall &&
sudo /usr/local/sbin/gtog-docker-firewall apply closed &&
sudo /usr/local/sbin/gtog-docker-firewall verify closed
```

Revisar el contenido del drop-in deshabilitado y comprobar que el nombre activo está libre. Si coincide con la versión del repositorio, reactivarlo y recargar systemd. Esto no reinicia Docker.

```sh
sudo test ! -e /etc/systemd/system/docker.service.d/gtog-firewall.conf &&
sudo mv /etc/systemd/system/docker.service.d/gtog-firewall.conf.disabled /etc/systemd/system/docker.service.d/gtog-firewall.conf &&
sudo systemctl daemon-reload &&
sudo systemctl show docker.service -p ExecStartPre -p ExecStartPost
```

Mantener Caddy detenido. Validar en una ventana autorizada, con acceso de recuperación a mano. Un reinicio de Docker comprueba los enganches de systemd con el estado del kernel vigente. El reinicio del VPS es el que comprueba el arranque con el forwarding de arranque y las cadenas previas al daemon. Después de cada hito, verificar la política, SSH, salud interna y ausencia de publicaciones. Si vuelve a fallar el arranque, usar el diario y la reversión de esta guía.

## Apertura futura

Los verbos de aplicación y verificación reciben el estado operativo. En 8.3.5.1 solo se admite `closed` y `public` falla antes de modificar reglas. En 8.3.7, previa autorización, se incorporará la política `public` al mismo mecanismo. Para DNAT se comprobarán los puertos originales con `conntrack`, la correspondencia TCP 80→80 y 443→443 y el bridge de destino de la publicación de Caddy. Para una publicación IPv6 a través de `docker-proxy`, decidir tras verificar el recorrido por `INPUT` qué aperturas de UFW hacen falta. No se prevé publicar UDP/443. El firewall filtra interfaces y puertos. La exclusividad de Caddy se verifica también en Compose y en los sockets del host. [Publicación de puertos](https://docs.docker.com/engine/network/port-publishing/)

La revisión local incluyó sintaxis de shell y simulaciones sin iptables ni systemd. Las regresiones de arranque en frío se ejecutan con `python3 tests/test_docker_firewall.py -v`. Cubren UFW sin forwarding, creación de las cadenas antes de Docker, reutilización de los saltos, políticas permisivas, discrepancias del forwarding, serialización de conntrack y fallos parciales.

En 8.3.5.4 quedan pendientes la verificación externa de exposición en IPv4 e IPv6 y la prueba de bloqueo de una publicación accidental en un entorno aislado. El ensayo operativo de reversión y recuperación del firewall queda en 8.3.9. [Matriz de validación](deployment-validation.md)
