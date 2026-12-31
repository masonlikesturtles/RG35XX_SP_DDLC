#!/bin/bash
XDG_DATA_HOME=${XDG_DATA_HOME:-$HOME/.local/share}
if [ -d "/opt/system/Tools/PortMaster/" ]; then
  controlfolder="/opt/system/Tools/PortMaster"
elif [ -d "/opt/tools/PortMaster/" ]; then
  controlfolder="/opt/tools/PortMaster"
elif [ -d "$XDG_DATA_HOME/PortMaster/" ]; then
  controlfolder="$XDG_DATA_HOME/PortMaster"
else
  controlfolder="/roms/ports/PortMaster"
fi
source $controlfolder/control.txt
[ -f "${controlfolder}/mod_${CFW_NAME}.txt" ] && source "${controlfolder}/mod_${CFW_NAME}.txt"
get_controls

GAMEDIR=/$directory/ports/ddlc
cd "$GAMEDIR"
> "$GAMEDIR/log.txt" && exec > >(tee "$GAMEDIR/log.txt") 2>&1

runtime="renpy_8.1.3"
if [ ! -f "$controlfolder/libs/${runtime}.squashfs" ]; then
  $ESUDO $controlfolder/harbourmaster --quiet --no-check runtime_check "${runtime}.squashfs"
fi
if [ ! -f "$controlfolder/libs/${runtime}.squashfs" ]; then
  pm_message "Ren'Py 8.1.3 runtime is missing. Connect to Wi-Fi and launch again."
  sleep 5
  exit 1
fi
renpydir="$GAMEDIR/renpy"
$ESUDO mkdir -p "$renpydir"
$ESUDO umount "$renpydir" 2>/dev/null
$ESUDO mount "$controlfolder/libs/${runtime}.squashfs" "$renpydir"

mkdir -p "$GAMEDIR/conf"
bind_directories ~/.renpy "$GAMEDIR/conf"

export SDL_GAMECONTROLLERCONFIG="$sdl_controllerconfig"
export DISPLAY_WIDTH DISPLAY_HEIGHT
export PYTHONHOME="$renpydir"
export PYTHONPATH="$renpydir/lib/python3.9"
if [ -f "${controlfolder}/libgl_${CFW_NAME}.txt" ]; then
  source "${controlfolder}/libgl_${CFW_NAME}.txt"
else
  source "${controlfolder}/libgl_default.txt"
fi

$GPTOKEYB "startRENPY" -c "$GAMEDIR/ddlc.gptk" &
pm_platform_helper "$renpydir/lib/py3-linux-aarch64/startRENPY"
"$renpydir/startRENPY" "$GAMEDIR/game"

if [[ "$PM_CAN_MOUNT" != "N" ]]; then
  $ESUDO umount "$renpydir"
fi
pm_finish
