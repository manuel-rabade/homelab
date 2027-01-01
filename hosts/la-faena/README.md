# la-faena

- Propósito: Hipervisor DMZ
- Hardware: [KAMRUI E3B](https://store.kamrui.com/products/e3b-mini-pc)
  - AMD Ryzen 7 7730U (Zen 3 8C/16T, hasta 4.5 GHz)
  - AMD Radeon Graphics (Vega, 8 CU)
  - 16 GB LPDDR4X RAM
  - 512 GB SSD SATA M.2 Superheer
  - Ethernet 1G
  - Wi-Fi 802.11ax
- OS: [Proxmox VE](https://www.proxmox.com/en/products/proxmox-virtual-environment/overview) 9.3 (trixie)
- Redes:
  - `DMZ` 192.168.2.3
  - `VPS` 192.168.7.1

## Servicios

- Hipervisor para contenedores LXC y máquinas virtuales en la `DMZ`, conectado por Wi-Fi.
  - [bombay](../../instances/bombay/): máquina virtual para el servidor público del homelab.
  - [el-jacalito](../../instances/el-jacalito/): máquina virtual para el servidor Matrix de la *hipermegaRHED*.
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
- [nftables.conf](nftables.conf): firewall del hipervisor y de `VPS`. En el hipervisor vive en `/etc/nftables.conf`.
  - Al hipervisor entra completa la `LAN`, y las demás redes solo pueden hacerle ping.
  - Las instancias solo salen a internet, sin los puertos de correo ni de acceso remoto, y están aisladas entre sí.

## Mantenimiento

- [ ] Revisar salud del SSD SATA: `smartctl -a /dev/sda`
  - `SMART overall-health self-assessment test result` debe ser `PASSED`.
  - Por `RAW_VALUE`, deben estar en `0`:
    - `Reallocated_Sector_Ct`
    - `Current_Pending_Sector`
    - `Offline_Uncorrectable`
    - `UDMA_CRC_Error_Count`
- [ ] Tareas comunes de Proxmox: [MAINTENANCE.md](../../MAINTENANCE.md#proxmox)
- [ ] Verificar que el firewall esté cargado: `nft list ruleset`
  - Deben aparecer las tablas `inet vps` y `bridge vps`, con `policy drop` en `input` y `forward` de la primera.
  - Los contadores muestran el tráfico bloqueado. Si alguno crece mucho, investigar qué instancia lo genera.

## Pendientes

- [ ] Configurar los avisos por correo: `Datacenter → Notifications`
  - Hoy no llegan: Proxmox los manda directo por el puerto 25, que no tiene salida, y se quedan en la cola de `mailq`. Usar un servidor SMTP autenticado, que necesita una excepción en el firewall de [salon-corona](../salon-corona/), o Gotify.
- [ ] Respaldar las instancias en [el-respiro](../el-respiro/)
  - Hoy el único destino es `local`, en el mismo SSD, así que no protege si falla el disco.
  - [ ] Definir cómo llegan los respaldos a la `LAN`
    - [salon-corona](../salon-corona/) no deja pasar de la `DMZ` a la `LAN`, así que no alcanza el NFS de [el-respiro](../el-respiro/). La alternativa a abrir ese paso es que un equipo de la `LAN` los recoja.
  - [ ] Programar un trabajo nocturno que guarde 7 diarios, 4 semanales y 3 mensuales: `Datacenter → Backup → Add`
  - [ ] Probar la restauración de una instancia
- [ ] Respaldar la configuración del hipervisor en [el-respiro](../el-respiro/)
  - Los trabajos de Proxmox solo cubren las instancias. Programar una copia de `/etc`, que incluye `/etc/pve`, por el mismo camino.
- [ ] Subir el Wi-Fi a WPA3
- [ ] Buscar una actualización del BIOS que corrija el reloj `tsc`
  - El kernel lo marca como inestable y usa `hpet`, que es más lento.
- [ ] Endurecer los permisos de `/etc/network/interfaces`
  - Con `600`, la interfaz web no puede leer las redes, porque corre como `www-data`.

## Bitácora

### 2026-12-29 Ajustes al firewall

- La `LAN` y la tailnet ahora entran completas al hipervisor, no solo a SSH y a la interfaz web, igual que en [savoy](../savoy/).
- Las instancias de `VPS` ya no salen a internet por los puertos de correo ni de acceso remoto, los mismos que bloquea [salon-corona](../salon-corona/README.md#2026-12-29-firewall-de-salida-y-nombres-en-el-dns). Se probó desde [bombay](../../instances/bombay/) con SSH y correo.
- Los cambios de [nftables.conf](nftables.conf) se cargaron con `systemctl reload nftables`.

### 2026-12-28 Firewall del hipervisor y de VPS

- Se agregó [nftables.conf](nftables.conf) para proteger al hipervisor y aislar `VPS`. SSH y la interfaz web solo aceptan a la `LAN` y a la tailnet, que llega por [la-esperanza](../la-esperanza/) con su IP. Las instancias salen a internet, menos por el puerto 25, y no alcanzan las redes privadas ni a las demás instancias. Al hipervisor solo le pueden hacer ping. Como no llegan al DNS del router, deben usar uno público.
- Las reglas se aplicaron con una reversión automática a los 5 minutos, porque el Wi-Fi es el único acceso al equipo, y se canceló al comprobar que SSH y la interfaz web respondían:
  ```bash
  systemd-run --on-active=5min --unit=fw-rollback systemctl disable --now nftables
  systemctl enable --now nftables
  systemctl stop fw-rollback.timer
  ```

### 2026-12-25 Mantenimiento, accesos y actualización a 9.3

- Se agregó `/etc/ssh/sshd_config.d/10-homelab.conf` para que SSH solo acepte llave pública.
- Se creó una cuenta propia con el rol `Administrator` para la interfaz web:
  ```bash
  pveum user add <usuario>@pve
  pveum acl modify / --users <usuario>@pve --roles Administrator
  pveum passwd <usuario>@pve
  ```
- Se desactivaron los depósitos enterprise de Proxmox VE y Ceph y se agregaron los gratuitos en `/etc/apt/sources.list.d/proxmox.sources`.
- Se actualizó a Proxmox VE 9.3.1 con el kernel 7.0.14 y se reinició sin problemas.
- Se apagó el ahorro de energía del Wi-Fi con una línea en el bloque de `nic1` de `/etc/network/interfaces`:
  ```text
      post-up /usr/sbin/iw dev nic1 set power_save off
  ```
  El ping promedio desde [la-esperanza](../la-esperanza/) bajó de 54 a 1.1 ms.

### 2026-10-04 Instalación de la-faena

Segundo hipervisor Proxmox VE, este en la `DMZ` y conectado solo por Wi-Fi. Una interfaz Wi-Fi en modo cliente no puede ser puerto de un bridge, así que el `vmbr0` del instalador no sirve: el equipo sale por la tarjeta Wi-Fi con IP fija `192.168.2.3` y las instancias viven en una red interna ruteada, `192.168.7.0/24`, con direcciones fijas. Falta la ruta hacia esa red, así que por ahora las instancias no tienen salida.

Durante la configuración el equipo tuvo internet por el puerto Ethernet con DHCP: se comentó el bloque de `vmbr0` en `/etc/network/interfaces`, se agregó `iface nic0 inet dhcp` y se aplicó con `ifreload -a`. Así se instalaron las herramientas de Wi-Fi con `apt install wpasupplicant iw`, y `iw dev wlp1s0 scan` comprobó que la tarjeta veía la red. La tarjeta Wi-Fi seguía llamándose `wlp1s0` porque `/usr/local/lib/systemd/network/50-pmx-nic1.link`, el archivo con el que Proxmox fija los nombres de las interfaces, la busca como `Type=ether`; se cambió a `Type=wlan` y tras un `reboot` quedó como `nic1`.

`vmbr0` se volvió a declarar sin puertos físicos, como gateway de `192.168.7.0/24`, y se activó el reenvío de paquetes:

```bash
echo "net.ipv4.ip_forward=1" > /etc/sysctl.d/10-forward.conf
```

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
