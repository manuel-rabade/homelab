```
                 _       _
                (_)     | |
 _ __ ___   __ _ _ _ __ | |_ ___ _ __   __ _ _ __   ___ ___
| '_ ` _ \ / _` | | '_ \| __/ _ \ '_ \ / _` | '_ \ / __/ _ \
| | | | | | (_| | | | | | ||  __/ | | | (_| | | | | (_|  __/
|_| |_| |_|\__,_|_|_| |_|\__\___|_| |_|\__,_|_| |_|\___\___|
```

Tareas de mantenimiento comunes a varios equipos. Las tareas propias de cada equipo están en la sección `## Mantenimiento` de su página, que enlaza aquí las que le aplican.

## Equipos e instancias

Rutina base, según el tipo de equipo.

### Linux

Aplica a [la-esperanza](hosts/la-esperanza/), [savoy](hosts/savoy/), [dux-de-venecia](hosts/dux-de-venecia/), [balalaika](instances/balalaika/), [bombay](instances/bombay/) y [el-jacalito](instances/el-jacalito/). Las excepciones se anotan en la página de cada equipo.

- [ ] Revisar servicios caídos y errores antes de empezar: `systemctl --failed`, `systemctl --user --failed` y `journalctl -b -p err`
- [ ] Revisar uso de disco: `df -h -x tmpfs -x devtmpfs -x overlay -x efivarfs`
- [ ] Actualizar dotfiles (`root` y `manuel`): `git -C ~ pull`
- [ ] Actualizar paquetes: `apt update && apt full-upgrade && apt autoremove`
- [ ] Reiniciar: `reboot`
- [ ] Revisar que el arranque esté limpio: `systemctl --failed`, `systemctl --user --failed` y `journalctl -b -p warning`
- [ ] Revisar que `/etc/hosts` tenga solo la plantilla estándar: `cat /etc/hosts`
  - Debe tener `localhost` en `127.0.0.1`, el propio equipo en `127.0.1.1` como `<hostname>.homelab <hostname>` y las líneas de IPv6 de Debian; los demás equipos se resuelven por el DNS de `salon-corona`.
- [ ] Verificar que el DNS local resuelva nombres cortos: `getent hosts salon-corona`
  - Debe responder con `salon-corona.homelab`; si no, revisar que `homelab` esté como dominio de búsqueda.
- [ ] Verificar que la hora esté sincronizada: `timedatectl`
  - Debe mostrar `System clock synchronized: yes` y `NTP service: active`; tras reiniciar puede tardar unos minutos.
- [ ] Verificar que SSH solo acepte llave pública y nunca `root`: `sshd -T | grep -E '^(passwordauthentication|permitrootlogin) '`
  - Debe mostrar `passwordauthentication no` y `permitrootlogin no`.

### Proxmox

Aplica a [covadonga](hosts/covadonga/) y [la-faena](hosts/la-faena/). Es la rutina de [Linux](#linux) sin los dotfiles, que estos equipos no tienen, ni la plantilla de `/etc/hosts`, porque Proxmox necesita que el hostname resuelva a la IP del hipervisor en la red, no a `127.0.1.1`. Las excepciones se anotan en la página de cada equipo.

- [ ] Revisar servicios caídos y errores antes de empezar: `systemctl --failed`, `systemctl --user --failed` y `journalctl -b -p err`
- [ ] Revisar uso de disco: `df -h -x tmpfs -x devtmpfs -x overlay -x efivarfs`
- [ ] Actualizar paquetes: `apt update && apt full-upgrade && apt autoremove`
- [ ] Revisar las instancias antes de reiniciar: `qm list` y `pct list`
  - Al reiniciar, Proxmox apaga las instancias en orden, pero al arrancar solo levanta las que tienen `onboot: 1`; anotar las que estén corriendo sin esa opción para arrancarlas a mano después.
- [ ] Reiniciar: `reboot`
- [ ] Revisar que el arranque esté limpio: `systemctl --failed`, `systemctl --user --failed` y `journalctl -b -p warning`
- [ ] Verificar que el DNS local resuelva nombres cortos: `getent hosts salon-corona`
  - Debe responder con `salon-corona.homelab`; si no, revisar que `homelab` esté como dominio de búsqueda.
- [ ] Verificar que la hora esté sincronizada: `chronyc tracking`
  - Debe mostrar `Leap status: Normal` y un `System time` a menos de un segundo de la hora de NTP.
- [ ] Verificar que SSH solo acepte llave pública: `sshd -T | grep -E '^(passwordauthentication|permitrootlogin) '`
  - Debe mostrar `passwordauthentication no` y `permitrootlogin without-password`, el nombre con el que `sshd -T` reporta `prohibit-password`.

### LXC

Aplica a [el-regio](instances/el-regio/) y [la-barata](instances/la-barata/). Las excepciones se anotan en la página de cada instancia.

- [ ] Revisar servicios caídos: `systemctl --failed`
- [ ] Revisar uso de disco: `df -h -x tmpfs -x devtmpfs -x overlay -x efivarfs`
- [ ] Actualizar paquetes: `apt update && apt full-upgrade && apt autoremove`

## Software instalado manualmente

Programas que no vienen del gestor de paquetes ni de la tienda de apps del OS. Los que corren en un solo equipo tienen su rutina en la página de ese equipo.

### Versiones nuevas

Aplica cuando hay una versión más nueva que la instalada.

1. Revisar en sus notas qué implica actualizar desde la instalada.
2. Si no es una actualización limpia, anotarla en los `## Pendientes` del equipo y saltarla, para no demorar el resto del mantenimiento.
3. Si es limpia, seguir con las subtareas de la actualización.

### phpSysInfo

Aplica a [savoy](hosts/savoy/) y [dux-de-venecia](hosts/dux-de-venecia/), que sirven phpSysInfo desde `~/www/phpsysinfo/` con la versión de la página del proyecto, no la de Debian, y comparten el mismo `phpsysinfo.ini`. Las excepciones se anotan en la página de cada equipo.

- [ ] Revisar la versión instalada: `grep "'PSI_VERSION'" ~/www/phpsysinfo/read_config.php`
  - Compararla con la última de [phpSysInfo releases](https://github.com/phpsysinfo/phpsysinfo/releases); si hay una nueva, seguir los pasos de [Versiones nuevas](#versiones-nuevas).
  - [ ] Actualizar phpSysInfo
    - Descarga la versión nueva junto a la instalada, le copia el `phpsysinfo.ini` y deja la anterior en `phpsysinfo.old`:
      ```bash
      v=<version>
      cd ~/www
      curl -fsSL "https://github.com/phpsysinfo/phpsysinfo/archive/refs/tags/v$v.tar.gz" | tar -xz
      diff phpsysinfo/phpsysinfo.ini.new "phpsysinfo-$v/phpsysinfo.ini.new"
      cp phpsysinfo/phpsysinfo.ini "phpsysinfo-$v/"
      mv phpsysinfo phpsysinfo.old && mv "phpsysinfo-$v" phpsysinfo
      ```
    - El `diff` muestra lo que cambió en las opciones por omisión; pasar a `phpsysinfo.ini` lo que aplique, igual en los dos equipos.
  - [ ] Verificar que phpSysInfo responda sin errores: `curl -s http://localhost/phpsysinfo/xml.php | grep -o '<Errors.*'`
    - Debe mostrar `<Errors/></tns:phpsysinfo>`, y `/phpsysinfo/` debe verse bien en el navegador.
  - [ ] Borrar la versión anterior: `rm -rf ~/www/phpsysinfo.old`
