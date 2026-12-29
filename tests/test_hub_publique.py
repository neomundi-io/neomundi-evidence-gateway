"""Le hub de navigation publique (docs/index.html et ses neuf rubriques) ne
publie rien hors liste, et aucun de ses liens internes n est mort.

CE QUE CE FICHIER NE FAIT PAS : il ne rejuge pas docs/demo/, deja gardee par
test_demo_publique.py. Il couvre les surfaces NEUVES de la refonte
2026-12-04 -- docs/index.html, docs/<rubrique>/index.html, docs/data/ -- qui
n existaient pas avant et qu aucun controle ne couvrait.

    python tests/test_hub_publique.py
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "tools"))

import fuite  # noqa: E402

DOCS = RACINE / "docs"
RUBRIQUES = (
    "overview", "topologies", "capability-matrix", "evidence-coverage",
    "evidence-packs", "verify", "measure-runtime", "connectors", "quickstart",
    # Rubrique Architecture, ajoutee le 2026-12-26.
    "architecture-functional", "architecture-technical", "architecture-solution",
    # Rubriques metrologiques, ajoutees le 2026-12-29. Les inscrire ICI n'est pas
    # une formalite : sans cette ligne le scan de fuite dedie IGNORE ces dossiers,
    # et rien ne le signale.
    "metrology", "guarantees",
)

BILAN: list[tuple[str, str, str]] = []


def _dire(etat: str, intitule: str, detail: str = "") -> None:
    BILAN.append((etat, intitule, detail))


def controle_les_neuf_rubriques_existent() -> None:
    # Le compte est DERIVE de RUBRIQUES, jamais ecrit en dur : un libelle fige
    # devient faux des la premiere rubrique ajoutee, sans qu'aucun test ne le voie.
    manquantes = [r for r in RUBRIQUES if not (DOCS / r / "index.html").is_file()]
    _dire("FAIL" if manquantes else "PASS",
          f"les {len(RUBRIQUES)} rubriques du plan editorial existent toutes",
          f"{manquantes}" if manquantes else f"{len(RUBRIQUES)} / {len(RUBRIQUES)}")


def controle_aucune_fuite_dans_le_hub() -> None:
    hits = fuite.scan_path(DOCS / "index.html") + [
        h for r in RUBRIQUES for h in fuite.scan_path(DOCS / r)
    ] + fuite.scan_path(DOCS / "data") + fuite.scan_path(DOCS / "assets")
    _dire("FAIL" if hits else "PASS",
          "aucune fuite (e-mail, cle, IP privee, chemin machine) dans le hub et ses rubriques",
          f"{hits}" if hits else "0 hit")


def controle_aucun_lien_interne_mort() -> None:
    """GitHub Pages sert UNIQUEMENT docs/ comme racine. Un lien dont la
    cible resolue existe sur le disque mais ECHAPPE a docs/ (via ../) est
    mort en production meme si `.exists()` rend True -- piege reel paye le
    2026-12-04 : le depot porte un demo/ A LA RACINE (demo.sh, sans rapport),
    distinct de docs/demo/, et `href="../demo/"` depuis docs/index.html
    resolvait vers CE demo/-la sans jamais etre scanne depuis le dehors.
    """
    docs_resolu = DOCS.resolve()
    pages = list(DOCS.rglob("index*.html"))
    casses = []
    for page in pages:
        texte = page.read_text(encoding="utf-8")
        sans_script = re.sub(r"<script\b.*?</script>", "", texte, flags=re.S)
        for m in re.finditer(r'(?:href|src)="([^"]+)"', sans_script):
            url = m.group(1)
            if url.startswith(("http://", "https://", "#", "mailto:")):
                continue
            # 🔴 Retirer la chaine de requete et le fragment AVANT de resoudre.
            # Sans cela, un parametre anti-cache legitime — `?v=organisation`,
            # ajoute aux trois visites guidees le 2026-12-29 — faisait declarer
            # ABSENT un fichier bien present : le chemin resolu portait le `?`.
            # Le controle devenait rouge sur `main` sans qu'aucun lien ne soit
            # casse, et un controle qui crie a tort finit par ne plus etre lu.
            # Ce n'est pas un assouplissement : le CHEMIN est toujours resolu,
            # et un chemin faux reste refuse.
            chemin_seul = url.split("?", 1)[0].split("#", 1)[0]
            if not chemin_seul:
                continue
            cible = (page.parent / chemin_seul).resolve()
            if not cible.exists():
                casses.append(f"{page.relative_to(RACINE)} -> {url} (absent)")
            elif docs_resolu not in (cible, *cible.parents):
                casses.append(f"{page.relative_to(RACINE)} -> {url} (hors de docs/, donc hors de ce que Pages sert)")
    _dire("FAIL" if casses else "PASS",
          "aucun lien interne mort dans les pages du hub, et aucun n echappe a la racine servie par Pages",
          "; ".join(casses) if casses else f"{len(pages)} page(s), tous les liens internes resolvent")


def controle_donnees_publiques_sont_un_json_valide() -> None:
    souci = []
    for nom in ("topologies.json", "capabilities.json", "coverage-current.json", "manifest.json"):
        chemin = DOCS / "data" / nom
        if not chemin.is_file():
            souci.append(f"{nom} absent")
            continue
        try:
            json.loads(chemin.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            souci.append(f"{nom} : JSON invalide -- {exc}")
    _dire("FAIL" if souci else "PASS",
          "les données du hub et leur manifeste sont du JSON valide",
          "; ".join(souci) if souci else "4 / 4")


def controle_manifest_concorde_avec_les_octets_servis() -> None:
    import hashlib
    manifest = json.loads((DOCS / "data" / "manifest.json").read_text(encoding="utf-8"))
    souci = []
    for entry in manifest["files"]:
        chemin = DOCS / "data" / entry["file"]
        if not chemin.is_file():
            souci.append(f"{entry['file']} : absent")
            continue
        octets = chemin.read_bytes()
        if len(octets) != entry["bytes"] or hashlib.sha256(octets).hexdigest() != entry["sha256"]:
            souci.append(f"{entry['file']} : empreinte divergente")
    _dire("FAIL" if souci else "PASS",
          "le manifeste de docs/data concorde octet pour octet avec ce qui est servi",
          "; ".join(souci) if souci else f"{len(manifest['files'])} fichier(s), 0 ecart")


def main() -> int:
    controle_les_neuf_rubriques_existent()
    controle_aucune_fuite_dans_le_hub()
    controle_aucun_lien_interne_mort()
    controle_donnees_publiques_sont_un_json_valide()
    controle_manifest_concorde_avec_les_octets_servis()

    for etat, intitule, detail in BILAN:
        print(f"[{etat}] {intitule}" + (f" -- {detail}" if detail else ""))
    reussis = sum(1 for e, _, _ in BILAN if e == "PASS")
    echoues = sum(1 for e, _, _ in BILAN if e == "FAIL")
    print(f"\nBILAN : {reussis} PASS, {echoues} FAIL")
    return 1 if echoues else 0


if __name__ == "__main__":
    sys.exit(main())
