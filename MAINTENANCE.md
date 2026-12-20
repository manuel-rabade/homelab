```
                 _       _
                (_)     | |
 _ __ ___   __ _ _ _ __ | |_ ___ _ __   __ _ _ __   ___ ___
| '_ ` _ \ / _` | | '_ \| __/ _ \ '_ \ / _` | '_ \ / __/ _ \
| | | | | | (_| | | | | | ||  __/ | | | (_| | | | | (_|  __/
|_| |_| |_|\__,_|_|_| |_|\__\___|_| |_|\__,_|_| |_|\___\___|
```

Tareas de mantenimiento comunes a varios hosts. Las tareas propias de cada host están en la sección `## Mantenimiento` de su página, que enlaza aquí las que le aplican.

## Linux

Aplica a [la-esperanza](hosts/la-esperanza/), [savoy](hosts/savoy/), [dux-de-venecia](hosts/dux-de-venecia/) y [balalaika](cloud/balalaika/). Las excepciones se anotan en la página de cada host.

- [ ] Revisar servicios caídos y errores antes de empezar: `systemctl --failed`, `systemctl --user --failed` y `journalctl -b -p err`
- [ ] Revisar uso de disco: `df -h -x tmpfs -x devtmpfs -x overlay`
- [ ] Actualizar dotfiles (`root` y `manuel`): `git -C ~ pull`
- [ ] Actualizar paquetes: `apt update && apt full-upgrade && apt autoremove`
- [ ] Reiniciar: `reboot`
- [ ] Revisar que el arranque esté limpio: `systemctl --failed`, `systemctl --user --failed` y `journalctl -b -p warning`
- [ ] Revisar que `/etc/hosts` tenga solo la plantilla estándar: `cat /etc/hosts`
  - Debe tener `localhost` en `127.0.0.1`, el propio host en `127.0.1.1` como `<hostname>.homelab <hostname>` y las líneas de IPv6 de Debian; los demás equipos se resuelven por el DNS de `salon-corona`.
- [ ] Verificar que el DNS local resuelva nombres cortos: `getent hosts salon-corona`
  - Debe responder con `salon-corona.homelab`; si no, revisar que `homelab` esté como dominio de búsqueda.
