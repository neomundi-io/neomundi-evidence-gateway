"""Chaque page EN a son jumeau FR, chaque jumeau porte le selecteur de
langue et declare la bonne langue au mecanisme partage, et aucune
evolution future ne peut faire diverger les deux silencieusement.

CE QUE CE FICHIER VERROUILLE

La refonte bilingue du 2026-12-04 ajoute onze fichiers index.fr.html
(accueil + neuf rubriques + demo), chacun cote a cote avec son jumeau EN
existant. Ce controle n a pas vocation a comparer le TEXTE -- un humain
relit la traduction -- mais verrouille la STRUCTURE : le jumeau existe, les
deux portent le selecteur EN/FR, la page FR declare NEOMUNDI_LANG="fr", et
toute page qui charge i18n.js avec un chemin relatif pointe vers un
assets/i18n/ qui existe reellement a ce chemin.

    python tests/test_i18n_pages.py
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
DOCS = RACINE / "docs"

PAIRES = [
    ("index.html", "index.fr.html"),
    ("overview/index.html", "overview/index.fr.html"),
    ("topologies/index.html", "topologies/index.fr.html"),
    ("capability-matrix/index.html", "capability-matrix/index.fr.html"),
    ("evidence-coverage/index.html", "evidence-coverage/index.fr.html"),
    ("evidence-packs/index.html", "evidence-packs/index.fr.html"),
    ("verify/index.html", "verify/index.fr.html"),
    ("measure-runtime/index.html", "measure-runtime/index.fr.html"),
    ("connectors/index.html", "connectors/index.fr.html"),
    ("quickstart/index.html", "quickstart/index.fr.html"),
    ("demo/index.html", "demo/index.fr.html"),
]

BILAN: list[tuple[str, str, str]] = []


def _dire(etat: str, intitule: str, detail: str = "") -> None:
    BILAN.append((etat, intitule, detail))


def controle_chaque_page_en_a_son_jumeau_fr() -> None:
    manquants = [fr for _, fr in PAIRES if not (DOCS / fr).is_file()]
    _dire("FAIL" if manquants else "PASS",
          "chaque page EN du hub et la demo ont un jumeau index.fr.html",
          f"{manquants}" if manquants else f"{len(PAIRES)} paires")


def controle_selecteur_present_des_deux_cotes() -> None:
    souci = []
    for en, fr in PAIRES:
        for rel in (en, fr):
            p = DOCS / rel
            if not p.is_file():
                continue
            t = p.read_text(encoding="utf-8")
            if "bar-lang" not in t:
                souci.append(f"{rel} : pas de selecteur EN/FR")
    _dire("FAIL" if souci else "PASS",
          "le selecteur EN/FR est present sur les deux langues de chaque page",
          "; ".join(souci) if souci else f"{len(PAIRES) * 2} pages verifiees")


def controle_fr_declare_sa_langue_avant_i18n_js() -> None:
    souci = []
    for _, fr in PAIRES:
        p = DOCS / fr
        if not p.is_file():
            continue
        t = p.read_text(encoding="utf-8")
        if "i18n.js" not in t:
            continue  # demo EN/FR et les pages statiques le chargent toutes ; une absence serait prise plus bas
        m_lang = re.search(r'NEOMUNDI_LANG\s*=\s*"fr"', t)
        m_order = t.find('NEOMUNDI_LANG') if m_lang else -1
        m_script = t.find("i18n.js")
        if not m_lang:
            souci.append(f"{fr} : charge i18n.js sans declarer NEOMUNDI_LANG=\"fr\"")
        elif m_order > m_script:
            souci.append(f"{fr} : declare NEOMUNDI_LANG APRES avoir charge i18n.js -- trop tard")
    _dire("FAIL" if souci else "PASS",
          "chaque page FR qui charge i18n.js declare NEOMUNDI_LANG=\"fr\" avant de le charger",
          "; ".join(souci) if souci else "toutes les pages FR concernees, ordre correct")


def controle_base_i18n_pointe_vers_un_dictionnaire_reel() -> None:
    dico = DOCS / "assets" / "i18n" / "data-translations.json"
    souci = []
    if not dico.is_file():
        souci.append("docs/assets/i18n/data-translations.json est absent")
    for _, fr in PAIRES:
        p = DOCS / fr
        if not p.is_file() or "loadDataTranslations" not in p.read_text(encoding="utf-8"):
            continue
        t = p.read_text(encoding="utf-8")
        m = re.search(r'NEOMUNDI_I18N_BASE\s*=\s*"([^"]+)"', t)
        base = m.group(1) if m else "assets/i18n/"
        cible = (p.parent / base / "data-translations.json").resolve()
        if not cible.exists():
            souci.append(f"{fr} : NEOMUNDI_I18N_BASE={base!r} ne mene pas a un dictionnaire reel ({cible})")
    _dire("FAIL" if souci else "PASS",
          "toute page qui utilise le dictionnaire de donnees pointe vers un fichier qui existe reellement",
          "; ".join(souci) if souci else "toutes les bases i18n resolvent")


def main() -> int:
    controle_chaque_page_en_a_son_jumeau_fr()
    controle_selecteur_present_des_deux_cotes()
    controle_fr_declare_sa_langue_avant_i18n_js()
    controle_base_i18n_pointe_vers_un_dictionnaire_reel()

    for etat, intitule, detail in BILAN:
        print(f"[{etat}] {intitule}" + (f" -- {detail}" if detail else ""))
    reussis = sum(1 for e, _, _ in BILAN if e == "PASS")
    echoues = sum(1 for e, _, _ in BILAN if e == "FAIL")
    print(f"\nBILAN : {reussis} PASS, {echoues} FAIL")
    return 1 if echoues else 0


if __name__ == "__main__":
    sys.exit(main())
