# bombay

- Propósito: Servidor público
- Hipervisor: [la-faena](../../hosts/la-faena/)
- Tipo: VM
- Recursos:
  - 2 núcleos
  - 2 GB RAM
  - 40 GB en `/`
- OS: [Debian](https://www.debian.org) 13 (trixie)
- Redes:
  - `VPS` 192.168.7.2

## Servicios

Nada por ahora.

## Referencias

- [Debian Cloud Images](https://cloud.debian.org/images/cloud/): imágenes oficiales de Debian para máquinas virtuales.
- [Cloud-Init Support](https://pve.proxmox.com/wiki/Cloud-Init_Support): cómo Proxmox le pasa la red, el usuario y la llave a la imagen.
- [PrivateByte Gateway](https://privatebyte.com/gateway): IP pública fija por un túnel de WireGuard.

## Archivos de configuración y scripts

- `/etc/ssh/sshd_config.d/10-homelab.conf`: SSH solo con llave pública y sin login de `root`.
- `/etc/systemd/resolved.conf.d/no-llmnr.conf`: desactiva LLMNR en systemd-resolved.
- `/etc/pve/qemu-server/102.conf` en [la-faena](../../hosts/la-faena/): recursos, disco, red, DNS y usuario de la máquina virtual.

## Mantenimiento

- [ ] Tareas comunes de Linux: [MAINTENANCE.md](../../MAINTENANCE.md#linux)
  - No aplican la revisión de `/etc/hosts`, que escribe cloud-init, ni la verificación del DNS local, porque usa DNS públicos.

## Pendientes

- [ ] Agregar un firewall propio, antes de publicarla en internet
  - Lo que entre por el túnel va cifrado, así que no lo filtran [salon-corona](../../hosts/salon-corona/) ni [la-faena](../../hosts/la-faena/).
  - Por el túnel solo deben entrar `80` y `443`, y SSH solo desde la `LAN` y la tailnet.
- [ ] Instalar el sitio personal, `rabade.xyz`, en NGINX
- [ ] Publicarla en internet con el gateway de PrivateByte, por WireGuard
  - Al cancelar el servicio se pierde la IP, y cambiar de ubicación también la cambia.
  - Con la IP lista, apuntar ahí el registro `A` de `rabade.xyz` y sacar su certificado con certbot.
- [ ] Hacer en `rabade.mx` un mirror de `rabade.net`
- [ ] Instalar Wiki.js para la wiki de Meshtitlan
  - Va en Docker con PostgreSQL, y NGINX queda enfrente.
- [ ] Respaldar la wiki
  - Con un `pg_dump` programado, además del respaldo de las instancias que [la-faena](../../hosts/la-faena/) tiene pendiente.

## Bitácora

### 2026-12-29 Instalación de bombay

Primera instancia de [la-faena](../../hosts/la-faena/), una máquina virtual para un servidor público, como [balalaika](../balalaika/). Se creó con la imagen oficial de Debian 13 para la nube, en su variante `genericcloud`, con un kernel solo para máquinas virtuales, y el ID `102`. La imagen ya viene instalada y toma de Proxmox la IP, el DNS, el usuario y su llave pública por cloud-init:

```bash
cd /var/lib/vz/import
B=https://cloud.debian.org/images/cloud/trixie/latest
F=debian-13-genericcloud-amd64.qcow2
wget $B/$F
wget -qO- $B/SHA512SUMS | grep " $F$" | sha512sum -c

grep manuel@homelab /root/.ssh/authorized_keys > /root/manuel.pub
qm create 102 --name bombay --ostype l26 --machine q35 \
  --cpu host --cores 2 --memory 2048 --balloon 0 \
  --scsihw virtio-scsi-single --net0 virtio,bridge=vmbr0 \
  --serial0 socket --agent enabled=1 --onboot 1
qm set 102 --scsi0 local-lvm:0,import-from=local:import/$F,discard=on,ssd=1,iothread=1
qm disk resize 102 scsi0 40G
qm set 102 --scsi1 local-lvm:cloudinit --boot order=scsi0 \
  --ciuser manuel --sshkeys /root/manuel.pub \
  --ipconfig0 ip=192.168.7.2/24,gw=192.168.7.1 \
  --nameserver "1.1.1.1 8.8.8.8"
rm /root/manuel.pub
qm start 102
```

Dentro de la máquina virtual se instaló el agente de QEMU, se puso la zona horaria y se apagó LLMNR:

```bash
sudo apt install -y qemu-guest-agent
sudo timedatectl set-timezone America/Mexico_City
sudo mkdir -p /etc/systemd/resolved.conf.d
printf '[Resolve]\nLLMNR=no\n' | sudo tee /etc/systemd/resolved.conf.d/no-llmnr.conf
sudo systemctl restart systemd-resolved
```

Se agregó `/etc/ssh/sshd_config.d/10-homelab.conf` para que SSH solo acepte llave pública y nunca `root`.

Se pusieron los dotfiles de `manuel` y de `root`, con Emacs y el locale `es_MX.UTF-8`, que usa su `.bashrc`:

```bash
sudo apt install -y git emacs-nox
sudo sed -i 's/^# *es_MX.UTF-8 UTF-8/es_MX.UTF-8 UTF-8/' /etc/locale.gen && sudo locale-gen
R=https://github.com/manuel-rabade/dotfiles.git
S="cd ~ && git init -q -b master && git remote add origin $R && git fetch -q origin && git checkout -f -B master --track origin/master"
bash -c "$S"
sudo -H bash -c "$S"
```

Emacs instaló como recomendados `exim4` y `mailutils`, un servidor de correo que aquí no hace falta, y se quitaron:

```bash
sudo apt purge exim4-base exim4-config exim4-daemon-light mailutils mailutils-common
sudo apt autoremove --purge
```

Desde `bombay` se comprobó el firewall de [la-faena](../../hosts/la-faena/README.md#2026-12-28-firewall-del-hipervisor-y-de-vps): sale a internet, pero no alcanza las redes privadas ni el puerto 25, y al hipervisor solo le puede hacer ping. Al reiniciar volvió con su red y sus servicios bien.
