"""Le generateur de manifeste doit reproduire, a l octet, le manifeste
REELLEMENT publie -- et exclure toujours lui-meme de sa propre liste.

Ce controle est la codification d une verification faite a la main pendant la
refonte 2026-12-04 : docs/demo/data/manifest.json ne couvre QUE artifacts/ et
data/, jamais la page elle-meme. Un generateur qui marcherait sur tout
docs/demo/ produirait un manifeste PLUS LARGE que celui publie, et les
controles de test_demo_publique.py qui en dependent rougiraient.

    python tests/test_generation_manifeste.py
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "tools"))

import generate_manifest as gm  # noqa: E402

BILAN: list[tuple[str, str, str]] = []


def _dire(etat: str, intitule: str, detail: str = "") -> None:
    BILAN.append((etat, intitule, detail))


def controle_reproduit_le_manifeste_demo_publie() -> None:
    publie = json.loads((RACINE / "docs" / "demo" / "data" / "manifest.json").read_text(encoding="utf-8"))
    recalcule = gm.collect(RACINE / "docs" / "demo", ["artifacts", "data"])

    fa = {f["file"]: f["sha256"] for f in publie["files"]}
    fb = {f["file"]: f["sha256"] for f in recalcule}

    souci = []
    if set(fa) != set(fb):
        souci.append(f"ensembles de chemins differents : publie-seul={set(fa)-set(fb)} recalcule-seul={set(fb)-set(fa)}")
    for chemin in set(fa) & set(fb):
        if fa[chemin] != fb[chemin]:
            souci.append(f"{chemin} : empreinte divergente")

    _dire("FAIL" if souci else "PASS",
          "le generateur reproduit a l octet le manifeste demo REELLEMENT publie",
          "; ".join(souci) if souci else f"{len(fa)} fichier(s), 0 divergence")


def controle_exclut_toujours_lui_meme() -> None:
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp)
        (base / "a.json").write_text("{}", encoding="utf-8")
        (base / "manifest.json").write_text('{"files": []}', encoding="utf-8")
        entries = gm.collect(base, ["."])
    noms = [e["file"] for e in entries]
    souci = "manifest.json" in noms
    _dire("FAIL" if souci else "PASS",
          "manifest.json ne se cite jamais lui-meme, meme s il existe deja au moment du calcul",
          f"{noms}")


def controle_empreinte_correspond_aux_octets_reels() -> None:
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp)
        contenu = b"contenu de test, verifiable"
        (base / "x.bin").write_bytes(contenu)
        entries = gm.collect(base, ["."])
    attendu = hashlib.sha256(contenu).hexdigest()
    obtenu = entries[0]["sha256"] if entries else None
    _dire("PASS" if obtenu == attendu else "FAIL",
          "l empreinte ecrite est bien le sha256 des octets du fichier, pas une valeur de convenance",
          f"attendu={attendu} obtenu={obtenu}")


def main() -> int:
    controle_reproduit_le_manifeste_demo_publie()
    controle_exclut_toujours_lui_meme()
    controle_empreinte_correspond_aux_octets_reels()

    for etat, intitule, detail in BILAN:
        print(f"[{etat}] {intitule}" + (f" -- {detail}" if detail else ""))
    reussis = sum(1 for e, _, _ in BILAN if e == "PASS")
    echoues = sum(1 for e, _, _ in BILAN if e == "FAIL")
    print(f"\nBILAN : {reussis} PASS, {echoues} FAIL")
    return 1 if echoues else 0


if __name__ == "__main__":
    sys.exit(main())
