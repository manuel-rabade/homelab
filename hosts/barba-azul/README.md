# barba-azul

- Propósito: Hub IoT
- Hardware: [Raspberry Pi 5](https://www.raspberrypi.com/products/raspberry-pi-5/)
  - Broadcom BCM2712 (Cortex-A76 quad-core 2.4 GHz)
  - 8 GB LPDDR4X RAM
  - 128 GB microSDXC [Samsung PRO Endurance](https://www.samsung.com/us/computing/memory-storage/memory-cards/pro-endurance-adapter-microsdxc-128gb-mb-mj128ka-am/)
  - Ethernet 1G
  - Wi-Fi 802.11ac
- OS: [Home Assistant OS](https://www.home-assistant.io) 18
- Redes:
  - `LAN` 192.168.1.4
  - `IOT` 192.168.3.3

## Servicios

- Plataforma de automatización del hogar.
- Integra y controla dispositivos IoT.
- Servidor API para que otros equipos operen dispositivos IoT.
  - [el-respiro](../el-respiro/): enciende y apaga el enchufe de su disco externo con [backup-usb](../el-respiro/backup-usb).
- Terminal web con la app `Terminal & SSH`, sin exponer SSH en la red.

## Referencias

- [Marketplace](https://www.home-assistant.io/integrations/marketplace/): tienda de integraciones de la comunidad, integrada en Home Assistant desde 2026.11 en lugar de HACS.
- [hassio-ecoflow-cloud](https://github.com/tolwi/hassio-ecoflow-cloud): integración para monitorear y controlar la DELTA 3 por medio de la nube de EcoFlow.
- [REST API](https://developers.home-assistant.io/docs/api/rest/): API HTTP de Home Assistant para operar Home Assistant desde otros equipos.

## Archivos de configuración y scripts

- `/ssl/barba-azul.crt` y `/ssl/barba-azul.key`: certificado autofirmado de la interfaz web y su llave, configurados en `Settings → System → Network → HTTP server`. [el-respiro](../el-respiro/) tiene una copia del certificado para [backup-usb](../el-respiro/backup-usb).

## Mantenimiento

- [ ] Revisar las notificaciones en `Notifications` de la barra lateral
  - Investigar cada una y después limpiarlas con `Dismiss all`.
- [ ] Revisar `Repairs` y `Logs` en `Settings → System`
- [ ] Revisar uso de disco: `Settings → System → Storage`
  - La base de datos (`Home Assistant` en la barra) debe seguir en cientos de MB; si crece a varios GB, revisar qué guarda el `recorder`.
- [ ] Verificar copias de seguridad automáticas: `Settings → System → Backups`
  - Debe decir `Backed up`, con la última copia automática de menos de 24 horas y guardada en `2 locations`: la microSD y `Off-site backups` de `Home Assistant Link`.
- [ ] Aplicar actualizaciones de integraciones, Core, apps y OS: `Settings → System → Updates`
  - Actualizar primero las integraciones de `Marketplace`, que se cargan con el reinicio de Core; después Core, las apps y al final OS, que reinicia el host.
  - Cuando Core salta varias versiones, leer antes la sección de cambios incompatibles de cada versión en `Read release announcement`.
  - Dejar activado `Automatic backup before update`.
  - OS puede pedir una versión intermedia (de 18.1 hubo que pasar por 18.3 para llegar a 18.5); después de reiniciar, volver a `Updates` hasta que no quede ninguna.
- [ ] Revisar que la conexión remota siga activa: `Settings → Home Assistant Link → Remote access` en `On`
- [ ] Revisar entidades no disponibles: `Settings → Devices & services → Entities` con `Filters → Status → Unavailable`
- [ ] Revisar sesiones y tokens: `Profile → Security`
  - `Refresh tokens` solo debe tener sesiones conocidas, y `Long-lived access tokens` solo el de [el-respiro](../el-respiro/), usado por última vez en el respaldo del jueves.
- [ ] Revisar la vigencia del certificado: `openssl x509 -in /ssl/barba-azul.crt -noout -enddate`
  - Se corre en `Terminal`, después de instalar `openssl` con `apk add openssl`.
  - No se renueva solo. Si le quedan menos de 90 días, repetir los comandos de la [Bitácora del 2026-12-26](#2026-12-26-interfaz-web-solo-por-https), reiniciar Home Assistant y copiar el certificado nuevo a `~/.ha-cert.pem` en [el-respiro](../el-respiro/), o `backup-usb` deja de prender el disco.

## Pendientes

- [ ] Probar un mensaje de voz en las bocinas de Google
  - Con HTTPS activo deben recibir el audio por la URL de `Home Assistant Link`.
- [ ] Revisar a detalle las capacidades de los dispositivos en Home Assistant
- [ ] Guardar las copias de seguridad también en [el-respiro](../el-respiro/)
  - Hoy se guardan en la microSD y en `Off-site backups` de `Home Assistant Link`, que conserva solo la más reciente.
  - Home Assistant puede montar una carpeta SMB del NAS con `Settings → System → Storage → Add network storage`, con uso `Backup`, y agregarla como ubicación en `Settings → System → Backups → Configure backup settings`.
- [ ] Resolver la ruta directa a `VMS`
  - Home Assistant OS no tiene rutas estáticas persistentes, así que el tráfico hacia `VMS` pasa por [salon-corona](../salon-corona/) gracias al NOTRACK.
  - Opciones posibles:
    - `nmcli` en el host: no está soportado, y según el foro la ruta se pierde al reiniciar o al cambiar la red desde la interfaz.
    - Un add-on que agregue la ruta al arrancar: depende de un add-on de terceros y a veces falla.
    - DHCP con IP reservada: recibiría la ruta por la opción 121 de [salon-corona](../salon-corona/), pero la `LAN` deja de tener IP fija.
    - Quedarse con el NOTRACK: no requiere nada más.
- [ ] Conectar Home Assistant a Ollama en [el-regio](../../instances/el-regio/)
  - Antes, pedir una llave en Ollama y escoger el modelo rápido, que son pendientes de [el-regio](../../instances/el-regio/).
  - En `Settings → Devices & services → Add Integration → Ollama`, usar la URL `http://el-regio.homelab:11434` y la llave de Home Assistant.
  - En `Add conversation agent`, poner el `.md` de contexto en `Instructions`, elegir `Device control` en `AI tools` y dejar apagado `Think before responding`.
  - Exponer a Assist solo un par de luces al principio, y dejar fuera la bomba, los calentadores y el enchufe del disco de respaldo.

## Bitácora

### 2026-12-26 Interfaz web solo por HTTPS

Se creó un certificado autofirmado en `Terminal`:

```bash
apk add openssl
openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:prime256v1 -nodes \
  -days 825 -subj "/CN=barba-azul" \
  -addext "subjectAltName=DNS:barba-azul,DNS:barba-azul.homelab,DNS:localhost,IP:192.168.1.4" \
  -keyout /ssl/barba-azul.key -out /ssl/barba-azul.crt
chmod 600 /ssl/barba-azul.key
```

- Se configuró en `Settings → System → Network → HTTP server`, y el `8123` dejó de responder por HTTP. Vence el 2029-03-30.
- En `Home Assistant URL`, la URL de `Local network` pasó de `Automatic` a `https://barba-azul:8123`, porque el modo automático no funciona con un certificado propio.
- [backup-usb](../el-respiro/backup-usb) de [el-respiro](../el-respiro/) ahora llama a la API por HTTPS.

### 2026-12-19 Mantenimiento y actualización a 2026.12

Primer pase de mantenimiento completo, ya con la interfaz en inglés. Home Assistant venía de 2026.7.1 y tenía un aviso en `Repairs` por una vulnerabilidad de `orjson`, por la que Nabu Casa había cortado `Remote access` seis días antes.

1. EcoFlowCloud quedó en 1.8.1. Una caída de internet cortó la primera descarga y al reintentar HACS bajó la versión más reciente. Desde 1.8.0 el nivel de batería se lee de `soc` en lugar de `cmsBattSoc`; la DELTA 3 siguió reportando bien.
2. Core pasó de 2026.7.1 a 2026.12.3, que reemplaza `orjson` por `meteorjson` y resolvió el aviso. Con el salto llegaron dos cambios de 2026.11 y 2026.12: HACS se migró solo a `Marketplace`, dentro de `Settings`, y Home Assistant Cloud pasó a llamarse `Home Assistant Link`. `Remote access` volvió a `On` sin intervención.
3. `Terminal & SSH` pasó a 10.6.0.
4. OS pasó de 18.1 a 18.5 en dos pasos. El canal estable obliga a pasar por 18.3 (`hassos-upgrade` en `stable.json`), y cada instalación necesitó el `Reboot` manual de la tarjeta de la actualización. El segundo paso terminó el 2026-12-20.

Se activó la autenticación de dos factores con `Authenticator app`. Después del reinicio, el token de [el-respiro](../el-respiro/) respondió `API running.` y `switch.hdd_backup` siguió disponible.

### 2026-07-20 Monitoreo de la estación EcoFlow

Para monitorear y controlar la DELTA 3 Classic desde Home Assistant se instalaron HACS y la integración EcoFlow Cloud.

1. HACS se instaló con la aplicación `Get HACS` del listado oficial de Home Assistant, con la configuración básica.
2. `hassio-ecoflow-cloud` se instaló por medio de HACS y se agregó un dispositivo EcoFlow en el modo `private_api`, que por el momento es el único que soporta la DELTA 3.
