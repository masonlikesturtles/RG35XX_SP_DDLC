#!/usr/bin/env python3
"""Turn your own DDLC download into a muOS port. Needs Python 3.9 or newer.

usage: convert.py DOWNLOAD [ddlc.zip]

DOWNLOAD is the PC zip from https://ddlc.moe, or the folder you extracted it to.
Your download is not changed.
"""
import glob, io, os, pickle, shutil, subprocess, sys, tempfile, zipfile, zlib

HERE = os.path.dirname(os.path.abspath(__file__))


class NoCode(pickle.Unpickler):
    """An archive index holds only plain data, so refuse anything else."""
    def find_class(self, module, name):
        # How Python 3 stores bytes in the older pickle format.
        if (module, name) in (("_codecs", "encode"), ("__builtin__", "bytes")):
            return super().find_class(module, name)
        raise pickle.UnpicklingError("Unexpected object in archive index")


def inside(folder, name):
    path = os.path.abspath(os.path.join(folder, name))
    if not path.startswith(os.path.abspath(folder) + os.sep):
        sys.exit("Unsafe file name in archive: " + name)
    return path


def extract_rpa(archive, out):
    with open(archive, "rb") as f:
        header = f.readline().split()
        if not header or header[0] != b"RPA-3.0":
            sys.exit("Unsupported archive: " + archive)
        offset, key = int(header[1], 16), int(header[2], 16)
        f.seek(offset)
        index = NoCode(io.BytesIO(zlib.decompress(f.read())), encoding="latin1").load()
        for name, parts in index.items():
            path = inside(out, name)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "wb") as dest:
                for part in parts:
                    start, length = part[0] ^ key, part[1] ^ key
                    prefix = part[2] if len(part) > 2 else b""
                    if isinstance(prefix, str):
                        prefix = prefix.encode("latin1")
                    f.seek(start)
                    dest.write(prefix + f.read(length - len(prefix)))


def find_game(folder):
    for root, _, files in os.walk(folder):
        if os.path.basename(root) == "game" and "scripts.rpa" in files:
            return root
    sys.exit("Could not find game/scripts.rpa. Use the PC download from https://ddlc.moe")


def main():
    if len(sys.argv) not in (2, 3):
        sys.exit(__doc__)
    source = os.path.abspath(sys.argv[1])
    output = os.path.abspath(sys.argv[2] if len(sys.argv) == 3 else "ddlc.zip")
    if not os.path.exists(source):
        sys.exit("Not found: " + source)
    if os.path.exists(output):
        sys.exit("Already exists, move it first: " + output)

    with tempfile.TemporaryDirectory() as work:
        if os.path.isfile(source):
            print("Unzipping...")
            with zipfile.ZipFile(source) as z:
                z.extractall(os.path.join(work, "download"))
            source = os.path.join(work, "download")
        original = find_game(source)

        stage = os.path.join(work, "stage")
        game = os.path.join(stage, "game")
        characters = os.path.join(stage, "characters")
        shutil.copytree(original, game, ignore=shutil.ignore_patterns("*.rpa", "saves", "cache", "firstrun"))
        print("Unpacking archives...")
        for archive in sorted(glob.glob(os.path.join(original, "*.rpa"))):
            extract_rpa(archive, game)

        print("Decompiling scripts...")
        subprocess.run([sys.executable, os.path.join(HERE, "unrpyc", "unrpyc.py"), "--clobber", "--no-init-offset", game], check=True)

        # The character files may be next to the game, or only inside the archives.
        os.makedirs(characters, exist_ok=True)
        beside = os.path.join(os.path.dirname(original), "characters")
        for folder in (game, beside):
            for chr_file in glob.glob(os.path.join(folder, "*.chr")):
                shutil.copy(chr_file, characters)
        missing = [n for n in ("monika", "natsuki", "sayori", "yuri")
                   if not os.path.exists(os.path.join(characters, n + ".chr"))]
        if missing:
            sys.exit("Missing character files: %s. Start from a fresh download." % ", ".join(missing))

        print("Applying the muOS patch...")
        built = os.path.join(work, "build")
        subprocess.run([sys.executable, os.path.join(HERE, "patch.py"), stage, built],
                       check=True, stdout=subprocess.DEVNULL)

        print("Zipping...")
        partial = output + ".part"
        with zipfile.ZipFile(partial, "w", zipfile.ZIP_DEFLATED) as z:
            for root, _, files in os.walk(built):
                for name in files:
                    path = os.path.join(root, name)
                    z.write(path, os.path.relpath(path, built))
        os.replace(partial, output)

    print("Done: %s\nCopy it to MUOS/PortMaster/autoinstall on your SD card, then open PortMaster." % output)


if __name__ == "__main__":
    main()
