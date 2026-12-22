"""seal.py write DIR | seal.py verify DIR  -- MANIFEST.sha256 over every other file in DIR."""
import hashlib
import pathlib
import sys

NAME = "MANIFEST.sha256"


def digests(root):
    return {p.relative_to(root).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(root.rglob("*"))
            if p.is_file() and p.name != NAME and "__pycache__" not in p.parts}


def write(root):
    (root / NAME).write_text("".join(f"{h}  {n}\n" for n, h in digests(root).items()))


def verify(root):
    want = dict(reversed(line.split("  ", 1)) for line in (root / NAME).read_text().splitlines())
    have = digests(root)
    return sorted(n for n in want.keys() | have.keys() if want.get(n) != have.get(n))


if __name__ == "__main__":
    root = pathlib.Path(sys.argv[2])
    if sys.argv[1] == "write":
        write(root)
    else:
        bad = verify(root)
        print("manifest OK" if not bad else "manifest MISMATCH: " + ", ".join(bad))
        sys.exit(bool(bad))
