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
  - `RHED` tailnet

## Servicios

- SBC (single board computer) de colección.
- Nodo de la *hipermegaRHED*.
- Servidor web NGINX con una portada que enlaza a phpSysInfo y a la estación TinyGS.
- phpSysInfo en `/phpsysinfo`, con el estado del host.
- Proxy de solo lectura en `/tinygs` hacia el dashboard de la estación TinyGS; responde `502`, y en lugar de corregirlo se va a migrar a [savoy](../savoy/) (ver [Pendientes](#pendientes)).

## Referencias

- [BeagleBone System Reference Manual](https://github.com/beagleboard/BeagleBone/blob/master/BeagleBone_SRM_A6_0_1.pdf)
- [Debian 12.x (Bookworm) - Monthly Snapshot - 2023-10-07](https://forum.beagleboard.org/t/debian-12-x-bookworm-monthly-snapshot-2023-10-07/36175)
- [NGINX](https://nginx.org)
- [phpSysInfo](https://phpsysinfo.github.io/phpsysinfo/)
- [TinyGS](https://tinygs.com)
- [Red Hispana de Entusiastas Digitales](https://rhed.xyz)
- [Tailscale](https://tailscale.com)

## Archivos de configuración y scripts

- `/etc/ssh/sshd_config.d/10-homelab.conf`: SSH solo con llave pública y sin login de `root`.
- `/etc/sudoers.d/manuel`: `sudo` sin password para `manuel`.
- `/etc/systemd/network/eth0.network`: IP estática de `SBC` por systemd-networkd.
- `/etc/resolvconf.conf`: DNS por openresolv, con `salon-corona` como único servidor y `homelab` como dominio de búsqueda; Tailscale corre con `--accept-dns=false` para no reemplazarlo.
- `/etc/nginx/sites-available/www`: sitio de NGINX en el puerto 80, sirve `~/www` y pasa los `.php` a PHP-FPM 8.2.
- `/etc/nginx/snippets/tinygs.conf`: proxy de `/tinygs` hacia el dashboard de la estación TinyGS; solo acepta `GET`, rechaza el parámetro `c1` y agrega la autenticación de la estación, por eso tiene permisos `600`.
- `~/www/`: portada (`index.html` y `style.css`) y phpSysInfo en `~/www/phpsysinfo/`.
- `~/www/phpsysinfo/phpsysinfo.ini`: configuración de phpSysInfo.

## Mantenimiento

- [ ] Tareas comunes de Linux: [MAINTENANCE.md](../../MAINTENANCE.md#linux)
- [ ] Verificar estado de Tailscale: `tailscale status`
- [ ] Verificar estado de NGINX: `systemctl status nginx`
- [ ] Verificar estado de PHP-FPM: `systemctl status php8.2-fpm`

## Pendientes

- [ ] Migrar el proxy de TinyGS a [savoy](../savoy/)
  - Al terminar, quitar `/etc/nginx/snippets/tinygs.conf`, su `include` en el sitio y el enlace de la portada.
- [ ] *Web Shell Museo de SBCs*
- [ ] Quitar Tailscale
  - `SBC` es una red aislada: solo la `LAN` y `savoy` deben tener acceso.

## Bitácora

### 2026-12-25 Endurecimiento de SSH

Se agregó `/etc/ssh/sshd_config.d/10-homelab.conf` para que SSH solo acepte llave pública y nunca `root`.

### 2026-12-19 Mantenimiento y DNS solo local

Primer pase completo de [MAINTENANCE.md](../../MAINTENANCE.md#linux). Se actualizaron 100 paquetes, lo que corrigió la falla de `bb-usb-gadgets` al arrancar, y `apt autoremove` quitó 8, entre ellos `unattended-upgrades`: las actualizaciones se hacen a mano en cada mantenimiento.

El DNS quedó solo en la red local. openresolv usa `salon-corona` como único servidor, con `homelab` como dominio de búsqueda, en `/etc/resolvconf.conf`:

```bash
name_servers=192.168.2.1
search_domains=homelab
```

Para que Tailscale no lo reemplace con el DNS de la *hipermegaRHED*, corre con `tailscale set --accept-dns=false`.

De paso:

- `/etc/hosts` quedó con la plantilla estándar.
- Se purgaron los paquetes que solo dejaban configuración (`rc`).
- Se borraron los kernels r72 y r79. Quedan tres, de r82 a r84, y arranca con r84.
