# DDLC patch for muOS (RG35XX SP, 4:3)

Unofficial patch that builds a muOS / PortMaster port of Doki Doki Literature Club from your own copy.
Not affiliated with or endorsed by Team Salvato.

This repository contains no game art, audio, story or game files. Get the game from https://ddlc.moe and
follow https://teamsalvato.com/ip-guidelines. Do not share the built output.

## Build
1. Download the PC version from https://ddlc.moe.
2. With Python 3.9 or newer: `python3 convert.py ddlc-win.zip` (use your download's file name).
3. Copy the resulting `ddlc.zip` to `MUOS/PortMaster/autoinstall/` and open PortMaster.

The converter includes [unrpyc](https://github.com/CensoredUsername/unrpyc) (MIT, see `unrpyc/LICENSE`).

Needs the PortMaster `renpy_8.1.3` runtime, fetched on first launch with Wi-Fi.

## Status
Screen shape (Auto, 16:9, 3:2, 4:3) is under Settings; restart to apply.
Tested on desktop Ren'Py 8.1.3 at 640x480. Not fully played through. Some full-screen art may be cropped.

## License
MIT, for the patch and launcher only. The game belongs to Team Salvato.
