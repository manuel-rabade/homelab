# el-regio

- Propósito: Inferencia de LLMs
- Hipervisor: [covadonga](../../hosts/covadonga/)
- Tipo: LXC
- Recursos:
  - 8 núcleos
  - AMD Radeon 780M (compartida con el host)
  - 16 GB RAM
  - 40 GB en `/` (sistema e imágenes de Docker)
  - 200 GB en `/srv` (modelos, sin respaldo)
- OS: [Ubuntu](https://ubuntu.com) 26.04 LTS
- Redes:
  - `VMS` 192.168.5.2

## Servicios

- [Ollama](https://ollama.com) en Docker, en `http://el-regio:11434`, con la GPU por Vulkan.
  - [la-barata](../la-barata/): Open WebUI usa sus modelos para el chat.
  - No pide contraseña: lo alcanzan la `LAN` y los equipos de los usuarios de la tailnet.
  - La GPU dispone de unos 32 GB para los modelos y su contexto, entre su VRAM y la RAM de [covadonga](../../hosts/covadonga/).

## Referencias

- [Ollama](https://docs.ollama.com): documentación oficial.
- [Ollama en Docker Hub](https://hub.docker.com/r/ollama/ollama/tags): versiones de la imagen.
- [Biblioteca de Ollama](https://ollama.com/library): modelos disponibles.

## Archivos de configuración y scripts

- [compose.yaml](compose.yaml): levanta Ollama con la versión fija y acceso a la GPU. En el contenedor vive en `/opt/ollama/compose.yaml`.
- `/srv/ollama`: modelos de Ollama.
- `/etc/pve/lxc/102.conf` en [covadonga](../../hosts/covadonga/): recursos, red, discos y GPU del contenedor.

## Mantenimiento

- [ ] Revisar servicios caídos: `systemctl --failed`
- [ ] Revisar uso de disco: `df -h / /srv`
- [ ] Borrar los modelos que ya no se usen: `docker exec ollama ollama list` y `docker exec ollama ollama rm <modelo>`
- [ ] Actualizar paquetes: `apt update && apt full-upgrade && apt autoremove`
- [ ] Actualizar Ollama: `docker compose -f /opt/ollama/compose.yaml pull && docker compose -f /opt/ollama/compose.yaml up -d`
  - Antes, cambiar la versión de la imagen en [compose.yaml](compose.yaml) y copiarlo a `/opt/ollama/`.
- [ ] Verificar que Ollama detecte la GPU: `docker logs ollama 2>&1 | grep 'inference compute'`
  - Debe mostrar `library=Vulkan` y la Radeon 780M.
- [ ] Verificar que los modelos corran en la GPU: `docker exec ollama ollama ps`
  - Con un modelo cargado, `PROCESSOR` debe decir `100% GPU`.
- [ ] Borrar las imágenes viejas de Docker: `docker image prune -a`
  - Cada versión de Ollama ocupa casi 9 GB.

## Pendientes

- [ ] Agregar los embeddings a Ollama: `docker exec ollama ollama pull nomic-embed-text`
- [ ] Evaluar Lemonade, Whisper y ComfyUI
- [ ] Comparar la velocidad de Ollama con ROCm contra Vulkan
  - La 780M no está en la lista de GPU que Ollama soporta con ROCm, así que hay que forzarla.

## Bitácora

### 2026-12-27 Instalación de el-regio

Primera instancia de [covadonga](../../hosts/covadonga/), un contenedor LXC sin privilegios para correr LLMs en la GPU. Se creó con la plantilla de Ubuntu 26.04 y el ID `102`:

```bash
pveam update
pveam download local ubuntu-26.04-standard_26.04-1_amd64.tar.zst
pct create 102 local:vztmpl/ubuntu-26.04-standard_26.04-1_amd64.tar.zst \
  --hostname el-regio \
  --unprivileged 1 --features nesting=1,keyctl=1 \
  --cores 8 --memory 16384 \
  --rootfs local-lvm:40 \
  --mp0 local-lvm:200,mp=/srv,backup=0 \
  --net0 name=eth0,bridge=vmbr0,ip=192.168.5.2/24,gw=192.168.5.1 \
  --ssh-public-keys /root/.ssh/authorized_keys \
  --onboot 1
pct start 102
```

Se le dio acceso a la GPU y la zona horaria del host, y se reinició. `991` es el grupo `render` dentro del contenedor, distinto del `993` del host:

```bash
pct set 102 --dev0 /dev/dri/renderD128,gid=991
pct set 102 --timezone host
pct reboot 102
```

Ya dentro del contenedor se actualizó el sistema, se generaron los locales `en_US.UTF-8` y `es_MX.UTF-8`, y se instaló Docker desde los depósitos de Ubuntu:

```bash
apt-get update && apt-get -y full-upgrade
sed -i -E 's/^# *((en_US|es_MX)\.UTF-8 UTF-8)/\1/' /etc/locale.gen && locale-gen
apt-get install -y docker.io docker-compose-v2
```

Se levantó Ollama 0.40.26 con [compose.yaml](compose.yaml). La imagen oficial ya trae el controlador de AMD, así que no hizo falta ROCm:

```bash
docker compose -f /opt/ollama/compose.yaml up -d
```

Antes de descargar modelos se tomó un snapshot en [covadonga](../../hosts/covadonga/):

```bash
pct snapshot 102 ollama-base --description "Docker and Ollama 0.40.26 with Vulkan, no models"
```

Se descargaron dos modelos:

```bash
docker exec ollama ollama pull qwen3:8b
docker exec ollama ollama pull gpt-oss:20b
```

Los dos corrieron al 100% en la GPU, con 32K de contexto y una pregunta corta:

- `qwen3:8b` dio 15.5 tokens por segundo y ocupó 10 GB.
- `gpt-oss:20b` dio 19.6 tokens por segundo y ocupó 12 GB.

Caben cargados a la vez. Su memoria no cuenta en el límite del contenedor, cuyos procesos usaron menos de 1 GB de RAM.
