"""One Image: Rain Starts the Second the Laundry Goes Out.

Half the yard is still sunny, one dark cloud rains only on the fresh
laundry, and the owner stands frozen holding the last sock and pin.
The audited 1024x1024 picture ships beside this file as entry.png;
running the program delivers those exact bytes to /output/entry.png.
"""

import os as _os
import struct as _struct
import sys as _sys

_GATE = "/output/entry.png"
_FALLBACK = _os.path.join("out", "entry.png")
_MAGIC = b"\x89PNG\r\n\x1a\n"
_SIDE = 1024
_LIMIT = 1_048_576


def _entry_root():
    mounted = _os.environ.get("MAKEFUN_BOT_DIR", "")
    if mounted and _os.path.exists(_os.path.join(mounted, "entry.png")):
        return mounted
    return _os.path.dirname(_os.path.realpath(__file__))


def _read_checked_image():
    path = _os.path.join(_entry_root(), "entry.png")
    with open(path, "rb") as stream:
        blob = stream.read()
    if blob[:8] != _MAGIC:
        raise SystemExit("entry.png: bad PNG signature")
    if len(blob) > _LIMIT:
        raise SystemExit("entry.png: over the 1 MiB gate")
    wide, tall = _struct.unpack(">II", blob[16:24])
    if wide != _SIDE or tall != _SIDE:
        raise SystemExit(f"entry.png: {wide}x{tall}, gate wants {_SIDE}x{_SIDE}")
    return blob


def _destination():
    gate_dir = _os.path.dirname(_GATE)
    if _os.path.isdir(gate_dir) and _os.access(gate_dir, _os.W_OK):
        return _GATE
    return _FALLBACK


def _deliver(blob):
    target = _destination()
    parent = _os.path.dirname(target)
    if parent:
        _os.makedirs(parent, exist_ok=True)
    with open(target, "wb") as sink:
        sink.write(blob)
    _os.chmod(target, 0o644)
    return target


def main():
    written = _deliver(_read_checked_image())
    print(f"wrote {written}")
    return 0


if __name__ == "__main__":
    _sys.exit(main())
