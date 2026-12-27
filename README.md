```
 __                                  ___             __
/\ \                                /\_ \           /\ \
\ \ \___     ___     ___ ___      __\//\ \      __  \ \ \____
 \ \  _ `\  / __`\ /' __` __`\  /'__`\\ \ \   /'__`\ \ \ '__`\
  \ \ \ \ \/\ \L\ \/\ \/\ \/\ \/\  __/ \_\ \_/\ \L\.\_\ \ \L\ \
   \ \_\ \_\ \____/\ \_\ \_\ \_\ \____\/\____\ \__/.\_\\ \_,__/
    \/_/\/_/\/___/  \/_/\/_/\/_/\/____/\/____/\/__/\/_/ \/___/
```

Fuente de verdad de mi infraestructura casera: [redes](#redes), [computadoras](#computadoras-y-equipos), [dispositivos](#dispositivos-iot-y-multimedia) y [servicios cloud](#servicios-cloud), más la [bitácora](#bitácora) del trabajo hecho en cada host.

- [MAINTENANCE.md](MAINTENANCE.md): tareas de mantenimiento comunes a varios hosts.
- [TODO.md](TODO.md): pendientes de mejora del homelab.
- [LICENSE](LICENSE): licencia del depósito (CC0 1.0).

## Redes

Cinco zonas segmentan la casa por nivel de confianza: `LAN` confiable, `DMZ` para los equipos expuestos, `GUEST` aislada para las visitas, e `IOT` y `MEDIA` para los dispositivos del hogar. `VMS`, `SBC` y `VPS` son subredes internas detrás de [covadonga](hosts/covadonga/), [savoy](hosts/savoy/) y [la-faena](hosts/la-faena/). Encima corre `VPN`, la tailnet personal en [Tailscale](https://tailscale.com).

| Zona    | Segmento       | Propósito                     | Medio                     | Políticas         |
|---------|----------------|-------------------------------|---------------------------|-------------------|
| `LAN`   | 192.168.1.0/24 | Equipos confiables            | Wi-Fi 2.4/5 GHz, Ethernet | Sin restricciones |
| `DMZ`   | 192.168.2.0/24 | Equipos expuestos             | Wi-Fi 5 GHz               | Dispositivos aislados<br>Acceso a internet limitado |
| `IOT`   | 192.168.3.0/24 | Dispositivos IoT              | Wi-Fi 2.4 GHz             | Dispositivos aislados<br>Acceso a internet controlado por dispositivo |
| `MEDIA` | 192.168.4.0/24 | Dispositivos multimedia       | Wi-Fi 5 GHz               | Dispositivos aislados<br>Acceso a internet controlado por dispositivo<br>Acceso limitado a `LAN` |
| `VMS`   | 192.168.5.0/24 | VMs y contenedores privados   | Bridge virtual            | Sin restricciones |
| `SBC`   | 192.168.6.0/24 | Colección SBC                 | Ethernet                  | Red aislada<br>Acceso a internet limitado |
| `VPS`   | 192.168.7.0/24 | Servidores virtuales públicos | Bridge virtual            | Red aislada<br>Acceso a internet limitado por servidor |
| `GUEST` | 192.168.8.0/24 | Equipos de visitas            | Wi-Fi 2.4/5 GHz           | Dispositivos aislados<br>Acceso a internet limitado |
| `VPN`   | 100.64.0.0/10  | Acceso remoto                 | WireGuard (Tailscale)     | Acceso controlado por cliente |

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
| [salon-corona](hosts/salon-corona/)     | Router y AP | [GL.iNet GL-MT6000](https://www.gl-inet.com/products/gl-mt6000/) | [OpenWrt](https://openwrt.org) 24 | `LAN`&nbsp;192.168.1.1<br>`DMZ`&nbsp;192.168.2.1<br>`IOT`&nbsp;192.168.3.1<br>`MEDIA`&nbsp;192.168.4.1 |
| [la-esperanza](hosts/la-esperanza/)     | Laboratorio LAN | [NanoPC T6 LTS](https://www.friendlyelec.com/index.php?route=product/product&path=69&product_id=292) | [Armbian](https://armbian.com) 26 (trixie) | `LAN`&nbsp;192.168.1.2<br>`VPN`&nbsp;tailnet |
| [el-respiro](hosts/el-respiro/)         | NAS         | [QNAP TS-253E](https://www.qnap.com/en/product/ts-253e) | [QTS](https://www.qnap.com/la/operating-system/qts) 5.2 | `LAN`&nbsp;192.168.1.3<br>`VPN`&nbsp;tailnet |
| [barba-azul](hosts/barba-azul/)         | Hub IoT     | [Raspberry Pi 5](https://www.raspberrypi.com/products/raspberry-pi-5/) | [Home Assistant OS](https://www.home-assistant.io) 18 | `LAN`&nbsp;192.168.1.4<br>`IOT`&nbsp;192.168.3.3 |
| [covadonga](hosts/covadonga/)           | Hipervisor LAN | [Minisforum UM890 Pro](https://www.minisforum.com/products/minisforum-um890-pro) | [Proxmox VE](https://www.proxmox.com/en/products/proxmox-virtual-environment/overview) 9.3 (trixie) | `LAN`&nbsp;192.168.1.5<br>`VMS`&nbsp;192.168.5.1<br>`VPN`&nbsp;tailnet |
| [savoy](hosts/savoy/)                   | Laboratorio DMZ | [Raspberry Pi 4B](https://www.raspberrypi.com/products/raspberry-pi-4-model-b/) | [Armbian](https://armbian.com) 26 (trixie) | `DMZ`&nbsp;192.168.2.2<br>`SBC`&nbsp;192.168.6.1<br>`RHED`&nbsp;tailnet |
| [la-faena](hosts/la-faena/)             | Hipervisor DMZ | [KAMRUI E3B](https://store.kamrui.com/products/e3b-mini-pc) | [Proxmox VE](https://www.proxmox.com/en/products/proxmox-virtual-environment/overview) 9.3 (trixie) | `DMZ`&nbsp;192.168.2.3<br>`VPS`&nbsp;192.168.7.1 |
| [dux-de-venecia](hosts/dux-de-venecia/) | SBC vintage | [BeagleBone](https://www.beagleboard.org/boards/beaglebone-original) | [Debian](https://www.debian.org) 12 (bookworm) | `SBC`&nbsp;192.168.6.2 |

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
| Heltec WiFi LoRa 32 (V4)         | Nodo Meshtastic                 | `IOT`   | `cuatro-veinte` | 192.168.3.10 |
| Kasa Smart Power Strip KP303     | Multicontacto                   | `IOT`   | | |
| Magic Home WiFi LED Controller   | Tira led                        | `IOT`   | | |
| Mi Air Purifier 3C               | Purificador de aire             | `IOT`   | | |
| TCL TV 55" 4K UHD                | Televisión                      | `IOT`   | | |
| Wemo Insight Smart Plug          | Switch para calentador          | `IOT`   | | |
| Wemo Mini Smart Plug             | Switch para bomba presurizadora | `IOT`   | | |
| Wemo Mini Smart Plug             | Switch para calentador de agua  | `IOT`   | | |
| Wiz DIM/5W G25 Amber             | Foco atenuable                  | `IOT`   | | |
| Wyze Smart Plug                  | Switch para lámpara             | `IOT`   | | |

## Servicios Cloud

VMs rentadas fuera de la red casera para servicios que necesitan exponerse a internet. Por ahora solo `balalaika`, una `e2-micro` con Debian en Google Cloud que hospeda mis sitios web (rabade.net, rabade.dev, entre otros), un servidor oPodSync para sincronizar mi historial de podcasts escuchados en AntennaPod y depósitos Git personales. Está en la tailnet `VPN` solo para administrarla: SSH y git entran por ahí, y desde ella no alcanza nada de la casa.

| Hostname                      | Propósito        | Proveedor | Instancia | OS | IP |
| ----------------------------- | ---------------- | --------- | --------- | -- | -- |
| [balalaika](cloud/balalaika/) | Servidor público | [Google Cloud](https://cloud.google.com) | `e2-micro` | [Debian](https://www.debian.org) 12 (bookworm) | 34.67.134.108 |

## Bitácora

Vista agregada del trabajo registrado en cada host, de lo más reciente a lo más viejo.

| Fecha | Host | Descripción |
| ----- | ---- | ----------- |
| [Dic&nbsp;26,&nbsp;2026](cloud/balalaika/README.md#2026-12-26-conexión-a-la-tailnet-personal) | [balalaika](cloud/balalaika/) | Entró a la tailnet personal con `tag:public`, y la política de acceso solo deja abrir conexiones a los equipos de los usuarios, así que no alcanza nada de la casa. El puerto 22 se cerró a internet y SSH y git quedan por la tailnet |
| [Dic&nbsp;26,&nbsp;2026](hosts/el-respiro/README.md#2026-12-26-interfaz-web-solo-por-https) | [el-respiro](hosts/el-respiro/) | La interfaz de QTS solo funciona por HTTPS: el `8080` redirige al `443`. `backup-usb` llama a Home Assistant por HTTPS y valida su certificado |
| [Dic&nbsp;26,&nbsp;2026](hosts/barba-azul/README.md#2026-12-26-interfaz-web-solo-por-https) | [barba-azul](hosts/barba-azul/) | Home Assistant solo funciona por HTTPS, con un certificado autofirmado que vence el 2029-03-30. Al renovarlo hay que copiarlo a `el-respiro` para que `backup-usb` siga funcionando |
| [Dic&nbsp;25,&nbsp;2026](hosts/salon-corona/README.md#2026-12-25-rutas-wi-fi-ssh-https-zona-dmz-y-nodos-lora) | [salon-corona](hosts/salon-corona/) | Rutas a `VMS` y `VPS`, seguridad del Wi-Fi normalizada, canales fijos (11 en 2.4 GHz y 161 en 5 GHz), SSH solo con llave pública y LuCI solo por HTTPS. La zona `guest` pasó a `dmz` y `savoy` solo volvió a conectarse al reiniciar la radio de 5 GHz; la estación TinyGS y el nodo Meshtastic pasaron a `la-pasita` y `cuatro-veinte`, y `Allow-TinyGS-Savoy` deja a `savoy` llegar al puerto 80 de `la-pasita` |
| [Dic&nbsp;25,&nbsp;2026](hosts/covadonga/README.md#2026-12-25-mantenimiento-accesos-red-interna-y-actualización-a-93) | [covadonga](hosts/covadonga/) | Actualización a Proxmox VE 9.3 con los depósitos gratuitos, SSH solo con llave pública y cuenta propia para la interfaz web. La IP pasó a `nic0` y `vmbr0` quedó como bridge interno de `VMS`, anunciada a la tailnet con Tailscale |
| [Dic&nbsp;25,&nbsp;2026](hosts/la-faena/README.md#2026-12-25-mantenimiento-accesos-y-actualización-a-93) | [la-faena](hosts/la-faena/) | Actualización a Proxmox VE 9.3, con los depósitos gratuitos en lugar de los enterprise. SSH solo acepta llave pública, la interfaz web tiene una cuenta propia y el Wi-Fi quedó sin ahorro de energía |
| [Dic&nbsp;25,&nbsp;2026](hosts/la-esperanza/README.md#2026-12-25-endurecimiento-de-ssh-y-subnet-router-de-tailscale) | [la-esperanza](hosts/la-esperanza/) | Se agregó el drop-in `10-homelab.conf` para que SSH solo acepte llave pública y nunca `root`. Tailscale anuncia `DMZ`, `SBC` y `VPS` como subnet router, con split DNS de `homelab` hacia `salon-corona` |
| [Dic&nbsp;25,&nbsp;2026](hosts/savoy/README.md#2026-12-25-endurecimiento-de-ssh-phpsysinfo-y-proxies) | [savoy](hosts/savoy/) | SSH solo acepta llave pública y nunca `root`, y se instaló NGINX con PHP-FPM 8.4 y phpSysInfo 3.4.7 de la página del proyecto. NGINX hace de proxy de `/dux-de-venecia/` hacia `dux-de-venecia.homelab`, y se copió el proxy de TinyGS de `dux-de-venecia` para migrarlo |
| [Dic&nbsp;25,&nbsp;2026](hosts/dux-de-venecia/README.md#2026-12-25-endurecimiento-de-ssh-limpieza-y-phpsysinfo-347) | [dux-de-venecia](hosts/dux-de-venecia/) | SSH solo acepta llave pública y nunca `root`, se desinstaló Tailscale, con lo que dejó de ser nodo de la *hipermegaRHED*, y se quitó el proxy de TinyGS. phpSysInfo pasó a 3.4.7 con la configuración unificada con `savoy` y NGINX dejó de servir `phpsysinfo.ini` |
| [Dic&nbsp;20,&nbsp;2026](hosts/el-respiro/README.md#2026-12-20-cliente-de-torrents-qbittorrent) | [el-respiro](hosts/el-respiro/) | qBittorrent corre en un contenedor con la imagen oficial, con la interfaz web en el `8090` porque QTS ocupa el `8080`. Descarga en el SSD y deja lo terminado en `media/Descargas`; el tráfico por ProtonVPN queda pendiente |
| [Dic&nbsp;19,&nbsp;2026](cloud/balalaika/README.md#2026-12-19-mantenimiento-y-ajustes-de-seguridad) | [balalaika](cloud/balalaika/) | Primer mantenimiento completo: el reinicio pasó del kernel 6.1.0-50, que corría desde julio, al 6.1.0-59, y se purgaron 39 kernels viejos. La IP dejó de mostrar la página por omisión de NGINX y ahora sirve `rabade.com`, se apagó LLMNR y oPodSync dejó de mostrar sus errores a los visitantes |
| [Dic&nbsp;19,&nbsp;2026](hosts/barba-azul/README.md#2026-12-19-mantenimiento-y-actualización-a-202612) | [barba-azul](hosts/barba-azul/) | Home Assistant pasó de 2026.7.1 a 2026.12.3 y el OS a 18.5, lo que resolvió la vulnerabilidad de `orjson` por la que Nabu Casa había cortado el acceso remoto. HACS se migró a `Marketplace` y se activó la autenticación de dos factores |
| [Dic&nbsp;19,&nbsp;2026](hosts/dux-de-venecia/README.md#2026-12-19-mantenimiento-y-dns-solo-local) | [dux-de-venecia](hosts/dux-de-venecia/) | Primer mantenimiento completo, con 100 paquetes actualizados. El DNS quedó solo por `salon-corona`, con Tailscale corriendo con `--accept-dns=false` para no reemplazarlo |
| [Dic&nbsp;19,&nbsp;2026](hosts/el-respiro/README.md#2026-12-19-tailscale-y-mantenimiento-a-fondo) | [el-respiro](hosts/el-respiro/) | Tailscale conecta la NAS a la tailnet personal (`VPN`) y QTS pasó a 5.2.11. Se reparó el `Security Checkup`, que no corría desde junio por una autorización caducada, y la carpeta `backups` se sumó a la copia al disco externo |
| [Dic&nbsp;19,&nbsp;2026](hosts/la-esperanza/README.md#2026-12-19-dns-local-y-fallo-controlado-de-go-librespot) | [la-esperanza](hosts/la-esperanza/) | Se cambió el DNS de la `LAN` a `salon-corona` con `homelab` como dominio de búsqueda, y el de Tailscale queda como secundario. El fallo de go-librespot que marca la revisión del arranque es esperado: `After=network-online.target` no tiene efecto en una unidad de usuario y `Restart=always` lo recupera a los 5 segundos |
| [Dic&nbsp;19,&nbsp;2026](hosts/savoy/README.md#2026-12-19-mantenimiento-y-cambio-de-cable) | [savoy](hosts/savoy/) | Un apagado por bajo voltaje cortó la actualización y dejó dpkg a medias; se cambió el cable de alimentación y se reparó dpkg. El bootloader pasó a la EEPROM del 2026-11-17 y `homelab` quedó como dominio de búsqueda |
| [Oct&nbsp;4,&nbsp;2026](hosts/la-faena/README.md#2026-10-04-instalación-de-la-faena) | [la-faena](hosts/la-faena/) | Alta del segundo hipervisor Proxmox VE, en la `DMZ` y conectado solo por Wi-Fi. Como una interfaz Wi-Fi no puede ser puerto de un bridge, las instancias quedan en una red interna ruteada detrás del host |
| [Oct&nbsp;3,&nbsp;2026](hosts/covadonga/README.md#2026-10-03-migración-a-proxmox-ve) | [covadonga](hosts/covadonga/) | Reinstalación con Proxmox VE 9.2 para hospedar contenedores LXC y máquinas virtuales |
| [Ago&nbsp;22,&nbsp;2026](hosts/covadonga/README.md#2026-08-22-instalación-de-covadonga) | [covadonga](hosts/covadonga/) | Alta del mini PC dedicado a experimentar con LLMs locales. Se instaló Ubuntu Server 26.04 LTS con IP fija en la `LAN` |
| [Ago&nbsp;16,&nbsp;2026](hosts/el-respiro/README.md#2026-08-16-respaldo-automático-al-disco-externo) | [el-respiro](hosts/el-respiro/) | El script `backup-usb` prende el enchufe inteligente del disco externo, espera el montaje y vigila el registro de eventos hasta que terminan los trabajos de HBS. Si todos salen bien desmonta y apaga el disco, reportando cada paso por `Notification Center` |
| [Jul&nbsp;20,&nbsp;2026](hosts/barba-azul/README.md#2026-07-20-monitoreo-de-la-estación-ecoflow) | [barba-azul](hosts/barba-azul/) | Instalación de HACS y de la integración EcoFlow Cloud en Home Assistant. Con ella se monitorea y controla la estación DELTA 3 Classic en modo `private_api` |
| [Jul&nbsp;4,&nbsp;2026](hosts/savoy/README.md#2026-07-04-conexión-a-la-hipermegarhed) | [savoy](hosts/savoy/) | Alta del nodo en la *hipermegaRHED*, la red mesh sobre WireGuard de la RHED. Se instaló Tailscale desde su depósito y se registró el nodo contra el servidor Headscale del KPR |
| [Jun&nbsp;28,&nbsp;2026](hosts/la-esperanza/README.md#2026-06-28-migración-a-go-librespot) | [la-esperanza](hosts/la-esperanza/) | Endpoint de Spotify Connect corriendo como servicio systemd de usuario. Se eligió go-librespot sobre raspotify por estar activamente mantenido, con salida por el códec rt5616 y volumen por software |
| [Jun&nbsp;23,&nbsp;2026](hosts/la-esperanza/README.md#2026-06-23-audio-roto-por-kernel-618) | [la-esperanza](hosts/la-esperanza/) | El kernel 6.18 rompió la salida de audio del códec rt5616, una regresión del driver y no de la configuración. Se bajó a la serie 6.12 con armbian-config y se retuvieron los paquetes con `apt-mark hold` |
| [Abr&nbsp;1,&nbsp;2026](hosts/el-respiro/README.md#2026-04-01-servidor-multimedia-jellyfin) | [el-respiro](hosts/el-respiro/) | Jellyfin corre en un contenedor de `Container Station` con la imagen oficial, en el puerto `8096` y con `/share/media` montado. No recibe `/dev/dri`, así que transcodifica por CPU |
