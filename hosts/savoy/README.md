# savoy

- Propósito: Laboratorio DMZ
- Hardware: [Raspberry Pi 4B](https://www.raspberrypi.com/products/raspberry-pi-4-model-b/)
  - Broadcom BCM2711 (Cortex-A72 quad-core 1.8 GHz)
  - 4 GB LPDDR4 RAM
  - 64 GB microSDXC [ADATA High Endurance](https://www.adata.com/us/consumer/614/)
  - Ethernet 1G
  - Wi-Fi 802.11ac
- OS: [Armbian](https://armbian.com) 26 (trixie)
- Redes:
  - `DMZ` 192.168.2.2
  - `SBC` 192.168.6.1
  - `RHED` tailnet

## Servicios

- Nodo de la *hipermegaRHED*.
- Router de la red `SBC`.
  - [dux-de-venecia](../dux-de-venecia/): rutea su tráfico hacia la `DMZ` e internet.
- Servidor web NGINX con la página de `savoy` para la *hipermegaRHED*.
  - [dux-de-venecia](../dux-de-venecia/): publica su sitio en `/dux-de-venecia/`.
- phpSysInfo en `/phpsysinfo`, con el estado del equipo.
- Récords de uptime con uptimed, que se ven en phpSysInfo.

## Referencias

- [Red Hispana de Entusiastas Digitales](https://rhed.xyz)
- [Kernel Panic Room](https://kernelpanic.lol): hackerspace en Querétaro.
- [WireGuard](https://www.wireguard.com)
- [Tailscale](https://tailscale.com)
- [Headscale](https://headscale.net)
- [NGINX](https://nginx.org)
- [phpSysInfo](https://phpsysinfo.github.io/phpsysinfo/)
- [uptimed](https://github.com/rpodgorny/uptimed)

## Archivos de configuración y scripts

- `/etc/ssh/sshd_config.d/10-homelab.conf`: SSH solo con llave pública y sin login de `root`.
- `/etc/sudoers.d/manuel`: `sudo` sin password para `manuel`.
- `/etc/sysctl.d/10-ip_forward.conf`: IP forwarding.
- [nftables.conf](nftables.conf): firewall del equipo y de `SBC`. En el equipo vive en `/etc/nftables.conf`.
  - Al equipo entra completa la `LAN`, la *hipermegaRHED* solo alcanza la página web y las demás redes solo pueden hacerle ping.
  - `SBC` solo sale a internet, sin los puertos de correo ni de acceso remoto, y al DNS de [salon-corona](../salon-corona/).
- `/etc/netplan/30-wifi-static.yaml`: IP estática de la `DMZ` por netplan, con [salon-corona](../salon-corona/) como DNS y `homelab` como dominio de búsqueda.
- `/etc/netplan/40-eth-static.yaml`: IP estática de `SBC` por netplan.
- `/etc/nginx/sites-available/www`: sitio de NGINX en el puerto 80, sirve `~/www` y pasa los `.php` a PHP-FPM.
  - Hace de proxy de `/dux-de-venecia/` hacia `dux-de-venecia.homelab`.
- `~/www/`: página de `savoy`, que se edita y se publica desde el depósito `rhed-www`, con permisos `755`; el home tiene `711` para que NGINX pueda llegar a ella.
- `~/www/museo-sbcs/`: página del *Museo de SBCs*, del mismo depósito.
- `~/www/phpsysinfo/`: phpSysInfo, con la versión de la página del proyecto.
- `~/www/phpsysinfo/phpsysinfo.ini`: configuración de phpSysInfo.
- `/etc/uptimed.conf`: cada cuánto se guardan los récords de uptime y desde qué duración cuentan.
- `/root/tinygs.conf`: el proxy de TinyGS que tenía [dux-de-venecia](../dux-de-venecia/), en espera de finalizar la migración.

## Mantenimiento

- [ ] Tareas comunes de Linux: [MAINTENANCE.md](../../MAINTENANCE.md#linux)
- [ ] Verificar que el firewall esté cargado: `nft list table inet savoy`
  - `input` y `forward` deben tener `policy drop`.
  - Los cambios se aplican con `systemctl reload nftables`. Detener o reiniciar el servicio borra también las reglas de Tailscale.
- [ ] Verificar conectividad hacia la red `SBC`: `ping -c 3 192.168.6.2`
- [ ] Verificar estado de Tailscale: `tailscale status`
- [ ] Verificar estado de NGINX: `systemctl status nginx`
- [ ] Verificar estado de PHP-FPM: `systemctl status php8.4-fpm`
- [ ] Verificar estado de uptimed: `systemctl status uptimed`
- [ ] Tareas de phpSysInfo: [MAINTENANCE.md](../../MAINTENANCE.md#phpsysinfo)

## Pendientes

- [ ] Proxy de TinyGS en `/la-pasita/`
  - Partir de `/root/tinygs.conf`, el proxy que tenía [dux-de-venecia](../dux-de-venecia/). La estación ahora es `la-pasita` en `IOT`, y la regla `Allow-TinyGS-Savoy` de [salon-corona](../salon-corona/) ya deja pasar a `savoy`.
  - La estación contesta `/` como portal cautivo si el `Host` no es su IP, así que el proxy tiene que mandar `Host: 192.168.3.2`.
  - Su firmware manda `Content-Length` dos veces en `/` y `/dashboard`, y NGINX lo rechaza con `502` desde la 1.23.0, sin opción para evitarlo.

## Bitácora

### 2026-12-29 Firewall de savoy y de SBC

- Se instaló `nftables` con `apt install nftables` y se agregó [nftables.conf](nftables.conf), que protege al equipo y aísla `SBC`.
- Las reglas de Tailscale aceptan todo lo que llega de la *hipermegaRHED*, SSH incluido. Ahora solo alcanza la página web y ping, comprobado desde otro nodo.
- La `LAN` y la tailnet del homelab, que llega por [la-esperanza](../la-esperanza/) con su IP, entran completas a `savoy` y a `SBC`.
- `SBC` ya no alcanza las redes privadas, salvo el DNS del router, ni sale a internet por los puertos que bloquea [salon-corona](../salon-corona/README.md#2026-12-29-firewall-de-salida-y-nombres-en-el-dns). Se probó desde [dux-de-venecia](../dux-de-venecia/).
- Las reglas se aplicaron con una reversión automática a los 5 minutos, porque el Wi-Fi es el único acceso al equipo, y se canceló al comprobar que SSH, la página y Tailscale respondían. La reversión borra solo la tabla propia, porque detener `nftables` también borra las de Tailscale:
  ```bash
  systemd-run --on-active=5min --unit=fw-rollback sh -c "nft destroy table inet savoy; systemctl disable nftables"
  systemctl enable --now nftables
  systemctl stop fw-rollback.timer
  ```

### 2026-12-27 Página nueva, configuración de phpSysInfo y récords de uptime

- Se publicó la página nueva, con el *Museo de SBCs* en `/museo-sbcs/`, desde el depósito `rhed-www`.
- Se configuró phpSysInfo con el tema `dark` y los récords de uptime, sin inodos ni opciones de montaje.
- Se instaló `uptimed`, que guarda los récords cada 5 minutos, y se activó `systemd-time-wait-sync` para que espere la hora de internet, porque la Raspberry Pi 4 no tiene reloj propio. Los timers con horario también la esperan.
  ```bash
  sudo apt install --no-install-recommends uptimed
  sudo sed -i -e "s/^UPDATE_INTERVAL=.*/UPDATE_INTERVAL=300/" -e "s/^LOG_MINIMUM_UPTIME=.*/LOG_MINIMUM_UPTIME=300/" /etc/uptimed.conf
  sudo systemctl restart uptimed
  sudo systemctl enable systemd-time-wait-sync
  ```

### 2026-12-25 Endurecimiento de SSH, instalación de phpSysInfo y proxies

- Se agregó `/etc/ssh/sshd_config.d/10-homelab.conf` para que SSH solo acepte llave pública y nunca `root`.
- Se instaló NGINX con PHP-FPM y phpSysInfo de la página del proyecto en `~/www`, con la misma configuración que [dux-de-venecia](../dux-de-venecia/).
- NGINX hace de proxy de `/dux-de-venecia/` hacia `dux-de-venecia.homelab`, así que el sitio de [dux-de-venecia](../dux-de-venecia/) queda publicado en `savoy` y su phpSysInfo en `/dux-de-venecia/phpsysinfo/`.
- Se copió a `/root/tinygs.conf` el proxy de TinyGS de [dux-de-venecia](../dux-de-venecia/), para migrarlo.

### 2026-12-19 Mantenimiento y cambio de cable

Primer pase completo de [MAINTENANCE.md](../../MAINTENANCE.md#linux).

La actualización de paquetes se cortó a la mitad porque `savoy` se apagó por bajo voltaje: el registro tenía más de mil avisos y la alarma de `rpi_volt` seguía activa. La alimentaba un cable USB-A largo y delgado desde un puerto de 15 W de la EcoFlow, y la Raspberry Pi 4 pide 5.1 V y 3 A. Con un cable nuevo, una prueba de carga ya no marcó bajo voltaje.

El corte dejó varios paquetes sin configurar y dañó `/var/lib/dpkg/triggers/Unincorp`, donde dpkg anota los triggers que tiene pendientes. El archivo quedó lleno de bytes nulos y dpkg fallaba antes de empezar. Se reparó en este orden:

```bash
# Empty the corrupted triggers file so dpkg can read its state again
truncate -s 0 /var/lib/dpkg/triggers/Unincorp
# Finish configuring the packages the crash left half-installed
dpkg --configure -a
# Fix broken dependencies, then rerun the interrupted upgrade
apt -f install
apt full-upgrade && apt autoremove
# Check installed files against their package checksums
dpkg --verify
```

`dpkg --verify` solo marcó archivos de configuración y los de `base-files` que Armbian reescribe, igual que en [la-esperanza](../la-esperanza/).

De paso:

- El bootloader se actualizó a la EEPROM del 2026-11-17 y el kernel quedó en 6.18.68.
- `/etc/netplan/30-wifi-static.yaml` agregó `homelab` como dominio de búsqueda, así que los nombres cortos del homelab resuelven por [salon-corona](../salon-corona/).
- Los archivos de `/etc/netplan/` quedaron en `600`, como pide netplan, y los dos `.bak` de la instalación se renombraron a `.orig`.
- `/etc/hosts` quedó con la plantilla estándar.

### 2026-07-04 Conexión a la *hipermegaRHED*

La *hipermegaRHED* es la red de la Red Hispana de Entusiastas Digitales, una red privada para conectar equipos, servicios y experimentos. Técnicamente, es una red mesh basada en WireGuard que usa los clientes de Tailscale y un servidor Headscale hospedado por el KPR para coordinar los nodos.

Se agregaron la llave de firma y el depósito de Tailscale:

```bash
curl -fsSL https://pkgs.tailscale.com/stable/debian/trixie.noarmor.gpg | tee /usr/share/keyrings/tailscale-archive-keyring.gpg >/dev/null
curl -fsSL https://pkgs.tailscale.com/stable/debian/trixie.tailscale-keyring.list | tee /etc/apt/sources.list.d/tailscale.list
```

Se instaló Tailscale con `apt update && apt install tailscale`.

Se dio de alta el nodo apuntando al servidor Headscale de la *hipermegaRHED* con `tailscale up --login-server https://hipermega.rhed.xyz`. El comando imprime una URL de registro, y la solicitud se pasó a un administrador de la *hipermegaRHED* para que autorizara el nodo en el servidor Headscale.

La conexión se verificó con `tailscale status`.
