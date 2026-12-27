# salon-corona

- Propósito: Router y AP
- Hardware: [GL.iNet GL-MT6000](https://www.gl-inet.com/products/gl-mt6000/)
  - MediaTek MT7986A (Filogic 830, Cortex-A53 quad-core 2.0 GHz)
  - 1 GB DDR4 RAM
  - 8 GB eMMC
  - 2 Ethernet 2.5G
  - 4 Ethernet 1G
  - Wi-Fi 802.11ac/ax/n
  - Wi-Fi 802.11ax/b/g/n
- OS: [OpenWrt](https://openwrt.org) 24
- Redes:
  - `LAN` 192.168.1.1
  - `DMZ` 192.168.2.1
  - `IOT` 192.168.3.1
  - `MEDIA` 192.168.4.1

## Servicios

- Router principal y punto de acceso inalámbrico.
- Aplica segmentación, enrutamiento y políticas de firewall entre las zonas de red.
- Servidor DHCP de las redes `LAN`, `DMZ`, `IOT` y `MEDIA`.
- Servidor DNS de todas las redes con los hosts locales bajo el dominio `homelab`, también para la tailnet personal: en la consola de Tailscale, `DNS → Nameservers` le manda `homelab` por split DNS a `192.168.2.1`, alcanzable por el subnet router de [la-esperanza](../la-esperanza/), y `DNS → Search domains` agrega `homelab` para los nombres cortos.

## Referencias

- [[OpenWrt Wiki] GL.iNet GL-MT6000](https://openwrt.org/toh/gl.inet/gl-mt6000)
- [OpenWrt Firmware Selector](https://firmware-selector.openwrt.org/?target=mediatek%2Ffilogic&id=glinet_gl-mt6000): imágenes de OpenWrt para el GL-MT6000.

## Archivos de configuración y scripts

- `/etc/config/network`: interfaces y bridges de cada zona. `br-lan` agrupa los puertos `lan1` a `lan5`, mientras que `br-dmz`, `br-iot` y `br-media` no tienen puertos y solo reciben redes Wi-Fi. El puerto WAN (`eth1`) va al módem del proveedor con la IP fija `192.168.100.2`, y el módem en `192.168.100.1` es su salida a internet. Las rutas estáticas llevan a `VMS` por [covadonga](../covadonga/), a `SBC` por [savoy](../savoy/) y a `VPS` por [la-faena](../la-faena/).
- `/etc/config/firewall`: una zona por red. `lan` entra a todas las demás, mientras que `dmz`, `iot` y `media` rechazan lo que llega al router o va hacia otra zona y solo salen a `wan`. Las reglas `Allow-Ping-*`, `Allow-DHCP-*` y `Allow-DNS-*` de cada zona abren en el router solo ping, DHCP y DNS, `Allow-Jellyfin-Media` deja a `MEDIA` llegar solo a Jellyfin en [el-respiro](../el-respiro/) (`192.168.1.3:8096`) y `Allow-TinyGS-Savoy` deja a [savoy](../savoy/) (`192.168.2.2`) llegar solo a la interfaz web de `la-pasita` en `IOT` (`192.168.3.2:80`). Las reglas `NoTrack-LAN-VMS` y `NoTrack-VMS-LAN` sacan del seguimiento de conexiones el tráfico entre la `LAN` y `VMS`, como respaldo para los equipos de la `LAN` sin la ruta directa a `VMS`: sin ella la ruta es asimétrica y `drop_invalid` tira lo que el router ve a medias.
- `/etc/config/dhcp`: dnsmasq como DHCP y DNS de todas las zonas, con el dominio `homelab` resuelto solo aquí y entregado a los clientes. Cada host e instancia tiene su nombre fijo con su IP, y `la-pasita` (estación TinyGS) y `cuatro-veinte` (nodo Meshtastic) en `IOT` tienen IP reservada. En la `LAN`, la opción 121 entrega la ruta a `VMS` por [covadonga](../covadonga/) junto con la ruta por omisión, porque quien acepta la 121 ignora el gateway normal.
- `/etc/config/wireless`: las cinco redes Wi-Fi. En 5 GHz (`HE80`, canal 161) van `lan`, `dmz` y `media` con WPA2/WPA3 (`sae-mixed`), y en `dmz` los clientes están aislados entre sí. En 2.4 GHz (`HT20`, canal 11) van `lan` con `sae-mixed` e `iot` solo con WPA2 (`psk2+ccmp`) y sin PMF, por compatibilidad con sus dispositivos.
- `/etc/config/dropbear`: SSH solo con llave pública, sin password para ningún usuario, incluido `root`. Las llaves autorizadas están en `/etc/dropbear/authorized_keys`.
- `/etc/config/uhttpd`: servidor web de LuCI, con `redirect_https` para que HTTP solo redirija a HTTPS. El certificado autofirmado y su llave están en `/etc/uhttpd.crt` y `/etc/uhttpd.key`.
- [dhcp-probe.py](dhcp-probe.py): manda un `DHCPDISCOVER` que pide la opción 121 y muestra la oferta del router, sin tomar una IP. Se corre con `sudo` desde un host de la `LAN` con IP fija, como [la-esperanza](../la-esperanza/).

## Mantenimiento

- [ ] Revisar estado del router: `Status → Overview`
- [ ] Revisar logs del sistema: `logread -e error`
- [ ] Hacer backup del sistema
  - [ ] Guardar configuración: `sysupgrade -b /tmp/backup-config-salon-corona.tar.gz`
  - [ ] Guardar lista de paquetes: `opkg list-installed > /tmp/backup-opkg-salon-corona.txt`
  - [ ] Descargar respaldos: `scp -O root@salon-corona:/tmp/backup-*-salon-corona.* ~`
- [ ] Buscar actualizaciones: `owut check`
- [ ] Aplicar actualización: `owut upgrade`
- [ ] Buscar actualizaciones mayores: `owut versions`
- [ ] Revisar canales y congestión Wi-Fi: `Network → Wireless`
- [ ] Revisar reglas de firewall y redirecciones de puertos: `Network → Firewall`
- [ ] Revisar la vigencia del certificado de LuCI: `openssl s_client -connect salon-corona:443 </dev/null 2>/dev/null | openssl x509 -noout -enddate`
  - Se corre desde otra computadora de la `LAN`, porque el router no tiene `openssl`.
  - No se renueva solo. Si le quedan menos de 90 días, borrar `/etc/uhttpd.crt` y `/etc/uhttpd.key` y reiniciar con `/etc/init.d/uhttpd restart`, que genera otro.

## Pendientes

- [ ] Actualizar a OpenWrt 25
  - La imagen del GL-MT6000 está en el Firmware Selector de `## Referencias`.
  - [ ] Revisar la actualización: `owut check --version-to 25.12.4 --verbose`
  - [ ] Aplicar la actualización: `owut upgrade --version-to 25.12.4`
  - [ ] Cambiar la lista de paquetes de `## Mantenimiento` de `opkg list-installed` a `apk`
    - OpenWrt 25 reemplaza `opkg` por `apk`.
- [ ] Cambiar el SSID de la red Wi-Fi de la `DMZ`
  - El SSID actual se recicla para `GUEST`.
- [ ] Crear la zona `GUEST` para visitas
  - Segmento `192.168.8.0/24`, con un bridge `br-guest` sin puertos, su DHCP y una zona de firewall que rechace lo que va hacia otra zona, solo salga a `wan` y abra en el router solo ping, DHCP y DNS.
  - Usar el SSID actual de la `DMZ` con los clientes aislados entre sí.
- [ ] Limitar la salida a internet de la `DMZ`
  - Hoy la zona `dmz` reenvía sin restricciones a `wan`. La idea es limitar a los equipos de la `DMZ`, sobre todo en ancho de banda.
- [ ] Limitar la salida a internet de `SBC`
  - Hoy su tráfico llega por [savoy](../savoy/) a la zona `dmz` y sale sin restricciones a `wan`.
- [ ] Limitar la salida a internet de `VPS`
  - Hoy su tráfico llega por [la-faena](../la-faena/) a la zona `dmz` y sale sin restricciones a `wan`.
- [ ] Controlar por dispositivo la salida a internet de `IOT` y `MEDIA`
  - Hoy las zonas `iot` y `media` reenvían sin restricciones a `wan`. Hace falta saber qué servicios en la nube usa cada dispositivo, incluidas las integraciones de [barba-azul](../barba-azul/), para dejar pasar solo eso.
- [ ] Aislar entre sí los dispositivos de `IOT`
  - [barba-azul](../barba-azul/) entra a `IOT` por la misma Wi-Fi y habla directo con los dispositivos, así que el aislamiento también lo cortaría a él.
- [ ] Aislar entre sí los dispositivos de `MEDIA`
- [ ] Quitar el gateway sobrante de `lan`: `Network → Interfaces → lan → General Settings`
  - `network.lan.gateway` apunta a `192.168.100.1`, que no está en `br-lan`, así que el kernel no instala esa ruta y la ruta por omisión real sale por `wan`.

## Bitácora

### 2026-12-27 Tráfico entre la LAN y VMS y DNS de sus instancias

Desde la `LAN`, las conexiones hacia [el-regio](../../instances/el-regio/), la primera instancia de `VMS`, abrían pero no pasaban datos, y [el-regio](../../instances/el-regio/) no alcanzaba a los equipos de la `LAN`. Por la tailnet sí funcionaba. La ruta era asimétrica: los equipos de la `LAN` mandaban al router el tráfico hacia `VMS` y el router lo reenviaba a [covadonga](../covadonga/), pero las instancias responden directo por [covadonga](../covadonga/). El router veía solo la mitad de cada conexión, y `drop_invalid` la tiraba. La solución es que los equipos de la `LAN` vayan directo a `VMS` por [covadonga](../covadonga/), con una ruta estática los de IP fija y por DHCP los demás. Para los que no tengan la ruta, el router deja pasar ese tráfico sin seguimiento de conexiones, como respaldo.

- Se agregó a `/etc/config/dhcp` la opción 121 en la `LAN`, que entrega la ruta a `VMS` por [covadonga](../covadonga/) junto con la ruta por omisión por el router. [dhcp-probe.py](dhcp-probe.py), corrido desde [la-esperanza](../la-esperanza/), confirmó que la oferta la trae.

  ```bash
  uci add_list dhcp.lan.dhcp_option='121,192.168.5.0/24,192.168.1.5,0.0.0.0/0,192.168.1.1' && uci commit dhcp && service dnsmasq reload
  ```

- Como respaldo, se agregaron a `/etc/config/firewall` las reglas `NoTrack-LAN-VMS` y `NoTrack-VMS-LAN`, una por sentido entre `192.168.1.0/24` y `192.168.5.0/24`. `drop_invalid` sigue activo para todo lo demás.

  ```text
  config rule 'notrack_lan_vms'
  	option name 'NoTrack-LAN-VMS'
  	option src 'lan'
  	option family 'ipv4'
  	option proto 'all'
  	option src_ip '192.168.1.0/24'
  	option dest_ip '192.168.5.0/24'
  	option target 'NOTRACK'

  config rule 'notrack_vms_lan'
  	option name 'NoTrack-VMS-LAN'
  	option src 'lan'
  	option family 'ipv4'
  	option proto 'all'
  	option src_ip '192.168.5.0/24'
  	option dest_ip '192.168.1.0/24'
  	option target 'NOTRACK'
  ```

  ```bash
  uci commit firewall && service firewall reload
  ```

- `NoTrack-VMS-LAN` no ve tráfico: lo que va de `VMS` a la `LAN` sale directo por [covadonga](../covadonga/), sin pasar por el router.
- Se agregaron al DNS las instancias de `VMS`: [el-regio](../../instances/el-regio/) en `192.168.5.2` y [la-barata](../../instances/la-barata/) en `192.168.5.3`.

  ```bash
  uci add dhcp domain && uci set dhcp.@domain[-1].name='el-regio' && uci set dhcp.@domain[-1].ip='192.168.5.2' && uci add dhcp domain && uci set dhcp.@domain[-1].name='la-barata' && uci set dhcp.@domain[-1].ip='192.168.5.3' && uci commit dhcp && service dnsmasq reload
  ```

### 2026-12-25 Rutas, Wi-Fi, SSH, HTTPS, zona DMZ y nodos LoRa

- Se agregaron las rutas estáticas a `VMS` por [covadonga](../covadonga/) y a `VPS` por [la-faena](../la-faena/).
- Se normalizó la configuración de seguridad del Wi-Fi.
- Se fijaron los canales tras revisar la ocupación de cada radio y escanear 2.4 GHz:
  - 2.4 GHz pasó del canal 1 al 11. El 1 pasaba ocupado el 80% del tiempo, casi todo por redes ajenas, y en el escaneo de 78 redes el 11 tenía encima 11 redes fuertes, contra 20 del 1 y 19 del 6.
  - 5 GHz dejó el modo automático y quedó fijo en el 161, donde ya estaba, con 19% de ocupación y fuera de los canales DFS.
- Se apagaron `PasswordAuth` y `RootPasswordAuth` en dropbear, así que SSH solo acepta llave pública.
- Se activó `Redirect to HTTPS` en LuCI y se renovó su certificado autofirmado. El nuevo vence el 2028-01-27.
- La zona `guest` pasó a `dmz` en `network`, `dhcp`, `firewall` y `wireless`: la interfaz, el bridge `br-dmz`, la zona del firewall con sus reglas `Allow-Ping-DMZ`, `Allow-DHCP-DMZ` y `Allow-DNS-DMZ`, y la red Wi-Fi. El SSID, la clave y las IPs quedaron igual.
  - [savoy](../savoy/) no se reconectó al Wi-Fi tras el cambio: siguió creyéndose conectado al AP que se había reiniciado. Volvió al reiniciar la radio de 5 GHz con `wifi down radio1` y `wifi up radio1`.
- Las reservas DHCP de `IOT` cambiaron de nombre con las mismas IPs: la estación TinyGS pasó de `tinygs` a `la-pasita` y el nodo Meshtastic de `meshtastic` a `cuatro-veinte`.
- La regla `Allow-TinyGS-Savoy` abre el paso de [savoy](../savoy/) al puerto 80 de `la-pasita`, para el proxy de TinyGS que se va a migrar ahí.
