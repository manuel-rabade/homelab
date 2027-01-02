```
 __                                  ___             __
/\ \                                /\_ \           /\ \
\ \ \___     ___     ___ ___      __\//\ \      __  \ \ \____
 \ \  _ `\  / __`\ /' __` __`\  /'__`\\ \ \   /'__`\ \ \ '__`\
  \ \ \ \ \/\ \L\ \/\ \/\ \/\ \/\  __/ \_\ \_/\ \L\.\_\ \ \L\ \
   \ \_\ \_\ \____/\ \_\ \_\ \_\ \____\/\____\ \__/.\_\\ \_,__/
    \/_/\/_/\/___/  \/_/\/_/\/_/\/____/\/____/\/__/\/_/ \/___/
```

Fuente de verdad de mi infraestructura casera: [redes](#redes), [computadoras](#computadoras-y-equipos), [instancias](#instancias) y [dispositivos](#dispositivos-iot-y-multimedia), más la [bitácora](#bitácora) del trabajo hecho en cada equipo.

- [DNS.md](DNS.md): configuración de DNS para dominios.
- [MAINTENANCE.md](MAINTENANCE.md): tareas de mantenimiento comunes.
- [TODO.md](TODO.md): pendientes para mejorar el homelab.
- [LICENSE](LICENSE): licencia del depósito (CC0 1.0).

## Redes

Cinco zonas segmentan el homelab por nivel de confianza: `LAN` confiable, `DMZ` para los equipos expuestos, `GUEST` para las visitas, e `IOT` y `MEDIA` para los dispositivos del hogar. `VMS`, `SBC` y `VPS` son subredes internas detrás de [covadonga](hosts/covadonga/), [savoy](hosts/savoy/) y [la-faena](hosts/la-faena/). `VPN` es la tailnet del homelab en [Tailscale](https://tailscale.com).

| Zona | Medio | Descripción | Políticas |
| ---- | ----- | ----------- | --------- |
| `LAN`&nbsp;192.168.1.0/24 | Ethernet y Wi-Fi | Equipos confiables | Sin restricciones |
| `DMZ`&nbsp;192.168.2.0/24 | Wi-Fi | Equipos expuestos | Clientes aislados con acceso limitado a internet |
| `IOT`&nbsp;192.168.3.0/24 | Wi-Fi | Dispositivos IoT | Clientes aislados con acceso a internet controlado por dispositivo |
| `MEDIA`&nbsp;192.168.4.0/24 | Wi-Fi | Dispositivos multimedia | Clientes aislados con acceso limitado a `LAN` y a internet controlado por dispositivo |
| `VMS`&nbsp;192.168.5.0/24 | Virtual | VMs y contenedores privados | Sin restricciones |
| `SBC`&nbsp;192.168.6.0/24 | Ethernet | Colección SBC | Red aislada con acceso limitado a internet |
| `VPS`&nbsp;192.168.7.0/24 | Virtual | Servidores virtuales públicos | Red aislada con acceso a internet limitado por servidor |
| `GUEST`&nbsp;192.168.8.0/24 | Wi-Fi | Equipos de visita | Clientes aislados con acceso limitado a internet |
| `VPN`&nbsp;100.64.0.0/10 | WireGuard | Acceso remoto | Acceso controlado por cliente |

### Mapa

```
                                 +------------+
                                 |  Internet  |
                                 +------------+
                                       |
                                       |
                          +--------------------------+
        +---------------- |       salon-corona       |---------+
        |                 +--------------------------+         |
        |                              |                       |
        |                              |                       |
+----------------+             +----------------+              |    +----------------+
|      LAN       |             |      DMZ       |              +----|      IOT       |
| 192.168.1.0/24 |             | 192.168.2.0/24 |              |    | 192.168.3.0/24 |
+----------------+             +----------------+              |    +----------------+
        |                              |                       |
        |                              |                       |    +----------------+
+----------------+           +---------+----------+            +----|     MEDIA      |
|   covadonga    |           |                    |            |    | 192.168.4.0/24 |
+----------------+           |                    |            |    +----------------+
        |            +----------------+   +----------------+   |
        |            |     savoy      |   |    la-faena    |   |    +----------------+
+----------------+   +----------------+   +----------------+   +----|      GUEST     |
|      VMS       |           |                    |                 | 192.168.8.0/24 |
| 192.168.5.0/24 |           |                    |                 +----------------+
+----------------+   +----------------+   +----------------+
                     |      SBC       |   |      VPS       |
                     | 192.168.6.0/24 |   | 192.168.7.0/24 |
                     +----------------+   +----------------+
```

## Computadoras y Equipos

Las computadoras administradas del homelab, sin contar las personales, cada una con su página en [hosts/](hosts/) como fuente de verdad. Los equipos dedicados son el router [salon-corona](hosts/salon-corona/), el NAS [el-respiro](hosts/el-respiro/) y el hub IoT [barba-azul](hosts/barba-azul/). Los laboratorios Linux son [la-esperanza](hosts/la-esperanza/) en la `LAN` y [savoy](hosts/savoy/) en la `DMZ`. De la colección de SBCs, por el momento solo [dux-de-venecia](hosts/dux-de-venecia/) está en línea, y su router es [savoy](hosts/savoy/). Los hipervisores son [covadonga](hosts/covadonga/) en la `LAN` y [la-faena](hosts/la-faena/) en la `DMZ`.

| Hostname | Propósito | Hardware y OS | Redes |
| -------- | --------- | ------------- | ----- |
| [salon-corona](hosts/salon-corona/) | Router y AP | [GL.iNet GL-MT6000](https://www.gl-inet.com/products/gl-mt6000/) con [OpenWrt](https://openwrt.org) 24 | `LAN`&nbsp;192.168.1.1<br>`DMZ`&nbsp;192.168.2.1<br>`IOT`&nbsp;192.168.3.1<br>`MEDIA`&nbsp;192.168.4.1 |
| [la-esperanza](hosts/la-esperanza/) | Laboratorio LAN | [NanoPC T6 LTS](https://www.friendlyelec.com/index.php?route=product/product&path=69&product_id=292) con [Armbian](https://armbian.com) 26 (trixie) | `LAN`&nbsp;192.168.1.2<br>`VPN`&nbsp;tailnet |
| [el-respiro](hosts/el-respiro/) | NAS | [QNAP TS-253E](https://www.qnap.com/en/product/ts-253e) con [QTS](https://www.qnap.com/la/operating-system/qts) 5.2 | `LAN`&nbsp;192.168.1.3<br>`VPN`&nbsp;tailnet |
| [barba-azul](hosts/barba-azul/) | Hub IoT | [Raspberry Pi 5](https://www.raspberrypi.com/products/raspberry-pi-5/) con [Home Assistant OS](https://www.home-assistant.io) 18 | `LAN`&nbsp;192.168.1.4<br>`IOT`&nbsp;192.168.3.3 |
| [covadonga](hosts/covadonga/) | Hipervisor LAN | [Minisforum UM890 Pro](https://www.minisforum.com/products/minisforum-um890-pro) con [Proxmox VE](https://www.proxmox.com/en/products/proxmox-virtual-environment/overview) 9.3 (trixie) | `LAN`&nbsp;192.168.1.5<br>`VMS`&nbsp;192.168.5.1<br>`VPN`&nbsp;tailnet |
| [savoy](hosts/savoy/) | Laboratorio DMZ | [Raspberry Pi 4B](https://www.raspberrypi.com/products/raspberry-pi-4-model-b/) con [Armbian](https://armbian.com) 26 (trixie) | `DMZ`&nbsp;192.168.2.2<br>`SBC`&nbsp;192.168.6.1 |
| [la-faena](hosts/la-faena/) | Hipervisor DMZ | [KAMRUI E3B](https://store.kamrui.com/products/e3b-mini-pc) con [Proxmox VE](https://www.proxmox.com/en/products/proxmox-virtual-environment/overview) 9.3 (trixie) | `DMZ`&nbsp;192.168.2.3<br>`VPS`&nbsp;192.168.7.1 |
| [dux-de-venecia](hosts/dux-de-venecia/) | SBC vintage | [BeagleBone](https://www.beagleboard.org/boards/beaglebone-original) con [Debian](https://www.debian.org) 12 (bookworm) | `SBC`&nbsp;192.168.6.2 |

## Instancias

Las máquinas virtuales y contenedores del homelab, cada instancia con su página en [instances/](instances/) como fuente de verdad. En [covadonga](hosts/covadonga/) viven las privadas: [el-regio](instances/el-regio/) corre modelos de IA local y [la-barata](instances/la-barata/) las aplicaciones que los usan. Las públicas son servidores para internet, sin acceso al resto del homelab: [balalaika](instances/balalaika/), rentado en la nube, y, en [la-faena](hosts/la-faena/), [bombay](instances/bombay/) y [el-jacalito](instances/el-jacalito/), que será el servidor Matrix de la *hipermegaRHED*.

| Hostname | Propósito | Tipo y OS | Redes |
| -------- | --------- | --------- | ----- |
| [balalaika](instances/balalaika/) | Servidor público | VM en [GCP](https://cloud.google.com) con [Debian](https://www.debian.org) 12 (bookworm) | `WAN`&nbsp;34.67.134.108<br>`VPN`&nbsp;tailnet |
| [el-regio](instances/el-regio/) | Inferencia de LLMs | LXC en [covadonga](hosts/covadonga/) con [Ubuntu](https://ubuntu.com) 26.04 LTS | `VMS`&nbsp;192.168.5.2 |
| [la-barata](instances/la-barata/) | Aplicaciones de IA | LXC en [covadonga](hosts/covadonga/) con [Ubuntu](https://ubuntu.com) 26.04 LTS | `VMS`&nbsp;192.168.5.3 |
| [bombay](instances/bombay/) | Servidor público | VM en [la-faena](hosts/la-faena/) con [Debian](https://www.debian.org) 13 (trixie) | `WAN`&nbsp;144.225.93.230<br>`VPS`&nbsp;192.168.7.2 |
| [el-jacalito](instances/el-jacalito/) | Servidor Matrix | VM en [la-faena](hosts/la-faena/) con [Debian](https://www.debian.org) 13 (trixie) | `VPS`&nbsp;192.168.7.3 |

## Dispositivos IoT y Multimedia

Los aparatos conectados del hogar que no son computadoras administradas. Los estoy integrando poco a poco, hasta donde sea posible, a mi instancia de [Home Assistant](https://www.home-assistant.io) que vive en [barba-azul](hosts/barba-azul/). Aparte están los nodos LoRa, con los que experimento con radio: `la-pasita` recibe telemetría de satélites y `cuatro-veinte` mensajes de una red en malla.

| Dispositivo | Propósito | Hostname | Red |
| ----------- | --------- | -------- | --- |
| Becasmart Flower Waterer | Sistema de riego | | `IOT` |
| EcoFlow DELTA 3 Classic | UPS del homelab | | `IOT` |
| Google Nest Hub | Pantalla cocina | | `MEDIA` |
| Google Nest Mini | Bocina estudio | | `MEDIA` |
| Google Nest Mini | Bocina recámara | | `MEDIA` |
| Google TV Streamer 4K | Reproductor multimedia | | `MEDIA` |
| Lilygo TTGO LoRa 32 V1.6.1 | Estación TinyGS | `la‑pasita` | `IOT`&nbsp;192.168.3.2 |
| Heltec WiFi LoRa 32 (V4) | Nodo Meshtastic | `cuatro‑veinte` | `IOT`&nbsp;192.168.3.10 |
| Kasa Smart Power Strip | Multicontacto | | `IOT` |
| Magic Home WiFi LED Controller | Tira LED | | `IOT` |
| Mi Air Purifier 3C | Purificador de aire | | `IOT` |
| TCL TV 55" 4K UHD | Televisión | | `IOT` |
| Wemo Insight Smart Plug | Switch para calentador | | `IOT` |
| Wemo Mini Smart Plug | Switch para bomba presurizadora | | `IOT` |
| Wemo Mini Smart Plug | Switch para calentador de agua | | `IOT` |
| Wiz G25 Amber | Foco atenuable | | `IOT` |
| Wyze Smart Plug | Switch para lámpara | | `IOT` |

## Bitácora

Vista agregada del trabajo registrado en cada equipo, de lo más reciente a lo más viejo.

| Fecha | Equipo | Descripción |
| ----- | ---- | ----------- |
| [2026‑12‑31](instances/el-jacalito/README.md#2026-12-31-instalación-de-el-jacalito) | [el-jacalito](instances/el-jacalito/) | Alta de la máquina virtual para el servidor Matrix de la *hipermegaRHED* con Debian 13. Sale a internet y no alcanza al resto del homelab |
| [2026‑12‑31](instances/balalaika/README.md#2026-12-31-nginx-certbot-y-sismoalertamx) | [balalaika](instances/balalaika/) | Se agregó `sismoalerta.mx` y se quitó `rabade.mx`, que se migró a [bombay](instances/bombay/). NGINX ya no acepta TLS 1.0 y 1.1 y rechaza las visitas por IP |
| [2026‑12‑30](instances/bombay/README.md#2026-12-30-túnel-de-privatebyte-firewall-y-sitios-web) | [bombay](instances/bombay/) | IP pública fija por un túnel de WireGuard a PrivateByte, con firewall propio. NGINX sirve `rabade.xyz`, `rabade.mx` y los dominios de Meshtitlan, y rechaza las visitas por IP |
| [2026‑12‑29](hosts/savoy/README.md#2026-12-29-firewall-de-savoy-y-de-sbc) | [savoy](hosts/savoy/) | Firewall nuevo: la *hipermegaRHED* solo alcanza la página web y ping, y `SBC` queda aislada de las demás redes |
| [2026‑12‑29](hosts/la-faena/README.md#2026-12-29-ajustes-al-firewall) | [la-faena](hosts/la-faena/) | La `LAN` y la tailnet entran completas al hipervisor, y `VPS` sale a internet con los mismos límites que en [salon-corona](hosts/salon-corona/) |
| [2026‑12‑29](instances/bombay/README.md#2026-12-29-instalación-de-bombay) | [bombay](instances/bombay/) | Alta de la primera máquina virtual de [la-faena](hosts/la-faena/), un servidor público con Debian 13. Sale a internet y no alcanza al resto del homelab |
| [2026‑12‑29](hosts/salon-corona/README.md#2026-12-29-firewall-de-salida-y-nombres-en-el-dns) | [salon‑corona](hosts/salon-corona/) | Firewall más estricto para lo que sale a internet desde `DMZ`, `SBC`, `VPS`, `IOT` y `MEDIA`, y nombres de [bombay](instances/bombay/) y [el-jacalito](instances/el-jacalito/) en el DNS |
| [2026‑12‑28](hosts/la-faena/README.md#2026-12-28-firewall-del-hipervisor-y-de-vps) | [la-faena](hosts/la-faena/) | Firewall con nftables: al hipervisor solo entran la `LAN` y la tailnet, y las instancias de `VPS` solo salen a internet, aisladas entre sí y de las redes privadas |
| [2026‑12‑27](instances/la-barata/README.md#2026-12-27-instalación-de-la-barata) | [la-barata](instances/la-barata/) | Alta del contenedor LXC con Open WebUI, conectado a Ollama en [el-regio](instances/el-regio/). Caddy lo publica por HTTPS con un certificado autofirmado |
| [2026‑12‑27](hosts/savoy/README.md#2026-12-27-página-nueva-configuración-de-phpsysinfo-y-récords-de-uptime) | [savoy](hosts/savoy/) | Página nueva con el *Museo de SBCs*, y phpSysInfo con tema oscuro y récords de uptime. No tiene reloj propio, así que `uptimed` espera la hora de internet para contar |
| [2026‑12‑27](hosts/dux-de-venecia/README.md#2026-12-27-configuración-de-phpsysinfo-y-récords-de-uptime) | [dux-de-venecia](hosts/dux-de-venecia/) | phpSysInfo con tema oscuro y récords de uptime. Su reloj se reinicia cuando se apaga, así que `uptimed` espera la hora de internet para contar |
| [2026‑12‑27](instances/el-regio/README.md#2026-12-27-instalación-de-el-regio) | [el-regio](instances/el-regio/) | Alta del contenedor LXC para correr LLMs con Ollama en Docker, sobre la GPU por Vulkan. Se compararon seis modelos por tiempo de carga, primer token, respuesta total y velocidad |
| [2026‑12‑27](hosts/salon-corona/README.md#2026-12-27-tráfico-entre-la-lan-y-vms-y-dns-de-sus-instancias) | [salon‑corona](hosts/salon-corona/) | La ruta de la `LAN` a `VMS` era asimétrica y `drop_invalid` tiraba sus conexiones. Ahora va directa por [covadonga](hosts/covadonga/), con NOTRACK en el router como respaldo |
| [2026‑12‑27](hosts/la-esperanza/README.md#2026-12-27-ruta-directa-a-vms) | [la‑esperanza](hosts/la-esperanza/) | La ruta a `VMS` por [covadonga](hosts/covadonga/) quedó fija en netplan, así que el tráfico hacia las instancias ya no pasa por el router |
| [2026‑12‑27](hosts/el-respiro/README.md#2026-12-27-ruta-a-vms-jellyfin-por-la-tailnet-y-filtro-de-respaldo) | [el-respiro](hosts/el-respiro/) | Ruta estática a `VMS` por [covadonga](hosts/covadonga/), sin las rutas de la tailnet, que le ganaban, y Jellyfin acepta la tailnet como red local. `HBS` ya excluye `incomplete`, por nombre y no por ruta |
| [2026‑12‑26](instances/balalaika/README.md#2026-12-26-conexión-a-la-tailnet-del-homelab) | [balalaika](instances/balalaika/) | Entró a la tailnet del homelab con `tag:public`, sin acceso a ningún equipo ni subred. El puerto 22 se cerró a internet, así que SSH y git van por la tailnet |
| [2026‑12‑26](hosts/el-respiro/README.md#2026-12-26-interfaz-web-solo-por-https) | [el-respiro](hosts/el-respiro/) | La interfaz de QTS solo funciona por HTTPS: el puerto HTTP pasó del `8080` al `80` y solo redirige al `443`. `backup-usb` llama a Home Assistant por HTTPS y valida su certificado |
| [2026‑12‑26](hosts/barba-azul/README.md#2026-12-26-interfaz-web-solo-por-https) | [barba-azul](hosts/barba-azul/) | Home Assistant solo funciona por HTTPS, con un certificado autofirmado que vence el 2029-03-30 |
| [2026‑12‑25](hosts/salon-corona/README.md#2026-12-25-rutas-wi-fi-ssh-https-zona-dmz-y-nodos-lora) | [salon‑corona](hosts/salon-corona/) | Rutas a `VMS` y `VPS`, canales de Wi-Fi fijos, SSH solo con llave pública y LuCI solo por HTTPS. La zona `guest` pasó a `dmz` y los nodos LoRa cambiaron de nombre |
| [2026‑12‑25](hosts/covadonga/README.md#2026-12-25-mantenimiento-accesos-red-interna-y-actualización-a-93) | [covadonga](hosts/covadonga/) | Actualización a Proxmox VE 9.3, SSH solo con llave pública y cuenta propia para la interfaz web. `vmbr0` quedó como bridge interno de `VMS`, y Tailscale anuncia esa red a la tailnet |
| [2026‑12‑25](hosts/la-faena/README.md#2026-12-25-mantenimiento-accesos-y-actualización-a-93) | [la-faena](hosts/la-faena/) | Actualización a Proxmox VE 9.3, SSH solo con llave pública y cuenta propia para la interfaz web. El Wi-Fi quedó sin ahorro de energía |
| [2026‑12‑25](hosts/la-esperanza/README.md#2026-12-25-endurecimiento-de-ssh-y-subnet-router-de-tailscale) | [la‑esperanza](hosts/la-esperanza/) | SSH solo acepta llave pública y nunca `root`. Tailscale anuncia `DMZ`, `SBC` y `VPS`, con split DNS de `homelab` hacia [salon-corona](hosts/salon-corona/) |
| [2026‑12‑25](hosts/savoy/README.md#2026-12-25-endurecimiento-de-ssh-instalación-de-phpsysinfo-y-proxies) | [savoy](hosts/savoy/) | SSH solo acepta llave pública y nunca `root`, y se instaló NGINX con phpSysInfo. NGINX hace de proxy del sitio web de [dux-de-venecia](hosts/dux-de-venecia/) en `/dux-de-venecia/` |
| [2026‑12‑25](hosts/dux-de-venecia/README.md#2026-12-25-endurecimiento-de-ssh-limpieza-y-actualización-de-phpsysinfo) | [dux-de-venecia](hosts/dux-de-venecia/) | SSH solo acepta llave pública y nunca `root`, y se quitaron Tailscale y el proxy de TinyGS. phpSysInfo se actualizó y quedó con la misma configuración que en [savoy](hosts/savoy/) |
| [2026‑12‑20](hosts/el-respiro/README.md#2026-12-20-cliente-de-torrents-qbittorrent) | [el-respiro](hosts/el-respiro/) | qBittorrent corre en un contenedor con la interfaz web en el `8080`. Descarga en el SSD y deja lo terminado en `media/Descargas` |
| [2026‑12‑19](instances/balalaika/README.md#2026-12-19-mantenimiento-y-ajustes-de-seguridad) | [balalaika](instances/balalaika/) | Primer mantenimiento completo, con el kernel en 6.1.0-59. La IP sirve `rabade.com` en lugar de la página por omisión de NGINX, se apagó LLMNR y oPodSync ya no muestra sus errores |
| [2026‑12‑19](hosts/barba-azul/README.md#2026-12-19-mantenimiento-y-actualización-a-202612) | [barba-azul](hosts/barba-azul/) | Home Assistant pasó a 2026.12.3 y el OS a 18.5, lo que resolvió la vulnerabilidad de `orjson` que había cortado el acceso remoto. Se activó la autenticación de dos factores |
| [2026‑12‑19](hosts/dux-de-venecia/README.md#2026-12-19-mantenimiento-y-dns-solo-local) | [dux-de-venecia](hosts/dux-de-venecia/) | Primer mantenimiento completo. El DNS quedó solo por [salon-corona](hosts/salon-corona/), con Tailscale en `--accept-dns=false` |
| [2026‑12‑19](hosts/el-respiro/README.md#2026-12-19-tailscale-y-mantenimiento-a-fondo) | [el-respiro](hosts/el-respiro/) | El NAS entró a la tailnet del homelab con Tailscale y QTS pasó a 5.2.11. Se reparó el `Security Checkup` y la carpeta `backups` se sumó a la copia al disco externo |
| [2026‑12‑19](hosts/la-esperanza/README.md#2026-12-19-dns-local-y-fallo-controlado-de-go-librespot) | [la‑esperanza](hosts/la-esperanza/) | El DNS de la `LAN` pasó a [salon-corona](hosts/salon-corona/), con `homelab` como dominio de búsqueda. El fallo de go-librespot al arrancar es esperado: `Restart=always` lo recupera a los 5 segundos |
| [2026‑12‑19](hosts/savoy/README.md#2026-12-19-mantenimiento-y-cambio-de-cable) | [savoy](hosts/savoy/) | Un apagado por bajo voltaje dejó dpkg a medias: se cambió el cable de alimentación y se reparó dpkg. Se actualizó la EEPROM del bootloader y `homelab` quedó como dominio de búsqueda |
| [2026‑10‑04](hosts/la-faena/README.md#2026-10-04-instalación-de-la-faena) | [la-faena](hosts/la-faena/) | Alta del segundo hipervisor Proxmox VE, en la `DMZ` y solo por Wi-Fi. Las instancias quedan en una red interna ruteada, porque una interfaz Wi-Fi no puede ser puerto de un bridge |
| [2026‑10‑03](hosts/covadonga/README.md#2026-10-03-migración-a-proxmox-ve) | [covadonga](hosts/covadonga/) | Reinstalación con Proxmox VE 9.2 para hospedar contenedores y máquinas virtuales |
| [2026‑08‑22](hosts/covadonga/README.md#2026-08-22-instalación-de-covadonga) | [covadonga](hosts/covadonga/) | Alta del mini PC dedicado a experimentar con LLMs locales. Se instaló Ubuntu Server 26.04 LTS con IP fija en la `LAN` |
| [2026‑08‑16](hosts/el-respiro/README.md#2026-08-16-respaldo-automático-al-disco-externo) | [el-respiro](hosts/el-respiro/) | `backup-usb` prende el disco externo con un enchufe inteligente y vigila los trabajos de `HBS`. Si todos salen bien, desmonta y apaga el disco |
| [2026‑07‑20](hosts/barba-azul/README.md#2026-07-20-monitoreo-de-la-estación-ecoflow) | [barba-azul](hosts/barba-azul/) | Se instalaron HACS y la integración EcoFlow Cloud para monitorear y controlar la DELTA 3 Classic |
| [2026‑07‑04](hosts/savoy/README.md#2026-07-04-conexión-a-la-hipermegarhed) | [savoy](hosts/savoy/) | Alta del nodo en la *hipermegaRHED*, la red mesh sobre WireGuard de la RHED, registrado en el servidor Headscale del KPR |
| [2026‑06‑28](hosts/la-esperanza/README.md#2026-06-28-migración-a-go-librespot) | [la‑esperanza](hosts/la-esperanza/) | go-librespot quedó como endpoint de Spotify Connect, en un servicio systemd de usuario. Se eligió sobre raspotify por estar activamente mantenido |
| [2026‑06‑23](hosts/la-esperanza/README.md#2026-06-23-audio-roto-por-kernel-618) | [la‑esperanza](hosts/la-esperanza/) | El kernel 6.18 rompió el audio del rt5616 por una regresión del driver. Se volvió a la serie 6.12 y se retuvieron los paquetes del kernel |
| [2026‑04‑01](hosts/el-respiro/README.md#2026-04-01-servidor-multimedia-jellyfin) | [el-respiro](hosts/el-respiro/) | Jellyfin corre en un contenedor de `Container Station` en el puerto `8096`. No recibe `/dev/dri`, así que transcodifica por CPU |
