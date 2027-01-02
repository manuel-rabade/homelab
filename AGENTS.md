```
                          █
 ▀▀▀▄ ▄▀▀▀█ ▄▀▀▀▄ █▀▀▀▄  ▀█▀  ▄▀▀▀▀
▄▀▀▀█ █   █ █▀▀▀▀ █   █   █    ▀▀▀▄
▀▄▄▄█ ▀▄▄▄█ ▀▄▄▄▄ █   █   ▀▄▄ ▄▄▄▄▀
       ▄▄▄▀
```

Guide for maintaining this repository's documentation. Read it before adding or modifying content to keep the existing style and format.

## Overview

This repository is the source of truth for my homelab infrastructure.

- [README.md](README.md): top-level inventory of networks, computers and devices, plus the aggregated work log.
- [DNS.md](DNS.md): DNS settings shared by all my domains.
- [MAINTENANCE.md](MAINTENANCE.md): recurring-maintenance tasks shared by several hosts.
- [TODO.md](TODO.md): backlog of improvements for the homelab.
- [hosts/](hosts/): one folder per computer (e.g. [hosts/la-esperanza/](hosts/la-esperanza/)): scripts, config files and a `README.md`.
- [instances/](instances/): one folder per virtual machine or LXC container, in the homelab or rented (e.g. [instances/balalaika/](instances/balalaika/)): same page structure as a host.

Each host's `hosts/hostname/README.md` (and each instance's `instances/hostname/README.md`) is the single source of truth for that host. The `## Computadoras y Equipos`, `## Instancias` and `## Bitácora` tables in [README.md](README.md) are **aggregated views**: regenerated from the host pages, never authored directly. When you change a host page, regenerate the affected views to match. [hosts/la-esperanza/README.md](hosts/la-esperanza/README.md) is the canonical example of a host page.

## Resúmenes de sección

Every `##` section in [README.md](README.md) opens with a short summary paragraph, placed between the heading and the section's content. Spanish prose, usually one or two sentences, giving the gist: what the section holds and its notable specifics (roles, groupings, what sits on which network). The paragraph is authored directly, even in the sections whose table is a derived view ([Computadoras y Equipos](#computadoras-y-equipos), [Instancias](#instancias), [Bitácora](#bitácora)): the table below is regenerated from the host pages, the summary above is written by hand.

Keep the summary in sync with the data it describes: whenever the table or the host pages behind it change (a host or device added, retired, moved between networks, or repurposed), update the paragraph in the same edit so it never contradicts the content below it.

## Redes

Authored directly in [README.md](README.md). Defines the network zones.

- The section summary (see [Resúmenes de sección](#resúmenes-de-sección)), which for this section also names the homelab tailnet, `VPN`. It only names it: what the tailnet reaches through a host (subnet routes, split DNS) is documented on that host's page. An external zone, one run by someone else that a host joins as a client, like the [RHED](https://rhed.xyz) tailnet (`RHED`), stays out of the summary and the table, and is documented on that host's page.
- A table `Zona | Medio | Descripción | Políticas`, one row per zone, the homelab tailnet `VPN` included. `Zona` holds the zone code and its segment, joined by `&nbsp;` so they never split (`` `LAN`&nbsp;192.168.1.0/24 ``). `Medio` holds the kind of medium in plain text, wired before wireless (`Ethernet y Wi-Fi`, `Virtual`, `WireGuard`). The Wi-Fi bands stay out of the table: they are documented on the page of [salon-corona](hosts/salon-corona/). `Políticas` holds a single short phrase covering all the policies of the zone, capitalized and without a trailing period (`Clientes aislados con acceso limitado a internet`).
- A `### Mapa` subsection holding an ASCII diagram of how the zones connect (only the hosts that route between networks, not every host). It comes from outside this repo: maintained in [textik.com](https://textik.com) and imported as-is, so never edit or regenerate it. Its lines stay within 93 columns, the widest a code block renders on the GitHub repo page without a horizontal scrollbar: check the widest line whenever the diagram changes and warn when it goes over, rather than fixing it here.

Keep zone codes in backticks. Update the table when a zone is added or removed.

## Computadoras y Equipos

The inventory table in [README.md](README.md) is **derived** from the host pages, which are the source of truth. Columns `Hostname | Propósito | Hardware y OS | Redes`, each cell taken from the matching host page:

- **Hostname** ← folder name, linked to `hosts/hostname/`.
- **Propósito** ← `Propósito:` bullet, with regular spaces (`Router y AP`).
- **Hardware y OS** ← one phrase: the `Hardware:` bullet verbatim, link included, sub-bullets dropped, then `con` and the `OS:` bullet verbatim without its label, link included, sub-bullets dropped, with regular spaces (`[Raspberry Pi 5](https://www.raspberrypi.com/products/raspberry-pi-5/) con [Home Assistant OS](https://www.home-assistant.io) 18`).
- **Redes** ← `Redes:` sub-bullets joined with `<br>`, the space inside each pair written as `&nbsp;` so a zone never gets split from its address (`` `LAN`&nbsp;192.168.1.2<br>`VPN`&nbsp;tailnet ``). An external zone (`RHED`) is left out, as in [Redes](#redes): it stays only on the host page.

Strip the trailing period from every cell. `Redes` is plural because a host can sit on several networks. Rows go by the host's main network, in the order `LAN`, `DMZ`, `SBC`, then by IP. When you add or retire a host, update this table.

The section summary (see [Resúmenes de sección](#resúmenes-de-sección)) groups the computers by kind of machine: dedicated appliances, Linux labs, the SBC collection and hypervisors. Networks appear only to tell two hosts of the same kind apart, and what each host runs stays on its page. When a host is added, retired or repurposed, update its group.

### Host page

Each host has a folder `hosts/hostname/` whose `README.md` is the source of truth for that host. Every host page has the same structure, in this order. The identity bullets and every `##` section are **always present**; an empty `##` section holds the line `Nada por ahora.` instead of being omitted.

1. `# hostname`: matches the folder name (see [Naming hosts](#naming-hosts)).
2. **Identity bullets**, in order, the fields the inventory table mirrors:
   - `- Propósito:` short role, one phrase.
   - `- Hardware:` the specific machine model, linked; internal components as 2-space sub-bullets when relevant, ordered processor, graphics, RAM, storage, networking, then expansion. Every host gives the same level of detail: only what the formats below ask for, leaving out RAM speed, cache, power draw and the like:
     - Processor: a plain sub-bullet reading `<maker and model> (<architecture> <cores> <clock>)`:
       - Architecture: the core's name (`Zen 4`, `Tremont`, `Cortex-A76`), not the platform's (`Elkhart Lake`). A commercial name of the chip worth keeping goes before it (`Filogic 830, Cortex-A53`).
       - Cores: `8C/16T` when the processor has more threads than cores, `quad-core` when it doesn't, nothing for a single core. A chip that mixes cores counts each kind (`4× Cortex-A76 + 4× Cortex-A55`).
       - Clock: always the maximum, never the base one. It goes after a comma and `hasta` when the clock boosts above a base one or differs between kinds of core (`Intel Celeron J6412 (Tremont quad-core, hasta 2.6 GHz)`), and bare otherwise (`Broadcom BCM2712 (Cortex-A76 quad-core 2.4 GHz)`).
     - Graphics: a plain sub-bullet right after the processor, only when the GPU is worth naming apart from it (e.g. `AMD Radeon 780M (RDNA 3, 12 CU)`).
     - RAM: a plain sub-bullet reading `<capacity> <type> RAM` (e.g. `8 GB LPDDR4X RAM`), with the module layout in parentheses when the RAM is socketed (`64 GB DDR5 RAM (2 × 32 GB)`). No parentheses means it is soldered. The type is the exact one: `LPDDR4X` is neither `LPDDR4` nor `DDR4`.
     - Storage: `<capacity/type> <interface> <model>`. When the slot holds a specific device model worth naming, name it inline and linked on the same line (e.g. `32 GB microSDHC [SanDisk Ultra](url)`). When only the brand is known, it goes unlinked (`512 GB SSD SATA M.2 Superheer`), and built-in flash goes without either (`64 GB eMMC`). Internal storage goes before external. Exception: a multi-disk array can't inline several models, so it stays a bare line with each linked model nested one level deeper (e.g. `2 × 16 TB SATA RAID 1` with `Toshiba N300` and `WD Gold` as sub-bullets).
     - Networking: one sub-bullet per interface or port group, wired before wireless, the speed only. Prefix the port count only when there is more than one (`Ethernet 1G`, `2 Ethernet 2.5G`, `4 Ethernet 1G`), or give the newest Wi-Fi 802.11 standard alone, without the older ones it also supports (`Wi-Fi 802.11ax`). A machine with one radio per band takes one sub-bullet per radio, with the band in parentheses (`Wi-Fi 802.11ax (5 GHz)`).
     - Expansion: a plain sub-bullet last, for a free port or slot that matters for plans (e.g. `OCuLink PCIe 4.0 x4 disponible para eGPU`).
   - `- OS:` name and version, linked when there's an official page.
   - `- Redes:` 2-space sub-bullets, one per network: `` `ZONA` IP `` for local zones, `` `VPN` tailnet `` / `` `RHED` tailnet `` for overlays (the tailnet, not the Tailscale/Headscale service running it).
3. `## Servicios`: what the host runs. One bullet per service, each a full sentence ending in a period. A service another host consumes takes a sub-bullet per consumer, `- [hostname](../hostname/): qué hace por ese equipo.`, also a full sentence with its period. See [hosts/barba-azul/README.md](hosts/barba-azul/README.md). A service can also take plain sub-bullets for a detail that doesn't fit its sentence (a limit, a caveat, a list of what it hosts), each following the trailing-period rule for its kind of line, after any consumer sub-bullets.
4. `## Referencias`: external links (official docs, repos).
5. `## Archivos de configuración y scripts`: the host's configuration and scripts - repo files in the folder (filename linked), relevant on-host config paths, and the paths a script reads or writes when they matter for maintenance (its token file, its log), all backticked and each with a short description. Write on-host paths with `~/` when they sit in a user's home, absolute otherwise. A file whose description needs more than a sentence or two takes the details as plain sub-bullets. See [hosts/salon-corona/README.md](hosts/salon-corona/README.md).
6. `## Mantenimiento`: recurring service checklist, task definitions only, boxes left unchecked. Tasks shared by several hosts live in [MAINTENANCE.md](MAINTENANCE.md) instead. The list runs top to bottom, and a host they apply to places a task linking there (`` - [ ] Tareas comunes de Linux: [MAINTENANCE.md](../../MAINTENANCE.md#linux) ``) at the point where they belong, with its own tasks above it (done before) or below it (done after). Plain sub-bullets beneath that task note any exception and its reason, or a step of the host's own that goes in the middle of the shared tasks. Software installed by hand, outside the package manager or the app store of the OS (a binary, a git clone, a container), always takes a task to check its version against the latest one, which links the steps for a newer one in [MAINTENANCE.md](MAINTENANCE.md#versiones-nuevas) instead of repeating them. A task that depends on what another one finds goes nested beneath it, like the update beneath that check. Each task names where it is done:
   - Shell host: an inline command (`` Tarea: `comando` ``).
   - GUI appliance: point at the UI instead - a single app or section woven in with a preposition (`` Verificar el contenedor de Jellyfin en `Container Station` ``), or a multi-step navigation path as `` Tarea: `Menú → Submenú → Opción` ``. See [hosts/el-respiro/README.md](hosts/el-respiro/README.md) for a GUI-appliance example.
   - Trailing periods follow the rule by kind of line in [Writing conventions](#writing-conventions). Example in [hosts/el-respiro/README.md](hosts/el-respiro/README.md): the nested SMART `- [ ]` checkbox has no period, the notes beneath it do, the ones that introduce a list of attributes end with a colon, and the attribute names in those lists take nothing.
   - Example of a host with a step before the shared tasks, one in the middle of them and one after:
     ```markdown
     - [ ] Avisar que el equipo se va a reiniciar
     - [ ] Tareas comunes de Linux: [MAINTENANCE.md](../../MAINTENANCE.md#linux)
       - Antes de reiniciar, detener go-librespot: `systemctl --user stop go-librespot`.
     - [ ] Verificar go-librespot: `systemctl --user status go-librespot`
     ```
7. `## Pendientes`: one-off or future tasks for this host, decided or still being evaluated; an idea to evaluate starts with `Evaluar` or `Comparar`. Ideas that involve several hosts or change the machine itself go to [TODO.md](TODO.md) (see [TODO](#todo)).
8. `## Bitácora`: work log, newest entry on top. Each entry is `### YYYY-MM-DD Título corto` followed by a summary; the title starts with a capital letter (`### 2026-12-19 Mantenimiento y actualización a 2026.12`); commands go in fenced code blocks. Every entry also gets a row in the [Bitácora](#bitácora) table of [README.md](README.md): add it in the same edit that adds the entry.
   - One entry per host per day: work done on the same day goes into that day's entry, retitled to cover all of it.
   - An entry records what changed and the finding worth remembering, in the impersonal voice (`Se instaló…`, `Se cambió…`), never in the first person nor as instructions. A small change is one line naming the file or setting and what it does (`` Se agregó `/etc/ssh/sshd_config.d/10-homelab.conf` para que SSH solo acepte llave pública. ``). A reason goes in only when it is known to be true, not guessed.
   - A series of independent changes is a `-` list, one bullet per change, with its code block indented beneath it. A story with context, where each step follows from the last, is prose.
   - Commands that were run go in the entry as code blocks, even when they will be needed again (a `docker run` that recreates a container, the line that restores a cron entry): a `## Mantenimiento` task or a `## Pendientes` item that needs them links the entry. Only scripts and config files are kept as files, in the host's folder and listed in `## Archivos de configuración y scripts`, like [go-librespot/config.yml](hosts/la-esperanza/go-librespot/config.yml); the entry links them instead of copying them. A short config file can stay in the entry as a code block instead.
   - An entry about a script explains at a high level what it does and why it works that way. Its internals, and what had to be learned to write it, go in the script's own comments.

Template:

```markdown
# hostname

- Propósito: Rol breve
- Hardware: [Modelo](url)
  - Componente adicional si aplica
- OS: [Nombre](url) versión
- Redes:
  - `ZONA` 192.168.x.y
  - `VPN` tailnet

## Servicios

- Qué corre el equipo.

## Referencias

- [Enlace oficial](url)

## Archivos de configuración y scripts

- [script.sh](script.sh): descripción breve.
- `/etc/ejemplo.conf`: qué configura.

## Mantenimiento

- [ ] Tarea con comando: `comando`

## Pendientes

Nada por ahora.

## Bitácora

### 2026-06-24 Título corto

Resumen del trabajo realizado.
```

## Instancias

The `## Instancias` table in [README.md](README.md) is **derived** from the instance pages, the same source-of-truth model as [Computadoras y Equipos](#computadoras-y-equipos). An instance is a virtual machine or an LXC container, whether it runs on a hypervisor of the homelab or is rented from a provider: [Computadoras y Equipos](#computadoras-y-equipos) holds the physical machines, this section the virtual ones. Columns `Hostname | Propósito | Tipo y OS | Redes`, each cell taken from the matching instance page:

- **Hostname** ← folder name, linked to `instances/hostname/`.
- **Propósito** ← `Propósito:` bullet, as in [Computadoras y Equipos](#computadoras-y-equipos).
- **Tipo y OS** ← one phrase: the `Tipo:` bullet, its parentheses dropped, then `en` and the `Hipervisor:` bullet, link included, then `con` and the `OS:` bullet verbatim without its label, link included, with regular spaces (`VM en [GCP](https://cloud.google.com) con [Debian](https://www.debian.org) 12 (bookworm)`). A host keeps its name, its link rewritten from `../../hosts/hostname/` to `hosts/hostname/` (`LXC en [covadonga](hosts/covadonga/)`), and a provider takes its usual abbreviation, never the name of its command-line tool: `GCP` for Google Cloud, not `GCloud`; `AWS` for Amazon Web Services; `OCI` for Oracle Cloud. The `Recursos:` bullet stays on the instance page and out of the table.
- **Redes** ← `Redes:` sub-bullets, under the same rules as in [Computadoras y Equipos](#computadoras-y-equipos).

Strip the trailing period from every cell. Rows go rented instances first, then the ones in the homelab by network and IP. When you add or retire an instance, update this table.

The section summary (see [Resúmenes de sección](#resúmenes-de-sección)) says what belongs here, points at [instances/](instances/) as the source of truth, and groups the instances by whom they serve: the private ones, for use inside the homelab, and the public ones, servers for the internet. Resources, OS and administration details stay out of it. When an instance is added, retired or repurposed, update its group.

### Instance page

Each instance has a folder `instances/hostname/` whose `README.md` is its source of truth, next to the config files it runs from (its `compose.yaml`). It follows the same section order and rules as a [host page](#host-page), and its `## Mantenimiento` links the shared tasks in [MAINTENANCE.md](MAINTENANCE.md) the same way. Only the identity bullets differ: `Hipervisor`, `Tipo` and `Recursos` replace the physical `Hardware`.

- `- Hipervisor:` where it runs: the host, linked to its folder, or the provider for a rented instance, linked to its site.
- `- Tipo:` `VM` or `LXC`, followed for a rented instance by the provider's instance type, in backticks and parentheses, which stays on the page and out of the table (`` VM (`e2-micro`) ``).
- `- Recursos:` one 2-space sub-bullet per resource, in the same order as the components of `Hardware`. Anything beyond the bare resource goes in parentheses:
  - Processor: `8 núcleos` for an instance in the homelab, `2 vCPU` for a rented one.
  - Graphics: only when the instance has access to a GPU (`AMD Radeon 780M (compartida por el hipervisor)`).
  - RAM: `<capacity> RAM` (`16 GB RAM`).
  - Storage: one sub-bullet per volume, `/` first, reading `` <capacity> en `<mount point>` ``, with what it holds and whether it is backed up in parentheses when it matters (`` 200 GB en `/srv` (modelos, sin respaldo) ``). A rented instance gives the kind of disk and the provider's name for it there (`` 30 GB en `/` (HDD, `pd-standard`) ``).
- `- Redes:` as on a host page, plus `` `WAN` IP `` for the public IP of an instance, whether it comes with a rented one or through a tunnel. `WAN` is only that label, not a zone of the homelab, so it stays out of [Redes](#redes).

The hypervisor's page links its instances from `## Servicios` without repeating their details.

Template:

```markdown
# hostname

- Propósito: Rol breve
- Hipervisor: [hostname](../../hosts/hostname/)
- Tipo: LXC
- Recursos:
  - 4 núcleos
  - 8 GB RAM
  - 32 GB en `/`
  - 50 GB en `/srv` (qué guarda, si se respalda)
- OS: [Nombre](url) versión
- Redes:
  - `ZONA` 192.168.x.y
  - `VPN` tailnet

## Servicios

- Qué corre la instancia.

## Referencias

- [Enlace oficial](url)

## Archivos de configuración y scripts

- [compose.yaml](compose.yaml): qué servicios levanta.
- `/etc/ejemplo.conf`: qué configura.

## Mantenimiento

- [ ] Tarea con comando: `comando`

## Pendientes

Nada por ahora.

## Bitácora

### 2026-06-24 Título corto

Resumen del trabajo realizado.
```

## Naming hosts

A hostname is the proper name of the place it is named after, in lowercase, without accents and with hyphens for spaces. This covers computers, instances and the devices with a hostname.

- It takes the article (`el`, `la`) only when the article is part of the place's name: `la-faena`, but `savoy`.
- `dux-de-venecia` is the one exception: it drops the article of El Dux de Venecia because the name is already long.
- Whenever I pick or propose a new hostname, give me feedback on it before it is set up anywhere: whether it follows this rule (check the place's real name instead of assuming it), whether it is easy to confuse with an existing one, and how it reads in commands and URLs. Suggest an alternative when something is off.

## Dispositivos IoT y Multimedia

Authored directly in [README.md](README.md). Devices that aren't full hosts (no folder). Table `Dispositivo | Propósito | Hostname | Red`. The column is `Red` (singular) because each device sits on exactly one network, unlike the computers table's `Redes` (plural). `Dispositivo` holds the commercial name, without a part number or a link (`Kasa Smart Power Strip`, not `Kasa Smart Power Strip KP303`), plus the board version when it decides the firmware (`Lilygo TTGO LoRa 32 V1.6.1`). `Red` holds the zone and, for a device with a reserved address, its IP joined to it by `&nbsp;` (`` `IOT`&nbsp;192.168.3.2 ``). `Hostname` holds the hostname in backticks, its hyphens written as non-breaking hyphens (U+2011) so it never wraps (`` `la‑pasita` ``). Leave it blank for devices without a reserved address.

The section summary (see [Resúmenes de sección](#resúmenes-de-sección)) says how the devices relate to the rest of the homelab, not what the table already shows: networks, brands and models.

## Bitácora

The `## Bitácora` table in [README.md](README.md) is a **derived** view of the `## Bitácora` entries of every host and instance page: one row per entry, all hosts merged into a single timeline, newest first. It sits at the bottom of [README.md](README.md), after [Dispositivos IoT y Multimedia](#dispositivos-iot-y-multimedia), because it grows without bound and the inventory is what the page is for. Columns `Fecha | Equipo | Descripción`:

- **Fecha** ← the date of the entry heading, `YYYY-MM-DD`, linked to the entry, its hyphens written as non-breaking hyphens (U+2011) in the link text, never in the URL, so the date never wraps: `[2026‑08‑22](hosts/covadonga/README.md#2026-08-22-instalación-de-covadonga)`. The anchor is the whole heading text lowercased, spaces turned into hyphens, accents kept and punctuation dropped, so `### 2026-06-23 Audio roto por kernel 6.18` anchors as `#2026-06-23-audio-roto-por-kernel-618` and the italics of `### 2026-07-04 Conexión a la *hipermegaRHED*` vanish in `#2026-07-04-conexión-a-la-hipermegarhed`.
- **Equipo** ← folder name, linked to `hosts/hostname/` or `instances/hostname/`, the same link text as the inventory tables, except that `la-esperanza` and `salon-corona` take non-breaking hyphens (U+2011) in the link text, never in the URL (`[la‑esperanza](hosts/la-esperanza/)`). The other hosts keep the regular hyphen: `dux-de-venecia` is too long to hold on one line.
- **Descripción** ← two sentences at most, written for this table rather than copied from the entry: what was done and the part worth remembering, in around 180 characters. Versions in between, counts, and temporary or pending steps stay in the entry. Keep the prose conventions of the entry itself: backticks for technical terms, italics for *hipermegaRHED* and links for the other hosts, with the path from the root (`[covadonga](hosts/covadonga/)`).

Rows carry no trailing period. Rows sort by the entry date, newest first; two entries on the same host and date sort by the order they appear on the host page. When an entry is added, edited or removed, update this table in the same edit.

## DNS

[DNS.md](DNS.md) is authored directly: a `## Configuración` list with the DNS settings all my domains share, and a `## Verificación` block with the commands to check them. It never holds an inventory of them: their registrars, DNS providers, mail services and pending fixes stay out of this repository.

## Maintenance checklist

[MAINTENANCE.md](MAINTENANCE.md) is authored directly: it holds the maintenance tasks shared by several hosts, while each host page keeps the tasks that are its own. Two `##` sections, `## Equipos e instancias` for the routines of the OS and `## Software instalado manualmente` for the programs installed by hand, each opening with a short sentence. Inside them, one `### group` subsection per group of hosts (`### Linux` for the Linux hosts that share the same routine), opening with a sentence that lists the hosts it applies to, linked, in the order of the inventory tables, followed by the checklist under the same rules as a host page's `## Mantenimiento`. The exception is `### Versiones nuevas`: the steps to follow when software installed by hand has a newer version, linked from each task that checks one.

- A task moves here only when it is the same on every host of the group. A host that does it differently keeps the shared task and notes the exception on its own page, with the reason.
- When a host joins or leaves a group, update the host list here and the linking task on the host page in the same edit.

Checked boxes (`[x]`) are ephemeral working state for a service pass; never commit them. Task lists live unchecked in git, here and on the host pages.

## TODO

[TODO.md](TODO.md) is authored directly: the backlog of improvements for the homelab, in three `##` sections, `## Prioridad alta`, `## Prioridad media` and `## Prioridad baja`, each roughly in priority order. It follows the format of a host's `## Pendientes`: one `- [ ]` checkbox per item, a short instruction without a trailing period, with plain sub-bullets as full sentences for context and nested checkboxes for sub-steps. An item that concerns a single host goes to that host's `## Pendientes` instead, ideas to evaluate included, unless it is an idea that changes the machine itself (a migration, a replacement, new hardware): that one stays here, naming the host in the item. When an item is done, remove it; the work itself is recorded in the Bitácora of the hosts it touched.

## Before writing

Read the context before generating anything, documentation above all. Having read this guide at the start of the session is not enough:

1. **The rule**: reread the section of this guide that covers what is about to be written (for a log entry, step 8 of the [host page](#host-page) and [Bitácora](#bitácora)).
2. **The surroundings**: read the whole page being changed, the pages it links that the change touches, and two or three recent pieces of the same kind (entries, rows, tasks) for their length and voice. When an existing piece contradicts this guide, the guide wins: point it out instead of copying it.
3. **The draft**: check it against that section rule by rule, and fix it before showing it.

## Writing conventions

- **Language**:
  - **Spanish**: only in the documentation prose: `README.md`, `DNS.md`, `MAINTENANCE.md`, `TODO.md` and the per-host `README.md` files. This is what a human reads.
  - **English**: everything else: this `AGENTS.md`, commit and PR messages, config files, scripts, code, inline commands, code comments, and file/folder names.
  - Technical vocabulary stays in English inside Spanish prose when that's the norm (router, hostname, RAID 1, NAS). Literal labels stay as written (`Propósito:`, `Redes:`, `## Bitácora`, ...).
  - GUI labels are quoted exactly as the interface shows them. Every web interface in the homelab is kept in English, so its menus, buttons and fields are documented in English inside the Spanish prose: QTS on [el-respiro](hosts/el-respiro/), LuCI on [salon-corona](hosts/salon-corona/) and Home Assistant on [barba-azul](hosts/barba-azul/), where the language is a per-user setting, so only the admin profile is switched and the other users keep theirs. If an interface ever shows up in another language, switch it back to English before a maintenance pass instead of documenting the translated labels.
  - When writing Spanish prose, translate «repository» as «depósito», not «repositorio».
  - The containers and virtual machines of a Proxmox host, its «guests», are «instancias» in Spanish prose, never «huéspedes» nor «invitados». The verb «hospedar» is fine.
  - Zone codes take no article, like proper names (`` hacia `IOT` ``, `` de `SBC` ``), except `LAN` and `DMZ`: they are common nouns in Spanish, so they take «la» when they stand alone (`` en la `LAN` ``, `` hacia la `DMZ` e internet ``). In a list of zones every code goes bare, `LAN` and `DMZ` included (`` no deja que `DMZ`, `SBC` ni `VPS` lleguen a la `LAN` ``). One phrase in [README.md](README.md) is an accepted exception and stays as it is: `` acceso limitado a `LAN` `` in the `Políticas` of `MEDIA`.
  - «Tailnet» is feminine in Spanish prose, because it is a network («la red»): «la tailnet del homelab», «de la tailnet», «a la tailnet», never «el tailnet».
  - «NAS» is masculine in Spanish prose: «el NAS», «del NAS», never «la NAS».
  - «Firewall» is masculine in Spanish prose, like «cortafuegos»: «el firewall», «del firewall», never «la firewall». It stays in English, never translated.
  - «Host» is not used in Spanish prose: a machine is «equipo», and one that runs instances is «hipervisor» when set apart from them. It stays in commands, paths and names quoted from an interface.
  - The operating system is «OS» in Spanish prose too, as the `OS:` identity bullet spells it, never «SO», and it is masculine: «el OS pasó a 18.5», «se actualizó el OS».
- **Dashes**: use a regular hyphen (`-`); never em dashes (`—`) or en dashes (`–`).
- **Lines**: let prose flow, one line per paragraph; don't hard-wrap by hand.
- **Heading hierarchy**: host and instance pages go `# hostname` then `## section`. Root `README.md` goes `## category` for its sections, with one exception: the `### Mapa` subsection under `## Redes`. [MAINTENANCE.md](MAINTENANCE.md) goes `## section` then `### group`, and [DNS.md](DNS.md) and [TODO.md](TODO.md) only `## section`. Other `### name` subsections appear only inside host and instance pages (`## Bitácora` entries). A `## Bitácora` entry that covers independent topics, as a day's entry often does, breaks into `#### name` subsections, one per topic. Steps of a single piece of work stay as paragraphs, and so does a lone subsection or one of a line or two. Bold text is never used as a heading.
- **No frontmatter**: files start straight with the content.
- **Banner**: the five top-level docs open with an ASCII-art title (figlet) instead of an `#` heading, each in its own font: `larry3d` for `README.md`, `block` for `DNS.md`, `doom` for `MAINTENANCE.md`, `small` for `TODO.md`, `terminus` for `AGENTS.md`. Host pages use a plain `# hostname`.
- **Backticks** for technical terms: network zones (`LAN`, `DMZ`, `IOT`, `MEDIA`, `SBC`), CIDR segments and IPs, hostnames (unless linked, see **Hostnames**), file paths, inline commands, and GUI app names and menu navigation paths (`App Center`, `Control Panel → System → System Status`). Exception: IPs and segments stay bare in tables and in a host page's identity bullets, as the templates show (`` `LAN` 192.168.1.2 ``).
- **Italics** (`*…*`): only for proper names, never for general emphasis. Two cases: (a) *hipermegaRHED*, the proper name of the `RHED` overlay network - used in narrative prose (Bitácora, and the Servicios/Pendientes items tied to it); in structured fields use the backticked zone code `` `RHED` `` instead (`Redes` bullets and `Mantenimiento` tasks), the two being synonyms. (b) The codename of a planned experiment or project, e.g. `*Museo de SBCs*`, `*Disco duro hipermegaRHED*`; when the codename embeds the network name the whole phrase stays italic.
- **Links**: use the bare filename or path as link text, without backticks (`[README.md](README.md)`). Internal references by anchor; external links to official documentation or repositories under `## Referencias`. A page may still link its own hosted sites or services inline in `## Servicios`.
- **Hostnames**: a link or backticks, depending on where the name appears:
  - On a host or instance page, another host is linked to its folder (`[savoy](../savoy/)`, or `[balalaika](../../instances/balalaika/)` across `hosts/` and `instances/`) in every section, `## Bitácora` included. Every mention is linked, even when a paragraph repeats the name.
  - The page's own host takes backticks, and so does a host without a page, such as a retired one: when a host's folder is removed, its links turn into backticks.
  - In [README.md](README.md) every mention of a host or instance with a page is linked to its folder too, in the summaries and in the `Descripción` cells of [Bitácora](#bitácora), so it isn't mistaken for a network zone. The devices with a hostname have no page, so they take backticks.
  - In [MAINTENANCE.md](MAINTENANCE.md) and [TODO.md](TODO.md) hostnames take backticks, except in the host list that opens each group in [MAINTENANCE.md](MAINTENANCE.md), which is linked.
  - A hostname used as a literal value (in a command, path, URL, domain name or command output, or as a name being resolved) always takes backticks.
  - A homelab host goes by its short name everywhere, commands and URLs included (`http://el-respiro:8080`). The `.homelab` domain is kept for the values a service uses on its own, so they don't depend on the search domain (`dux-de-venecia.homelab` in the `proxy_pass` of `savoy`), and for quoting a value that carries it, such as a certificate, `/etc/hosts` or a command's output.
  - In headings the hostname is plain text.
- **Sub-bullets** nest 2 spaces.
- **Tables** (markdown pipes) for inventories; `<br>` to stack multiple values in one cell, and `&nbsp;` in place of a space that must not become a line break (the `Zona` cells of [Redes](#redes), the `Redes` cells of [Computadoras y Equipos](#computadoras-y-equipos) and of [Instancias](#instancias), and the `Red` cells of [Dispositivos IoT y Multimedia](#dispositivos-iot-y-multimedia)). A `&nbsp;` only works outside backticks: a code span renders it literally. The non-breaking hyphen character (U+2011), typed directly, keeps a value on one line in three places only: the hostnames of [Dispositivos IoT y Multimedia](#dispositivos-iot-y-multimedia), and in [Bitácora](#bitácora) the dates of the `Fecha` column and `la-esperanza` and `salon-corona` in the `Equipo` column. It looks like a regular hyphen but a search for the value won't match it, so don't use it anywhere else. GitHub strips CSS and `<nobr>`, so `&nbsp;` and U+2011 are the only way to keep text together: when a table does not fit, GitHub narrows each column down to its longest word and breaks at any space or hyphen, a hyphen between digits included. Keep whole only the short values that read as one (a zone with its address, a device hostname, a date), and leave the long cell of each row free to wrap (`Políticas`, `Hardware y OS`, `Tipo y OS`, `Descripción`). Check a table on GitHub, not only in the VS Code preview, whose widths differ.
- **Lists** with `-`; checkboxes `- [ ]` for maintenance and pending tasks. Bullets go without a blank line between them, nor around a code block nested in one.
- **Trailing periods** in a list go by the kind of line, never by its section or how deeply it is nested:
  - A task (a checkbox line, `- [ ]`) is a short title with no period, wherever it sits: `## Mantenimiento`, `## Pendientes`, [MAINTENANCE.md](MAINTENANCE.md) or [TODO.md](TODO.md). The title names a single action, and a command or GUI path it names is part of it (`` - [ ] Revisar uso de disco: `df -h` ``). The how, the why and the expected result go in a plain sub-bullet beneath it.
  - A plain bullet that is a sentence ends with a period: the items of `## Servicios`, the notes beneath a task, the bullets and numbered steps of a Bitácora entry. A `name: description` line counts as a sentence when the part after the colon says what the thing is or does: the entries of `## Archivos de configuración y scripts`, the described links of `## Referencias`, the file list in [README.md](README.md). A sentence keeps its period even when a list hangs from it (`Hospeda sitios web.` on [instances/balalaika/README.md](instances/balalaika/README.md)).
  - A plain bullet that is a fragment, a name, link, value or attribute, takes no period, even with a short qualifier (`` `22 Unknown_Attribute` en el WD ``): the identity bullets and their sub-bullets, a bare link in `## Referencias`, a `label: value` pair (`Sitio de experimentos: [rabade.dev](https://rabade.dev)`). A line that only introduces the list below it and doesn't stand on its own ends with a colon instead (`` En el NVMe, por `Raw Value`: ``).
- **Fenced code blocks** for multi-line commands, scripts or configuration; inline backticks for a single command. Warn when an opening fence has no language tag (`bash` for shell, `yaml`, `markdown`, ...); the only blocks that stay language-less are the figlet banners of the five top-level docs and the imported ASCII network diagram in `README.md`.
- **Verbatim records**: material kept as evidence of what a tool produced (model answers, a benchmark's output, a log) stays exactly as it came out, mistakes included, so these conventions don't apply to it. The rules of [Public repository](#public-repository) still do: anything private is replaced with a placeholder.
  - A short one goes in the Bitácora entry, in a fenced block. A long one gets its own file in the host's or instance's folder, named in English with its date as `YYYYMMDD` (`model-comparison-20261227.md`), and linked from the entry instead of listed in `## Archivos de configuración y scripts`.
  - The text around it follows the conventions as usual, and says what the record is and where it came from. Prose is quoted in blockquotes, and output goes in fenced blocks tagged `text`.
- **Tone**: concise and technical; no filler. OS versions and hardware models always specific and linked, except in the table of [Dispositivos IoT y Multimedia](#dispositivos-iot-y-multimedia).

## Commits

English, like everything outside the documentation prose. A commit reads:

- **Subject**: one line in the imperative mood, capitalized, no trailing period, kept short (around 50-70 characters). It names the change as a whole (`Add per-section summaries to README and document the convention`).
- **Body**: separated from the subject by a blank line, present whenever the change needs explaining. Unlike the documentation prose, commit bodies **are** hard-wrapped by hand, at around 72 columns. Open with a sentence on the what and why, then continue as prose paragraphs or a `-` bullet list. When several files or areas change, lead each bullet with the one it touches (`README.md:`, `AGENTS.md:`, `instances/balalaika/README.md:`). Backtick technical terms as in the docs (`### Mapa`, `IOT`, `git -C ~ pull`).
- **No trailers**: the message ends with the body. Never credit an assistant (no `Co-Authored-By:` line) and never link back to an assistant session (no `Claude-Session:` line or similar).
- **Nothing staged ahead of time**: I decide what goes in and when. Changes stay in the working tree, without `git add`, until the commit is approved.
- **Every commit confirmed on its own**: before committing, propose the message and the changes that go in (and what stays out), then wait for an explicit yes to that exact version. A reply with an adjustment is not approval: apply it and ask again. Approving one commit doesn't cover the next, and rewording a commit message needs the same confirmation.
- **Only this session's changes**: several sessions work in parallel on the same tree, so a commit takes only what this session changed. A file that also holds another session's changes is staged in parts (a patch applied with `git apply --cached`), and its `git diff` is checked again right before staging: another session may have touched it between the proposal and the commit.
- **No `.gitignore` changes on my own initiative**: if something looks like it should be ignored, ask first and let me decide.
- **Changing a commit keeps its dates**: when I ask to change an existing commit, its content or its message, only what I asked for changes. Both of its dates, the author date and the committer date, stay exactly as they were, and so do the author and committer. A plain `git commit --amend` or `git rebase` keeps the author date but resets the committer date to now, so rebuild the commit with `GIT_AUTHOR_DATE` and `GIT_COMMITTER_DATE` taken from the original, rebuild the commits after it the same way, and then check that every rebuilt commit's header and message match the original. Only the hashes may change.

PR messages follow the same voice.

### Before a commit

Before proposing a commit, reread this whole guide from the file, not from memory, and check the full diff and the commit message against every rule that applies to them, content as well as format. The list below is the minimum, not the limit: a rule that isn't on it still counts.

1. **Derived views**: the tables in [README.md](README.md) match the host pages that changed: inventory cells, and for the Bitácora the date, anchor and order of each row, with one row per entry. The host list of each group in [MAINTENANCE.md](MAINTENANCE.md) matches the hosts and instances that link it.
2. **Section summaries**: each summary paragraph in [README.md](README.md) still agrees with the content below it (see [Resúmenes de sección](#resúmenes-de-sección)).
3. **Writing conventions**: no em or en dashes, link text without backticks, every fenced block tagged with its language, trailing periods and colons by kind of line (task, sentence or fragment), Spanish only in the documentation prose and «depósito» for repository (see [Writing conventions](#writing-conventions)).
4. **Links**: internal links and anchors resolve, and new or changed external links respond. When a site refuses automated checks, say so instead of assuming the link works.
5. **Public repository**: the check in [Public repository](#public-repository).
6. **Report**: when proposing the commit, say what was checked, what was fixed along the way and what could not be checked.

## Remote hosts

Whenever a task involves a remote machine (a host or instance reached over SSH, a web UI, an API, or any other channel), confirm with me before making any change there: state the exact commands or actions and the host they target, then wait for my explicit go-ahead. Read-only inspection (checking status, reading config files and logs) needs no confirmation. An approval covers only the changes it names: anything new, or a retry after a failure, needs its own confirmation.

### Maintenance passes

When I ask for maintenance on a host, run its checklist with me step by step:

- **Order**: follow the host's `## Mantenimiento` list from top to bottom (see step 6 of the [host page](#host-page), with its example). When the list reaches the task linking [MAINTENANCE.md](MAINTENANCE.md), run the shared tasks there, in their order, fitting in any step that a note beneath that task places among them.
- **One task at a time**: before each task, state the exact command or action and wait for my go-ahead; after it, report the result and wait for my OK before the next one. Unlike the rule above, this covers read-only checks too. Never run two tasks together or skip one without asking.
- **After the reboot**: as a step of its own, check that every service in the host's `## Servicios` is running again, and report any that is not before going on. This includes services with their own task later in the list: the repeat is a deliberate double check.

## Public repository

This repository is public on GitHub. Before writing anything into it, and again before every commit, check that the change exposes nothing private or that could weaken the security of the infrastructure. When in doubt, leave it out and ask me.

- **Never**: secrets of any kind (passwords, API keys, tokens, auth keys, private keys, Wi-Fi passphrases, recovery codes), even in an example or a command; public IPs of the home connection (a rented instance's `WAN` IP is fine); the tailnet name (`*.ts.net`), device tailnet IPs and node keys; MAC addresses and serial numbers; account emails and usernames on external services; personal data of other people.
- **Use placeholders** when a command or config needs one of the above (`<tailnet>.ts.net`, `<token>`), and point at the on-host path where the real value lives instead of copying it.
- **Already accepted**: private LAN addresses and segments (`192.168.x.y`), hostnames, the local domain `homelab`, hardware models and OS versions. These are the inventory this repository exists for.
- **Config files pulled from a host** are read in full and scrubbed before they are added: strip or replace every value covered above.
- **Untracked scratch files** in the working tree (notes, dumps, lists) stay out of commits unless I ask for them, and get reviewed like any other change when I do.
