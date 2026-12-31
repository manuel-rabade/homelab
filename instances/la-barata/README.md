# la-barata

- Propósito: Aplicaciones de IA
- Hipervisor: [covadonga](../../hosts/covadonga/)
- Tipo: LXC
- Recursos:
  - 4 núcleos
  - 8 GB RAM
  - 40 GB en `/` (sistema, imágenes de Docker y datos)
- OS: [Ubuntu](https://ubuntu.com) 26.04 LTS
- Redes:
  - `VMS` 192.168.5.3

## Servicios

- [Open WebUI](https://openwebui.com) en Docker, en `https://la-barata`: chat con los modelos de Ollama que corren en [el-regio](../el-regio/).
  - Pide cuenta, y el registro de cuentas nuevas está cerrado.
- [Caddy](https://caddyserver.com) en Docker: proxy de Open WebUI por HTTPS, con un certificado autofirmado. El puerto `80` solo redirige al `443`.

## Referencias

- [Open WebUI](https://docs.openwebui.com): documentación oficial.
- [Caddy](https://caddyserver.com/docs/): documentación oficial.

## Archivos de configuración y scripts

- [compose.yaml](compose.yaml): levanta Open WebUI y Caddy con versiones fijas. En el contenedor vive en `/opt/open-webui/compose.yaml`.
- [Caddyfile](Caddyfile): nombres, certificado y destino del proxy. En el contenedor vive en `/opt/open-webui/Caddyfile`.
- `/opt/open-webui/tls/`: certificado autofirmado (`la-barata.crt`) y su llave (`la-barata.key`).
- `/srv/open-webui`: datos de Open WebUI, con las cuentas, las conversaciones, los documentos y la clave que firma las sesiones.
- `/etc/pve/lxc/103.conf` en [covadonga](../../hosts/covadonga/): recursos, red y disco del contenedor.

## Mantenimiento

- [ ] Tareas comunes de LXC: [MAINTENANCE.md](../../MAINTENANCE.md#lxc)
- [ ] Revisar las versiones de Open WebUI y Caddy: `grep image: /opt/open-webui/compose.yaml`
  - Compararlas con las últimas de [Open WebUI releases](https://github.com/open-webui/open-webui/releases) y [Caddy releases](https://github.com/caddyserver/caddy/releases); si hay una nueva, seguir los pasos de [MAINTENANCE.md](../../MAINTENANCE.md#versiones-nuevas).
  - [ ] Actualizar Open WebUI y Caddy: `docker compose -f /opt/open-webui/compose.yaml pull && docker compose -f /opt/open-webui/compose.yaml up -d`
    - Antes, cambiar las versiones en [compose.yaml](compose.yaml) y copiarlo a `/opt/open-webui/`.
- [ ] Verificar que los contenedores estén arriba: `docker ps`
  - `open-webui` debe decir `healthy`.
- [ ] Verificar que conteste un modelo en `https://la-barata`
- [ ] Revisar la vigencia del certificado: `openssl x509 -in /opt/open-webui/tls/la-barata.crt -noout -enddate`
  - No se renueva solo. Si le quedan menos de 90 días, repetir el comando de `openssl` de la [Bitácora del 2026-12-27](#2026-12-27-instalación-de-la-barata) y reiniciar Caddy con `docker restart caddy`.
- [ ] Borrar las imágenes viejas de Docker: `docker image prune -a`
  - Cada versión de Open WebUI ocupa unos 6 GB.

## Pendientes

- [ ] Evaluar si conviene apagar las herramientas integradas de Open WebUI
  - Con ellas activas, una pregunta llegó a los modelos con 7,000 a 9,400 tokens de entrada, que tardaron de 15 a 33 segundos en leer. Falta medir cuánto baja sin ellas.
- [ ] Agregar SearXNG para que Open WebUI busque en la web
- [ ] Agregar Kiwix
  - Sus archivos pesan mucho y se pueden volver a descargar, así que van en un disco aparte, sin respaldo.
- [ ] Evaluar LiteLLM

## Bitácora

### 2026-12-27 Instalación de la-barata

Segunda instancia de [covadonga](../../hosts/covadonga/), un contenedor LXC sin privilegios y sin GPU para las aplicaciones de IA. Se creó con la misma plantilla que [el-regio](../el-regio/) y el ID `103`, con un solo disco porque todo lo que guarda se debe respaldar:

```bash
pct create 103 local:vztmpl/ubuntu-26.04-standard_26.04-1_amd64.tar.zst \
  --hostname la-barata \
  --unprivileged 1 --features nesting=1,keyctl=1 \
  --cores 4 --memory 8192 \
  --rootfs local-lvm:40 \
  --net0 name=eth0,bridge=vmbr0,ip=192.168.5.3/24,gw=192.168.5.1 \
  --ssh-public-keys /root/.ssh/authorized_keys \
  --timezone host \
  --onboot 1
pct start 103
```

Dentro del contenedor se actualizó el sistema, se generaron los locales y se instaló Docker, como en [el-regio](../el-regio/README.md#2026-12-27-instalación-de-el-regio), más `curl`. Al terminar se reinició con `pct reboot 103`.

Se levantó Open WebUI 0.14.3 con [compose.yaml](compose.yaml), conectado a Ollama por la IP de [el-regio](../el-regio/):

```bash
docker compose -f /opt/open-webui/compose.yaml up -d
```

La primera cuenta quedó como administradora y con ella se cerró el registro.

Se les preguntó a los dos modelos `cual es el significado de la vida?`, y los tiempos incluyen cargarlos en la GPU:

- `gpt-oss:20b` tardó 1 min 4 s y escribió a 18.8 tokens por segundo.
- `qwen3:8b` tardó 1 min 33 s y escribió a 12.2 tokens por segundo.

Se configuró Caddy 2.11.9 enfrente de Open WebUI, que dejó de publicar su puerto, con un certificado autofirmado que vence el 2029-04-01:

```bash
mkdir -p /opt/open-webui/tls
openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:prime256v1 -nodes \
  -days 825 -subj "/CN=la-barata.homelab" \
  -addext "subjectAltName=DNS:la-barata.homelab,DNS:la-barata" \
  -keyout /opt/open-webui/tls/la-barata.key -out /opt/open-webui/tls/la-barata.crt
chmod 600 /opt/open-webui/tls/la-barata.key
docker compose -f /opt/open-webui/compose.yaml up -d
```

Al final se tomó un snapshot en [covadonga](../../hosts/covadonga/):

```bash
pct snapshot 103 open-webui-base --description "Open WebUI 0.14.3 behind Caddy 2.11.9 with HTTPS"
```
