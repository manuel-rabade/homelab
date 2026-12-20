# balalaika

- Propósito: Servidor público
- Proveedor: [Google Cloud](https://cloud.google.com)
- Instancia: `e2-micro`
- OS: [Debian](https://www.debian.org) 12 (bookworm)
- IP: 34.67.134.108

## Servicios

- Hospeda sitios web.
  - Página personal: [rabade.net](https://rabade.net) y [rabade.mx](https://rabade.mx)
  - Sitio de experimentos: [rabade.dev](https://rabade.dev)
  - Sitio pendiente: [rabade.com](https://rabade.com)
  - Fotoetnografías de la pandemia: [fotoetnografiasdelapandemia.com](https://fotoetnografiasdelapandemia.com)
- Servidor de [oPodSync](https://ops.rabade.net) para sincronizar mi historial de podcasts escuchados en AntennaPod.
- Aloja depósitos Git personales.

## Referencias

- [oPodSync](https://github.com/kd2org/opodsync)
- [AntennaPod](https://antennapod.org)

## Archivos de configuración y scripts

- `/etc/nginx/nginx.conf`: configuración general de NGINX.
- `/etc/nginx/sites-available/`: una configuración por dominio, habilitada con un enlace en `/etc/nginx/sites-enabled/`; la de `rabade.net` incluye la redirección de `rabade.mx`, y `rabade.com` es el sitio por omisión.
- `/etc/letsencrypt/`: certificados de certbot.
- `/etc/systemd/resolved.conf.d/no-llmnr.conf`: desactiva LLMNR en systemd-resolved.
- `~/www/opodsync/server/data/config.local.php`: configuración de oPodSync.

## Mantenimiento

- [ ] Tareas comunes de Linux: [MAINTENANCE.md](../../MAINTENANCE.md#linux)
  - No aplican la revisión de `/etc/hosts` ni la verificación del DNS local: `balalaika` está fuera del homelab.
- [ ] Verificar estado de NGINX: `systemctl status nginx`
- [ ] Revisar la vigencia de los certificados SSL: `certbot certificates`
- [ ] Verificar que los sitios web respondan: `curl -sI https://<sitio>`
  - Cada sitio de `## Servicios` debe responder `200` con `Server: nginx`, sin versión; `rabade.mx` responde `302` hacia `rabade.net`.
- [ ] Verificar que AntennaPod sincronice con oPodSync: `sqlite3 -readonly /home/manuel/www/opodsync/server/data/data.sqlite "SELECT datetime(max(changed), 'unixepoch', 'localtime') FROM episodes_actions"`
  - Antes, reproducir unos segundos de un episodio en AntennaPod y forzar la sincronización desde la app. La fecha que devuelve la consulta debe ser la de esa reproducción.
  - Si no aparece, buscar la petición en el log con `grep -i antennapod /var/log/nginx/opodsync.access.log`: un `POST /api/2/episodes` con `200` que no llegó a la base apunta a oPodSync, y si no hay petición, a la app.

## Pendientes

- [ ] Conectar a tailnet `VPN`
  - Es un servidor expuesto a internet: conectarlo con ACLs de Tailscale que limiten a qué nodos del homelab puede llegar.
  - Al conectarlo, cerrar el puerto 22 a internet en el firewall de Google Cloud, para que SSH y git queden solo por la tailnet.
- [ ] Rotar los logs de oPodSync
  - `~/www/opodsync/server/data/debug.log` crece sin límite y ya pesa más de 10 MB; no tiene regla en `/etc/logrotate.d/`.

## Bitácora

### 2026-12-19 Mantenimiento y ajustes de seguridad

Primer pase completo de [MAINTENANCE.md](../../MAINTENANCE.md#linux). `balalaika` llevaba encendida desde el 2026-07-05 con el kernel 6.1.0-50: en ese tiempo `unattended-upgrades` instaló nueve kernels nuevos, del 6.1.0-51 al 6.1.0-59, pero ninguno corrió hasta este reinicio, que arrancó con el 6.1.0-59.

- `apt upgrade` actualizó seis paquetes de Google Cloud, entre ellos `google-guest-agent` y `google-cloud-cli`; los de PHP 8.2 ya los había subido `unattended-upgrades` esa mañana.
- `apt-get purge ~c` purgó 39 kernels viejos que `unattended-upgrades` había quitado sin purgar y que solo dejaban configuración (`rc`). Quedan el 6.1.0-50 y el 6.1.0-59.
- En `/var/log/nginx/opodsync.access.log` se confirmó que AntennaPod sigue sincronizando.

#### Sitio por omisión de NGINX

El sitio `default` de Debian respondía en la IP con `Welcome to nginx!`, y por HTTPS la IP caía en el primer sitio que cargaba NGINX. Al día siguiente se deshabilitó `default` y `rabade.com` quedó como `default_server` en los puertos 80 y 443, así que una visita por IP llega a ese sitio:

```bash
sudo rm /etc/nginx/sites-enabled/default
sudo sed -i -E 's/^(\s*listen (\[::\]:)?(80|443 ssl));/\1 default_server;/' /etc/nginx/sites-available/rabade
sudo nginx -t && sudo systemctl reload nginx
```

#### LLMNR

systemd-resolved escuchaba LLMNR en `0.0.0.0:5355`, que no sirve en una VM en la nube. Se apagó en un archivo aparte para no tocar `/etc/systemd/resolved.conf.d/gce-resolved.conf`, que instala Google:

```bash
printf '[Resolve]\nLLMNR=no\n' | sudo tee /etc/systemd/resolved.conf.d/no-llmnr.conf
sudo systemctl restart systemd-resolved
```

`resolvectl status` sigue mostrando `+LLMNR` en la interfaz, pero manda el ajuste global y el puerto 5355 ya no escucha.

#### oPodSync

oPodSync tenía `ERRORS_SHOW = true` en `~/www/opodsync/server/data/config.local.php`, así que un error en la página le mostraba al visitante rutas del servidor y fragmentos del código. Se cambió a `false` y los errores siguen quedando en `error.log`.
