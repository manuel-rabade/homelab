```
 __                                  ___             __
/\ \                                /\_ \           /\ \
\ \ \___     ___     ___ ___      __\//\ \      __  \ \ \____
 \ \  _ `\  / __`\ /' __` __`\  /'__`\\ \ \   /'__`\ \ \ '__`\
  \ \ \ \ \/\ \L\ \/\ \/\ \/\ \/\  __/ \_\ \_/\ \L\.\_\ \ \L\ \
   \ \_\ \_\ \____/\ \_\ \_\ \_\ \____\/\____\ \__/.\_\\ \_,__/
    \/_/\/_/\/___/  \/_/\/_/\/_/\/____/\/____/\/__/\/_/ \/___/
```

Fuente de verdad de mi infraestructura casera: [redes](#redes), [computadoras](#computadoras-y-equipos), [instancias](#instancias) y [dispositivos](#dispositivos-iot-y-multimedia), más la [bitácora](#bitácora) del trabajo hecho en cada host.

- [MAINTENANCE.md](MAINTENANCE.md): tareas de mantenimiento comunes a varios hosts.
- [TODO.md](TODO.md): pendientes de mejora del homelab.
- [LICENSE](LICENSE): licencia del depósito (CC0 1.0).

## Redes

Cinco zonas segmentan la casa por nivel de confianza: `LAN` confiable, `DMZ` para los equipos expuestos, `GUEST` aislada para las visitas, e `IOT` y `MEDIA` para los dispositivos del hogar. `VMS`, `SBC` y `VPS` son subredes internas detrás de [covadonga](hosts/covadonga/), [savoy](hosts/savoy/) y [la-faena](hosts/la-faena/). `VPN` es la tailnet personal en [Tailscale](https://tailscale.com).

| Zona    | Segmento       | Propósito                     | Medio                     | Políticas         |
|---------|----------------|-------------------------------|---------------------------|-------------------|
| `LAN`   | 192.168.1.0/24 | Equipos confiables            | Wi-Fi&nbsp;2.4/5&nbsp;GHz<br>Ethernet | Sin restricciones |
| `DMZ`   | 192.168.2.0/24 | Equipos expuestos             | Wi-Fi&nbsp;5&nbsp;GHz | Dispositivos aislados<br>Acceso a internet limitado |
| `IOT`   | 192.168.3.0/24 | Dispositivos IoT              | Wi-Fi&nbsp;2.4&nbsp;GHz | Dispositivos aislados<br>Acceso a internet controlado por dispositivo |
| `MEDIA` | 192.168.4.0/24 | Dispositivos multimedia       | Wi-Fi&nbsp;5&nbsp;GHz | Dispositivos aislados<br>Acceso a internet controlado por dispositivo<br>Acceso limitado a `LAN` |
| `VMS`   | 192.168.5.0/24 | VMs y contenedores privados   | Virtual                   | Sin restricciones |
| `SBC`   | 192.168.6.0/24 | Colección SBC                 | Ethernet                  | Red aislada<br>Acceso a internet limitado |
| `VPS`   | 192.168.7.0/24 | Servidores virtuales públicos | Virtual                   | Red aislada<br>Acceso a internet limitado por servidor |
| `GUEST` | 192.168.8.0/24 | Equipos de visitas            | Wi-Fi&nbsp;2.4/5&nbsp;GHz | Dispositivos aislados<br>Acceso a internet limitado |
| `VPN`   | 100.64.0.0/10  | Acceso remoto                 | WireGuard                 | Acceso controlado por cliente |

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

Las computadoras administradas del hogar, sin contar las personales, cada una con su página en [hosts/](hosts/) como fuente de verdad. Los equipos dedicados son el router `salon-corona`, el NAS `el-respiro` y el hub IoT `barba-azul`. Los hosts Linux son los laboratorios `la-esperanza` en la `LAN` y `savoy` en la `DMZ`, nodo de la *hipermegaRHED* y router de la red `SBC`, donde vive `dux-de-venecia`. Los hipervisores son `covadonga` en la `LAN` y `la-faena` en la `DMZ`.

| Hostname                          | Propósito   | Hardware | OS | Redes |
| --------------------------------- | ----------- | ---------------------------------------------------------------- | --- | --- |
| [salon-corona](hosts/salon-corona/)     | Router y AP | [GL.iNet GL-MT6000](https://www.gl-inet.com/products/gl-mt6000/) | [OpenWrt](https://openwrt.org)&nbsp;24 | `LAN`&nbsp;192.168.1.1<br>`DMZ`&nbsp;192.168.2.1<br>`IOT`&nbsp;192.168.3.1<br>`MEDIA`&nbsp;192.168.4.1 |
| [la-esperanza](hosts/la-esperanza/)     | Laboratorio LAN | [NanoPC T6 LTS](https://www.friendlyelec.com/index.php?route=product/product&path=69&product_id=292) | [Armbian](https://armbian.com)&nbsp;26 (trixie) | `LAN`&nbsp;192.168.1.2<br>`VPN`&nbsp;tailnet |
| [el-respiro](hosts/el-respiro/)         | NAS         | [QNAP TS-253E](https://www.qnap.com/en/product/ts-253e) | [QTS](https://www.qnap.com/la/operating-system/qts)&nbsp;5.2 | `LAN`&nbsp;192.168.1.3<br>`VPN`&nbsp;tailnet |
| [barba-azul](hosts/barba-azul/)         | Hub IoT     | [Raspberry Pi 5](https://www.raspberrypi.com/products/raspberry-pi-5/) | [Home Assistant OS](https://www.home-assistant.io)&nbsp;18 | `LAN`&nbsp;192.168.1.4<br>`IOT`&nbsp;192.168.3.3 |
| [covadonga](hosts/covadonga/)           | Hipervisor LAN | [Minisforum UM890 Pro](https://www.minisforum.com/products/minisforum-um890-pro) | [Proxmox VE](https://www.proxmox.com/en/products/proxmox-virtual-environment/overview)&nbsp;9.3 (trixie) | `LAN`&nbsp;192.168.1.5<br>`VMS`&nbsp;192.168.5.1<br>`VPN`&nbsp;tailnet |
| [savoy](hosts/savoy/)                   | Laboratorio DMZ | [Raspberry Pi 4B](https://www.raspberrypi.com/products/raspberry-pi-4-model-b/) | [Armbian](https://armbian.com)&nbsp;26 (trixie) | `DMZ`&nbsp;192.168.2.2<br>`SBC`&nbsp;192.168.6.1 |
| [la-faena](hosts/la-faena/)             | Hipervisor DMZ | [KAMRUI E3B](https://store.kamrui.com/products/e3b-mini-pc) | [Proxmox VE](https://www.proxmox.com/en/products/proxmox-virtual-environment/overview)&nbsp;9.3 (trixie) | `DMZ`&nbsp;192.168.2.3<br>`VPS`&nbsp;192.168.7.1 |
| [dux-de-venecia](hosts/dux-de-venecia/) | SBC vintage | [BeagleBone](https://www.beagleboard.org/boards/beaglebone-original) | [Debian](https://www.debian.org)&nbsp;12 (bookworm) | `SBC`&nbsp;192.168.6.2 |

## Instancias

Máquinas virtuales y contenedores LXC, en los hipervisores de la casa o rentados fuera de ella, cada uno con su página en [instances/](instances/) como fuente de verdad. Por ahora solo está `balalaika`, servidor público rentado y expuesto a internet, que se administra por la `VPN` y no alcanza nada de la casa.

| Hostname | Propósito | Hipervisor | Tipo | Recursos | OS | Redes |
| -------- | --------- | ---------- | ---- | -------- | -- | ----- |
| [balalaika](instances/balalaika/) | Servidor público | [Google Cloud](https://cloud.google.com) | VM | 2&nbsp;vCPU<br>1&nbsp;GB&nbsp;RAM<br>30&nbsp;GB&nbsp;en&nbsp;`/` | [Debian](https://www.debian.org)&nbsp;12 (bookworm) | `WAN`&nbsp;34.67.134.108<br>`VPN`&nbsp;tailnet |

## Dispositivos IoT y Multimedia

Dispositivos de propósito específico, a diferencia de las computadoras de propósito general, repartidos entre las redes `IOT` y `MEDIA`. En `IOT` predominan enchufes inteligentes (Wemo, Kasa, Wyze), iluminación (Magic Home, Wiz), nodos LoRa para TinyGS y Meshtastic y una estación EcoFlow que respalda el homelab como UPS; en `MEDIA` están las bocinas, pantallas y el reproductor de Google.

| Dispositivo                      | Propósito                       | Red    | Hostname | IP |
|----------------------------------|---------------------------------|---------|----------|----|
| Becasmart BAF-908 Flower Waterer | Sistema de riego                | `IOT`   | | |
| EcoFlow DELTA 3 Classic          | UPS del homelab                 | `IOT`   | | |
| Google Nest Hub                  | Pantalla cocina                 | `MEDIA` | | |
| Google Nest Mini                 | Bocina estudio                  | `MEDIA` | | |
| Google Nest Mini                 | Bocina recámara                 | `MEDIA` | | |
| Google TV Streamer 4K            | Reproductor multimedia          | `MEDIA` | | |
| Lilygo TTGO LoRa 32 V1.6.1       | Estación TinyGS                 | `IOT`   | `la-pasita` | 192.168.3.2 |
| Heltec WiFi LoRa 32 (V4)         | Nodo Meshtastic                 | `IOT`   | `cuatro‑veinte` | 192.168.3.10 |
| Kasa Smart Power Strip KP303     | Multicontacto                   | `IOT`   | | |
| Magic Home WiFi LED Controller   | Tira led                        | `IOT`   | | |
| Mi Air Purifier 3C               | Purificador de aire             | `IOT`   | | |
| TCL TV 55" 4K UHD                | Televisión                      | `IOT`   | | |
| Wemo Insight Smart Plug          | Switch para calentador          | `IOT`   | | |
| Wemo Mini Smart Plug             | Switch para bomba presurizadora | `IOT`   | | |
| Wemo Mini Smart Plug             | Switch para calentador de agua  | `IOT`   | | |
| Wiz DIM/5W G25 Amber             | Foco atenuable                  | `IOT`   | | |
| Wyze Smart Plug                  | Switch para lámpara             | `IOT`   | | |

## Bitácora

Vista agregada del trabajo registrado en cada host, de lo más reciente a lo más viejo.

| Fecha | Host | Descripción |
| ----- | ---- | ----------- |
| [Dic&nbsp;26,&nbsp;2026](instances/balalaika/README.md#2026-12-26-conexión-a-la-tailnet-personal) | [balalaika](instances/balalaika/) | Entró a la tailnet personal con `tag:public`, sin acceso a nada de la casa. El puerto 22 se cerró a internet, así que SSH y git van por la tailnet |
| [Dic&nbsp;26,&nbsp;2026](hosts/el-respiro/README.md#2026-12-26-interfaz-web-solo-por-https) | [el-respiro](hosts/el-respiro/) | La interfaz de QTS solo funciona por HTTPS: el `8080` redirige al `443`. `backup-usb` llama a Home Assistant por HTTPS y valida su certificado |
| [Dic&nbsp;26,&nbsp;2026](hosts/barba-azul/README.md#2026-12-26-interfaz-web-solo-por-https) | [barba-azul](hosts/barba-azul/) | Home Assistant solo funciona por HTTPS, con un certificado autofirmado que vence el 2029-03-30 |
| [Dic&nbsp;25,&nbsp;2026](hosts/salon-corona/README.md#2026-12-25-rutas-wi-fi-ssh-https-zona-dmz-y-nodos-lora) | [salon‑corona](hosts/salon-corona/) | Rutas a `VMS` y `VPS`, canales de Wi-Fi fijos, SSH solo con llave pública y LuCI solo por HTTPS. La zona `guest` pasó a `dmz`, y la estación TinyGS y el nodo Meshtastic quedaron como `la-pasita` y `cuatro-veinte` |
| [Dic&nbsp;25,&nbsp;2026](hosts/covadonga/README.md#2026-12-25-mantenimiento-accesos-red-interna-y-actualización-a-93) | [covadonga](hosts/covadonga/) | Actualización a Proxmox VE 9.3, SSH solo con llave pública y cuenta propia para la interfaz web. `vmbr0` quedó como bridge interno de `VMS`, y Tailscale anuncia esa red a la tailnet |
| [Dic&nbsp;25,&nbsp;2026](hosts/la-faena/README.md#2026-12-25-mantenimiento-accesos-y-actualización-a-93) | [la-faena](hosts/la-faena/) | Actualización a Proxmox VE 9.3, SSH solo con llave pública y cuenta propia para la interfaz web. El Wi-Fi quedó sin ahorro de energía |
| [Dic&nbsp;25,&nbsp;2026](hosts/la-esperanza/README.md#2026-12-25-endurecimiento-de-ssh-y-subnet-router-de-tailscale) | [la‑esperanza](hosts/la-esperanza/) | SSH solo acepta llave pública y nunca `root`. Tailscale anuncia `DMZ`, `SBC` y `VPS`, con split DNS de `homelab` hacia `salon-corona` |
| [Dic&nbsp;25,&nbsp;2026](hosts/savoy/README.md#2026-12-25-endurecimiento-de-ssh-phpsysinfo-y-proxies) | [savoy](hosts/savoy/) | SSH solo acepta llave pública y nunca `root`, y se instaló NGINX con phpSysInfo. NGINX hace de proxy del sitio web de `dux-de-venecia` en `/dux-de-venecia/` |
| [Dic&nbsp;25,&nbsp;2026](hosts/dux-de-venecia/README.md#2026-12-25-endurecimiento-de-ssh-limpieza-y-phpsysinfo-347) | [dux-de-venecia](hosts/dux-de-venecia/) | SSH solo acepta llave pública y nunca `root`, y se quitaron Tailscale y el proxy de TinyGS. phpSysInfo pasó a 3.4.7 |
| [Dic&nbsp;20,&nbsp;2026](hosts/el-respiro/README.md#2026-12-20-cliente-de-torrents-qbittorrent) | [el-respiro](hosts/el-respiro/) | qBittorrent corre en un contenedor con la interfaz web en el `8090`, porque QTS ocupa el `8080`. Descarga en el SSD y deja lo terminado en `media/Descargas` |
| [Dic&nbsp;19,&nbsp;2026](instances/balalaika/README.md#2026-12-19-mantenimiento-y-ajustes-de-seguridad) | [balalaika](instances/balalaika/) | Primer mantenimiento completo: el kernel pasó a 6.1.0-59 y se purgaron 39 kernels viejos. La IP sirve `rabade.com` en lugar de la página por omisión de NGINX, se apagó LLMNR y oPodSync ya no muestra sus errores |
| [Dic&nbsp;19,&nbsp;2026](hosts/barba-azul/README.md#2026-12-19-mantenimiento-y-actualización-a-202612) | [barba-azul](hosts/barba-azul/) | Home Assistant pasó a 2026.12.3 y el OS a 18.5, lo que resolvió la vulnerabilidad de `orjson` que había cortado el acceso remoto. Se activó la autenticación de dos factores |
| [Dic&nbsp;19,&nbsp;2026](hosts/dux-de-venecia/README.md#2026-12-19-mantenimiento-y-dns-solo-local) | [dux-de-venecia](hosts/dux-de-venecia/) | Primer mantenimiento completo. El DNS quedó solo por `salon-corona`, con Tailscale en `--accept-dns=false` |
| [Dic&nbsp;19,&nbsp;2026](hosts/el-respiro/README.md#2026-12-19-tailscale-y-mantenimiento-a-fondo) | [el-respiro](hosts/el-respiro/) | La NAS entró a la tailnet personal con Tailscale y QTS pasó a 5.2.11. Se reparó el `Security Checkup` y la carpeta `backups` se sumó a la copia al disco externo |
| [Dic&nbsp;19,&nbsp;2026](hosts/la-esperanza/README.md#2026-12-19-dns-local-y-fallo-controlado-de-go-librespot) | [la‑esperanza](hosts/la-esperanza/) | El DNS de la `LAN` pasó a `salon-corona`, con `homelab` como dominio de búsqueda. El fallo de go-librespot al arrancar es esperado: `Restart=always` lo recupera a los 5 segundos |
| [Dic&nbsp;19,&nbsp;2026](hosts/savoy/README.md#2026-12-19-mantenimiento-y-cambio-de-cable) | [savoy](hosts/savoy/) | Un apagado por bajo voltaje dejó dpkg a medias: se cambió el cable de alimentación y se reparó dpkg. Se actualizó la EEPROM del bootloader y `homelab` quedó como dominio de búsqueda |
| [Oct&nbsp;4,&nbsp;2026](hosts/la-faena/README.md#2026-10-04-instalación-de-la-faena) | [la-faena](hosts/la-faena/) | Alta del segundo hipervisor Proxmox VE, en la `DMZ` y solo por Wi-Fi. Las instancias quedan en una red interna ruteada, porque una interfaz Wi-Fi no puede ser puerto de un bridge |
| [Oct&nbsp;3,&nbsp;2026](hosts/covadonga/README.md#2026-10-03-migración-a-proxmox-ve) | [covadonga](hosts/covadonga/) | Reinstalación con Proxmox VE 9.2 para hospedar contenedores LXC y máquinas virtuales |
| [Ago&nbsp;22,&nbsp;2026](hosts/covadonga/README.md#2026-08-22-instalación-de-covadonga) | [covadonga](hosts/covadonga/) | Alta del mini PC dedicado a experimentar con LLMs locales. Se instaló Ubuntu Server 26.04 LTS con IP fija en la `LAN` |
| [Ago&nbsp;16,&nbsp;2026](hosts/el-respiro/README.md#2026-08-16-respaldo-automático-al-disco-externo) | [el-respiro](hosts/el-respiro/) | `backup-usb` prende el disco externo con un enchufe inteligente y vigila los trabajos de HBS. Si todos salen bien, desmonta y apaga el disco |
| [Jul&nbsp;20,&nbsp;2026](hosts/barba-azul/README.md#2026-07-20-monitoreo-de-la-estación-ecoflow) | [barba-azul](hosts/barba-azul/) | Se instalaron HACS y la integración EcoFlow Cloud para monitorear y controlar la DELTA 3 Classic |
| [Jul&nbsp;4,&nbsp;2026](hosts/savoy/README.md#2026-07-04-conexión-a-la-hipermegarhed) | [savoy](hosts/savoy/) | Alta del nodo en la *hipermegaRHED*, la red mesh sobre WireGuard de la RHED, registrado en el servidor Headscale del KPR |
| [Jun&nbsp;28,&nbsp;2026](hosts/la-esperanza/README.md#2026-06-28-migración-a-go-librespot) | [la‑esperanza](hosts/la-esperanza/) | go-librespot quedó como endpoint de Spotify Connect, en un servicio systemd de usuario. Se eligió sobre raspotify por estar activamente mantenido |
| [Jun&nbsp;23,&nbsp;2026](hosts/la-esperanza/README.md#2026-06-23-audio-roto-por-kernel-618) | [la‑esperanza](hosts/la-esperanza/) | El kernel 6.18 rompió el audio del rt5616 por una regresión del driver. Se volvió a la serie 6.12 y se retuvieron los paquetes del kernel |
| [Abr&nbsp;1,&nbsp;2026](hosts/el-respiro/README.md#2026-04-01-servidor-multimedia-jellyfin) | [el-respiro](hosts/el-respiro/) | Jellyfin corre en un contenedor de `Container Station` en el puerto `8096`. No recibe `/dev/dri`, así que transcodifica por CPU |
