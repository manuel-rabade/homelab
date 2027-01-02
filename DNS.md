```
_|_|_|    _|      _|    _|_|_|
_|    _|  _|_|    _|  _|
_|    _|  _|  _|  _|    _|_|
_|    _|  _|    _|_|        _|
_|_|_|    _|      _|  _|_|_|
```

Lo que comparten todos mis dominios en su DNS, para que uno nuevo quede igual que los demás.

## Configuración

- El dominio apunta a su servidor con un registro `A`.
- Ningún dominio tiene subdominio `www`.
- El TTL es de 10 minutos en los registros `A` y de 1 hora en los de correo.
- Un dominio sin correo lo declara:
  - SPF en la raíz: `v=spf1 -all`
  - DMARC en `_dmarc`: `v=DMARC1; p=reject`
- Un dominio con correo usa los registros SPF y DKIM de su servicio, y DMARC con `p=quarantine` como mínimo.

## Verificación

```bash
dig +nssearch <dominio>                    # every server answers
dig +noall +answer @<servidor> A <dominio> # server IP and TTL
dig +short www.<dominio>                   # empty
dig +short MX <dominio>                    # empty without mail
dig +short TXT <dominio>                   # SPF
dig +short TXT _dmarc.<dominio>            # DMARC
```
