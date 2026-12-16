# Preparación del VPS

El propietario ejecutó y validó manualmente la preparación de `gtog-prod`. Los fragmentos reproducen la configuración comunicada. Las secuencias de referencia y los comandos de comprobación sirven para repetir el procedimiento sobre la plataforma descrita en la [arquitectura](architecture.md). El historial exacto de todas las invocaciones y los archivos APT originales no se han facilitado. Confirmar los marcadores antes de usar los comandos.

## 1. Acceso SSH

El acceso administrativo usa `debian`, puerto 22/TCP y claves ED25519. La imagen cloud conserva el permiso sudo `(ALL) NOPASSWD: ALL`. Las claves públicas habitual y de recuperación están autorizadas en `~/.ssh/authorized_keys` del VPS. El propietario mantuvo intacto `~/.ssh/config` del Mac.

Para conectar con la clave habitual, sustituir los marcadores por su ruta local y la IP del VPS.

```bash
ssh -o IdentitiesOnly=yes -i '<RUTA_CLAVE_HABITUAL>' -p 22 'debian@<IP_VPS>'
```

El nombre de la clave habitual es `gtog_ovh_ed25519`. El procedimiento para la clave `gtog_recovery_ed25519` se describe en [recuperación](disaster-recovery.md).

Antes de aplicar cambios SSH durante una reconstrucción, conservar la sesión administrativa y comprobar el acceso por clave desde una segunda sesión. El propietario aplicó los siguientes valores en `/etc/ssh/sshd_config.d/00-gtog-hardening.conf`.

```text
PermitRootLogin no
PasswordAuthentication no
KbdInteractiveAuthentication no
PubkeyAuthentication yes
```

En una reconstrucción, validar la sintaxis y los valores efectivos antes de recargar SSH.

```bash
sudo sshd -t
sudo sshd -T
sudo systemctl reload ssh
```

El propietario verificó la configuración efectiva tras reiniciar. El acceso directo de root, la autenticación por contraseña y la autenticación interactiva por teclado quedan deshabilitados.

## 2. Sistema operativo

Actualizar el sistema, establecer el hostname e instalar el paquete de actualizaciones automáticas.

```bash
sudo apt update
sudo apt upgrade
sudo hostnamectl set-hostname gtog-prod
sudo apt install unattended-upgrades
```

Crear los directorios de configuración si faltan. Aplicar los siguientes contenidos y conservar los ajustes de la imagen cloud que sean compatibles.

El fragmento `/etc/systemd/resolved.conf.d/99-gtog.conf` deshabilita LLMNR.

```ini
[Resolve]
LLMNR=no
```

El fragmento `/etc/cloud/cloud.cfg.d/99-gtog.cfg` define cómo cloud-init gestiona el hostname y `/etc/hosts`.

```yaml
preserve_hostname: true
manage_etc_hosts: false
```

La configuración efectiva de APT fue la siguiente. En una reconstrucción, incorporar los valores en un fragmento local de `/etc/apt/apt.conf.d/` y comprobar que prevalecen con `apt-config dump`. La revisión de los orígenes permitidos de `unattended-upgrades` debe confirmar la selección de actualizaciones de seguridad. El fragmento original de APT y sus orígenes permitidos no se detallaron en el registro comunicado.

```text
APT::Periodic::Update-Package-Lists "1";
APT::Periodic::Unattended-Upgrade "1";
Unattended-Upgrade::Automatic-Reboot "false";
```

Reiniciar manualmente tras la actualización del kernel y la configuración del sistema.

```bash
sudo reboot
```

Tras reconectar, verificar los valores efectivos.

```bash
hostnamectl
cat /etc/os-release
uname -m
uname -r
timedatectl
resolvectl status
apt-config dump
systemctl --failed
cat /etc/hosts
```

El propietario confirmó el hostname `gtog-prod`, Debian 13.6, el kernel `6.12.121+deb13-cloud-amd64`, UTC, NTP activo, LLMNR deshabilitado y cero servicios fallidos. Tras reiniciar apareció una entrada duplicada para el hostname original de OVH en `/etc/hosts`. El hostname nuevo funciona. La observación sigue abierta, con origen sin confirmar y sin impacto bloqueante comunicado.

## 3. Firewall

El propietario configuró UFW con esta secuencia.

```bash
sudo apt install ufw
sudo ufw default deny incoming
sudo ufw default allow outgoing
sudo ufw allow 22/tcp comment 'SSH'
sudo ufw enable
```

Antes de habilitar UFW en una reconstrucción, comprobar `IPV6=yes` en `/etc/default/ufw` y la política de tráfico enrutado denegado. Si esta última difiere, aplicar `sudo ufw default deny routed`. Confirmar que SSH queda permitido y mantener 80/TCP y 443/TCP pendientes de habilitación.

```bash
sudo ufw status verbose
sudo ss -lntup
```

El propietario confirmó que UFW está activo para IPv4 e IPv6, las entradas y el tráfico enrutado se deniegan por defecto y las salidas se permiten. SSH es el único servicio TCP público. El DNS local escucha exclusivamente en loopback.

Tras instalar Docker se revisaron las reglas IPv4, IPv6 y NAT. Se confirmó la existencia de las cadenas `DOCKER-USER` y `DOCKER-FORWARD` y de las reglas NAT de salida. Para repetir la inspección, listar las reglas de ambas familias de direcciones.

```bash
sudo iptables -S
sudo ip6tables -S
sudo iptables -t nat -S
sudo ip6tables -t nat -S
```

Docker puede publicar puertos eludiendo determinadas reglas de UFW. El propietario verificó la [política cerrada de Docker y UFW](docker-firewall.md#validación-en-ovh-del-16-de-diciembre-de-2026) en 8.3.5.1. La comprobación de exposición desde fuera del VPS y la prueba aislada de publicación accidental quedan pendientes en 8.3.5.4. La apertura pública se reserva para 8.3.7.

## 4. Docker

El propietario instaló Docker desde su repositorio oficial para Debian Trixie y AMD64. En una reconstrucción, preparar APT para usar ese repositorio firmado.

```bash
sudo apt update
sudo apt install ca-certificates curl
sudo install -m 0755 -d /etc/apt/keyrings
sudo curl -fsSL https://download.docker.com/linux/debian/gpg -o /etc/apt/keyrings/docker.asc
sudo chmod a+r /etc/apt/keyrings/docker.asc
```

Guardar esta definición en `/etc/apt/sources.list.d/docker.sources`.

```text
Types: deb
URIs: https://download.docker.com/linux/debian
Suites: trixie
Components: stable
Architectures: amd64
Signed-By: /etc/apt/keyrings/docker.asc
```

Actualizar el índice de APT, instalar los paquetes y verificar la instalación.

```bash
sudo apt update
sudo apt install docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
sudo docker version
sudo docker compose version
containerd --version
runc --version
sudo docker run --rm hello-world
```

El propietario verificó Docker Engine 29.10.2, Docker Compose 5.8.1, containerd 2.4.3 y runc 1.5.3. `hello-world` se ejecutó correctamente. La instalación de referencia selecciona las versiones ofrecidas por APT en ese momento.

La administración se realiza con sudo. El usuario `debian` queda fuera del grupo `docker` y el daemon no tiene acceso remoto habilitado.

El propietario configuró el controlador de logs y su rotación en `/etc/docker/daemon.json`.

```json
{
  "log-driver": "local",
  "log-opts": {
    "max-size": "20m",
    "max-file": "5"
  }
}
```

El propietario validó el archivo con `dockerd --validate`, reinició el servicio y comprobó el resultado con `docker info`.

```bash
sudo dockerd --validate --config-file=/etc/docker/daemon.json
sudo systemctl restart docker
sudo docker info
```

## 5. Conectividad desde el VPS

Las pruebas comunicadas se realizaron desde el host, sin autenticación, acceso a datos ni envío de correos. Los comandos siguientes permiten repetir verificaciones equivalentes si están disponibles `dig` y `openssl`.

Para Atlas, resolver el registro SRV y repetir la comprobación TLS con el nombre DNS de cada uno de los tres nodos devueltos.

```bash
dig +short SRV '_mongodb._tcp.<HOST_SRV_ATLAS>'
openssl s_client -connect '<NODO_ATLAS>:27017' -servername '<NODO_ATLAS>' \
  -verify_hostname '<NODO_ATLAS>' -verify_return_error -tls1_3 </dev/null
```

El propietario confirmó la resolución SRV, la conectividad TCP en 27017 y la negociación TLS 1.3, con certificados y nombres válidos en los tres nodos.

Para Mailjet, comprobar STARTTLS en 587/TCP. En la sesión interactiva, enviar `EHLO gtog-prod` y `QUIT`.

```bash
openssl s_client -starttls smtp -connect in-v3.mailjet.com:587 \
  -servername in-v3.mailjet.com -verify_hostname in-v3.mailjet.com \
  -verify_return_error -tls1_3 -crlf
```

El propietario confirmó STARTTLS y TLS 1.3, con certificado y hostname válidos. La respuesta SMTP incluyó `250 CHUNKING`. El [primer despliegue](internal-deployment-ovh.md#atlas) acreditó la autenticación de Atlas desde el contenedor del backend. Quedan pendientes las comprobaciones funcionales de Atlas y la conexión autenticada a Mailjet desde el contenedor.

## 6. Estado al finalizar

| Comprobación | Último resultado comunicado |
| --- | --- |
| Memoria | 444 MiB utilizados, aproximadamente 10 GiB disponibles |
| Disco | 93 GiB disponibles, 2 % ocupado |
| Swap | Sin configurar |
| Contenedores activos y servicios fallidos | Cero en ambos casos |
| Servicio TCP público | Solo SSH |
| Firewall | Activo |

Para repetir la comprobación, consultar recursos, servicios y puertos de escucha.

```bash
free -h
df -h /
swapon --show
sudo docker ps
systemctl --failed
sudo ss -lntup
sudo ufw status verbose
```

El propietario aprobó el cierre del bloque 8.3.2 el 14 de diciembre de 2026, según el [plan de producción](roadmap.md). Las observaciones y las validaciones pendientes de esta guía siguen abiertas.

## 7. Estado durante el primer despliegue interno

Las salidas del 15 de diciembre de 2026 comunicadas por el propietario para el [primer despliegue interno](internal-deployment-ovh.md) reflejan este estado.

| Comprobación | Resultado |
| --- | --- |
| Hostname y plataforma | `gtog-prod`, `linux/amd64` |
| Sistema y kernel | Debian GNU/Linux 13.8 (Trixie), `6.12.121+deb13-cloud-amd64` |
| Motor y Compose | Docker Engine 29.10.2, Docker Compose 5.8.1 |
| Recursos | 6 vCPU, 11 GiB de memoria visible y 93 GiB de disco disponibles antes de desplegar |
| Systemd y firewall | Cero servicios fallidos. UFW activo, solo SSH permitido en IPv4 e IPv6. |

Se observó el paso de Debian 13.6 a 13.8 desde la preparación inicial. La causa queda sin confirmar porque el historial de `unattended-upgrades` sigue sin consultarse.
