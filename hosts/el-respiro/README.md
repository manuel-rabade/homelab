# el-respiro

- Propósito: NAS
- Hardware: [QNAP TS-253E](https://www.qnap.com/en/product/ts-253e)
  - Intel Celeron J6412 (quad-core 2.0 GHz)
  - 16 GB DDR4 RAM
  - 1 TB SSD NVMe [Kingston NV3](https://www.kingston.com/en/ssd/nv3-nvme-pcie-ssd)
  - 2 × 16 TB SATA RAID 1
    - [Toshiba N300](https://www.toshiba-storage.com/products/toshiba-internal-hard-drives-n300/)
    - [WD Gold](https://www.westerndigital.com/products/internal-drives/wd-gold-sata-hdd)
  - 16 TB USB 3.0 [Seagate Expansion Desktop](https://www.seagate.com/products/external-hard-drives/expansion-desktop-hard-drive/)
  - 2 Ethernet 2.5G
- OS: [QTS](https://www.qnap.com/la/operating-system/qts) 5.2
- Redes:
  - `LAN` 192.168.1.3
  - `VPN` tailnet

## Servicios

- Servidor de archivos SMB para la red local.
- Servidor multimedia Jellyfin, puerto `8096`.
- Cliente de torrents qBittorrent, puerto `8090`.
- Respaldo automático de datos al disco externo.
- Nodo de Tailscale en la tailnet personal (`VPN`).

## Referencias

- [Jellyfin](https://hub.docker.com/r/jellyfin/jellyfin): imagen oficial de Docker del servidor multimedia.
- [qBittorrent](https://hub.docker.com/r/qbittorrentofficial/qbittorrent-nox): imagen oficial de Docker del cliente de torrents.
- [Hybrid Backup Sync](https://www.qnap.com/en/software/hybrid-backup-sync): la aplicación de QTS que hace los respaldos al disco externo.
- [Home Assistant REST API](https://developers.home-assistant.io/docs/api/rest/): API HTTP con la que el script de respaldo prende y apaga el enchufe del disco externo.

## Archivos de configuración y scripts

- [backup-usb](backup-usb): prende y apaga el disco externo por medio de Home Assistant, y vigila los trabajos de HBS que respaldan en él.
- `/etc/config/crontab`: programación de [backup-usb](backup-usb).
- `~/.ha-token`: token de acceso a Home Assistant.
- `~/.ha-cert.pem`: copia del certificado autofirmado de [barba-azul](../barba-azul/), el único en el que confía [backup-usb](backup-usb).
- `~/backup-usb.log`: bitácora que deja el script de respaldo.
- `/share/containers/jellyfin/config`: configuración y base de datos de Jellyfin, montada en `/config`.
- `/share/containers/qbittorrent/config`: configuración de qBittorrent, montada en `/config`.

## Mantenimiento

- [ ] Revisar las alertas en la campana de la barra superior
  - Investigar cada una y después limpiarlas con `Clear All`.
- [ ] Revisar estado de discos y volúmenes: `Control Panel → System → Storage & Snapshots → Overview`
  - `NAS Host` y los discos `HDD 1`, `HDD 2` y `SSD 1` deben estar en verde (`Good`), y los volúmenes `RAID` y `SSD` en `Ready`.
  - [ ] Revisar temperatura y atributos SMART de cada disco: `Storage → Disks/VJBOD → Health → View Details → SMART Information`
    - El selector de la parte superior del diálogo cambia de disco sin cerrarlo.
    - En los discos SATA, el `Raw Value` de estos atributos debe ser `0`; cualquiera mayor es señal temprana de falla:
      - `5 Retired_Block_Count`
      - `197 Current_Pending_Sector`
      - `198 Uncorrectable_Sector_Count`
      - `199 SATA_R-Error_Count`
    - En los discos SATA con helio, el `Value` de la condición del helio debe seguir en `100`:
      - `22 Unknown_Attribute` en el WD
      - `23 Unknown_Attribute` y `24 Unknown_Attribute` en el Toshiba
    - En el NVMe, por `Raw Value`:
      - `0 Critial Warning` debe ser `0`.
      - `3 Available Spare` debe estar muy por arriba de `4 Available Spare Threshold`.
      - `5 Percentage Used` debe ser bajo; cerca de `100` el SSD llegó al final de su vida útil.
      - `160 Media and Data Integrity Errors` debe ser `0`.
- [ ] Revisar temperaturas, fuente y ventilador: `Control Panel → System → System Status → Hardware Information`
  - `CPU temperature` debe estar por debajo de 70 °C.
  - `System temperature` debe estar por debajo de 45 °C.
  - Las temperaturas de los discos (`3.5" SATA HDD 1 temperature`, `M.2 SSD 1 controller temperature`, etc.) deben estar por debajo de 50 °C.
  - `PSU status` debe ser `Ready`.
  - `System fan 1 speed` debe ser mayor a `0 RPM`; en `0` el ventilador está detenido.
- [ ] Validar últimas sincronizaciones: `HBS 3 → Jobs → My Jobs`
  - `Backup SSD` y `Backup RAID` deben estar en `Success`, con fecha del jueves más reciente a las 02:05.
  - Si alguno falló, el icono de registros en la columna `Action` muestra el detalle.
- [ ] Verificar respaldos automáticos del sistema: `File Station → RAID → backups → el-respiro`
  - [ ] Respaldar la configuración antes de actualizar: `Control Panel → System → Backup / Restore → Back Up Now`
- [ ] Actualizar QTS: `Control Panel → System → Firmware Update`
  - Si la NAS lleva mucho tiempo encendida, QTS la reinicia primero sin instalar nada; al volver hay que dar `Update` otra vez.
- [ ] Actualizar las apps: `App Center → My Apps → Install Updates: All`
  - Actualizar `Container Station` reinicia los contenedores, y `SMB Service` corta un momento las carpetas compartidas.
  - Repetir hasta que la sección `Update` quede vacía: al actualizar unas apps pueden aparecer otras.
- [ ] Revisar el escaneo de seguridad: `Security Center → Security Checkup`
  - [ ] Ejecutar un escaneo con `Scan`
    - El resultado debe ser `No risk detected`.
    - Si detecta algún riesgo, investigarlo antes de seguir con el mantenimiento.
  - `Scan schedule` no debe estar en `Unavailable`. Si lo está, el icono de calendario muestra `Authorization Expired` en la cuenta `Log On As`, y se renueva con `Apply`.
- [ ] Verificar los servicios
  - [ ] Verificar el contenedor de Jellyfin: `Container Station → Containers`
    - `jellyfin` debe estar en `Running`, y la pestaña `Logs` del panel inferior debe terminar sin errores después de `Startup complete`.
  - [ ] Verificar el contenedor de qBittorrent: `Container Station → Containers`
    - `qbittorrent` debe estar en `Running`, y su interfaz web debe abrir en `http://el-respiro:8090`.
  - [ ] Abrir una carpeta compartida por SMB
    - Fuera de casa, abrir `smb://el-respiro` por la tailnet, o listar los shares desde [la-esperanza](../la-esperanza/), que tiene `smbclient`: `ssh -t la-esperanza 'smbclient -L //192.168.1.3 -U manuel'`.
  - [ ] Verificar Tailscale desde una computadora de la tailnet: `tailscale ping el-respiro`
    - Debe responder `pong`. Si responde pero SSH o la interfaz web no, revisar las reglas de Tailscale en el perfil activo de QuFirewall.
  - [ ] Verificar que siga la entrada de cron de `backup-usb`: `grep backup-usb /etc/config/crontab`
    - Es una línea agregada a mano en un archivo que QTS administra y puede reescribir; para reponerla, ver la [Bitácora del 2026-08-16](#programación-periódica).
- [ ] Revisar de nuevo las alertas en la campana de la barra superior
  - El reinicio y las actualizaciones generan alertas nuevas que la primera revisión no alcanzó a ver.

## Pendientes

- [ ] Programar pruebas SMART en cada disco: rápida semanal y completa mensual
- [ ] Configurar reglas de alerta para eventos SMART, de temperatura y del ventilador
- [ ] Configurar instantáneas
- [ ] Actualizar Jellyfin
- [ ] Activar la transcodificación por GPU en Jellyfin
  - El contenedor no recibe `/dev/dri`, así que transcodifica por CPU aunque la NAS tiene la GPU integrada del Celeron J6412. Hay que recrearlo con `--device /dev/dri`, así que conviene hacerlo junto con la actualización, y después activar Intel QuickSync en `Dashboard → Playback → Transcoding`.
- [ ] Monitorear la copia de seguridad programada de la configuración
  - Entre el 2026-08-23 y el 2026-12-19 no generó archivos en `/share/backups/el-respiro`, y el 2026-12-20 sí generó uno. En teoría fue porque QTS no crea un respaldo si la configuración no cambió desde el anterior, pero el 2026-12-19 también se desmarcó y volvió a marcar la programación, lo que reescribe su entrada de cron, y pudo haberse arreglado por eso.
  - [ ] Revisar que aparezca un archivo nuevo al día siguiente de cada cambio de configuración
- [ ] Confirmar que `Backup SSD` excluya `incomplete`
  - La regla de `Rules` se puso con la ruta completa de la carpeta, y no es seguro que HBS filtre por ruta y no solo por nombre. Después del respaldo del 2026-12-24, el archivo testigo `hbs-filter-test` de `incomplete` debe aparecer como `Filtered` en el reporte `Filtered and Skipped files`; si no aparece, cambiar la regla al nombre `incomplete` a secas.
  - [ ] Borrar el testigo al terminar
- [ ] Sacar el tráfico de qBittorrent por ProtonVPN con `gluetun`

## Bitácora

### 2026-12-26 Interfaz web solo por HTTPS

- Se activó `Force redirect HTTP connection to HTTPS` en `Control Panel → System → General Settings → System Administration`, así que el `8080` solo redirige al `443`, con el certificado autofirmado que trae QTS.
- [backup-usb](backup-usb) ahora llama a Home Assistant por HTTPS y valida el certificado de [barba-azul](../barba-azul/) con `~/.ha-cert.pem`.

### 2026-12-20 cliente de torrents qBittorrent

Se instaló qBittorrent en un contenedor con la imagen oficial `qbittorrentofficial/qbittorrent-nox`. El contenedor se creó por SSH con `docker run`, en lugar del formulario de `Container Station`, para poder fijar `--stop-timeout` y tener el comando exacto para recrearlo. `docker` no está en el `PATH` de SSH:

```bash
/share/CACHEDEV1_DATA/.qpkg/container-station/bin/docker run -d \
  --name qbittorrent \
  --restart unless-stopped \
  --stop-timeout 300 \
  -e QBT_LEGAL_NOTICE=confirm \
  -e QBT_WEBUI_PORT=8090 \
  -e PUID=1000 -e PGID=100 -e UMASK=000 \
  -e TZ=America/Mexico_City \
  -p 8090:8090 \
  -v /share/containers/qbittorrent/config:/config \
  -v /share/containers/qbittorrent/incomplete:/incomplete \
  -v /share/media/Descargas:/downloads \
  qbittorrentofficial/qbittorrent-nox:latest
```

- La interfaz web va en el `8090` porque el `8080`, el de omisión, lo ocupa la interfaz de QTS.
- El `--stop-timeout 300` le da hasta 5 minutos para guardar el estado de los torrents al detenerse.
- Las descargas en curso se escriben en `incomplete`, en el SSD, para no llenar el RAID de escrituras dispersas, y qBittorrent las mueve a `/share/media/Descargas` al terminar. Jellyfin monta todo `/share/media`, pero su única biblioteca es `Películas`, así que lo que llega a `Descargas` no aparece hasta acomodarlo ahí.
- No se publica el puerto de entrada de los peers, y en qBittorrent se desactivó UPnP / NAT-PMP para que no le pida uno a [salon-corona](../salon-corona/): el puerto de entrada llegará con ProtonVPN. Los límites globales quedaron en 20 MB/s de bajada y 10 MB/s de subida, de un enlace de 700 Mbps simétrico.

#### Respaldos

`Backup SSD` respalda todo `containers`, así que `incomplete` se excluyó en `Rules`: son archivos a medias que cambian todo el tiempo y se pueden volver a bajar. `Descargas` sí entra en `Backup RAID`, y como ese trabajo borra en el destino lo que ya no está en el origen, mover algo de `Descargas` a `Películas` no deja duplicados en el disco externo.

### 2026-12-19 Tailscale y mantenimiento a fondo

Se instaló Tailscale desde `App Center` y la NAS quedó como nodo de la tailnet personal (`VPN`), así que su SSH, su interfaz web y SMB se alcanzan directo desde fuera de casa.

El perfil activo de QuFirewall, `Include subnets only`, solo deja entrar a la `LAN` y tiraba todo el tráfico de la tailnet aunque `tailscale ping` respondiera. Se le agregaron dos reglas `Allow` antes de los `All → Deny`, una para `100.64.0.0/10` en IPv4 y otra para `fd7a:115c:a1e0::/48` en IPv6, con `Interface: All`: con `VPN (Gateway)` no coinciden con la interfaz de Tailscale y el tráfico sigue bloqueado.

De paso se hizo un mantenimiento a fondo:

- QTS pasó de 5.2.9 a 5.2.11, junto con seis apps. Como la NAS llevaba encendida desde septiembre, QTS se reinició primero sin instalar nada y hubo que volver a dar `Update` al regresar.
- El `Security Checkup` programado no corría desde el 2026-06-30: la autorización de la cuenta `Log On As` había caducado (`Authorization Expired`) y la programación aparecía como `Unavailable`, con una alerta cada semana. Se renovó con `Apply` en el icono de calendario, la programación quedó los viernes a las 03:00 y el escaneo, ya con todo actualizado, salió `No risk detected`.
- La carpeta `backups`, donde QTS guarda los respaldos de su configuración, no estaba en ningún trabajo de HBS y solo vivía en el RAID. Se agregó a `Backup RAID`, que la copia a `Backup/RAID/backups` en el disco externo.

### 2026-08-16 Respaldo automático al disco externo

El disco externo está alimentado por un enchufe inteligente y permanece apagado entre respaldos. Quien copia los datos es HBS, con sus propios trabajos y su propia programación; [backup-usb](backup-usb) solo se encarga de la corriente y de mirar: prende el enchufe, espera el montaje, sigue en el registro de eventos cuándo arranca y cuándo termina cada trabajo, reporta lo que vio y, si todo salió bien, desmonta y apaga el disco. El proceso completo es:

1. Cron ejecuta `backup-usb` los jueves a las 2:00.
2. El script lee el token de Home Assistant, rota la bitácora de la corrida anterior y marca la hora de corte.
3. Llama al servicio `switch.turn_on` de la API de Home Assistant sobre el enchufe del disco.
4. Espera hasta 5 minutos a que el disco monte. Si no monta, avisa y sigue de todos modos.
5. A las 2:05 HBS arranca `Backup SSD` y `Backup RAID` por su propia programación.
6. El script lee el registro de eventos cada minuto y anota cada arranque y cada final conforme aparecen, con un límite de 4 horas para el lote completo.
7. Reporta tres cuentas: cuántos trabajos arrancaron, cuántos terminaron bien y cuántos terminaron con errores.
8. Si todos terminaron bien desmonta el disco y llama a `switch.turn_off`. Cualquier otro desenlace lo deja montado y encendido para revisarlo a mano.

Las llamadas a Home Assistant van autenticadas con un token de acceso de larga duración que el script lee de `~/.ha-token`. Antes de leerlo verifica que el archivo tenga permisos `600` y cancela si están más abiertos. Cada paso manda una notificación con `notify`, la utilería de `Notification Center`, y todo queda además registrado en `~/backup-usb.log`.

#### ¿Por qué el script no lanza los trabajos?

La API de HBS vive en `/cc3/v1/` y exige un encabezado `X-QNAP-SID` que solo entrega `authLogin.cgi` después de un login real, así que un script desatendido tendría que guardar la contraseña de una cuenta de admin para pedir un SID que además caduca. Me pareció más sencillo programar `backup-usb` unos minutos antes que los trabajos de HBS y vigilar el registro de eventos para saber cuándo apagar el disco.

La otra alternativa sin autenticación es `hbs3-rr3c`, el motor de copia de HBS derivado de rclone: `hbssync origen destino` no pide credenciales y devuelve código de salida en vez de exigir sondeo, pero no usa las definiciones de trabajos ni deja registro en sus informes, que es justo lo que se revisa en el mantenimiento.

#### Programación periódica

La entrada de cron quedó puesta con:

```bash
echo "0 2 * * 4 /share/homes/manuel/backup-usb" >> /etc/config/crontab
crontab /etc/config/crontab && /etc/init.d/crond.sh restart
```

La entrada está agregada a mano en un archivo que QTS administra y puede reescribir, así que se revisa con `grep backup-usb /etc/config/crontab` en cada mantenimiento. El entorno de cron se prueba con `env -i PATH=/usr/bin:/bin /bin/bash`, más pobre que el real: si el `PATH` y el `USER_HOME` que fija el script bastan ahí, bastan en cron.

#### Notas de QTS

Todo esto es sobre la parte de `notify` de `backup-usb`, o sea la función `notify_send` y las variables `NOTIFY_*` que la alimentan. Es lo que costó trabajo averiguar y no se ve leyendo el script:

- `NOTIFY_KEY` pasado por `-M` no es un identificador del mensaje, es una llave que `notify` busca en el catálogo de la app que se pasa en `-A`. Si la encuentra imprime la plantilla de QNAP y tira el texto del script, así que la llave tiene que no existir: `backup-usb` sirve porque las llaves de `A200` son todas numéricas o `Vnnn`.
- `-A` tiene que ser una app registrada: un ID inventado devuelve código 12 y no manda nada. `-C` no se valida y una categoría inventada devuelve 0, pero el evento sale sin categoría. Se usa `A200` (Hybrid Backup Sync) con `C006` (System).
- Los avisos no salen por correo solos. Hay que crear una regla en `Notification Center` que empate con el `NOTIFY_PREFIX` en los tres niveles (`info`, `warning` y `error`), porque la regla general de la NAS arranca en `warning` y tira todo el `info`.
- `notify` siempre termina en 0, aunque el evento no empate con ninguna regla y nunca salga de la NAS. El veredicto está en `/var/log/nc.log` (`1 policies matched` contra `not match any policy`) y el resultado del envío en `/mnt/ext/opt/NotificationCenter/qanalytics/analytic.log`.
- QTS guarda los registros en dos lugares: `notify` escribe en la base MariaDB de `QuLog Center` (`qulogdb`) y `log_tool` en el SQLite `/mnt/HDA_ROOT/.logs/event.log`. `QuLog Center` muestra los dos, así que buscar en el archivo equivocado hace creer que la herramienta no sirve.

### 2026-04-01 servidor multimedia Jellyfin

Jellyfin corre en un contenedor creado desde el formulario de `Container Station` con la imagen oficial `jellyfin/jellyfin:latest`, que entonces era la 10.11.7. Corre como root, con la política de reinicio `unless-stopped`, y monta todo `/share/media`, aunque su única biblioteca es `Películas`. El formulario no deja el comando; este es el equivalente, reconstruido con `docker inspect`, para recrearlo:

```bash
/share/CACHEDEV1_DATA/.qpkg/container-station/bin/docker run -d \
  --name jellyfin \
  --restart unless-stopped \
  -p 8096:8096 \
  -v /share/containers/jellyfin/config:/config \
  -v /share/containers/jellyfin/cache:/cache \
  -v /share/media:/media \
  jellyfin/jellyfin:latest
```

El contenedor no recibe `/dev/dri`, así que no usa la GPU integrada del Celeron J6412 y cualquier transcodificación va por CPU.
