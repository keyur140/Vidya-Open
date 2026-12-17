#!/usr/bin/env python3
# Vidya Open: make the release zip the same way every time, so the same commit gives the same file.
# Author: KEYUR SHAILESHKUMAR PATEL, ORCID https://orcid.org/0009-0008-5261-043X
# Affiliations: 1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; 2) KP26 Research Lab, London, UK
# Note: Conducted independently; not an official Brunel University London project.
# Usage: python3 scripts/make_release_zip.py [output.zip]
# Every file that git tracks goes in, in sorted order, under vidya-open-<version>/, with one fixed date and one
# fixed file mode, so nothing depends on the clock or the computer. Prints the SHA-256 of the zip.
import hashlib, os, re, subprocess, sys, zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIXED_DATE = (2026, 12, 17, 0, 0, 0)        # date of the first public release; written on every entry


def version() -> str:
    return re.search(r'__version__\s*=\s*"([^"]+)"', open(os.path.join(ROOT, "vidya", "__init__.py"), encoding="utf-8").read()).group(1)


def build(out: str | None = None) -> tuple[str, str, int]:
    v = version(); prefix = f"vidya-open-{v}/"
    out = out or os.path.join(ROOT, f"vidya-open-{v}.zip")
    files = sorted(subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT).decode("utf-8").split("\0")[:-1])
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for f in files:
            zi = zipfile.ZipInfo(prefix + f, date_time=FIXED_DATE)
            zi.compress_type = zipfile.ZIP_DEFLATED; zi.create_system = 3; zi.external_attr = 0o100644 << 16
            with open(os.path.join(ROOT, f), "rb") as fh:
                z.writestr(zi, fh.read(), compresslevel=9)
    h = hashlib.sha256()
    with open(out, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return out, h.hexdigest(), len(files)


if __name__ == "__main__":
    out, sha, n = build(sys.argv[1] if len(sys.argv) > 1 else None)
    print(f"{sha}  {os.path.basename(out)}")
    print(f"{n} files, {os.path.getsize(out):,} bytes", file=sys.stderr)
