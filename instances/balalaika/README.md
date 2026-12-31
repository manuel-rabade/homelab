# balalaika

- Propósito: Servidor público
- Hipervisor: [Google Cloud](https://cloud.google.com)
- Tipo: VM (`e2-micro`)
- Recursos:
  - 2 vCPU (compartidos)
  - 1 GB RAM
  - 30 GB en `/` (HDD, `pd-standard`)
- OS: [Debian](https://www.debian.org) 12 (bookworm)
- Redes:
  - `WAN` 34.67.134.108
  - `VPN` tailnet

## Servicios

- Hospeda sitios web.
  - Página personal: [rabade.net](https://rabade.net) y [rabade.mx](https://rabade.mx)
  - Sitio de experimentos: [rabade.dev](https://rabade.dev)
  - Sitio pendiente: [rabade.com](https://rabade.com)
  - Fotoetnografías de la pandemia: [fotoetnografiasdelapandemia.com](https://fotoetnografiasdelapandemia.com)
- Servidor de [oPodSync](https://ops.rabade.net) para sincronizar mi historial de podcasts escuchados en AntennaPod.
- Aloja depósitos Git personales.
- Nodo de Tailscale en la tailnet del homelab (`VPN`), con `tag:public`.
  - Solo los equipos de los usuarios de la tailnet le abren conexiones, `balalaika` no alcanza ningún equipo ni subred del homelab.
  - SSH, y con él git, solo entra por la tailnet: el firewall de Google Cloud deja el puerto 22 abierto únicamente a IAP (`35.235.240.0/20`), como entrada de emergencia desde la consola.

## Referencias

- [oPodSync](https://github.com/kd2org/opodsync): servidor de sincronización de podcasts compatible con gPodder.
- [AntennaPod](https://antennapod.org): app de podcasts para Android que sincroniza con oPodSync.
- [Tailscale tags](https://tailscale.com/kb/1068/tags): cómo un nodo con tag queda fuera de las reglas de los usuarios.
- [IAP TCP forwarding](https://cloud.google.com/iap/docs/using-tcp-forwarding): la entrada SSH de emergencia desde la consola de Google Cloud.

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
- [ ] Revisar la versión de oPodSync: `git -C ~/www/opodsync describe --tags`
  - Compararla con la última de [oPodSync tags](https://github.com/kd2org/opodsync/tags); si hay una nueva, seguir los pasos de [MAINTENANCE.md](../../MAINTENANCE.md#versiones-nuevas).
  - Sus notas están en [CHANGES.md](https://github.com/kd2org/opodsync/blob/main/CHANGES.md).
  - [ ] Actualizar oPodSync
    - Copia la base de datos a `~/opodsync.sqlite` y cambia el código a la versión nueva:

      ```bash
      v=<version>
      cd ~/www/opodsync
      sqlite3 -readonly server/data/data.sqlite ".backup $HOME/opodsync.sqlite" &&
        git fetch --tags &&
        git checkout "$v"
      ```

    - Si la versión nueva falla, regresar a la anterior con `git checkout` y, si migró la base, reponer `~/opodsync.sqlite`.
- [ ] Verificar que AntennaPod sincronice con oPodSync: `sqlite3 -readonly /home/manuel/www/opodsync/server/data/data.sqlite "SELECT datetime(max(changed), 'unixepoch', 'localtime') FROM episodes_actions"`
  - Antes, reproducir unos segundos de un episodio en AntennaPod y forzar la sincronización desde la app. La fecha que devuelve la consulta debe ser la de esa reproducción.
  - Si no aparece, buscar la petición en el log con `grep -i antennapod /var/log/nginx/opodsync.access.log`: un `POST /api/2/episodes` con `200` que no llegó a la base apunta a oPodSync, y si no hay petición, a la app.
- [ ] Verificar estado de Tailscale: `tailscale status`
  - La línea de `balalaika` debe mostrar `tagged-devices` como dueño, no un usuario.

## Pendientes

- [ ] Rotar los logs de oPodSync
  - `~/www/opodsync/server/data/debug.log` crece sin límite y ya pesa más de 10 MB; no tiene regla en `/etc/logrotate.d/`.

## Bitácora

### 2026-12-26 Conexión a la tailnet del homelab

Se instaló Tailscale desde su depósito oficial y `balalaika` entró a la tailnet con `tag:public`, sin su DNS:

```bash
sudo tailscale up --advertise-tags=tag:public --accept-dns=false
```

Desde `balalaika` no responden los nodos de la tailnet ni `DMZ`, `VMS` y `SBC`, que sí responden desde la laptop. Los remotes de git pasaron de `rabade.net` a `balalaika`.

#### Política de acceso de la tailnet

Antes del alta se cambió la política en la consola de Tailscale (`Access controls → JSON editor`). La regla de por defecto dejaba abrir conexiones a cualquier equipo (`"src": ["*"]`); ahora solo a los equipos de los usuarios (`autogroup:member`), así que un nodo con tag no alcanza nada. `tagOwners` declara `tag:public` y solo un administrador lo asigna. `tests` son pruebas que la consola corre al guardar: desde `tag:public` no se llega a [el-respiro](../../hosts/el-respiro/) por la tailnet, a Home Assistant en [barba-azul](../../hosts/barba-azul/) ni a `DMZ`, `VMS`, `SBC` o `VPS`. La sección `ssh` quedó como estaba:

```jsonc
{
	"tagOwners": {"tag:public": ["autogroup:admin"]},
	"grants": [{"src": ["autogroup:member"], "dst": ["*"], "ip": ["*"]}],
	"hosts": {"el-respiro": "<ip-tailnet>"},
	"tests": [{
		"src": "tag:public",
		"deny": [
			"el-respiro:445", "192.168.1.4:8123", "192.168.2.1:53",
			"192.168.5.1:8006", "192.168.6.1:22", "192.168.7.1:8006",
		],
	}],
}
```

#### Firewall de Google Cloud

Se creó `default-allow-ssh-iap`, que abre el puerto 22 solo al rango de IAP para entrar desde la consola si falla Tailscale, y se borró `default-allow-ssh`, que lo abría a todo internet:

```bash
gcloud compute firewall-rules create default-allow-ssh-iap \
  --network=default --direction=INGRESS --priority=1000 \
  --source-ranges=35.235.240.0/20 --allow=tcp:22 \
  --description="SSH only through IAP (Google Cloud console)"
gcloud compute firewall-rules delete default-allow-ssh --quiet
```

### 2026-12-19 Mantenimiento y ajustes de seguridad

Primer pase completo de [MAINTENANCE.md](../../MAINTENANCE.md#linux). `balalaika` llevaba encendida desde el 2026-07-05 con el kernel 6.1.0-50: en ese tiempo `unattended-upgrades` instaló nueve kernels nuevos, del 6.1.0-51 al 6.1.0-59, pero ninguno corrió hasta este reinicio, que arrancó con el 6.1.0-59.

- `apt upgrade` actualizó seis paquetes de Google Cloud, entre ellos `google-guest-agent` y `google-cloud-cli`; los de PHP 8.2 ya los había subido `unattended-upgrades` esa mañana.
- `apt-get purge ~c` purgó 39 kernels viejos que `unattended-upgrades` había quitado sin purgar y que solo dejaban configuración (`rc`). Quedan el 6.1.0-50 y el 6.1.0-59.
- En `/var/log/nginx/opodsync.access.log` se confirmó que AntennaPod sigue sincronizando.

#### Sitio por omisión de NGINX

El sitio `default` de Debian respondía en la IP con `Welcome to nginx!`, y por HTTPS la IP caía en el primer sitio que cargaba NGINX. Se deshabilitó `default` y `rabade.com` quedó como `default_server` en los puertos 80 y 443, así que una visita por IP llega a ese sitio:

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
