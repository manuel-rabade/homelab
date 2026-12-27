# la-esperanza

- Propósito: Laboratorio LAN
- Hardware: [NanoPC T6 LTS](https://www.friendlyelec.com/index.php?route=product/product&path=69&product_id=292)
  - Rockchip RK3588 (4× Cortex-A76 + 4× Cortex-A55, hasta 2.4 GHz)
  - 16 GB LPDDR4X RAM
  - 64 GB eMMC
  - 500 GB SSD NVMe [WD Green SN3000](https://www.sandisk.com/products/ssd/internal-ssd/wd-green-sn3000-nvme-ssd)
  - 2 Ethernet 2.5G
- OS: [Armbian](https://armbian.com) 26 (trixie)
- Redes:
  - `LAN` 192.168.1.2
  - `VPN` tailnet

## Servicios

- Host para pruebas, scripts, automatizaciones y servicios dentro de la `LAN`.
- Reproductor de Spotify Connect con salida a un amplificador Fosi Audio TB10D1 y bocinas LG FBS162V.
- Nodo de Tailscale en la tailnet personal (`VPN`).
- Subnet router de la tailnet hacia `DMZ` (`192.168.2.0/24`), `SBC` (`192.168.6.0/24`) y `VPS` (`192.168.7.0/24`), con SNAT.
  - El acceso va en un solo sentido: [salon-corona](../salon-corona/) no deja que `DMZ`, `SBC` ni `VPS` lleguen a la `LAN`, así que desde esas zonas no se alcanza `la-esperanza` ni la tailnet. Del lado de la tailnet, la política de acceso solo deja usar las rutas a los equipos de los usuarios (`autogroup:member`), no a los nodos con tag como [balalaika](../../instances/balalaika/).

## Referencias

- [NanoPC-T6 - FriendlyELEC WiKi](https://wiki.friendlyelec.com/wiki/index.php/NanoPC-T6)
- [NanoPC T6 LTS - Armbian](https://www.armbian.com/nanopct6-lts/)
- [go-librespot](https://github.com/devgianlu/go-librespot)
- [Fosi Audio TB10D1](https://fosiaudio.com/es/pages/2-channel-amplifier-tb10d): amplificador de la salida de audio.

## Archivos de configuración y scripts

- `/etc/ssh/sshd_config.d/10-homelab.conf`: SSH solo con llave pública y sin login de `root`.
- `/etc/sudoers.d/manuel`: `sudo` sin password para `manuel`.
- `/etc/netplan/20-lan.yaml`: IP estática de la `LAN` por netplan, con [salon-corona](../salon-corona/) como DNS y `homelab` como dominio de búsqueda.
- `/etc/sysctl.d/99-tailscale.conf`: activa el reenvío de IPv4 para el subnet router de Tailscale.
- [config-audio](config-audio): restablece el códec rt5616 a un estado base limpio y ajusta el volumen maestro (salida por el jack 3.5mm trasero hacia el amplificador, captura y line-out desactivados, guarda `asound.state`).
- [go-librespot/config.yml](go-librespot/config.yml): configuración de go-librespot, va en `~/.config/go-librespot/`.
- [go-librespot/go-librespot.service](go-librespot/go-librespot.service): unidad systemd de usuario de go-librespot, va en `~/.config/systemd/user/`.

## Mantenimiento

- [ ] Revisar salud del SSD NVMe: `smartctl -a /dev/nvme0n1`
  - `SMART overall-health self-assessment test result` debe ser `PASSED`.
  - En `SMART/Health Information`:
    - `Critical Warning` debe ser `0x00`.
    - `Available Spare` debe estar muy por arriba de `Available Spare Threshold`.
    - `Percentage Used` debe ser bajo; cerca de `100%` el SSD llegó al final de su vida útil.
    - `Media and Data Integrity Errors` debe ser `0`.
    - `Temperature` debe estar por debajo de `Warning Comp. Temp. Threshold` (90 °C).
- [ ] Tareas comunes de Linux: [MAINTENANCE.md](../../MAINTENANCE.md#linux)
  - La revisión del arranque muestra `go-librespot.service: Failed with result 'exit-code'`. Es esperado: el servicio se recupera solo a los 5 segundos, como explica la [Bitácora del 2026-12-19](#fallo-de-go-librespot-al-arrancar).
- [ ] Verificar estado de Tailscale: `tailscale status`
- [ ] Verificar las rutas anunciadas: `tailscale debug prefs | grep -A4 AdvertiseRoutes`
  - Deben aparecer `192.168.2.0/24`, `192.168.6.0/24` y `192.168.7.0/24`, y `/proc/sys/net/ipv4/ip_forward` debe valer `1`.
- [ ] Verificar go-librespot: `systemctl --user status go-librespot`

## Pendientes

- [ ] Pasar el subnet router de Tailscale a [salon-corona](../salon-corona/)
  - Mientras se prueba, `la-esperanza` sigue anunciando las mismas rutas como respaldo. Al terminar, quitarlas con `sudo tailscale set --advertise-routes=` y borrar `/etc/sysctl.d/99-tailscale.conf`.
- [ ] Probar si un kernel nuevo corrige el audio del rt5616
  - Quitar el `hold` de los paquetes del kernel, actualizar y probar el audio, como explica la entrada [2026-06-23 Audio roto por kernel 6.18](#2026-06-23-audio-roto-por-kernel-618).

## Bitácora

### 2026-12-25 Endurecimiento de SSH y subnet router de Tailscale

Se agregó `/etc/ssh/sshd_config.d/10-homelab.conf` para que SSH solo acepte llave pública y nunca `root`.

Se activó el reenvío de IPv4 en `/etc/sysctl.d/99-tailscale.conf` y Tailscale anuncia `DMZ`, `SBC` y `VPS` a la tailnet con `sudo tailscale set --advertise-routes=192.168.2.0/24,192.168.6.0/24,192.168.7.0/24`. En la consola de Tailscale se aprobaron las rutas, se desactivó la expiración de la llave y se agregó `homelab` como split DNS hacia [salon-corona](../salon-corona/) (`192.168.2.1`) y como dominio de búsqueda.

### 2026-12-19 DNS local y fallo controlado de go-librespot

Los nombres de la red local solo se resolvían por Tailscale. Se cambió el DNS de la `LAN` a [salon-corona](../salon-corona/) y se agregó `homelab` como dominio de búsqueda en `/etc/netplan/20-lan.yaml`:

```yaml
      nameservers:
        addresses:
        - 192.168.1.1
        search:
        - homelab
```

```bash
sudo netplan generate && sudo netplan apply
```

El DNS de Tailscale queda activo como secundario: systemd-resolved solo le manda el dominio de la tailnet y las búsquedas inversas de sus rangos (`100.64.0.0/10` y `fd7a:115c:a1e0::/48`). El orden de búsqueda en `/etc/resolv.conf` queda `homelab <tailnet>.ts.net`, así que un nombre que exista en las dos redes resuelve primero a su IP local. Verificado con `getent hosts` y `resolvectl query`: `savoy`, `el-respiro` y `dux-de-venecia` resuelven por [salon-corona](../salon-corona/), y los equipos de la tailnet por el DNS de Tailscale.

#### Fallo de go-librespot al arrancar

La revisión del arranque del mantenimiento muestra `go-librespot.service: Failed with result 'exit-code'`, pero no es una falla real. [go-librespot.service](go-librespot/go-librespot.service) declara `After=network-online.target`, y una unidad de usuario no puede esperar a un target del sistema, así que esa línea no tiene efecto. Al encender, el primer arranque corre antes de que haya DNS y falla con `failed fetching apresolve URL`; `Restart=always` lo vuelve a arrancar a los 5 segundos y ya engancha.

### 2026-06-28 Migración a go-librespot

Endpoint de Spotify Connect ejecutándose como servicio systemd de usuario. Se eligió go-librespot sobre raspotify por estar activamente mantenido y manejar mejor la API actual de Spotify. Se instala como binario precompilado (no está en los depósitos de Armbian/Debian). La salida de audio es el códec rt5616 (`card 0`), con volumen manejado por software y controlado desde la app de Spotify.

#### Instalación

```bash
wget https://github.com/devgianlu/go-librespot/releases/download/v0.7.4/go-librespot_linux_arm64.tar.gz
tar -xzvf go-librespot_linux_arm64.tar.gz
mv go-librespot ~/bin/
```

#### Configuración

- [go-librespot/config.yml](go-librespot/config.yml) en `~/.config/go-librespot/`
- [go-librespot/go-librespot.service](go-librespot/go-librespot.service) en `~/.config/systemd/user/`

Notas de configuración:

- `audio_device` usa el nombre de la tarjeta (`realtekrt5616co`) en vez del índice para sobrevivir a un re-enumerado de tarjetas.
- Volumen por software (sin `external_volume`): da mejor rango bajo que el DAC del rt5616, inaudible debajo de ~30%.
- El servicio usa `Restart=always`: al arranque puede fallar el primer intento si la red no está lista (error `apresolve`), y reintenta hasta enganchar.

#### Activar al arranque

```bash
systemctl --user daemon-reload
systemctl --user enable --now go-librespot
sudo loginctl enable-linger manuel
```

El lingering hace que el servicio de usuario arranque al boot sin necesidad de una sesión activa.

#### Logs

Van al journal del sistema, no al de usuario:

```bash
systemctl --user status go-librespot
journalctl -t go-librespot -f
```

### 2026-06-23 Audio roto por kernel 6.18

El mantenimiento del 21 de junio subió el kernel a la serie 6.18 (6.18.35-current-rockchip64) y rompió la salida de audio: ALSA detecta el códec rt5616 y aplay no da error, pero no hay sonido (PCM en CLOSED, el i2s no inicializa). Es regresión del driver, no config.

Solución: downgrade vía armbian-config (`System → Kernel`) a la versión 25.11.2, serie 6.12 (6.12.58-current-rockchip64).

Para evitar que una futura actualización reinstale el 6.18, se retuvieron los paquetes del kernel:

```bash
sudo apt-mark hold linux-image-current-rockchip64 linux-dtb-current-rockchip64
```

Para probar un kernel nuevo en el futuro (por si se corrige la regresión del rt5616):

```bash
sudo apt-mark unhold linux-image-current-rockchip64 linux-dtb-current-rockchip64
sudo apt update && sudo apt upgrade
```

Probar el audio tras actualizar; si falla, volver a 6.12 con armbian-config y reaplicar el hold.
