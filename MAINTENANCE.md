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

- [ ] Revisar uso de disco: `df -h -x tmpfs -x devtmpfs -x overlay`
- [ ] Actualizar dotfiles (`root` y `manuel`): `git -C ~ pull`
- [ ] Actualizar paquetes: `apt update && apt full-upgrade && apt autoremove`
- [ ] Reiniciar: `reboot`
