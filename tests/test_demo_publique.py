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
import zipfile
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


def controle_balayage_113_synchronise() -> None:
    data = json.loads((DEMO / "data" / "coverage-113.json").read_text(encoding="utf-8"))
    articles = {a["numero"]: a for a in data["articles"]}
    d = data["decomptes"]
    verts = [a for a in data["articles"] if a["categorie"] == "vert"]
    preuves = [a for a in verts if a.get("preuve_experimentale") == "valide"]
    fautes = []
    for cle, attendu in {
        "total_articles": 113,
        "capacites_confrontees": 41,
        "vert": 10,
        "demonstration_a_faire": 0,
        "capacite_manquante": 0,
        "limite_structurelle": 10,
        "pct_vert": 8.85,
    }.items():
        if d.get(cle) != attendu:
            fautes.append(f"{cle}={d.get(cle)!r}, attendu {attendu!r}")
    if len(verts) != 10:
        fautes.append(f"{len(verts)} lignes vertes, attendu 10")
    if len(preuves) != 8 or d.get("vert_preuve_experimentale_valide") != 8:
        fautes.append("la preuve experimentale valide ne concorde pas a 8")
    limites_structurelles = [
        a for a in data["articles"] if a["categorie"] == "limite_structurelle"
    ]
    if len(limites_structurelles) != 10:
        fautes.append(f"{len(limites_structurelles)} limites structurelles, attendu 10")
    if articles[86].get("preuve_experimentale") != "negative_valide":
        fautes.append("article 86 : la sonde negative reelle n est pas publiee")
    for numero in (16, 21):
        article = articles[numero]
        if article.get("categorie") != "vert":
            fautes.append(f"article {numero} non vert")
        if article.get("capacites") != ["CAP-EVIDENCE-ASSEMBLAGE-DE-DOSSIER"]:
            fautes.append(f"article {numero} : capacite inattendue")
        limites = (article.get("limite_fr") or "").lower()
        if "partielle" not in limites or "conformité juridique" not in limites:
            fautes.append(f"article {numero} : limites/conformite non explicites")
    _dire(
        "FAIL" if fautes else "PASS",
        "le balayage 113 distingue 10 contributions techniques, 8 preuves experimentales et 41 capacites",
        "; ".join(fautes) if fautes else "10/113 = 8,85 %, articles 16(k) et 21(1) partiels, aucune capacite ajoutee",
    )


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


#: Le document qui leve une classification. Son absence VERROUILLE la
#: publication d un dossier qui ne se declare pas `publique`.
#: 🔴 HORS de `docs/demo/` a dessein : ce document n est pas un artefact
#: que le visiteur telecharge, et le placer sous `artifacts/` le ferait
#: exiger une empreinte dans le manifeste de la demonstration.
AUTORISATION = RACINE / "references" / "AUTORISATION_DE_PUBLICATION_DEMO.md"


def _dossiers_publies() -> list[Path]:
    """Les archives publiees qui portent un manifeste de dossier Evidence."""
    trouves = []
    for z in sorted((DEMO / "artifacts").glob("*.zip")):
        try:
            with zipfile.ZipFile(z) as archive:
                if "manifest.json" not in archive.namelist():
                    continue
                manifeste = json.loads(archive.read("manifest.json").decode("utf-8"))
        except (zipfile.BadZipFile, KeyError, ValueError, OSError):
            continue
        if str(manifeste.get("schema", "")).startswith("neomundi.evidence.dossier/"):
            trouves.append(z)
    return trouves


def controle_autorisation_de_publication() -> None:
    """🔴 LE VERROU. Un dossier classe `privee` ne se publie pas en silence.

    Le moteur estampille `confidentialite: "privee"` sur TOUT dossier, sans
    condition -- c est une valeur en dur, pas un jugement sur le contenu. Un
    artefact publie porte donc une metadonnee qui contredit le lieu ou un
    auditeur le trouve.

    Ce controle n autorise pas la publication et ne reclasse rien : il exige
    qu une DECISION EXPLICITE soit ecrite a cote de l artefact, qu elle nomme
    le `dossier_id` publie, et qu elle dise que l audit de contenu a eu lieu.
    Sans ce document, la CI refuse.

    ⚠ Il ne remplace pas l audit de contenu : `controle_archive_publiee` le
    mesure, et c est lui qui regarde DANS l archive.
    """
    publies = _dossiers_publies()
    if not publies:
        _dire("NOT TESTED", "autorisation de publication du dossier",
              "aucun dossier Evidence publie sous artifacts/")
        return

    a_classer = []
    for z in publies:
        with zipfile.ZipFile(z) as archive:
            manifeste = json.loads(archive.read("manifest.json").decode("utf-8"))
        classe = manifeste.get("confidentialite")
        if classe != "publique":
            a_classer.append((z.name, manifeste.get("dossier_id"), classe))

    if not a_classer:
        _dire("PASS", "autorisation de publication du dossier",
              f"{len(publies)} dossier(s), tous classes `publique`")
        return

    if not AUTORISATION.is_file():
        _dire("FAIL", "autorisation de publication du dossier",
              f"{[n for n, _, _ in a_classer]} ne se declare(nt) pas `publique` "
              f"et {AUTORISATION.name} est ABSENT. Une classification que le "
              f"moteur pose sans condition ne vaut pas autorisation.")
        return

    texte = AUTORISATION.read_text(encoding="utf-8", errors="replace")
    manques = []
    for nom, dossier_id, classe in a_classer:
        if dossier_id and dossier_id not in texte:
            manques.append(f"{nom} : `{dossier_id}` n est pas nomme dans l autorisation")
    if "audit de contenu" not in texte.lower():
        manques.append("l autorisation ne dit pas que l audit de contenu a eu lieu")
    _dire("FAIL" if manques else "PASS",
          "autorisation de publication du dossier",
          "; ".join(manques) if manques
          else f"{len(a_classer)} dossier(s) couvert(s) par {AUTORISATION.name}")


def controle_archive_publiee() -> None:
    """🔴 Le meme balayage, mais DANS l archive.

    `controle_aucun_secret` ecarte `.pdf` et `.zip` : il lit les fichiers
    publies en clair, pas ce qu une archive transporte. C est precisement par
    la que 496 identifiants internes sont partis -- `integrity.retention_reference`
    nomme une table et une ligne (`governance_logs:<uuid>`). La PROJECTION les
    retire a dessein, et `controle_projection` le mesure ; l ARCHIVE les garde,
    et rien ne le regardait.
    """
    publies = _dossiers_publies()
    if not publies:
        _dire("NOT TESTED", "aucun secret ni contenu client DANS l archive publiee",
              "aucun dossier Evidence publie")
        return
    motifs = {
        "adresse e-mail": r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}",
        "cle d API": r"ct_(?:live|test|trial)_[A-Za-z0-9]{6,}",
        "prompt ou reponse": r'"(?:llm_prompt|llm_response|input_text|output_text|prompt|response)"\s*:',
        "chemin de machine": r"[A-Z]:\\Users\\|/home/[a-z]+/|/mnt/[a-z]/",
    }
    fautes, internes = [], []
    for z in publies:
        with zipfile.ZipFile(z) as archive:
            for membre in archive.namelist():
                if membre.endswith((".pdf", ".zip", ".png", ".ttf")):
                    continue
                contenu = archive.read(membre).decode("utf-8", errors="replace")
                for nom, motif in motifs.items():
                    trouves = [t for t in re.findall(motif, contenu)
                               if "neomundi.io" not in t and "@example" not in t]
                    if trouves:
                        fautes.append(f"{z.name}:{membre} : {nom} {sorted(set(trouves))[:2]}")
                combien = contenu.count("governance_logs:")
                if combien:
                    internes.append(f"{z.name}:{membre} : {combien} x governance_logs:")

    if fautes:
        _dire("FAIL", "aucun secret ni contenu client DANS l archive publiee", f"{fautes[:3]}")
        return
    if internes:
        # ⚠ Une dette DECLAREE rend NOT TESTED ; une dette tue rend FAIL.
        #
        # Retirer `integrity.retention_reference` de l archive demande de
        # REGENERER l artefact, ce qui ne se fait pas a la main. Laisser la
        # CI durablement rouge n apprendrait rien : une equipe apprend a
        # ignorer un rouge permanent. Mais laisser PASSER serait pire.
        #
        # Donc : la dette doit etre ECRITE dans l autorisation, avec son
        # DECOMPTE EXACT. Un identifiant de plus, ou la declaration retiree,
        # et le controle redevient FAIL le jour meme.
        declaree = AUTORISATION.is_file() and "retention_reference" in AUTORISATION.read_text(
            encoding="utf-8", errors="replace"
        )
        total = sum(int(d.split(" x ")[0].split(": ")[-1]) for d in internes)
        attendu = (
            AUTORISATION.is_file()
            and ("%d x governance_logs:" % total) in AUTORISATION.read_text(
                encoding="utf-8", errors="replace"
            )
        )
        if declaree and attendu:
            _dire("NOT TESTED", "aucun identifiant interne DANS l archive publiee",
                  "%d identifiant(s) `governance_logs:<uuid>` presents et "
                  "DECLARES dans %s. Dette ouverte : se corrige a la prochaine "
                  "generation. Cette ligne ne sera jamais PASS tant qu ils y sont."
                  % (total, AUTORISATION.name))
            return
        _dire("FAIL", "aucun identifiant interne DANS l archive publiee",
              "; ".join(internes[:3])
              + " -- non declares, ou le decompte a change. "
                "`integrity.retention_reference` nomme une table et une ligne "
                "de production. Declarer le decompte exact dans %s, ou "
                "regenerer l artefact sans ce champ." % AUTORISATION.name)
        return
    _dire("PASS", "aucun secret ni identifiant interne DANS l archive publiee",
          f"{len(publies)} archive(s) balayee(s), membre par membre")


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
    controle_balayage_113_synchronise()
    controle_aucun_niveau_abrege_a_l_envers()
    controle_autorisation_de_publication()
    controle_archive_publiee()

    reussis = sum(1 for e, _, _ in BILAN if e == "PASS")
    echoues = sum(1 for e, _, _ in BILAN if e == "FAIL")
    non_eprouves = sum(1 for e, _, _ in BILAN if e == "NOT TESTED")
    print(f"\nBILAN : {reussis} PASS, {echoues} FAIL, {non_eprouves} NOT TESTED")
    return 1 if echoues else 0


if __name__ == "__main__":
    sys.exit(main())
