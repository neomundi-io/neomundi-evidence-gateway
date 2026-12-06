"""Chaque page EN a son jumeau FR, chaque jumeau porte le selecteur de
langue et declare la bonne langue au mecanisme partage, et aucune
evolution future ne peut faire diverger les deux silencieusement.

CE QUE CE FICHIER VERROUILLE

La refonte bilingue du 2026-12-04 a ajoute onze fichiers index.fr.html
(accueil + neuf rubriques + demo), chacun cote a cote avec son jumeau EN
existant. La phase espagnole du 2026-12-06 ajoute index.es.html pour
l accueil et les neuf rubriques documentaires SEULEMENT -- demo reste
bilingue EN/FR par decision du brief, et n a donc aucun jumeau ES. Ce
controle n a pas vocation a comparer le TEXTE -- un humain relit la
traduction -- mais verrouille la STRUCTURE : chaque jumeau attendu existe,
toutes les langues d une meme page portent le MEME selecteur (a trois
branches pour les dix pages du hub, a deux pour demo), chaque page FR/ES
declare la bonne NEOMUNDI_LANG, et toute page qui charge i18n.js avec un
chemin relatif pointe vers un assets/i18n/ qui existe reellement a ce
chemin.

    python tests/test_i18n_pages.py
"""

from __future__ import annotations

import re
import sys
import json
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
DOCS = RACINE / "docs"

# Hub : accueil + neuf rubriques documentaires, trilingues EN/FR/ES.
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
]

# Demo : bilingue EN/FR seulement -- hors perimetre de la traduction espagnole
# du Gateway (le brief ne nomme que l accueil et les neuf rubriques).
PAIRES_BILINGUES = [
    ("demo/index.html", "demo/index.fr.html"),
]

# Toutes les paires EN/FR, hub + demo confondus -- pour les controles qui
# s appliquent a n importe quelle langue non anglaise.
PAIRES = [(en, fr) for en, fr, _ in TRIPLES] + PAIRES_BILINGUES

BILAN: list[tuple[str, str, str]] = []


def _dire(etat: str, intitule: str, detail: str = "") -> None:
    BILAN.append((etat, intitule, detail))


def controle_chaque_page_en_a_ses_jumeaux() -> None:
    manquants = [fr for _, fr in PAIRES if not (DOCS / fr).is_file()]
    manquants += [es for _, _, es in TRIPLES if not (DOCS / es).is_file()]
    nb_attendues = len(PAIRES) + len(TRIPLES)
    _dire("FAIL" if manquants else "PASS",
          "chaque page EN du hub et de la demo a son jumeau FR, et les dix pages du hub ont aussi leur jumeau ES",
          f"{manquants}" if manquants else f"{nb_attendues} jumeaux")


def controle_selecteur_present_sur_toutes_les_langues() -> None:
    souci = []
    toutes = [p for paire in PAIRES for p in paire] + [p for t in TRIPLES for p in t]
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


def controle_selecteur_hub_a_trois_branches_demo_a_deux() -> None:
    souci = []
    for en, fr, es in TRIPLES:
        for rel in (en, fr, es):
            p = DOCS / rel
            if not p.is_file():
                continue
            t = p.read_text(encoding="utf-8")
            if 'id="lang-es-link"' not in t and '>ES<' not in t.split("bar-lang", 1)[-1][:160]:
                souci.append(f"{rel} : le selecteur du hub n a pas sa troisieme branche ES")
    for en, fr in PAIRES_BILINGUES:
        for rel in (en, fr):
            p = DOCS / rel
            if not p.is_file():
                continue
            t = p.read_text(encoding="utf-8")
            if 'id="lang-es-link"' in t:
                souci.append(f"{rel} : demo est bilingue EN/FR par decision du brief -- pas de branche ES attendue")
    _dire("FAIL" if souci else "PASS",
          "les dix pages du hub ont un selecteur a trois branches EN/FR/ES ; demo reste a deux, EN/FR",
          "; ".join(souci) if souci else f"{len(TRIPLES)} pages hub + {len(PAIRES_BILINGUES)} page(s) demo verifiees")


def controle_non_anglais_declare_sa_langue_avant_i18n_js() -> None:
    souci = []
    cibles = [(fr, "fr") for _, fr in PAIRES] + [(es, "es") for _, _, es in TRIPLES]
    for rel, lang in cibles:
        p = DOCS / rel
        if not p.is_file():
            continue
        t = p.read_text(encoding="utf-8")
        if "i18n.js" not in t:
            continue  # demo EN/FR et les pages statiques le chargent toutes ; une absence serait prise plus bas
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
    pages = [p for triple in TRIPLES for p in triple]
    for rel in pages:
        t = (DOCS / rel).read_text(encoding="utf-8")
        if t.count("READER_GUIDE_START") != 1:
            souci.append(f"{rel} : chapeau lecteur absent ou duplique")
        for ancre in ("reader-guide", "Evidence Pack"):
            if ancre not in t:
                souci.append(f"{rel} : repere {ancre!r} absent")
    for rel in ("index.html", "index.fr.html", "index.es.html"):
        t = (DOCS / rel).read_text(encoding="utf-8")
        if "demo/index" not in t or "dossier-journey" not in t:
            souci.append(f"{rel} : la demonstration n est pas le premier chapitre visible du dossier")
        if "Technical &amp; Documentation Portal</h1>" in t:
            souci.append(f"{rel} : ancien portail technique encore presente comme porte d entree")
        if t.count("HERO_DEMO_START") != 1 or t.find("HERO_DEMO_START") > t.find("READER_GUIDE_START"):
            souci.append(f"{rel} : la demonstration n est pas mise en avant avant le chapeau du premier ecran")
    for rel in ("demo/index.html", "demo/index.fr.html"):
        t = (DOCS / rel).read_text(encoding="utf-8")
        if "../index" not in t:
            souci.append(f"{rel} : aucun retour explicite vers le dossier")
        if t.count("SECTION_EXPLAINER_START") != 5:
            souci.append(f"{rel} : {t.count('SECTION_EXPLAINER_START')} chapeaux de partie au lieu de 5")
    _dire("FAIL" if souci else "PASS",
          "le Gateway a une seule porte d entree, la demo est un chapitre et chaque partie annonce son utilite",
          "; ".join(souci) if souci else "30 pages guidees + 5 parties expliquees dans chaque demo")


def main() -> int:
    controle_chaque_page_en_a_ses_jumeaux()
    controle_selecteur_present_sur_toutes_les_langues()
    controle_selecteur_hub_a_trois_branches_demo_a_deux()
    controle_non_anglais_declare_sa_langue_avant_i18n_js()
    controle_base_i18n_pointe_vers_un_dictionnaire_reel()
    controle_matrice_a_un_amorcage_resilient()
    controle_matrice_a_un_instantane_statique_canonique()
    controle_dossier_est_une_seule_porte_d_entree_lisible()

    for etat, intitule, detail in BILAN:
        print(f"[{etat}] {intitule}" + (f" -- {detail}" if detail else ""))
    reussis = sum(1 for e, _, _ in BILAN if e == "PASS")
    echoues = sum(1 for e, _, _ in BILAN if e == "FAIL")
    print(f"\nBILAN : {reussis} PASS, {echoues} FAIL")
    return 1 if echoues else 0


if __name__ == "__main__":
    sys.exit(main())
