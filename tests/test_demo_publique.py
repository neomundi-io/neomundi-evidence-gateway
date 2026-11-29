"""La demonstration publique ne peut pas publier ce qu elle n a pas suivi.

🔴 CE QUE CE FICHIER VERROUILLE, ET CE QU IL A DEJA ATTRAPE

Le `.gitignore` de ce depot refuse `*.zip` a dessein : *« ce depot ne porte
pas de materiau de preuve, et un `git add .` ne doit jamais en publier un par
accident »*. La regle est bonne -- et elle a avale l Evidence Pack de la
demonstration, qui est le seul artefact publie DELIBEREMENT.

Sans ce garde-fou, la page serait partie avec :

  - un lien de telechargement rendant 404 ;
  - une entree de manifeste pour un fichier ABSENT ;
  - un verificateur annoncant « unknown file » pour un fichier que la page
    pretend publier.

Le manifeste aurait donc dit vrai sur un fichier qui n existe pas. C est la
forme locale du defaut que ce chantier traque partout : une absence qui
ressemble a une publication.

⚠ Ces controles ne jugent PAS le rendu de la page. Ils jugent ce qu un
visiteur peut reellement telecharger, et l accord entre ce qui est publie et
ce que le manifeste annonce.

    python tests/test_demo_publique.py
"""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
DEMO = RACINE / "docs" / "demo"

BILAN: list[tuple[str, str, str]] = []


def _dire(etat: str, intitule: str, detail: str = "") -> None:
    BILAN.append((etat, intitule, detail))
    print(f"[{etat:10}] {intitule}" + (f" - {detail}" if detail else ""))


def _manifeste() -> dict:
    return json.loads((DEMO / "data" / "manifest.json").read_text(encoding="utf-8"))


def _suivis() -> set[str]:
    """Les chemins REELLEMENT suivis par git sous `docs/demo/`."""
    sortie = subprocess.run(  # noqa: S603
        ["git", "ls-files", "docs/demo"],  # noqa: S607
        cwd=RACINE, capture_output=True, text=True, check=True,
    ).stdout
    return {ligne.strip() for ligne in sortie.splitlines() if ligne.strip()}


# --------------------------------------------------------------- controles
def controle_fichiers_presents() -> None:
    manquants = [
        a for a in ("index.html", "MAINTENANCE.md", "DEMO_HANDOVER.md",
                    "data/manifest.json", "data/observations.json",
                    "data/coverage.json", "data/integrations.json")
        if not (DEMO / a).is_file()
    ]
    _dire("FAIL" if manquants else "PASS",
          "la page et ses donnees existent",
          f"manquants : {manquants}" if manquants else "7 fichiers")


def controle_suivi_par_git() -> None:
    """🔴 Le controle qui a attrape le ZIP avale par `*.zip`."""
    try:
        suivis = _suivis()
    except (OSError, subprocess.CalledProcessError) as exc:
        _dire("NOT TESTED", "chaque fichier du manifeste est suivi par git",
              f"git indisponible : {exc}")
        return
    absents = [e["file"] for e in _manifeste()["files"]
               if f"docs/demo/{e['file']}" not in suivis]
    _dire("FAIL" if absents else "PASS",
          "chaque fichier du manifeste est SUIVI par git",
          f"au manifeste mais non suivis : {absents} - verifier .gitignore"
          if absents else f"{len(_manifeste()['files'])} fichiers")


def controle_empreintes() -> None:
    faux = []
    for e in _manifeste()["files"]:
        f = DEMO / e["file"]
        if not f.is_file():
            faux.append(f"{e['file']} absent")
            continue
        o = f.read_bytes()
        if len(o) != e["bytes"] or hashlib.sha256(o).hexdigest() != e["sha256"]:
            faux.append(e["file"])
    _dire("FAIL" if faux else "PASS",
          "chaque empreinte publiee est JUSTE", f"{faux}" if faux else "")


def controle_aucun_fichier_sans_empreinte() -> None:
    """Un fichier distribue dont l empreinte n est pas publiee ne peut pas
    etre verifie par son destinataire."""
    annonces = {e["file"] for e in _manifeste()["files"]}
    presents = {
        f"{d}/{f.name}" for d in ("artifacts", "data")
        for f in sorted((DEMO / d).glob("*"))
        if f.is_file() and f.name != "manifest.json"
    }
    orphelins, fantomes = sorted(presents - annonces), sorted(annonces - presents)
    _dire("FAIL" if (orphelins or fantomes) else "PASS",
          "aucun fichier publie n echappe au manifeste",
          f"sans empreinte : {orphelins} ; sans fichier : {fantomes}"
          if (orphelins or fantomes) else "")
    propre = all(e["file"] != "data/manifest.json" for e in _manifeste()["files"])
    _dire("PASS" if propre else "FAIL",
          "le manifeste ne contient pas sa propre empreinte")


def controle_liens() -> None:
    html = (DEMO / "index.html").read_text(encoding="utf-8")
    morts = [c for c in set(re.findall(r'(?:href|src)="((?:data|artifacts)/[^"]+)"', html))
             if not (DEMO / c).is_file()]
    _dire("FAIL" if morts else "PASS",
          "aucun lien de telechargement ne pointe dans le vide", f"{morts}" if morts else "")


def controle_aucun_verdict_de_conformite() -> None:
    """🔴 La propriete non negociable d une surface publique.

    Le controle juge la tournure AFFIRMATIVE. « is not a compliance rate »
    est une denegation, et elle doit rester : un controle par sous-chaine la
    prendrait pour la faute qu elle previent.
    """
    html = (DEMO / "index.html").read_text(encoding="utf-8").lower()
    negations = ("not ", "never ", "no ", "n't ")
    fautes = []
    for interdit in ("is compliant", "fully compliant", "compliance achieved",
                     "certified by", "we certify", "conformity established",
                     "compliance rate", "compliance score"):
        depart = 0
        while (i := html.find(interdit, depart)) != -1:
            if not any(n in html[max(0, i - 40):i] for n in negations):
                fautes.append(interdit)
                break
            depart = i + 1
    _dire("FAIL" if fautes else "PASS",
          "aucun verdict de conformite n est prononce",
          f"tournures affirmatives : {fautes}" if fautes else "")

    absentes = [r for r in ("not a certification", "not a declaration of conformity",
                            "no coverage level means") if r not in html]
    _dire("FAIL" if absentes else "PASS",
          "les denegations obligatoires sont presentes", f"{absentes}" if absentes else "")


def controle_observations_historiques() -> None:
    html = (DEMO / "index.html").read_text(encoding="utf-8").lower()
    absentes = [p for p in ("historical observations, not a live feed",
                            "nothing on this page is being measured right now")
                if p not in html]
    _dire("FAIL" if absentes else "PASS",
          "le corpus est declare HISTORIQUE, jamais en direct",
          f"{absentes}" if absentes else "")


def controle_quatre_notions() -> None:
    html = (DEMO / "index.html").read_text(encoding="utf-8")
    manquantes = [n for n in ("Integrity", "Authenticity", "Provenance",
                              "Regulatory coverage") if f">{n}<" not in html]
    denegations = [d for d in ("It establishes no origin", "It is not a compliance rate")
                   if d not in html]
    _dire("FAIL" if (manquantes or denegations) else "PASS",
          "les quatre notions sont separees, avec ce qu elles n etablissent PAS",
          f"{manquantes + denegations}" if (manquantes or denegations) else "")


def controle_aucun_secret() -> None:
    """🔴 Un depot public a deja publie des noms de pilotes une fois."""
    motifs = {
        "adresse e-mail": r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}",
        "cle d API": r"ct_(?:live|test|trial)_[A-Za-z0-9]{6,}",
        "prompt ou reponse": r'"(?:llm_prompt|llm_response|input_text|output_text)"\s*:',
        "chemin de machine": r"[A-Z]:\\Users\\|/home/[a-z]+/|/mnt/[a-z]/",
    }
    fautes = []
    for f in sorted(DEMO.rglob("*")):
        if not f.is_file() or f.suffix in (".pdf", ".zip"):
            continue
        texte = f.read_text(encoding="utf-8", errors="replace")
        for nom, motif in motifs.items():
            trouves = [t for t in re.findall(motif, texte)
                       if "neomundi.io" not in t and "@example" not in t]
            if trouves:
                fautes.append(f"{f.name}: {nom} {sorted(set(trouves))[:2]}")
    _dire("FAIL" if fautes else "PASS",
          "aucun secret ni contenu client dans les fichiers publies",
          f"{fautes}" if fautes else "e-mail, cle, prompt, chemin : zero")


def controle_projection() -> None:
    obs = json.loads((DEMO / "data" / "observations.json").read_text(encoding="utf-8"))
    brut = json.dumps(obs)
    souci = []
    if "governance_logs:" in brut:
        souci.append("retention_reference presente")
    if obs["count"] != len(obs["observations"]):
        souci.append("le decompte ne correspond pas")
    _dire("FAIL" if souci else "PASS",
          "la projection ne porte pas la reference de retention interne",
          f"{souci}" if souci else f"{obs['count']} observations")


def controle_couverture() -> None:
    cov = json.loads((DEMO / "data" / "coverage.json").read_text(encoding="utf-8"))
    souci = []
    if cov["counts_v3"].get("documented_by_measurement", 0) != 0:
        souci.append("le zero `documented_by_measurement` a disparu")
    if len(cov["requirements"]) != 30:
        souci.append(f"{len(cov['requirements'])} exigences au lieu de 30")
    if any("level_v1" not in r or "level_v3" not in r for r in cov["requirements"]):
        souci.append("une exigence ne publie pas ses DEUX lectures")
    if cov["mapping"]["legal_review"].get("reviewed", 0) != 0:
        souci.append("une relecture juridique est declaree OBTENUE")
    _dire("FAIL" if souci else "PASS",
          "la couverture publie le zero, les deux lectures et l etat de relecture",
          f"{souci}" if souci else "30 exigences, 0 documentee, 30 non relues")


def controle_aucun_niveau_abrege_a_l_envers() -> None:
    """🔴 Le defaut que ce controle fige, et qui etait EN LIGNE.

    La colonne « v1 » abregeait chaque niveau par son premier mot. Donc
    `evidence_missing` s affichait « evidence » -- une pastille qui se lit
    comme une preuve PRESENTE, soit l inverse exact de ce qu elle dit -- et
    `not_covered` s affichait « not », qui ne dit rien du tout.

    Une absence qui ressemble a une presence : c est la faute que tout ce
    produit existe pour empecher, et elle etait dans son propre affichage.
    """
    html = (DEMO / "index.html").read_text(encoding="utf-8")
    fautes = []
    if 'split(" ")[0]' in html:
        fautes.append("un niveau est encore abrege par son premier mot")
    for niveau, attendu in (("evidence_missing", "missing"),
                            ("not_covered", "not covered"),
                            ("not_assessable", "not assessable"),
                            ("partially_documented", "partial"),
                            ("documented_by_measurement", "documented")):
        if f'{niveau}:"{attendu}"' not in html:
            fautes.append(f"{niveau} n a pas la forme courte « {attendu} »")
    for piege in ('"evidence"', '"not"'):
        if f"_missing:{piege}" in html or f"_covered:{piege}" in html:
            fautes.append(f"forme courte inversible : {piege}")
    _dire("FAIL" if fautes else "PASS",
          "aucun niveau de couverture n est abrege a l envers",
          f"{fautes}" if fautes else "5 formes courtes, aucune inversible")


def main() -> int:
    if not DEMO.is_dir():
        print(f"FAIL : {DEMO} est absent")
        return 1
    controle_fichiers_presents()
    controle_suivi_par_git()
    controle_empreintes()
    controle_aucun_fichier_sans_empreinte()
    controle_liens()
    controle_aucun_verdict_de_conformite()
    controle_observations_historiques()
    controle_quatre_notions()
    controle_aucun_secret()
    controle_projection()
    controle_couverture()
    controle_aucun_niveau_abrege_a_l_envers()

    reussis = sum(1 for e, _, _ in BILAN if e == "PASS")
    echoues = sum(1 for e, _, _ in BILAN if e == "FAIL")
    non_eprouves = sum(1 for e, _, _ in BILAN if e == "NOT TESTED")
    print(f"\nBILAN : {reussis} PASS, {echoues} FAIL, {non_eprouves} NOT TESTED")
    return 1 if echoues else 0


if __name__ == "__main__":
    sys.exit(main())
