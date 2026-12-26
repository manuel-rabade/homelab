# la-faena

- Propósito: Hipervisor DMZ
- Hardware: [KAMRUI E3B](https://store.kamrui.com/products/e3b-mini-pc)
  - AMD Ryzen 7 7730U (Zen 3 8C/16T, hasta 4.5 GHz)
  - AMD Radeon Graphics (Vega, 8 CU)
  - 16 GB DDR4 RAM (2 × 8 GB)
  - 512 GB SSD SATA M.2 Superheer
  - Ethernet 1G
  - Wi-Fi 802.11ax
- OS: [Proxmox VE](https://www.proxmox.com/en/products/proxmox-virtual-environment/overview) 9.3 (trixie)
- Redes:
  - `DMZ` 192.168.2.3
  - `VPS` 192.168.7.1

## Servicios

- Hipervisor para contenedores LXC y máquinas virtuales en la `DMZ`, conectado por Wi-Fi.
- Gateway de `VPS`, la red interna de las instancias.

## Referencias

- [Proxmox VE](https://pve.proxmox.com/pve-docs/): documentación oficial.

## Archivos de configuración y scripts

- `/etc/ssh/sshd_config.d/10-homelab.conf`: SSH solo con llave pública.
- `/etc/apt/sources.list.d/proxmox.sources`: depósitos gratuitos de Proxmox VE y Ceph.
- `/etc/apt/sources.list.d/pve-enterprise.sources` y `/etc/apt/sources.list.d/ceph.sources`: depósitos enterprise, desactivados con `Enabled: no`.
- `/etc/network/interfaces`: Wi-Fi `nic1` con IP fija, las credenciales de la red y el ahorro de energía apagado, bridge interno `vmbr0` sin puertos físicos y Ethernet `nic0` sin dirección.
- `/usr/local/lib/systemd/network/50-pmx-nic1.link`: fija el nombre `nic1` de la tarjeta Wi-Fi. Lo genera Proxmox con `Type=ether` y está cambiado a mano a `Type=wlan`.
- `/etc/sysctl.d/10-forward.conf`: activa el reenvío de paquetes IPv4 entre `vmbr0` y `nic1`.

## Mantenimiento

- [ ] Revisar salud del SSD SATA: `smartctl -a /dev/sda`
  - `SMART overall-health self-assessment test result` debe ser `PASSED`.
  - Por `RAW_VALUE`, deben estar en `0`:
    - `Reallocated_Sector_Ct`
    - `Current_Pending_Sector`
    - `Offline_Uncorrectable`
    - `UDMA_CRC_Error_Count`
- [ ] Tareas comunes de Proxmox: [MAINTENANCE.md](../../MAINTENANCE.md#proxmox)

## Pendientes

- [ ] Activar TOTP en la cuenta web: `Datacenter → Permissions → Two Factor → Add → TOTP`
- [ ] Configurar los avisos por correo: `Datacenter → Notifications`
  - Hoy no llegan: Proxmox los manda directo por el puerto 25, que no tiene salida, y se quedan en la cola de `mailq`. Usar un servidor SMTP autenticado o Gotify.
- [ ] Respaldar las instancias en [el-respiro](../el-respiro/)
  - Hoy el único destino es `local`, en el mismo SSD, así que no protege si falla el disco.
  - [ ] Definir cómo llegan los respaldos a la `LAN`
    - [salon-corona](../salon-corona/) no deja pasar de la `DMZ` a la `LAN`, así que no alcanza el NFS de [el-respiro](../el-respiro/). La alternativa a abrir ese paso es que un equipo de la `LAN` los recoja.
  - [ ] Programar un trabajo nocturno que guarde 7 diarios, 4 semanales y 3 mensuales: `Datacenter → Backup → Add`
  - [ ] Probar la restauración de una instancia
- [ ] Respaldar la configuración del host en [el-respiro](../el-respiro/)
  - Los trabajos de Proxmox solo cubren las instancias. Programar una copia de `/etc`, que incluye `/etc/pve`, por el mismo camino.
- [ ] Subir el Wi-Fi a WPA3
- [ ] Buscar una actualización del BIOS que corrija el reloj `tsc`
  - El kernel lo marca como inestable y usa `hpet`, que es más lento.
- [ ] Endurecer el firewall
  - La red `VPS` debe quedar aislada, porque hospeda servidores públicos.
  - [salon-corona](../salon-corona/) no deja pasar `VPS` hacia `LAN`, `IOT`, `MEDIA` ni `SBC`, y tiene pendiente limitar su salida a internet. Lo que no pasa por el router se filtra aquí: el tráfico de `VPS` hacia los demás equipos de la `DMZ`, que sale directo por `nic1`, y hacia el propio `la-faena`, con su SSH y su interfaz web.
- [ ] Endurecer los permisos de `/etc/network/interfaces`
- [ ] Instalar el servidor Matrix de la *hipermegaRHED*

## Bitácora

### 2026-12-25 Mantenimiento, accesos y actualización a 9.3

Se agregó `/etc/ssh/sshd_config.d/10-homelab.conf` para que SSH solo acepte llave pública.

Se creó una cuenta propia con el rol `Administrator` para la interfaz web:

```bash
pveum user add <usuario>@pve
pveum acl modify / --users <usuario>@pve --roles Administrator
pveum passwd <usuario>@pve
```

Se desactivaron los depósitos enterprise de Proxmox VE y Ceph y se agregaron los gratuitos en `/etc/apt/sources.list.d/proxmox.sources`.

Se actualizó a Proxmox VE 9.3.1 con el kernel 7.0.14 y se reinició sin problemas.

Se apagó el ahorro de energía del Wi-Fi con una línea en el bloque de `nic1` de `/etc/network/interfaces`:

```text
    post-up /usr/sbin/iw dev nic1 set power_save off
```

El ping promedio desde [la-esperanza](../la-esperanza/) bajó de 54 a 1.1 ms.

### 2026-10-04 Instalación de la-faena

Segundo hipervisor Proxmox VE, este en la `DMZ` y conectado solo por Wi-Fi. Una interfaz Wi-Fi en modo cliente no puede ser puerto de un bridge, así que el `vmbr0` del instalador no sirve: el equipo sale por la tarjeta Wi-Fi con IP fija `192.168.2.3` y las instancias viven en una red interna ruteada, `192.168.7.0/24`, con direcciones fijas. Falta la ruta hacia esa red, así que por ahora las instancias no tienen salida.

#### Red temporal por Ethernet

Tras instalar Proxmox VE se comentó el bloque de `vmbr0` en `/etc/network/interfaces` y se agregó el puerto Ethernet por DHCP, solo para tener internet durante la configuración:

```text
auto nic0
iface nic0 inet dhcp
```

```bash
ifreload -a
```

#### Wi-Fi

Con internet se instalaron las herramientas de Wi-Fi y se comprobó que la tarjeta ve la red:

```bash
apt install wpasupplicant iw
iw dev wlp1s0 scan
```

La tarjeta seguía llamándose `wlp1s0` porque `/usr/local/lib/systemd/network/50-pmx-nic1.link`, el archivo con el que Proxmox fija los nombres de las interfaces, la busca como `Type=ether`. Se cambió a `Type=wlan` y tras un `reboot` quedó como `nic1`. Ya con ese nombre se configuró en `/etc/network/interfaces` con IP fija y las credenciales de la red.

#### Red interna de las instancias

`vmbr0` se volvió a declarar, ahora sin puertos físicos y como gateway de `192.168.7.0/24`, y se activó el reenvío de paquetes, que se aplica en el siguiente arranque:

```bash
echo "net.ipv4.ip_forward=1" > /etc/sysctl.d/10-forward.conf
```

#### Resultado

`/etc/network/interfaces` quedó así, con el Ethernet sin dirección y su bloque DHCP comentado por si hace falta de rescate:

```text
auto lo
iface lo inet loopback

#auto nic0
#iface nic0 inet dhcp
iface nic0 inet manual

auto nic1
iface nic1 inet static
    address 192.168.2.3/24
    gateway 192.168.2.1
    wpa-ssid <SSID>
    wpa-psk <clave>

auto vmbr0
iface vmbr0 inet static
    address 192.168.7.1/24
    bridge-ports none
    bridge-stp off
    bridge-fd 0

source /etc/network/interfaces.d/*
```

La prueba final fue reiniciar sin el cable Ethernet: el equipo subió solo por Wi-Fi y todo funcionó.
