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
  - Página personal: [rabade.net](https://rabade.net)
  - Sitio de experimentos: [rabade.dev](https://rabade.dev)
  - Sitio pendiente: [rabade.com](https://rabade.com)
  - Sismo Alerta: [sismoalerta.mx](https://sismoalerta.mx)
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

- `/etc/nginx/nginx.conf`: configuración general de NGINX, modificada para aceptar solo TLS 1.2 y 1.3 y ocultar la versión.
- [nginx/sites-available/](nginx/sites-available/): un archivo por sitio, que en la instancia vive en `/etc/nginx/sites-available/` y se habilita con un enlace en `/etc/nginx/sites-enabled/`.
  - [homepage](nginx/sites-available/homepage): `rabade.net`, servido desde `~/www/homepage/public`.
  - [dev](nginx/sites-available/dev): `rabade.dev`, servido desde `~/dev`, con PHP y un `phpinfo.php` de diagnóstico.
  - [rabade](nginx/sites-available/rabade): `rabade.com`, servido desde `~/www/rabade`.
  - [sismoalerta](nginx/sites-available/sismoalerta): `sismoalerta.mx`, servido desde `~/www/sismoalerta`.
  - [fotoetnografiasdelapandemia](nginx/sites-available/fotoetnografiasdelapandemia): `fotoetnografiasdelapandemia.com`, servido desde `~/www/fotoetnografiasdelapandemia`, con PHP.
  - [opodsync](nginx/sites-available/opodsync): `ops.rabade.net`, servido desde `~/www/opodsync/server`, con PHP.
  - [reject](nginx/sites-available/reject): rechaza las visitas por IP o con un nombre desconocido.
- [nginx/snippets/https-redirect.conf](nginx/snippets/https-redirect.conf): atiende en el puerto `80` la validación de certbot, en `/var/www/html`, y manda lo demás a HTTPS. En la instancia vive en `/etc/nginx/snippets/`.
- `/etc/nginx/htpasswd`: usuario y contraseña de `phpinfo.php`.
- `/etc/php/8.2/fpm/pool.d/www.conf`: PHP-FPM, que escucha solo en `127.0.0.1:9000`.
- `/etc/letsencrypt/`: certificados de certbot, uno por dominio. `cli.ini` recarga NGINX al renovarlos.
- `/etc/systemd/resolved.conf.d/no-llmnr.conf`: desactiva LLMNR en systemd-resolved.
- `~/git/`: depósitos Git. El hook `homepage/hooks/post-receive` publica la página personal en `~/www/homepage`.
- `~/www/opodsync/server/data/config.local.php`: configuración de oPodSync.

## Mantenimiento

- [ ] Tareas comunes de Linux: [MAINTENANCE.md](../../MAINTENANCE.md#linux)
  - No aplican la revisión de `/etc/hosts` ni la verificación del DNS local: `balalaika` está fuera del homelab.
- [ ] Verificar estado de NGINX: `systemctl status nginx`
- [ ] Verificar estado de PHP-FPM: `systemctl status php8.2-fpm`
- [ ] Verificar que los sitios web respondan: `curl -sI https://<sitio>`
  - Cada sitio de `## Servicios` debe responder `200` con `Server: nginx`, sin versión.
- [ ] Revisar la vigencia de los certificados SSL: `certbot certificates`
- [ ] Probar la renovación de los certificados: `certbot renew --dry-run`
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

### 2026-12-31 NGINX, certbot y sismoalerta.mx

#### Configuración de NGINX y certbot

La configuración de NGINX y certbot se dejó con la misma estructura que en [bombay](../bombay/), después de respaldar la anterior. El respaldo contiene las llaves privadas de los certificados, así que al terminar se bajó a la laptop y se borró de `balalaika`:

```bash
sudo tar -C /etc -czf /root/nginx-letsencrypt-20261231.tar.gz nginx letsencrypt
```

- Las visitas por IP o con un nombre desconocido se rechazan. Antes caían en `rabade.com`, que por HTTP tampoco pasaba a HTTPS.
  ```bash
  sudo ln -s ../sites-available/reject /etc/nginx/sites-enabled/reject
  ```
- NGINX dejó de aceptar TLS 1.0 y 1.1 y de escuchar en IPv6, que la instancia no tiene.
  ```bash
  sudo sed -i -E 's/^(\s*)ssl_protocols .*/\1ssl_protocols TLSv1.2 TLSv1.3;/' /etc/nginx/nginx.conf
  sudo nginx -t && sudo systemctl reload nginx
  ```
- `phpinfo.php` en `rabade.dev` estaba abierto a todo internet, y ahora pide contraseña.
  ```bash
  h=$(openssl passwd -6)
  sudo install -m 640 -g www-data /dev/null /etc/nginx/htpasswd
  echo "<usuario>:$h" | sudo tee /etc/nginx/htpasswd >/dev/null
  ```
- El home pasó a `711` con `chmod 711 ~`, para que los demás usuarios no puedan listarlo.
- Certbot valida todos los dominios en `/var/www/html`, ya no en la carpeta de cada sitio.
  ```bash
  sudo sh -c "sed -i -E 's#= /home/manuel/[^,]*#= /var/www/html#' /etc/letsencrypt/renewal/*.conf"
  ```
- Se quitaron los bloques de `rabade.mx` y su certificado, porque el dominio pasó a [bombay](../bombay/).
  ```bash
  sudo certbot delete --non-interactive --cert-name rabade.mx
  ```

Los sitios respondieron igual que antes del cambio, AntennaPod volvió a sincronizar con oPodSync y el ensayo de renovación pasó con los cinco certificados que quedaron.

#### Sitio de Sismo Alerta

Se agregó `sismoalerta.mx`, con una página que redirige a su depósito en GitHub, igual que la de `rabade.dev`:

```bash
mkdir ~/www/sismoalerta
sed 's#github.com/manuel-rabade#github.com/manuel-rabade/sismo_alerta#g' ~/dev/index.html > ~/www/sismoalerta/index.html
```

NGINX rechaza los dominios que no conoce y no carga un sitio sin su certificado, así que primero se habilitó [sismoalerta](nginx/sites-available/sismoalerta) solo con el bloque del puerto `80`. Con el certificado listo se copió el archivo completo y se recargó NGINX:

```bash
sudo ln -s ../sites-available/sismoalerta /etc/nginx/sites-enabled/sismoalerta
sudo nginx -t && sudo systemctl reload nginx
sudo certbot certonly --non-interactive --webroot -w /var/www/html -d sismoalerta.mx
sudo nginx -t && sudo systemctl reload nginx
```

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
