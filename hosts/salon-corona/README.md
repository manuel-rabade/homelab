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
  - `GUEST` 192.168.2.1
  - `IOT` 192.168.3.1
  - `MEDIA` 192.168.4.1

## Servicios

- Router principal y punto de acceso inalámbrico.
- Aplica segmentación, enrutamiento y políticas de firewall entre las zonas de red.
- Servidor DHCP de las redes `LAN`, `GUEST`, `IOT` y `MEDIA`.
- Servidor DNS de todas las redes, incluida `SBC`, con los hosts locales bajo el dominio `homelab`.

## Referencias

- [[OpenWrt Wiki] GL.iNet GL-MT6000](https://openwrt.org/toh/gl.inet/gl-mt6000)
- [OpenWrt Firmware Selector](https://firmware-selector.openwrt.org/?target=mediatek%2Ffilogic&id=glinet_gl-mt6000): imágenes de OpenWrt para el GL-MT6000.

## Archivos de configuración y scripts

- `/etc/config/network`: interfaces de red, con la ruta estática a `192.168.6.0/24` por medio de [savoy](../savoy/), que se edita en `Network → Routing`.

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

## Pendientes

- [ ] Actualizar a OpenWrt 25
  - La imagen del GL-MT6000 está en el Firmware Selector de `## Referencias`.
  - [ ] Revisar la actualización: `owut check --version-to 25.12.4 --verbose`
  - [ ] Aplicar la actualización: `owut upgrade --version-to 25.12.4`
- [ ] Abrir el paso de `savoy` a la estación TinyGS en `IOT`
  - Lo necesita el proxy de TinyGS que se va a migrar a [savoy](../savoy/).

## Bitácora

Nada por ahora.
