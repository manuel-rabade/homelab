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
  - `WAN` 144.225.93.230
  - `VPS` 192.168.7.2

## Servicios

- Hospeda sitios web.
  - Sitio personal: [rabade.xyz](https://rabade.xyz)
  - Mirror pendiente de la página personal: [rabade.mx](https://rabade.mx)
  - Meshtitlan: [meshtitlan.net](https://meshtitlan.net)
    - Con [meshtitlan.com](https://meshtitlan.com) y [meshtitlan.org](https://meshtitlan.org) redirigidos a él
- Recibe conexiones de internet en una IP pública fija por el gateway de PrivateByte.
  - Por el túnel solo sale lo que usa la IP pública. Lo demás, como las actualizaciones, sale por la conexión del homelab.
  - El tráfico del túnel va cifrado, así que no lo filtran [salon-corona](../../hosts/salon-corona/) ni [la-faena](../../hosts/la-faena/), solo el firewall de `bombay`.

## Referencias

- [Debian Cloud Images](https://cloud.debian.org/images/cloud/): imágenes oficiales de Debian para máquinas virtuales.
- [Cloud-Init Support](https://pve.proxmox.com/wiki/Cloud-Init_Support): cómo Proxmox le pasa la red, el usuario y la llave a la imagen.
- [PrivateByte Gateway](https://privatebyte.com/gateway): IP pública fija por un túnel de WireGuard.

## Archivos de configuración y scripts

- `/etc/ssh/sshd_config.d/10-homelab.conf`: SSH solo con llave pública y sin login de `root`.
- `/etc/systemd/resolved.conf.d/no-llmnr.conf`: desactiva LLMNR en systemd-resolved.
- [nftables.conf](nftables.conf): firewall, que en la instancia vive en `/etc/nftables.conf`.
  - Del túnel solo entran `80`, `443` y ping, y de la `LAN`, con la tailnet incluida, entra todo.
- [wg0.conf](wg0.conf): túnel de WireGuard a PrivateByte, que en la instancia vive en `/etc/wireguard/wg0.conf`.
- `/etc/wireguard/privatebyte.key`: llave privada del túnel.
- [nginx/sites-available/](nginx/sites-available/): un archivo por sitio, que en la instancia vive en `/etc/nginx/sites-available/` y se habilita con un enlace en `/etc/nginx/sites-enabled/`.
  - [xyz](nginx/sites-available/xyz): `rabade.xyz`, servido desde `~/xyz`, con un `phpinfo.php` de diagnóstico.
  - [homepage](nginx/sites-available/homepage): `rabade.mx`, servido desde `~/www/homepage`.
  - [meshtitlan](nginx/sites-available/meshtitlan): los tres dominios de Meshtitlan, servidos desde `~/www/meshtitlan`.
  - [reject](nginx/sites-available/reject): rechaza las visitas por IP o con un nombre desconocido.
- [nginx/snippets/https-redirect.conf](nginx/snippets/https-redirect.conf): atiende en el puerto `80` la validación de certbot, en `/var/www/html`, y manda lo demás a HTTPS. En la instancia vive en `/etc/nginx/snippets/`.
- `/etc/nginx/htpasswd`: usuario y contraseña de `phpinfo.php`.
- `/etc/php/8.4/fpm/pool.d/www.conf`: PHP-FPM, que escucha solo en `127.0.0.1:9000`.
- `/etc/letsencrypt/`: certificados de certbot, uno por dominio. `cli.ini` recarga NGINX al renovarlos.
- `/etc/pve/qemu-server/102.conf` en [la-faena](../../hosts/la-faena/): recursos, disco, red, DNS y usuario de la máquina virtual.

## Mantenimiento

- [ ] Tareas comunes de Linux: [MAINTENANCE.md](../../MAINTENANCE.md#linux)
  - No aplican la revisión de `/etc/hosts`, que escribe cloud-init, ni la verificación del DNS local, porque usa DNS públicos.
- [ ] Verificar que el firewall esté cargado: `nft list ruleset`
  - Debe aparecer la tabla `inet filter`, con `policy drop` en `input`.
- [ ] Verificar el túnel: `wg show`
  - `latest handshake` debe ser de hace menos de tres minutos.
- [ ] Verificar la salida con la IP pública: `curl --interface 144.225.93.230 https://1.1.1.1/cdn-cgi/trace`
  - La línea `ip=` debe mostrar `144.225.93.230`.
- [ ] Verificar estado de NGINX: `systemctl status nginx`
- [ ] Verificar estado de PHP-FPM: `systemctl status php8.4-fpm`
- [ ] Verificar que los sitios web respondan: `curl -sI https://<sitio>`
  - `rabade.xyz`, `rabade.mx` y `meshtitlan.net` deben responder `200`.
  - `meshtitlan.com` y `meshtitlan.org` deben responder `302` hacia `meshtitlan.net`.
- [ ] Revisar la vigencia de los certificados SSL: `certbot certificates`
- [ ] Probar la renovación de los certificados: `certbot renew --dry-run`

## Pendientes

- [ ] Hacer en `rabade.mx` un mirror de `rabade.net`
- [ ] Instalar Wiki.js para la wiki de Meshtitlan
  - [ ] Respaldar la wiki
    - Con un `pg_dump` programado, además del respaldo de las instancias que [la-faena](../../hosts/la-faena/) tiene pendiente.

## Bitácora

### 2026-12-30 Túnel de PrivateByte, firewall y sitios web

#### Firewall y túnel de PrivateByte

PrivateByte entrega todos los puertos de entrada, así que primero se agregó el firewall de [nftables.conf](nftables.conf) y se generaron las llaves del túnel. En el panel de PrivateByte se registró la pública:

```bash
sudo apt install -y nftables wireguard-tools
sudo systemctl enable nftables
sudo systemctl restart nftables
sudo sh -c 'umask 077; wg genkey > /etc/wireguard/privatebyte.key'
sudo sh -c 'wg pubkey < /etc/wireguard/privatebyte.key'
```

La configuración de ejemplo de PrivateByte manda todo el tráfico por el túnel, incluidas las respuestas a la `LAN`, lo que habría cortado SSH. En [wg0.conf](wg0.conf) la ruta va en una tabla aparte, que solo usa lo que sale con la IP pública:

```bash
sudo systemctl enable --now wg-quick@wg0
```

Desde [balalaika](../balalaika/) se comprobó que la IP pública responde ping, que `80` y `443` pasan el firewall y que SSH está bloqueado. Al reiniciar, el firewall y el túnel volvieron solos.

#### Sitios web

Se instalaron NGINX, PHP-FPM y certbot para servir `rabade.xyz`, `rabade.mx` y los tres dominios de Meshtitlan, con una configuración parecida a la de [balalaika](../balalaika/). PHP-FPM se cambió a `127.0.0.1:9000`, y el home a `711` para que NGINX pueda llegar a las carpetas:

```bash
sudo apt install -y nginx certbot php-fpm
sudo sed -i -E 's/^listen = .*/listen = 127.0.0.1:9000/' /etc/php/8.4/fpm/pool.d/www.conf
sudo systemctl restart php8.4-fpm
mkdir -p ~/xyz ~/www/homepage ~/www/meshtitlan
chmod 711 ~
```

A `~/xyz` se copiaron `index.html` y `phpinfo.php` de `~/dev` en [balalaika](../balalaika/), y las otras dos carpetas tienen un `index.html` provisional con el nombre del dominio.

Los certificados se sacaron con el sitio de fábrica de NGINX todavía activo, uno por dominio para que la falla de uno no detenga a los demás:

```bash
echo 'deploy-hook = systemctl reload nginx' | sudo tee -a /etc/letsencrypt/cli.ini
for d in rabade.xyz rabade.mx meshtitlan.net meshtitlan.com meshtitlan.org; do
  sudo certbot certonly --non-interactive --agree-tos --register-unsafely-without-email \
    --webroot -w /var/www/html -d "$d"
done
```

Después se habilitaron los sitios de [nginx/sites-available/](nginx/sites-available/) y se quitó el de fábrica. `meshtitlan.com` y `meshtitlan.org` redirigen con `302` y no con `301`, que los navegadores guardan, porque el dominio principal puede cambiar:

```bash
cd /etc/nginx/sites-enabled
for s in reject xyz homepage meshtitlan; do sudo ln -s ../sites-available/$s $s; done
sudo rm default
sudo nginx -t && sudo systemctl reload nginx
```

La contraseña de `phpinfo.php` se creó con `openssl`:

```bash
h=$(openssl passwd -6)
sudo install -m 640 -g www-data /dev/null /etc/nginx/htpasswd
echo "<usuario>:$h" | sudo tee /etc/nginx/htpasswd >/dev/null
```

Desde [balalaika](../balalaika/) se comprobaron los cinco dominios, las redirecciones y el rechazo de las visitas por IP. El ensayo de renovación pasó con los cinco certificados.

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
