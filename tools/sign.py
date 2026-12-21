#!/usr/bin/env python3
"""
Semnează baza de definiții Torq Diag.

Folosire:  python tools/sign.py <cheie_privata.pem> [--app versionCode versionName url "note" [critical]]

- verifică fiecare fișier din v1/defs (JSON valid, id = numele fișierului, doar câmpurile cunoscute);
- scrie v1/index.json cu sha256 și versiunea fiecărui fișier;
- semnează index.json (ECDSA P-256 / SHA-256) în v1/index.json.sig.

Cheia privată NU se pune niciodată în repository.
"""
import base64, datetime, hashlib, json, os, sys
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "v1")
TARGETS = {"loadPct", "sootPct", "loadAuxPct", "sootG", "sootMeasG", "ashG", "kmSinceRegen", "minSinceRegen", "dpKpa",
           "inletC", "outletC", "oilKm", "oilDilutionPct", "lastRegenMin", "kmSinceDpfChange", "sootAfterRegenG",
           "regenCount", "regenFailed", "regenMode", "regenStage", "regenActive"}


def check(path, d):
    name = os.path.splitext(os.path.basename(path))[0]
    assert d["id"] == name, f"{path}: id trebuie să fie „{name}”"
    int(d["probe"], 16)
    for f in d["fields"]:
        assert f["target"] in TARGETS, f"{path}: țintă necunoscută {f['target']}"
        assert 0 <= int(f["did"], 16) <= 0xFFFF, f"{path}: adresă invalidă {f['did']}"
        assert set(f) <= {"did", "target", "expr", "min", "max", "minBytes", "fallback", "combine", "note"}, f"{path}: câmp necunoscut"


def main():
    if len(sys.argv) < 2:
        print(__doc__); sys.exit(1)
    key = serialization.load_pem_private_key(open(sys.argv[1], "rb").read(), password=None)
    old = {}
    idx_path = os.path.join(ROOT, "index.json")
    if os.path.exists(idx_path):
        prev = json.load(open(idx_path, encoding="utf-8"))
        old = {e["file"]: e for e in prev.get("defs", [])}
        app = prev.get("app")
    else:
        app = None
    if "--app" in sys.argv:
        a = sys.argv[sys.argv.index("--app") + 1:]
        app = {"versionCode": int(a[0]), "versionName": a[1], "url": a[2], "notes": a[3],
               "critical": len(a) > 4 and a[4] == "critical"}

    defs = []
    ddir = os.path.join(ROOT, "defs")
    for fn in sorted(os.listdir(ddir)):
        if not fn.endswith(".json"):
            continue
        p = os.path.join(ddir, fn)
        raw = open(p, "rb").read()
        check(p, json.loads(raw))
        h = hashlib.sha256(raw).hexdigest()
        rel = "defs/" + fn
        ver = old.get(rel, {}).get("version", 0)
        if old.get(rel, {}).get("sha256") != h:
            ver += 1
        defs.append({"file": rel, "sha256": h, "version": ver})

    index = {"schema": 1, "generated": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%MZ"), "defs": defs}
    if app:
        index["app"] = app
    data = json.dumps(index, ensure_ascii=False, indent=2).encode("utf-8")
    open(idx_path, "wb").write(data)
    sig = key.sign(data, ec.ECDSA(hashes.SHA256()))
    open(idx_path + ".sig", "w").write(base64.b64encode(sig).decode())
    print(f"Semnat: {len(defs)} definiții" + (f", aplicație {app['versionName']}" if app else ""))


if __name__ == "__main__":
    main()
