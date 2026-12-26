"""Coherence documentaire du dossier entreprise.

Ce controle existe parce qu un chiffre juste le jour ou il est ecrit devient
faux sans que personne ne le voie. Il compare ce que les PAGES affirment a ce
que les DONNEES canoniques portent, et refuse l ecart.

    python tests/test_coherence_documentaire.py
    python tests/test_coherence_documentaire.py --api https://api.neomundi.io

🔴 CE QUE CE CONTROLE NE FAIT PAS : il ne juge pas la qualite editoriale, il
ne verifie pas qu une capacite existe reellement -- le registre canonique en
repond -- et il ne remplace ni test_i18n_pages.py (parite des langues) ni
test_hub_publique.py (liens morts et fuites). Il ferme un trou precis : la
derive entre un chiffre publie et sa source.

Sans reseau par defaut. Avec --api, il ajoute une ligne NON BLOQUANTE
comparant la version de mesure SERVIE a celles declarees dans les projections.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
DOCS = RACINE / "docs"

# Les trois pages d architecture, dans leurs trois langues.
ARCHI = ("architecture-functional", "architecture-technical", "architecture-solution")
LANGUES = ("index.html", "index.fr.html", "index.es.html")

# Vocabulaire qui n a pas sa place sur une surface publique d entreprise :
# identifiants de defauts internes, chemins de code prives, noms d hotes.
MOTIFS_INTERNES = (
    (r"\bEVPACK-\d{3}\b", "identifiant de defaut interne"),
    (r"\bAPIREM-\d{3}\b", "identifiant de defaut interne"),
    (r"\bTEAM-\d{3}\b", "identifiant de defaut interne"),
    (r"\bARCH-MAITRE-\d{3}\b", "identifiant de defaut interne"),
    (r"\bCAPABILITY-MATRIX-[A-Z0-9-]+\b", "identifiant de chantier interne"),
    (r"govern-v3/app/", "chemin de code d un depot prive"),
    (r"\bprod-cpu\b", "nom d hote d infrastructure"),
    (r"neomundi-ci-\d|neomundi-lab-exec|neomundi-opengatellm-test", "nom d instance d infrastructure"),
)

BILAN: list[tuple[str, str, str]] = []


def _dire(etat: str, intitule: str, detail: str = "") -> None:
    BILAN.append((etat, intitule, detail))


def _pages_architecture() -> list[Path]:
    return [DOCS / r / f for r in ARCHI for f in LANGUES]


def _nombres_mis_en_avant(texte: str) -> list[int]:
    """Les grands chiffres des cartes `.kicker`, ceux qu un lecteur retient."""
    motif = r'<div class="kicker" style="font-size:2rem;letter-spacing:0">(\d+)</div>'
    return [int(n) for n in re.findall(motif, texte)]


def controle_les_chiffres_publies_viennent_des_donnees() -> None:
    """Un chiffre mis en avant doit exister dans les donnees canoniques."""
    capacites = json.loads((DOCS / "data" / "capabilities.json").read_text(encoding="utf-8"))
    topologies = json.loads((DOCS / "data" / "topologies.json").read_text(encoding="utf-8"))

    # Les integrations ont leur propre source publique, celle que la page
    # connectors/ rend deja. Publier un autre chiffre ailleurs serait une
    # contradiction interne au dossier -- c est exactement ce qu on refuse.
    integrations = json.loads((DOCS / "demo" / "data" / "integrations.json").read_text(encoding="utf-8"))

    attendus = {
        capacites["decomptes"]["declarees"],
        capacites["decomptes"]["comptabilisees"],
        topologies["decomptes"]["total"],
        topologies["decomptes"]["par_etat"].get("demontre", -1),
        *integrations["counts"].values(),
    }

    souci = []
    for page in _pages_architecture():
        for n in _nombres_mis_en_avant(page.read_text(encoding="utf-8")):
            if n not in attendus:
                souci.append(f"{page.relative_to(DOCS)} met en avant {n}, absent des donnees")
    _dire("FAIL" if souci else "PASS",
          "chaque chiffre mis en avant par une page d architecture existe dans les donnees canoniques",
          "; ".join(souci) if souci else f"valeurs autorisees {sorted(attendus)}")


def controle_les_trois_langues_portent_les_memes_chiffres() -> None:
    """Une divergence de chiffre entre langues est une erreur, jamais un choix."""
    souci = []
    for rubrique in ARCHI:
        vus = {f: _nombres_mis_en_avant((DOCS / rubrique / f).read_text(encoding="utf-8"))
               for f in LANGUES}
        if len(set(map(tuple, vus.values()))) > 1:
            souci.append(f"{rubrique} : " + " / ".join(f"{f}={v}" for f, v in vus.items()))
    _dire("FAIL" if souci else "PASS",
          "les trois langues d une page d architecture portent les memes chiffres",
          "; ".join(souci) if souci else f"{len(ARCHI)} rubrique(s) alignee(s)")


def _chiffres_connecteurs(texte: str) -> set[tuple[int, ...]]:
    """Les triplets « actifs / execution reelle / distribues » annonces dans la prose.

    Une page les ecrit de trois facons -- pastille, phrase, tableau -- et c est
    justement la que la contradiction se loge : une pastille disait 14 pendant
    que le corps de la meme page disait « 9 des 10 ».
    """
    vus: set[tuple[int, ...]] = set()
    for motif in (
        r"(\d+)\s+(?:active connectors|connecteurs actifs|conectores activos)"
        r"</span>\s*(\d+)\s+\S+\s+\S+[^0-9]{0,40}?(\d+)",
        r"(\d+)\s+of the\s+(\d+)\s+active connectors[^.]*?(\d+)\s+ship",
        r"(\d+)\s+des\s+(\d+)\s+connecteurs actifs[^.]*?(\d+)\s+sont distribu",
        r"(\d+)\s+de los\s+(\d+)\s+conectores activos[^.]*?(\d+)\s+se distribu",
    ):
        for trouve in re.findall(motif, texte, flags=re.S):
            vus.add(tuple(sorted(int(n) for n in trouve)))
    return vus


def controle_les_chiffres_de_connecteurs_ne_se_contredisent_pas() -> None:
    """Un meme triplet partout, ou la page ment a un endroit.

    🔴 Ce controle existe parce que l erreur a ete commise : les pages ont ete
    « alignees » sur une projection de demonstration qui ne portait que 10 des
    20 connecteurs du registre canonique. Elle SOUS-DECLARAIT une capacite
    demontree, ce qui est une faute de meme gravite qu une surdeclaration.
    """
    souci: list[str] = []
    vus: dict[str, set[tuple[int, ...]]] = {}
    for rubrique in ARCHI:
        triplets: set[tuple[int, ...]] = set()
        for fichier in LANGUES:
            triplets |= _chiffres_connecteurs(
                (DOCS / rubrique / fichier).read_text(encoding="utf-8"))
        if len(triplets) > 1:
            souci.append(f"{rubrique} : " + " vs ".join(
                "/".join(map(str, t)) for t in sorted(triplets)))
        vus[rubrique] = triplets
    if not any(vus.values()):
        souci.append("aucun triplet trouve : le motif ne reconnait plus la prose publiee")
    _dire("FAIL" if souci else "PASS",
          "les chiffres de connecteurs ne se contredisent pas, dans une page ni entre langues",
          "; ".join(souci) if souci else "triplet unique "
          + "/".join(map(str, sorted(set().union(*vus.values()))[0]))
          + f" sur {sum(1 for v in vus.values() if v)} rubrique(s) qui l annoncent")


def controle_projection_de_demonstration_vs_pages() -> None:
    """Non bloquant, et volontairement.

    La projection `docs/demo/data/integrations.json` est empreintee dans le
    manifeste de demonstration et couverte par une declaration de publication :
    la regenerer est une decision de publication, pas un geste de maintenance.
    🔴 Ce controle rend donc l ecart VISIBLE sans toucher a la donnee -- comme
    celui des versions de mesure, et pour la meme raison.
    """
    chemin = DOCS / "demo" / "data" / "integrations.json"
    if not chemin.exists():
        _dire("NOT TESTED", "projection de demonstration des connecteurs",
              "fichier absent")
        return
    comptes = json.loads(chemin.read_text(encoding="utf-8")).get("counts", {})
    projete = tuple(sorted(
        comptes.get(cle, 0) for cle in ("active", "evidence_e2_or_better", "published")))
    pages: set[tuple[int, ...]] = set()
    for page in _pages_architecture():
        pages |= _chiffres_connecteurs(page.read_text(encoding="utf-8"))
    if not pages:
        _dire("NOT TESTED", "projection de demonstration des connecteurs",
              "aucun triplet trouve dans les pages")
        return
    ecart = [t for t in pages if t != projete]
    detail = ("pages " + " ".join("/".join(map(str, t)) for t in sorted(pages))
              + " ; projection de demonstration " + "/".join(map(str, projete)))
    if ecart:
        detail += (" -- la projection est un instantane plus ancien ;"
                   " NE PAS aligner les pages dessus : l autorite est le"
                   " registre canonique de la bibliotheque de connecteurs")
    _dire("PASS", "ecart entre la projection de demonstration et les pages (non bloquant)",
          detail)


def controle_le_decompte_des_topologies_ne_confond_pas_documente_et_demontre() -> None:
    """🔴 Le defaut reel paye ici : 34 topologies DOCUMENTEES, 14 DEMONTREES.

    Annoncer 34 comme un total qualifie surdeclare d un facteur 2,4.
    """
    topologies = json.loads((DOCS / "data" / "topologies.json").read_text(encoding="utf-8"))
    total = topologies["decomptes"]["total"]
    demontre = topologies["decomptes"]["par_etat"].get("demontre", 0)

    pieges = (
        (fr"{total}\s*</div>\s*<p>\s*(topologies qualifi|qualified topolog|topolog[ií]as cualific)", "le total presente comme qualifie"),
    )
    souci = []
    for page in _pages_architecture():
        texte = page.read_text(encoding="utf-8")
        for motif, quoi in pieges:
            if re.search(motif, texte, re.I | re.S):
                souci.append(f"{page.relative_to(DOCS)} : {quoi}")
    _dire("FAIL" if souci else "PASS",
          "aucune page ne presente le total des topologies comme un total qualifie",
          "; ".join(souci) if souci else f"{total} documentees, {demontre} demontrees -- distinction tenue")


def controle_aucun_identifiant_interne_publie() -> None:
    """Identifiants de defauts, chemins de depots prives, noms d hotes.

    ⚠ Un identifiant deja present dans les DONNEES publiques generees est
    tolere : le registre canonique publie deliberement certaines limites avec
    leur identifiant, et la page capability-matrix les rend. Ce controle vise
    ce qui est ecrit A LA MAIN dans une page, pas la projection canonique.
    """
    publies = set()
    for fichier in (DOCS / "data").glob("*.json"):
        texte = fichier.read_text(encoding="utf-8")
        for motif, _ in MOTIFS_INTERNES:
            publies |= set(re.findall(motif, texte))

    souci = []
    pages = sorted(DOCS.rglob("index*.html"))
    for page in pages:
        texte = page.read_text(encoding="utf-8")
        for motif, quoi in MOTIFS_INTERNES:
            for trouve in set(re.findall(motif, texte)) - publies:
                souci.append(f"{page.relative_to(DOCS)} : {quoi} ({trouve})")
    detail = f"{len(pages)} page(s) examinee(s)"
    if publies:
        detail += f" ; {len(publies)} identifiant(s) tolere(s) car presents dans les donnees canoniques"
    _dire("FAIL" if souci else "PASS",
          "aucun identifiant interne, chemin de depot prive ou nom d hote ecrit a la main dans une page",
          "; ".join(sorted(set(souci))[:6]) if souci else detail)


def controle_les_projections_citent_leur_source_et_sa_date() -> None:
    """Un chiffre sans date n est pas un fait : la projection doit se dater."""
    souci = []
    for nom, cle in (("capabilities.json", "source_registre_version"),
                     ("topologies.json", "source_matrice_version")):
        donnees = json.loads((DOCS / "data" / nom).read_text(encoding="utf-8"))
        for champ in ("generated_on", cle):
            valeur = donnees.get(champ)
            if not (isinstance(valeur, str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}", valeur)):
                souci.append(f"{nom} : {champ} absent ou non date ({valeur!r})")
    _dire("FAIL" if souci else "PASS",
          "chaque projection publique porte sa date de generation et la version datee de sa source",
          "; ".join(souci) if souci else "2 projections datees")


def controle_version_servie_vs_versions_publiees(api: str | None) -> None:
    """NON BLOQUANT. Rend VISIBLE qu une qualification precede la version servie.

    🔴 Il ne faut SURTOUT PAS reecrire ces versions : dans la matrice, une
    version de mesure est le RELEVE de ce que l API servait pendant cette
    epreuve. La remplacer falsifierait la preuve. Ce controle sert a ce que
    l ecart soit su, pas efface.
    """
    topologies = json.loads((DOCS / "data" / "topologies.json").read_text(encoding="utf-8"))
    publiees = sorted({
        (t.get("versions") or {}).get("version_de_mesure_servie")
        for t in topologies["topologies"]
    } - {None})
    semver = sorted(v for v in publiees if re.fullmatch(r"\d+\.\d+\.\d+", v or ""))

    if not api:
        _dire("NOT TESTED",
              "version de mesure servie comparee aux versions des qualifications publiees",
              f"hors ligne ; versions presentes dans la matrice : {semver or 'aucune'} "
              "(relancer avec --api pour comparer)")
        return

    try:
        import urllib.request
        # Route publique, sans cle et non facturee. Un en-tete d agent est
        # necessaire : la requete nue est refusee en amont du service.
        requete = urllib.request.Request(
            f"{api.rstrip('/')}/v1/health",
            headers={"User-Agent": "neomundi-coherence-check/1.0", "Accept": "application/json"},
        )
        with urllib.request.urlopen(requete, timeout=20) as reponse:
            servie = json.load(reponse).get("measurement_version")
    except Exception as erreur:  # noqa: BLE001 - une sonde indisponible n est pas un echec
        _dire("NOT TESTED",
              "version de mesure servie comparee aux versions des qualifications publiees",
              f"sonde injoignable : {type(erreur).__name__}")
        return

    anterieures = [v for v in semver if v != servie]
    detail = f"servie {servie} ; qualifications publiees {semver or 'aucune'}"
    if anterieures:
        detail += (f" -- {len(anterieures)} version(s) anterieure(s) : la page doit dire que ces "
                   "qualifications ont ete conduites sous une version anterieure, et ne pas les reecrire")
    _dire("PASS", "version de mesure servie comparee aux versions des qualifications publiees", detail)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--api", help="base de l API de mesure, pour la ligne non bloquante")
    arguments = parser.parse_args()

    controle_les_chiffres_publies_viennent_des_donnees()
    controle_les_trois_langues_portent_les_memes_chiffres()
    controle_les_chiffres_de_connecteurs_ne_se_contredisent_pas()
    controle_projection_de_demonstration_vs_pages()
    controle_le_decompte_des_topologies_ne_confond_pas_documente_et_demontre()
    controle_aucun_identifiant_interne_publie()
    controle_les_projections_citent_leur_source_et_sa_date()
    controle_version_servie_vs_versions_publiees(arguments.api)

    for etat, intitule, detail in BILAN:
        print(f"[{etat}] {intitule}" + (f" -- {detail}" if detail else ""))
    reussis = sum(1 for e, _, _ in BILAN if e == "PASS")
    echoues = sum(1 for e, _, _ in BILAN if e == "FAIL")
    non_testes = sum(1 for e, _, _ in BILAN if e == "NOT TESTED")
    print(f"\nBILAN : {reussis} PASS, {echoues} FAIL, {non_testes} NOT TESTED")
    return 1 if echoues else 0


if __name__ == "__main__":
    sys.exit(main())
