# covadonga

- Propósito: Hipervisor LAN
- Hardware: [Minisforum UM890 Pro](https://www.minisforum.com/products/minisforum-um890-pro)
  - AMD Ryzen 9 8945HS (Zen 4 8C/16T, hasta 5.2 GHz)
  - AMD Radeon 780M (RDNA 3, 12 CU)
  - 64 GB DDR5 RAM (2 × 32 GB)
  - 1 TB SSD NVMe [Kingston NV3](https://www.kingston.com/en/ssd/nv3-nvme-pcie-ssd)
  - 2 Ethernet 2.5G
  - Wi-Fi 802.11ax
  - OCuLink PCIe 4.0 x4 disponible para eGPU
- OS: [Proxmox VE](https://www.proxmox.com/en/products/proxmox-virtual-environment/overview) 9.3 (trixie)
- Redes:
  - `LAN` 192.168.1.5
  - `VMS` 192.168.5.1
  - `VPN` tailnet

## Servicios

- Hipervisor para contenedores LXC y máquinas virtuales dentro de la `LAN`, pensado sobre todo para cargas de IA y LLMs locales.
  - [el-regio](../../instances/el-regio/): contenedor LXC para la inferencia de LLMs, con la GPU.
- Gateway de `VMS`, la red interna de las instancias.
- Nodo de Tailscale en la tailnet personal (`VPN`).
- Subnet router de la tailnet hacia `VMS` (`192.168.5.0/24`), con SNAT.
  - La política de acceso de la tailnet solo deja usar la ruta a los equipos de los usuarios (`autogroup:member`), no a los nodos con tag como [balalaika](../../instances/balalaika/).

## Referencias

- [Proxmox VE](https://pve.proxmox.com/pve-docs/): documentación oficial.

## Archivos de configuración y scripts

- `/etc/ssh/sshd_config.d/10-homelab.conf`: SSH solo con llave pública.
- `/etc/apt/sources.list.d/proxmox.sources`: depósitos gratuitos de Proxmox VE y Ceph.
- `/etc/apt/sources.list.d/pve-enterprise.sources` y `/etc/apt/sources.list.d/ceph.sources`: depósitos enterprise, desactivados con `Enabled: no`.
- `/etc/apt/sources.list.d/tailscale.list`: depósito oficial de Tailscale.
- `/etc/network/interfaces`: Ethernet `nic0` con IP fija y bridge interno `vmbr0` sin puertos físicos.
- `/etc/sysctl.d/10-forward.conf`: activa el reenvío de paquetes IPv4 entre `vmbr0`, `nic0` y la tailnet.

## Mantenimiento

- [ ] Revisar salud del SSD NVMe: `smartctl -a /dev/nvme0n1`
  - `SMART overall-health self-assessment test result` debe ser `PASSED`.
  - En `SMART/Health Information`:
    - `Critical Warning` debe ser `0x00`.
    - `Available Spare` debe estar muy por arriba de `Available Spare Threshold`.
    - `Percentage Used` debe ser bajo; cerca de `100%` el SSD llegó al final de su vida útil.
    - `Media and Data Integrity Errors` debe ser `0`.
    - `Temperature` debe estar por debajo de `Warning Comp. Temp. Threshold` (75 °C).
- [ ] Tareas comunes de Proxmox: [MAINTENANCE.md](../../MAINTENANCE.md#proxmox)
- [ ] Verificar estado de Tailscale: `tailscale status`
- [ ] Verificar la ruta anunciada: `tailscale debug prefs | grep -A2 AdvertiseRoutes`
  - Debe aparecer `192.168.5.0/24`, y `/proc/sys/net/ipv4/ip_forward` debe valer `1`.

## Pendientes

- [ ] Activar TOTP en la cuenta web: `Datacenter → Permissions → Two Factor → Add → TOTP`
- [ ] Configurar los avisos por correo: `Datacenter → Notifications`
  - Hoy no llegan: Proxmox los manda directo por el puerto 25, que no tiene salida, y se quedan en la cola de `mailq`. Usar un servidor SMTP autenticado o Gotify.
- [ ] Respaldar las instancias en [el-respiro](../el-respiro/)
  - Hoy el único destino es `local`, en el mismo NVMe, así que no protege si falla el disco.
  - [ ] Activar NFS en [el-respiro](../el-respiro/) y crear una carpeta compartida solo para esto
    - NFS da acceso por IP y no por usuario: permitir solo a `192.168.1.5`.
  - [ ] Agregarla como almacenamiento de respaldos: `Datacenter → Storage → Add → NFS`
  - [ ] Programar un trabajo nocturno que guarde 7 diarios, 4 semanales y 3 mensuales: `Datacenter → Backup → Add`
  - [ ] Dejar los modelos de los LLMs en un volumen aparte y sin respaldo
    - Pesan mucho y se pueden volver a descargar.
  - [ ] Probar la restauración de una instancia
- [ ] Respaldar la configuración del host en [el-respiro](../el-respiro/)
  - Los trabajos de Proxmox solo cubren las instancias. Programar una copia de `/etc`, que incluye `/etc/pve`.
- [ ] Crear `la-barata`, el contenedor LXC para las aplicaciones de IA
  - Empieza con Open WebUI conectado a [el-regio](../../instances/el-regio/). Después siguen SearXNG y Kiwix, y LiteLLM es opcional.
- [ ] Revisar en el BIOS si se puede bajar la VRAM de la Radeon 780M
  - Hoy aparta 2 GB de los 64, que Linux no puede usar como RAM. La GPU no depende de ellos, porque además toma hasta 30 GB de la RAM por GTT.
  - La opción suele llamarse `UMA Frame Buffer Size`. El equipo no tiene monitor, así que hay que conectarle uno para entrar al BIOS.

## Bitácora

### 2026-12-25 Mantenimiento, accesos, red interna y actualización a 9.3

- Se agregó `/etc/ssh/sshd_config.d/10-homelab.conf` para que SSH solo acepte llave pública.

- Se creó una cuenta propia con el rol `Administrator` para la interfaz web:

  ```bash
  pveum user add <usuario>@pve
  pveum acl modify / --users <usuario>@pve --roles Administrator
  pveum passwd <usuario>@pve
  ```

- Se desactivaron los depósitos enterprise de Proxmox VE y Ceph y se agregaron los gratuitos en `/etc/apt/sources.list.d/proxmox.sources`.

- Se actualizó a Proxmox VE 9.3.1 con el kernel 7.0.14 y se reinició sin problemas.

- Se movió la IP `192.168.1.5` de `vmbr0` a `nic0` y `vmbr0` quedó como bridge interno de `VMS`. `/etc/network/interfaces` quedó así:

  ```text
  auto lo
  iface lo inet loopback

  auto nic0
  iface nic0 inet static
      address 192.168.1.5/24
      gateway 192.168.1.1

  auto vmbr0
  iface vmbr0 inet static
      address 192.168.5.1/24
      bridge-ports none
      bridge-stp off
      bridge-fd 0

  iface nic1 inet manual

  iface nic2 inet manual

  source /etc/network/interfaces.d/*
  ```

- Se activó el reenvío de paquetes en `/etc/sysctl.d/10-forward.conf`:

  ```bash
  echo 'net.ipv4.ip_forward=1' > /etc/sysctl.d/10-forward.conf
  ```

- Se instaló Tailscale desde su depósito oficial y se anunció `VMS` a la tailnet personal:

  ```bash
  curl -fsSL https://pkgs.tailscale.com/stable/debian/trixie.noarmor.gpg -o /usr/share/keyrings/tailscale-archive-keyring.gpg
  curl -fsSL https://pkgs.tailscale.com/stable/debian/trixie.tailscale-keyring.list -o /etc/apt/sources.list.d/tailscale.list
  apt update && apt install tailscale
  tailscale up --advertise-routes=192.168.5.0/24 --accept-dns=false
  ```

  Con `--accept-dns=false`, Tailscale no reescribe `/etc/resolv.conf`, que los contenedores heredan por omisión. En la consola de Tailscale se aprobó la ruta y se desactivó la expiración de la llave.

### 2026-10-03 Migración a Proxmox VE

Se reemplazó Ubuntu Server por Proxmox VE 9.2 para que el equipo hospede contenedores LXC y máquinas virtuales en vez de correr todo sobre el sistema base. El disco quedó en ext4 sobre LVM con LVM-thin para las instancias, en lugar de ZFS: con un solo NVMe no hay redundancia que aprovechar y la RAM se reserva para los modelos.

### 2026-08-22 Instalación de covadonga

Nuevo mini PC dedicado a experimentar con LLMs locales. Se instaló Ubuntu Server 26.04 LTS con IP fija `192.168.1.5`.
