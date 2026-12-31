# dux-de-venecia

- Propósito: SBC vintage
- Hardware: [BeagleBone](https://www.beagleboard.org/boards/beaglebone-original)
  - TI Sitara AM3359 (Cortex-A8 720 MHz)
  - 256 MB DDR2 RAM
  - 32 GB microSDHC [SanDisk Ultra](https://www.sandisk.com/products/memory-cards/microsd-cards/sandisk-ultra-uhs-i-microsd)
  - Ethernet 100M
- OS: [Debian](https://www.debian.org) 12 (bookworm)
- Redes:
  - `SBC` 192.168.6.2

## Servicios

- SBC (single board computer) de colección.
- Servidor web NGINX.
- phpSysInfo en `/phpsysinfo`, con el estado del equipo.
- Récords de uptime con uptimed, que se ven en phpSysInfo.

## Referencias

- [BeagleBone System Reference Manual](https://github.com/beagleboard/BeagleBone/blob/master/BeagleBone_SRM_A6_0_1.pdf)
- [Debian 12.x (Bookworm) - Monthly Snapshot - 2023-10-07](https://forum.beagleboard.org/t/debian-12-x-bookworm-monthly-snapshot-2023-10-07/36175)
- [NGINX](https://nginx.org)
- [phpSysInfo](https://phpsysinfo.github.io/phpsysinfo/)
- [uptimed](https://github.com/rpodgorny/uptimed)

## Archivos de configuración y scripts

- `/etc/ssh/sshd_config.d/10-homelab.conf`: SSH solo con llave pública y sin login de `root`.
- `/etc/sudoers.d/manuel`: `sudo` sin password para `manuel`.
- `/etc/systemd/network/eth0.network`: IP estática de `SBC` por systemd-networkd.
- `/etc/resolvconf.conf`: DNS por openresolv, con [salon-corona](../salon-corona/) como único servidor y `homelab` como dominio de búsqueda.
- `/etc/nginx/sites-available/www`: sitio de NGINX en el puerto 80, sirve `~/www` y pasa los `.php` a PHP-FPM.
- `~/www/`: raíz del sitio, con permisos `755`; el home tiene `711` para que NGINX pueda llegar a ella.
- `~/www/phpsysinfo/`: phpSysInfo, con la versión de la página del proyecto.
- `~/www/phpsysinfo/phpsysinfo.ini`: configuración de phpSysInfo, la misma que en [savoy](../savoy/).
- `/etc/uptimed.conf`: cada cuánto se guardan los récords de uptime y desde qué duración cuentan.

## Mantenimiento

- [ ] Tareas comunes de Linux: [MAINTENANCE.md](../../MAINTENANCE.md#linux)
- [ ] Verificar estado de NGINX: `systemctl status nginx`
- [ ] Verificar estado de PHP-FPM: `systemctl status php8.2-fpm`
- [ ] Verificar estado de uptimed: `systemctl status uptimed`
- [ ] Tareas de phpSysInfo: [MAINTENANCE.md](../../MAINTENANCE.md#phpsysinfo)

## Pendientes

- [ ] Página para el *Museo de SBCs*

## Bitácora

### 2026-12-27 Configuración de phpSysInfo y récords de uptime

- Se configuró phpSysInfo con el tema `dark` y los récords de uptime, sin inodos ni opciones de montaje, igual que en [savoy](../savoy/).
- Se instaló `uptimed`, que guarda los récords cada 5 minutos, y se activó `systemd-time-wait-sync` para que espere la hora de internet, porque el reloj de la BeagleBone vuelve al 2000-01-01 sin corriente. Los timers con horario y `exim4` también la esperan. Los comandos son los mismos que en [savoy](../savoy/README.md#2026-12-27-página-nueva-configuración-de-phpsysinfo-y-récords-de-uptime).

### 2026-12-25 Endurecimiento de SSH, limpieza y actualización de phpSysInfo

- Se agregó `/etc/ssh/sshd_config.d/10-homelab.conf` para que SSH solo acepte llave pública y nunca `root`.
- Se desinstaló Tailscale (`apt purge tailscale tailscale-archive-keyring`) y se quitó `/etc/apt/sources.list.d/tailscale.list`.
- Se quitó el proxy de TinyGS: `/etc/nginx/snippets/tinygs.conf` y su `include` en el sitio. La configuración se copió a [savoy](../savoy/) para migrarla.
- phpSysInfo se actualizó, con la configuración unificada con [savoy](../savoy/), y NGINX dejó de servir `phpsysinfo.ini` y los archivos ocultos.

### 2026-12-19 Mantenimiento y DNS solo local

Primer pase completo de [MAINTENANCE.md](../../MAINTENANCE.md#linux). Se actualizaron 100 paquetes, lo que corrigió la falla de `bb-usb-gadgets` al arrancar, y `apt autoremove` quitó 8, entre ellos `unattended-upgrades`: las actualizaciones se hacen a mano en cada mantenimiento.

El DNS quedó solo en la red local. openresolv usa [salon-corona](../salon-corona/) como único servidor, con `homelab` como dominio de búsqueda, en `/etc/resolvconf.conf`:

```bash
name_servers=192.168.2.1
search_domains=homelab
```

Para que Tailscale no lo reemplace con el DNS de la *hipermegaRHED*, corre con `tailscale set --accept-dns=false`.

De paso:

- `/etc/hosts` quedó con la plantilla estándar.
- Se purgaron los paquetes que solo dejaban configuración (`rc`).
- Se borraron los kernels r72 y r79. Quedan tres, de r82 a r84, y arranca con r84.
