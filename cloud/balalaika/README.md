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

Nada por ahora.

## Mantenimiento

- [ ] Tareas comunes de Linux: [MAINTENANCE.md](../../MAINTENANCE.md#linux)
  - No aplican la revisión de `/etc/hosts` ni la verificación del DNS local: `balalaika` está fuera del homelab.
- [ ] Verificar estado de NGINX: `systemctl status nginx`
- [ ] Revisar la vigencia de los certificados SSL: `certbot certificates`
- [ ] Verificar que los sitios web respondan correctamente
- [ ] Verificar que AntennaPod sincronice con oPodSync

## Pendientes

- [ ] Conectar a tailnet `VPN`
  - Es un servidor expuesto a internet: conectarlo con ACLs de Tailscale que limiten a qué nodos del homelab puede llegar.
- [ ] Rotar los logs de oPodSync
  - `~/www/opodsync/server/data/debug.log` crece sin límite y ya pesa más de 10 MB; no tiene regla en `/etc/logrotate.d/`.

## Bitácora

Nada por ahora.
