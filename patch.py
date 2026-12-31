#!/usr/bin/env python3
"""Build a muOS port from your own copy of DDLC.

usage: patch.py SOURCE OUTPUT

SOURCE holds game/ (with .rpy sources and assets) and characters/.
"""
import glob, os, re, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
FILES = os.path.join(HERE, "files")

NAME_SCREEN = '''init -501 screen name_input(message, ok_action):
    modal True
    zorder 200
    style_prefix "confirm"
    add "gui/overlay/confirm.png"
    default upper = True

    frame:
        has vbox:
            xalign .5
            spacing 18
        label _(message):
            style "confirm_prompt"
            xalign 0.5
        text (player or "_"):
            xalign 0.5
        grid 9 3:
            xalign 0.5
            spacing 12
            for ch in ("ABCDEFGHIJKLMNOPQRSTUVWXYZ" if upper else "abcdefghijklmnopqrstuvwxyz"):
                textbutton ch action If(len(player) < 12, SetVariable("player", player + ch))
            textbutton " "
        hbox:
            xalign 0.5
            spacing 60
            textbutton "abc/ABC" action ToggleScreenVariable("upper")
            textbutton "Del" action SetVariable("player", player[:-1])
            textbutton _("OK") action [Play("sound", gui.activate_sound), ok_action]

'''

ASPECT_MENU = '''                vbox:
                    style_prefix "radio"
                    label _("Screen")
                    for shape, text in ((None, "Auto"), ("16:9", "16:9"), ("3:2", "3:2"), ("4:3", "4:3")):
                        textbutton text action [SetField(persistent, "aspect", shape), Notify("Restart the game to apply.")]

'''


def edit(game, name, pattern, repl, count=1):
    path = os.path.join(game, name)
    with open(path, encoding="utf-8-sig", newline="") as f:
        text = f.read()
    crlf = "\r\n" in text
    text = text.replace("\r\n", "\n")
    text, n = re.subn(pattern, lambda m: m.expand(repl), text, flags=re.M | re.S)
    if n != count:
        sys.exit("%s: expected %d match(es), found %d for %r" % (name, count, n, pattern))
    if crlf:
        text = text.replace("\n", "\r\n")
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(text)


def patch(game):
    edit(game, "definitions.rpy", r"python early:\n    import singleton\n\n    me = singleton\.SingleInstance\(\)\n\n", "")

    edit(game, "screens.rpy", r"init -501 screen name_input\(.*?(?=init -501 screen dialog\()", NAME_SCREEN.replace("\\", "\\\\"))
    edit(game, "screens.rpy", r"^            xoffset 50$", "            xoffset aspect_lerp(50, 0)")
    edit(game, "screens.rpy", r"^                if config\.developer:\n(?=                    vbox:\n                        style_prefix \"radio\"\n                        label _\(\"Rollback Side)", ASPECT_MENU + "                if config.developer:\n")

    edit(game, "effects.rpy", r"renpy\.display\.draw\.screenshot\(None, False\)", "renpy.display.draw.screenshot(renpy.game.interface.surftree)")
    edit(game, "effects.rpy", r"return srf\n", "return renpy.display.scale.smoothscale(srf, (1280, 720))\n")
    edit(game, "effects.rpy", r"timer delay action", "timer max(delay, 0.01) action", 2)
    edit(game, "effects.rpy", r"self\.width, self\.height = renpy\.get_physical_size\(\)\n            self\.height = self\.width \* 9 / 16\n", "self.width, self.height = 1280, 720\n")
    edit(game, "effects.rpy", r"self\.width, self\.height = renpy\.get_physical_size\(\).*?(?=            self\.number = number)", "self.width, self.height = 1280, 720\n\n")

    edit(game, "transforms.rpy", r"xcenter x\b", "xcenter int(640 + (x - 640) * aspect_k)", 11)

    for pos, wide, narrow in (("left", 100, 220), ("mid", 220, 285), ("right", 340, 355), ("glitch", 50, 210), ("m_glitch", 100, 220)):
        zoom = "" if pos == "glitch" else " zoom aspect_sticker_zoom"
        edit(game, "script-poemgame.rpy", r"(transform sticker_%s:\n    xcenter )%d " % (pos, wide), r"\g<1>aspect_lerp(%d, %d)%s " % (wide, narrow, zoom))

    edit(game, "splash.rpy", r'("gui/logo\.png"\n    subpixel True\n    xcenter )240', r"\g<1>aspect_lerp(240, 315)")
    edit(game, "splash.rpy", r"(image menu_particles:\n    2\.481\n    xpos )224", r"\g<1>aspect_lerp(224, 299)")


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    src, out = map(os.path.abspath, sys.argv[1:])
    if os.path.exists(out):
        sys.exit("Output folder already exists: " + out)
    if not glob.glob(os.path.join(src, "game", "*.rpy")):
        sys.exit("No .rpy files in %s/game" % src)

    root = os.path.join(out, "ddlc", "game")
    game = os.path.join(root, "game")
    shutil.copytree(os.path.join(src, "game"), game, ignore=shutil.ignore_patterns("*.rpyc", "saves", "cache", "firstrun"))
    shutil.copytree(os.path.join(src, "characters"), os.path.join(root, "characters"))
    for chr_file in glob.glob(os.path.join(src, "characters", "*.chr")):
        shutil.copy(chr_file, game)

    patch(game)
    with open(os.path.join(game, "script_version.txt"), "w") as f:
        f.write("(6, 99, 12)\n")
    shutil.copy(os.path.join(FILES, "zz_aspect.rpy"), game)
    shutil.copy(os.path.join(FILES, "ddlc.gptk"), os.path.join(out, "ddlc"))
    shutil.copy(os.path.join(FILES, "port.json"), out)
    launcher = os.path.join(out, "Doki Doki Literature Club.sh")
    shutil.copy(os.path.join(FILES, "Doki Doki Literature Club.sh"), launcher)
    os.chmod(launcher, 0o755)
    print("Done. Zip the contents of %s as ddlc.zip and put it in MUOS/PortMaster/autoinstall." % out)


if __name__ == "__main__":
    main()
