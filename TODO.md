```
 _____    ___
|_   _|__|   \ ___
  | |/ _ \ |) / _ \
  |_|\___/___/\___/
```

Pendientes de mejora para el homelab, más o menos en orden de prioridad. Nada de esto tiene fecha; se toma de aquí cuando haya tiempo.

- [ ] Terminar el DNS local y el de Tailscale
  - El lado de la `LAN` ya funciona: `salon-corona` resuelve todos los hosts con `homelab`, y `la-esperanza` lo usa desde el 2026-12-19, con el DNS de Tailscale como secundario para el dominio de la tailnet.
  - [ ] Revisar que los demás hosts Linux resuelvan los nombres cortos igual
  - [ ] Resolver los nombres de la `LAN` desde la tailnet
    - Con una ruta de split DNS para `homelab` hacia `salon-corona` y un subnet router para la `LAN`.
- [ ] Actualizar `dux-de-venecia` y `balalaika` a Debian 13 (trixie)
  - Debian 12 dejó el soporte de seguridad regular en julio de 2026 y solo tiene LTS hasta el 2028-06-30. El resto de los hosts Debian ya están en trixie.
- [ ] Darle al mantenimiento una cadencia y un registro
  - El registro de cada pasada iría en un `LOG.md` propio, no en la Bitácora. Más adelante ese archivo también podría recibir la tabla de Bitácora del README cuando crezca demasiado, en una sección aparte.
- [ ] Centralizar los respaldos y tener una copia fuera de casa
  - Automatizar el respaldo de las demás computadoras hacia `el-respiro`, empezando por los de `salon-corona`, que hoy se bajan a mano a `~`.
  - El RAID 1 de `el-respiro` es disponibilidad, no respaldo: mantener el disco externo de 16 TB como copia sincronizada y tener otra fuera de casa (`balalaika` o un bucket en la nube) para los datos irremplazables (3-2-1).
- [ ] Versionar los archivos de configuración, no solo sus rutas
  - Las páginas de host documentan rutas como `/etc/netplan` en `savoy` y `la-esperanza` o las rutas estáticas de `salon-corona`, pero los archivos solo viven en los equipos. Traerlos a la carpeta `hosts/hostname/` de cada uno, limpios según `## Public repository`, y listarlos en `## Archivos de configuración y scripts`.
  - Antes de traer el primero, correr gitleaks sobre todo el historial del depósito y considerar dejarlo en CI, como respaldo de la revisión de `## Public repository` de [AGENTS.md](AGENTS.md).
- [ ] Agregar monitoreo ligero y alertas
  - Solo `dux-de-venecia` corre phpSysInfo. Uptime Kuma (en `barba-azul` o `la-esperanza`) o pings desde Home Assistant avisarían de un host caído, un disco lleno en el NAS o un certificado por vencer en `balalaika` antes del siguiente mantenimiento.
- [ ] Escribir notas de recuperación por host
  - Un "cómo reconstruir" corto por host, o las configuraciones en el depósito más un script de arranque, para que una SD o una placa muerta se restaure rápido, sobre todo en `savoy`, `dux-de-venecia` y `salon-corona`.
- [ ] Evaluar migrar `el-respiro` de QTS a TrueNAS Community Edition
  - QTS queda intacto en la flash interna y TrueNAS arranca desde un disco propio (un SSD por USB o un slot M.2 libre), así que el cambio se revierte con el orden de arranque del BIOS.
  - El RAID 1 de QTS (mdadm y LVM) no sirve para ZFS: hay que borrar los dos discos de 16 TB y volver a copiar todo, con el disco externo como única copia mientras tanto, salvo que antes exista la copia fuera de casa del punto de respaldos.
  - Lo que depende de QTS, como [backup-usb](hosts/el-respiro/backup-usb) con HBS y Notification Center, se reimplementa; las instantáneas, las pruebas SMART programadas y las alertas vienen integradas.
  - [ ] Investigar si alguien ya instaló TrueNAS en un TS-253E
    - También en modelos con el mismo hardware. Interesan sobre todo los problemas con el ventilador y los LEDs del frente.
- [ ] Evaluar conectar `barba-azul` a `IOT` por una VLAN y filtrar lo que le llega
  - Hoy entra a `IOT` por Wi-Fi. Una VLAN etiquetada desde `salon-corona` le daría su IP de `IOT` por cable (`ha network vlan`) y permitiría apagar el Wi-Fi.
  - La VLAN sola no filtra: `barba-azul` seguiría en el mismo segmento que los dispositivos y ese tráfico pasa por el bridge de `IOT`, no por el firewall de zonas. Para filtrarlo hay que agregar reglas de bridge en nftables, o sacarlo a un segmento propio ruteado hacia `IOT`, a costa del descubrimiento por broadcast (mDNS, SSDP) de integraciones como Wemo, Kasa y WiZ.
  - Con el filtro, el puerto 22 de la app `Terminal & SSH` podría abrirse sin quedar expuesto a `IOT`.
  - [ ] Revisar que el camino de `salon-corona` a `barba-azul` deje pasar tramas con VLAN etiquetada
- [ ] Evaluar una eGPU para `covadonga` por el puerto OCuLink
- [ ] Evaluar un CDN frente a `balalaika`
