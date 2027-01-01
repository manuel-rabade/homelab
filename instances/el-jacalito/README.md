# el-jacalito

- Propósito: Servidor Matrix
- Hipervisor: [la-faena](../../hosts/la-faena/)
- Tipo: VM
- Recursos:
  - 2 núcleos
  - 4 GB RAM
  - 40 GB en `/`
- OS: [Debian](https://www.debian.org) 13 (trixie)
- Redes:
  - `VPS` 192.168.7.3

## Servicios

Nada por ahora.

## Referencias

- [Debian Cloud Images](https://cloud.debian.org/images/cloud/): imágenes oficiales de Debian para máquinas virtuales.
- [Cloud-Init Support](https://pve.proxmox.com/wiki/Cloud-Init_Support): cómo Proxmox le pasa la red, el usuario y la llave a la imagen.

## Archivos de configuración y scripts

- `/etc/ssh/sshd_config.d/10-homelab.conf`: SSH solo con llave pública y sin login de `root`.
- `/etc/systemd/resolved.conf.d/no-llmnr.conf`: desactiva LLMNR en systemd-resolved.
- [nftables.conf](nftables.conf): firewall, que en la instancia vive en `/etc/nftables.conf`.
  - Solo la `LAN` y `VPN`, la tailnet del homelab, pueden conectarse a todos sus puertos. Las demás redes, la *hipermegaRHED* incluida, solo pueden hacerle ping.
- `/etc/pve/qemu-server/103.conf` en [la-faena](../../hosts/la-faena/): recursos, disco, red, DNS y usuario de la máquina virtual.

## Mantenimiento

- [ ] Tareas comunes de Linux: [MAINTENANCE.md](../../MAINTENANCE.md#linux)
  - No aplican la revisión de `/etc/hosts`, que escribe cloud-init, ni la verificación del DNS local, porque usa DNS públicos.
- [ ] Verificar que el firewall esté cargado: `nft list ruleset`
  - Debe aparecer la tabla `inet filter`, con `policy drop` en `input`.

## Pendientes

- [ ] Conectarla a la *hipermegaRHED*
  - De esa red solo deben entrar `80`, `443` y ping.
- [ ] Conseguir la salida a internet por una máquina de la *hipermegaRHED* con IP pública
  - Debe reenviar `80` y `443`, este último sin descifrar, para que el certificado quede en `el-jacalito`.
  - También hacen falta los registros DNS del dominio que se use.
- [ ] Instalar Synapse, el servidor Matrix de la *hipermegaRHED*
  - Antes hay que definir el dominio de los usuarios, porque no se puede cambiar después sin empezar de cero.
  - Los puertos que publica Docker se saltan el firewall, así que deben publicarse solo en `127.0.0.1`.
- [ ] Respaldar el servidor Matrix antes de invitar usuarios
  - Debe incluir la base de datos, los archivos subidos y las llaves, además del respaldo de las instancias que [la-faena](../../hosts/la-faena/) tiene pendiente.

## Bitácora

### 2026-12-31 Instalación de el-jacalito

Segunda instancia de [la-faena](../../hosts/la-faena/), una máquina virtual para el servidor Matrix de la *hipermegaRHED*. Se creó y se configuró con los mismos comandos que [bombay](../bombay/README.md#2026-12-29-instalación-de-bombay), dotfiles incluidos, pero con el ID `103`, la IP `192.168.7.3` y 4 GB de RAM.

Emacs se instaló sin sus paquetes recomendados, para que no trajera el servidor de correo que en [bombay](../bombay/) hubo que quitar:

```bash
sudo apt install -y --no-install-recommends emacs-nox
```

Se agregó [nftables.conf](nftables.conf) con una reversión automática a los 5 minutos, que se canceló al comprobar que una conexión SSH nueva entraba:

```bash
sudo systemd-run --on-active=5min --unit=fw-rollback nft destroy table inet filter
sudo nft -f /etc/nftables.conf
sudo systemctl stop fw-rollback.timer
sudo systemctl enable nftables
```

Desde `el-jacalito` se comprobó que sale a internet, pero no alcanza a [salon-corona](../../hosts/salon-corona/), a [bombay](../bombay/), la interfaz web de [la-faena](../../hosts/la-faena/) ni el puerto 25. Al reiniciar volvió con su red, SSH y el firewall bien.
