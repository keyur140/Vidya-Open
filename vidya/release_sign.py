# Vidya Open: sign a release so that installed apps can prove an update really comes from the project (decision D28)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""Two commands, run by the project lead on their own computer:

  python -m vidya.release_sign keygen ~/vidya-release-key.pem     once: makes a private key OUTSIDE the project folder and
                                                                  writes the matching public key into app/js/update_key.js
  python -m vidya.release_sign sign ~/vidya-release-key.pem       every release: signs app/version.json

The private key must never be put in the project folder, the zip, or any chat. Whoever holds it can publish updates.
Method: ECDSA with curve P-256 and SHA-256 (built into every modern browser). What is signed: the version name and the
SHA-256 digest of the list of every file with its fingerprint."""
import base64
import json
import sys
from pathlib import Path

from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives.asymmetric.utils import decode_dss_signature

from .provenance import ROOT

APP = ROOT / "app"
_b64u = lambda n: base64.urlsafe_b64encode(n.to_bytes(32, "big")).rstrip(b"=").decode()
HEAD = """/* Vidya Open: public key for checking signed updates (decision D28).
   Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
   Conducted independently; not an official Brunel University London project.
   The app refuses any update that is not signed with the private key matching this public key. */
"""


def keygen(key_path: Path, app_dir: Path = APP) -> dict:
    key_path = Path(key_path).expanduser().resolve()
    if ROOT.resolve() in key_path.parents:
        raise SystemExit("Refusing: keep the private key OUTSIDE the project folder.")
    if key_path.exists():
        raise SystemExit(f"Refusing to overwrite an existing key: {key_path}")
    key = ec.generate_private_key(ec.SECP256R1())
    key_path.write_bytes(key.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()))
    key_path.chmod(0o600)
    pub = key.public_key().public_numbers()
    jwk = {"kty": "EC", "crv": "P-256", "x": _b64u(pub.x), "y": _b64u(pub.y)}
    (app_dir / "js" / "update_key.js").write_text(HEAD + "window.VIDYA_UPDATE_KEY = " + json.dumps(jwk) + ";\n", encoding="utf-8")
    return jwk


def sign(key_path: Path, app_dir: Path = APP) -> str:
    key = serialization.load_pem_private_key(Path(key_path).expanduser().read_bytes(), None)
    f = app_dir / "version.json"; m = json.loads(f.read_text(encoding="utf-8"))
    r, s = decode_dss_signature(key.sign((m["version"] + "\n" + m["digest"]).encode(), ec.ECDSA(hashes.SHA256())))
    m["signature"] = base64.b64encode(r.to_bytes(32, "big") + s.to_bytes(32, "big")).decode()     # the form browsers expect
    f.write_text(json.dumps(m, ensure_ascii=False, indent=0), encoding="utf-8")
    return m["signature"]


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] not in ("keygen", "sign"):
        raise SystemExit(__doc__)
    print(keygen(sys.argv[2]) if sys.argv[1] == "keygen" else sign(sys.argv[2]))
