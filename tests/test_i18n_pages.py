"""Verifie les pages EN/FR/ES du dossier et les anciens liens de demo.

    python tests/test_i18n_pages.py
"""

from __future__ import annotations

import re
import sys
import json
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
DOCS = RACINE / "docs"
sys.path.insert(0, str(RACINE / "tools"))
import dossier_navigation

# Accueil et chapitres du dossier, en anglais, francais et espagnol.
TRIPLES = [
    ("index.html", "index.fr.html", "index.es.html"),
    ("overview/index.html", "overview/index.fr.html", "overview/index.es.html"),
    ("topologies/index.html", "topologies/index.fr.html", "topologies/index.es.html"),
    ("capability-matrix/index.html", "capability-matrix/index.fr.html", "capability-matrix/index.es.html"),
    ("evidence-coverage/index.html", "evidence-coverage/index.fr.html", "evidence-coverage/index.es.html"),
    ("evidence-packs/index.html", "evidence-packs/index.fr.html", "evidence-packs/index.es.html"),
    ("verify/index.html", "verify/index.fr.html", "verify/index.es.html"),
    ("measure-runtime/index.html", "measure-runtime/index.fr.html", "measure-runtime/index.es.html"),
    ("connectors/index.html", "connectors/index.fr.html", "connectors/index.es.html"),
    ("quickstart/index.html", "quickstart/index.fr.html", "quickstart/index.es.html"),
    ("evaluate/index.html", "evaluate/index.fr.html", "evaluate/index.es.html"),
    ("capabilities/index.html", "capabilities/index.fr.html", "capabilities/index.es.html"),
    ("metrology/index.html", "metrology/index.fr.html", "metrology/index.es.html"),
    ("guarantees/index.html", "guarantees/index.fr.html", "guarantees/index.es.html"),
    ("integrate/index.html", "integrate/index.fr.html", "integrate/index.es.html"),
    ("security/index.html", "security/index.fr.html", "security/index.es.html"),
    ("architecture-functional/index.html", "architecture-functional/index.fr.html", "architecture-functional/index.es.html"),
    ("architecture-technical/index.html", "architecture-technical/index.fr.html", "architecture-technical/index.es.html"),
    ("architecture-solution/index.html", "architecture-solution/index.fr.html", "architecture-solution/index.es.html"),
]

PAIRES = [(en, fr) for en, fr, _ in TRIPLES]

BILAN: list[tuple[str, str, str]] = []


def _dire(etat: str, intitule: str, detail: str = "") -> None:
    BILAN.append((etat, intitule, detail))


def controle_chaque_page_en_a_ses_jumeaux() -> None:
    manquants = [fr for _, fr in PAIRES if not (DOCS / fr).is_file()]
    manquants += [es for _, _, es in TRIPLES if not (DOCS / es).is_file()]
    nb_attendues = len(PAIRES) + len(TRIPLES)
    _dire("FAIL" if manquants else "PASS",
          "chaque page du dossier a ses versions FR et ES",
          f"{manquants}" if manquants else f"{nb_attendues} jumeaux")


def controle_selecteur_present_sur_toutes_les_langues() -> None:
    souci = []
    toutes = [p for triple in TRIPLES for p in triple]
    for rel in toutes:
        p = DOCS / rel
        if not p.is_file():
            continue
        t = p.read_text(encoding="utf-8")
        if "bar-lang" not in t:
            souci.append(f"{rel} : pas de selecteur de langue")
    _dire("FAIL" if souci else "PASS",
          "le selecteur de langue est present sur chaque langue de chaque page",
          "; ".join(souci) if souci else f"{len(toutes)} pages verifiees")


def controle_selecteur_hub_a_trois_branches() -> None:
    souci = []
    for en, fr, es in TRIPLES:
        for rel in (en, fr, es):
            p = DOCS / rel
            if not p.is_file():
                continue
            t = p.read_text(encoding="utf-8")
            if 'id="lang-es-link"' not in t and '>ES<' not in t.split("bar-lang", 1)[-1][:160]:
                souci.append(f"{rel} : le selecteur du hub n a pas sa troisieme branche ES")
    _dire("FAIL" if souci else "PASS",
          "chaque chapitre du dossier propose les trois langues",
          "; ".join(souci) if souci else f"{len(TRIPLES)} chapitres verifies")


def controle_non_anglais_declare_sa_langue_avant_i18n_js() -> None:
    souci = []
    cibles = [(fr, "fr") for _, fr in PAIRES] + [(es, "es") for _, _, es in TRIPLES]
    for rel, lang in cibles:
        p = DOCS / rel
        if not p.is_file():
            continue
        t = p.read_text(encoding="utf-8")
        if "i18n.js" not in t:
            continue
        m_lang = re.search(rf'NEOMUNDI_LANG\s*=\s*"{lang}"', t)
        m_order = t.find('NEOMUNDI_LANG') if m_lang else -1
        m_script = t.find("i18n.js")
        if not m_lang:
            souci.append(f"{rel} : charge i18n.js sans declarer NEOMUNDI_LANG=\"{lang}\"")
        elif m_order > m_script:
            souci.append(f"{rel} : declare NEOMUNDI_LANG APRES avoir charge i18n.js -- trop tard")
    _dire("FAIL" if souci else "PASS",
          "chaque page FR ou ES qui charge i18n.js declare la bonne NEOMUNDI_LANG avant de le charger",
          "; ".join(souci) if souci else "toutes les pages FR/ES concernees, ordre correct")


def controle_base_i18n_pointe_vers_un_dictionnaire_reel() -> None:
    dico = DOCS / "assets" / "i18n" / "data-translations.json"
    souci = []
    if not dico.is_file():
        souci.append("docs/assets/i18n/data-translations.json est absent")
    cibles = [fr for _, fr in PAIRES] + [es for _, _, es in TRIPLES]
    for rel in cibles:
        p = DOCS / rel
        if not p.is_file() or "loadDataTranslations" not in p.read_text(encoding="utf-8"):
            continue
        t = p.read_text(encoding="utf-8")
        m = re.search(r'NEOMUNDI_I18N_BASE\s*=\s*"([^"]+)"', t)
        base = m.group(1) if m else "assets/i18n/"
        cible = (p.parent / base / "data-translations.json").resolve()
        if not cible.exists():
            souci.append(f"{rel} : NEOMUNDI_I18N_BASE={base!r} ne mene pas a un dictionnaire reel ({cible})")
    _dire("FAIL" if souci else "PASS",
          "toute page qui utilise le dictionnaire de donnees pointe vers un fichier qui existe reellement",
          "; ".join(souci) if souci else "toutes les bases i18n resolvent")


def controle_matrice_a_un_amorcage_resilient() -> None:
    souci = []
    for rel in TRIPLES[3]:
        t = (DOCS / rel).read_text(encoding="utf-8")
        attendus = (
            "site.js?v=20261206-2",
            "i18n.js?v=20261206-2",
            "NEOMUNDI_ASSET_ERRORS",
            "setTimeout",
            "clearTimeout",
            'typeof fetchJSON !== "function"',
        )
        absents = [marqueur for marqueur in attendus if marqueur not in t]
        if absents:
            souci.append(f"{rel} : garde-fous absents {absents}")
    _dire("FAIL" if souci else "PASS",
          "la Capability Matrix invalide le cache et sort toujours de l etat de chargement, succes ou echec",
          "; ".join(souci) if souci else "EN / FR / ES")


def controle_matrice_a_un_instantane_statique_canonique() -> None:
    data = json.loads((DOCS / "data" / "capabilities.json").read_text(encoding="utf-8"))
    ids = {c["id"] for c in data["capacites"]}
    attendu = (
        data["decomptes"]["declarees"],
        data["decomptes"]["comptabilisees"],
        len(data["decomptes"]["par_domaine"]),
    )
    souci = []
    for rel in TRIPLES[3]:
        t = (DOCS / rel).read_text(encoding="utf-8")
        compteurs = tuple(
            int(re.search(rf'id="{id_}">(\d+)', t).group(1))
            for id_ in ("s-decl", "s-cnt", "s-dom")
        )
        cartes = set(re.findall(r'<span class="mono">(CAP-[^<]+)</span>', t))
        if compteurs != attendu:
            souci.append(f"{rel} : compteurs {compteurs} != {attendu}")
        if cartes != ids:
            souci.append(f"{rel} : cartes statiques divergentes ({len(cartes)} / {len(ids)})")
        if 'id="list" class="loading"' in t:
            souci.append(f"{rel} : etat de chargement vide encore publie")
    _dire("FAIL" if souci else "PASS",
          "la Capability Matrix publie un instantane statique complet derive du JSON canonique",
          "; ".join(souci) if souci else f"EN / FR / ES : {len(ids)} cartes, compteurs {attendu}")


def controle_dossier_est_une_seule_porte_d_entree_lisible() -> None:
    souci = []
    for triple in TRIPLES[1:]:
        for rel in triple:
            t = (DOCS / rel).read_text(encoding="utf-8")
            if t.count("READER_GUIDE_START") != 1 or "reader-guide" not in t:
                souci.append(f"{rel} : chapeau lecteur absent ou duplique")
    for rel in TRIPLES[0]:
        t = (DOCS / rel).read_text(encoding="utf-8")
        for rubrique in ("evidence-packs", "integrate", "evaluate"):
            if f'class="card link" href="{rubrique}/{rel}"' not in t:
                souci.append(f"{rel} : pas d'acces direct vers {rubrique}")
    for triple in TRIPLES:
        for rel in triple:
            t = (DOCS / rel).read_text(encoding="utf-8")
            if re.search(r'href="(?:\.\./)?demo/(?:index[^"]*|#[^"]*|)"', t):
                souci.append(f"{rel} : lien de navigation vers la demo retiree")
    for rel in TRIPLES[0][:2]:
        t = (DOCS / "demo" / rel).read_text(encoding="utf-8")
        if f'<meta http-equiv="refresh" content="0; url=../{rel}">' not in t:
            souci.append(f"demo/{rel} : redirection absente ou mauvaise langue")
        if f'href="../{rel}"' not in t or "<script" in t:
            souci.append(f"demo/{rel} : la page doit uniquement mener au dossier")
    _dire("FAIL" if souci else "PASS",
          "l accueil donne trois acces directs et les anciens liens de demo menent au dossier",
          "; ".join(souci) if souci else "trois accueils et deux redirections verifies")


def controle_sommaire_commun() -> None:
    """Keep the saved HTML usable without JavaScript, in the chosen language."""
    souci = dossier_navigation.sync()
    pages = {f for triple in TRIPLES for f in triple}
    for path in pages:
        source = (DOCS / path).read_text(encoding="utf-8")
        nav = source.split('<nav id="contents"', 1)[1].split('</nav>', 1)[0]
        links = re.findall(r'<a href="([^"]+)"', nav)
        expected = {p for p in pages if Path(p).name == Path(path).name}
        actual = {((DOCS / path).parent / href).resolve().relative_to(DOCS).as_posix()
                  for href in links}
        if actual != expected or len(links) != len(expected) or nav.count('aria-current="page"') != 1:
            souci.append(f"{path} : sommaire incomplet, duplique ou langue incorrecte")
        if path.startswith("evidence-packs/"):
            # Les raccourcis du hero peuvent repeter un lien de telechargement.
            # Les quatre cartes de reference, elles, doivent rester sous l'ancre.
            zone = re.search(r'<div id="downloads"[^>]*>(.*?)</a>\s*</div>', source, re.S)
            files = re.findall(r'href="\.\./demo/artifacts/([^"]+)"', zone.group(1) + '</a>') if zone else []
            expected_files = {
                "executive-report.pdf", "detailed-evidence-report.pdf",
                "evidence-pack-248-original.zip", "evidence-pack-248-original.zip.jws",
            }
            all_files = re.findall(r'href="\.\./demo/artifacts/([^"]+)"', source)
            if (source.count('id="downloads"') != 1 or len(files) != 4
                    or set(files) != expected_files or set(all_files) != expected_files):
                souci.append(f"{path} : les quatre pieces doivent partager une ancre unique")
    _dire("FAIL" if souci else "PASS", "sommaire du dossier et pieces de reference",
          "; ".join(souci) if souci else f"{len(pages)} pages verifiees")


def controle_conservation():
    """Les trois versions distinguent les extraits et les expériences internes."""
    regles = {
        "index.fr.html": ("extraits", "propres expériences", "questions et réponses", "14 jours"),
        "index.html": ("excerpts", "own experiments", "questions and responses", "14 days"),
        "index.es.html": ("fragmentos", "propios experimentos", "preguntas y respuestas", "14 días"),
    }
    soucis = []
    for fichier, (*attendus, promesse) in regles.items():
        texte = (DOCS / "security" / fichier).read_text(encoding="utf-8").lower()
        if promesse in texte or not all(terme in texte for terme in attendus):
            soucis.append(fichier)
    _dire("FAIL" if soucis else "PASS", "conservation et campagnes internes",
          ", ".join(soucis) if soucis else "3 langues")


def main() -> int:
    controle_chaque_page_en_a_ses_jumeaux()
    controle_selecteur_present_sur_toutes_les_langues()
    controle_selecteur_hub_a_trois_branches()
    controle_non_anglais_declare_sa_langue_avant_i18n_js()
    controle_base_i18n_pointe_vers_un_dictionnaire_reel()
    controle_matrice_a_un_amorcage_resilient()
    controle_matrice_a_un_instantane_statique_canonique()
    controle_dossier_est_une_seule_porte_d_entree_lisible()
    controle_sommaire_commun()
    controle_conservation()

    for etat, intitule, detail in BILAN:
        print(f"[{etat}] {intitule}" + (f" -- {detail}" if detail else ""))
    reussis = sum(1 for e, _, _ in BILAN if e == "PASS")
    echoues = sum(1 for e, _, _ in BILAN if e == "FAIL")
    print(f"\nBILAN : {reussis} PASS, {echoues} FAIL")
    return 1 if echoues else 0


if __name__ == "__main__":
    sys.exit(main())
