#!/usr/bin/env python3
"""Le Space public ne publie que ce qu il a REELLEMENT joue.

🔴 CE QUE CE FICHIER FERME
--------------------------

`huggingface/evidence-lab/` est un banc public : n importe qui y joue le
verificateur sur deux archives du corpus et lit la sortie. Trois facons de le
rendre faux, et chacune a sa porte ici :

  1. **Ecrire le resultat au lieu de le mesurer.** Un decompte recopie dans la
     source du Space serait juste le jour de sa redaction et faux le jour ou le
     corpus bouge. Le cas « aucun verdict ecrit dans la source » l interdit.
  2. **Epingler des octets qui ne sont pas ceux du corpus.** Le Space lit les
     archives a un commit fige ; si `PINNED.json` designait une empreinte que
     le corpus ne declare pas, le Space montrerait un verdict sur un materiau
     qu il croit identifier. Les cas d epinglage le confrontent a l arbre ET au
     `SHA256SUMS` du corpus.
  3. **Annoncer une version que le depot a depassee.** Le Space annonce le
     verificateur `0.4.2` ; si le depot passe a la suivante, l annonce devient
     fausse en silence. Les cas de version la confrontent a
     `neomundi_evidence/__init__.py`.

🔴 ET LA QUATRIEME, LA PLUS COUTEUSE : un garde-fou dont on n a jamais vu
l echec. Les trois controles d integrite du Space sont donc mis en echec POUR
DE BON ici -- empreinte falsifiee, declaration de source falsifiee, version
fausse -- et le refus attendu est verifie, pas suppose.

CE QU IL N ETABLIT PAS
----------------------

Que le Space TOURNE sur Hugging Face. `gradio` n est pas installe ici a
dessein : ce fichier eprouve ce qui peut l etre hors ligne et sans lui. L etat
d execution du Space se lit sur le Hub, et nulle part ailleurs.

⚠ Une exemption, declaree plutot que cachee : `app.py` ecrit la phrase « exit
code `2` » en expliquant ce que fait `--strict`. C est une REGLE de l outil,
documentee dans son aide, pas un resultat mesure. Le cas qui suit n interdit
donc que les DECOMPTES de verdict.
"""

from __future__ import annotations

import copy
import json
import re
import sys
import tempfile
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
SPACE = RACINE / "huggingface" / "evidence-lab"
CONFORMANCE = RACINE / "verifier" / "conformance"

sys.path.insert(0, str(SPACE))

import corpus as corpus_space  # noqa: E402
import textes as textes_space  # noqa: E402

bilan: list[tuple[str, str, str]] = []


def noter(etat: str, intitule: str, detail: str = "") -> None:
    bilan.append((etat, intitule, detail))
    print("[%-10s] %s%s" % (etat, intitule, " - " + detail if detail else ""))


def entete(chemin: Path) -> dict:
    """Le bloc YAML de tete d une carte, lu sans dependance."""
    texte = chemin.read_text(encoding="utf-8")
    if not texte.startswith("---\n"):
        return {}
    brut = texte.split("---\n", 2)[1]
    champs: dict = {}
    cle_liste = None
    for ligne in brut.splitlines():
        if ligne.startswith("  - ") and cle_liste:
            champs[cle_liste].append(ligne[4:].strip())
            continue
        if ":" not in ligne:
            continue
        cle, _, valeur = ligne.partition(":")
        cle, valeur = cle.strip(), valeur.strip()
        if not valeur:
            cle_liste = cle
            champs[cle] = []
        else:
            cle_liste = None
            champs[cle] = valeur
    return champs


def cas_carte() -> None:
    carte = SPACE / "README.md"
    if not carte.is_file():
        noter("FAIL", "la carte du Space existe", str(carte))
        return
    champs = entete(carte)

    for cle in ("title", "emoji", "sdk", "sdk_version", "app_file", "license",
                "short_description"):
        if champs.get(cle):
            noter("PASS", "la carte declare `%s`" % cle, str(champs[cle])[:48])
        else:
            noter("FAIL", "la carte declare `%s`" % cle,
                  "absent : le Hub refuse la carte ou choisit a notre place")

    description = str(champs.get("short_description", ""))
    if len(description) <= 60:
        noter("PASS", "`short_description` tient dans la limite du Hub",
              "%d caracteres sur 60" % len(description))
    else:
        noter("FAIL", "`short_description` tient dans la limite du Hub",
              "%d caracteres : au-dela de 60 le Hub leve `Invalid metadata in "
              "README.md` AVANT tout envoi" % len(description))

    fichier = SPACE / str(champs.get("app_file", ""))
    if fichier.is_file():
        noter("PASS", "`app_file` designe un fichier reel", fichier.name)
    else:
        noter("FAIL", "`app_file` designe un fichier reel", str(fichier))


def cas_epinglage() -> None:
    epingle = corpus_space.charger_epingle()

    divergents = []
    for nom, piece in epingle["files"].items():
        source = RACINE / piece["path"]
        if not source.is_file():
            divergents.append("%s : absent de l arbre" % piece["path"])
            continue
        octets = source.read_bytes()
        import hashlib
        obtenue = hashlib.sha256(octets).hexdigest()
        if obtenue != piece["sha256"]:
            divergents.append("%s : arbre %s, epingle %s"
                              % (piece["path"], obtenue, piece["sha256"]))
        elif len(octets) != piece["bytes"]:
            divergents.append("%s : %d octets, epingle %d"
                              % (piece["path"], len(octets), piece["bytes"]))
    if divergents:
        noter("FAIL", "chaque piece epinglee est celle de l arbre",
              " ; ".join(divergents))
    else:
        noter("PASS", "chaque piece epinglee est celle de l arbre",
              "%d pieces, empreinte et taille" % len(epingle["files"]))

    declare = {}
    for ligne in (CONFORMANCE / "SHA256SUMS").read_text(
            encoding="utf-8").splitlines():
        if "  " in ligne:
            somme, _, chemin = ligne.partition("  ")
            declare[chemin.strip()] = somme.strip()

    ecarts = []
    for chemin, attendue in epingle["cross_checks"]["sha256sums_declares"].items():
        if declare.get(chemin) != attendue:
            ecarts.append("%s : corpus %s, epingle %s"
                          % (chemin, declare.get(chemin), attendue))
    if ecarts:
        noter("FAIL", "l epinglage est celui que le corpus DECLARE",
              " ; ".join(ecarts))
    else:
        noter("PASS", "l epinglage est celui que le corpus DECLARE",
              "confronte au SHA256SUMS du corpus, pas a lui-meme")

    version = (CONFORMANCE / "VERSION").read_text(encoding="utf-8").strip()
    if version == epingle["corpus_version"]:
        noter("PASS", "la version de corpus epinglee est celle de l arbre",
              version)
    else:
        noter("FAIL", "la version de corpus epinglee est celle de l arbre",
              "arbre %s, epingle %s" % (version, epingle["corpus_version"]))

    sys.path.insert(0, str(RACINE))
    import neomundi_evidence  # noqa: E402

    if epingle["verifier_version"] == neomundi_evidence.__version__:
        noter("PASS", "la version de verificateur epinglee est celle du depot",
              epingle["verifier_version"])
    else:
        noter("FAIL", "la version de verificateur epinglee est celle du depot",
              "depot %s, epingle %s -- le Space annonce et installe une "
              "version que le depot a depassee"
              % (neomundi_evidence.__version__, epingle["verifier_version"]))

    if neomundi_evidence.REVISION_DU_PROTOCOLE in epingle["protocol"]:
        noter("PASS", "la revision de protocole epinglee est celle du depot",
              epingle["protocol"])
    else:
        noter("FAIL", "la revision de protocole epinglee est celle du depot",
              "depot %s, epingle %s"
              % (neomundi_evidence.REVISION_DU_PROTOCOLE, epingle["protocol"]))


def cas_ci() -> None:
    """La carte affirme que la CI eprouve ces deux codes. On le verifie.

    🔴 Sans ce cas, la phrase « asserted by the repository's CI on every push »
    serait une affirmation sur nous-memes, invérifiable par le lecteur.
    """
    epingle = corpys = corpus_space.charger_epingle()
    flux = (RACINE / ".github" / "workflows" / "tests.yml").read_text(
        encoding="utf-8")
    cas = {c["key"]: c for c in epingle["cases"]}

    manquants = []
    for cle in ("intact", "tampered"):
        chemin = epingle["files"][cas[cle]["archive"]]["path"]
        if chemin not in flux:
            manquants.append(chemin)
    if manquants:
        noter("FAIL", "les deux archives du Space sont celles que la CI joue",
              "absentes de tests.yml : %s" % " ; ".join(manquants))
    else:
        noter("PASS", "les deux archives du Space sont celles que la CI joue",
              "tests.yml les nomme toutes les deux")

    attendus = ('attendre 0 verify "$V"', 'attendre 1 verify "$A"',
                'attendre 2 verify "$V" --strict')
    absents = [a for a in attendus if a not in flux]
    if absents:
        noter("FAIL", "la CI fige les codes de sortie que le Space affiche",
              "assertions absentes : %s" % " ; ".join(absents))
    else:
        noter("PASS", "la CI fige les codes de sortie que le Space affiche",
              "0 sur l intacte, 1 sur l alteree, 2 en mode strict")


def cas_bilingue() -> None:
    langues = textes_space.LANGUES
    cles = {langue: set(textes_space.TEXTES[langue]) for langue in langues}
    reference = cles[langues[0]]
    ecarts = {langue: reference ^ cles[langue] for langue in langues}
    manquantes = {l: sorted(e) for l, e in ecarts.items() if e}
    if manquantes:
        noter("FAIL", "aucune cle de prose ne manque dans une langue",
              json.dumps(manquantes, ensure_ascii=False))
    else:
        noter("PASS", "aucune cle de prose ne manque dans une langue",
              "%d cles, %d langues" % (len(reference), len(langues)))

    vides = [(l, c) for l in langues for c in cles[l]
             if not str(textes_space.TEXTES[l][c]).strip()]
    if vides:
        noter("FAIL", "aucune prose n est vide", str(vides))
    else:
        noter("PASS", "aucune prose n est vide",
              "une cle vide s afficherait comme un bloc blanc, sans rien dire")


def cas_aucun_resultat_ecrit() -> None:
    """Aucun DECOMPTE de verdict n est ecrit dans la source du Space."""
    motif = re.compile(r"\d+\s*(?:PASS|FAIL|NOT TESTED)")
    coupables = []
    for fichier in sorted(SPACE.glob("*.py")):
        for numero, ligne in enumerate(
                fichier.read_text(encoding="utf-8").splitlines(), 1):
            if motif.search(ligne):
                coupables.append("%s:%d" % (fichier.name, numero))
    if coupables:
        noter("FAIL", "aucun decompte de verdict ecrit dans la source du Space",
              "un decompte ecrit est une mesure recopiee : %s"
              % " ; ".join(coupables))
    else:
        noter("PASS", "aucun decompte de verdict ecrit dans la source du Space",
              "%d modules lus ; tout decompte affiche vient du rapport du "
              "verificateur" % len(list(SPACE.glob("*.py"))))


def cas_commandes_publiees() -> None:
    """Les commandes publiees nomment l epinglage, dans les deux langues."""
    epingle = corpus_space.charger_epingle()
    for langue in textes_space.LANGUES:
        bloc = textes_space.commandes(langue, epingle)
        attendus = (
            "neomundi-evidence-verify==%s" % epingle["verifier_version"],
            epingle["commit"],
            epingle["repository"],
        )
        absents = [a for a in attendus if a not in bloc]
        if absents:
            noter("FAIL", "les commandes publiees en `%s` nomment l epinglage"
                  % langue, "absents : %s" % " ; ".join(absents))
        else:
            noter("PASS", "les commandes publiees en `%s` nomment l epinglage"
                  % langue, "version, commit et depot")

    carte = (SPACE / "README.md").read_text(encoding="utf-8")
    absents = [a for a in ("neomundi-evidence-verify==%s"
                           % epingle["verifier_version"], epingle["commit"])
               if a not in carte]
    if absents:
        noter("FAIL", "la carte publie le meme epinglage que le Space",
              "absents : %s" % " ; ".join(absents))
    else:
        noter("PASS", "la carte publie le meme epinglage que le Space",
              "une carte qui citerait une autre version ferait echouer la "
              "reproduction du lecteur")


def cas_acquisition() -> None:
    """Les trois controles, dans les DEUX sens -- et l echec pour de bon."""
    import os
    epingle = corpus_space.charger_epingle()
    os.environ["EVIDENCE_LAB_CORPUS_DIR"] = str(RACINE)

    try:
        acquise = corpus_space.acquerir(
            Path(tempfile.mkdtemp(prefix="space-ok-")), epingle)
        if acquise.ok and len(acquise.controles) == 3:
            noter("PASS", "l acquisition accepte le corpus reel",
                  "3 controles joues, hors ligne, sur l arbre du depot")
        else:
            noter("FAIL", "l acquisition accepte le corpus reel",
                  acquise.raison or "controles : %d" % len(acquise.controles))

        faux = copy.deepcopy(epingle)
        premiere = next(iter(faux["files"]))
        faux["files"][premiere]["sha256"] = "0" * 64
        refus = corpus_space.acquerir(
            Path(tempfile.mkdtemp(prefix="space-ko1-")), faux)
        if not refus.ok and "empreinte divergente" in refus.raison:
            noter("PASS", "controle 1 mis en echec : empreinte falsifiee",
                  "refus, et la raison nomme les deux valeurs")
        else:
            noter("FAIL", "controle 1 mis en echec : empreinte falsifiee",
                  "accepte alors qu une empreinte etait fausse : ok=%s, %s"
                  % (refus.ok, refus.raison))

        faux = copy.deepcopy(epingle)
        cible = next(iter(faux["cross_checks"]["sha256sums_declares"]))
        faux["cross_checks"]["sha256sums_declares"][cible] = "0" * 64
        refus = corpus_space.acquerir(
            Path(tempfile.mkdtemp(prefix="space-ko2-")), faux)
        if not refus.ok and "SHA256SUMS" in refus.raison:
            noter("PASS", "controle 2 mis en echec : epinglage non declare par "
                          "la source", "refus, et la raison nomme la source")
        else:
            noter("FAIL", "controle 2 mis en echec : epinglage non declare par "
                          "la source",
                  "accepte : ok=%s, %s" % (refus.ok, refus.raison))

        faux = copy.deepcopy(epingle)
        faux["corpus_version"] = "0.0.0-inexistante"
        refus = corpus_space.acquerir(
            Path(tempfile.mkdtemp(prefix="space-ko3-")), faux)
        if not refus.ok and "version" in refus.raison:
            noter("PASS", "controle 3 mis en echec : version de corpus fausse",
                  "refus, et la raison nomme les deux versions")
        else:
            noter("FAIL", "controle 3 mis en echec : version de corpus fausse",
                  "accepte : ok=%s, %s" % (refus.ok, refus.raison))

        faux = copy.deepcopy(epingle)
        faux["files"]["inexistante.zip"] = {
            "path": "verifier/conformance/fixtures/inexistante.zip",
            "sha256": "0" * 64, "bytes": 1}
        refus = corpus_space.acquerir(
            Path(tempfile.mkdtemp(prefix="space-ko4-")), faux)
        if not refus.ok:
            noter("PASS", "une piece epinglee mais absente est un refus",
                  "le Space ne tourne pas sur un materiau incomplet")
        else:
            noter("FAIL", "une piece epinglee mais absente est un refus",
                  "accepte alors qu une piece manquait")
    finally:
        os.environ.pop("EVIDENCE_LAB_CORPUS_DIR", None)


def cas_declarations_du_space() -> None:
    """Ce que la carte DOIT dire, parce que l omettre tromperait."""
    carte = (SPACE / "README.md").read_text(encoding="utf-8")
    exigees = {
        "le corpus n est pas redistribue":
            "conformance corpus is not redistributed",
        "`NOT TESTED` n est pas une reussite": "`NOT TESTED` is not success",
        "le code 0 ne couvre pas ce qui n a pas tourne":
            "no control *failed*",
        "aucune qualification eIDAS": "eIDAS",
        "ni classement ni certification": "Not a certification",
        "les extras ne sont pas installes": "installs neither",
    }
    absentes = [nom for nom, marqueur in exigees.items() if marqueur not in carte]
    if absentes:
        noter("FAIL", "la carte porte les declarations qui la rendent honnete",
              "absentes : %s" % " ; ".join(absentes))
    else:
        noter("PASS", "la carte porte les declarations qui la rendent honnete",
              "%d declarations, chacune citee mot pour mot" % len(exigees))

    # ⚠ Les COMMENTAIRES de ce fichier nomment les deux extras, pour dire
    # pourquoi ils sont absents. Lire le fichier entier accusait donc le Space
    # de les installer -- faux positif mesure a la premiere execution. Seules
    # les lignes d exigence sont lues.
    requis = " ".join(
        ligne for ligne in (SPACE / "requirements.txt").read_text(
            encoding="utf-8").splitlines()
        if ligne.strip() and not ligne.lstrip().startswith("#"))
    epingle = corpus_space.charger_epingle()
    attendu = "neomundi-evidence-verify==%s" % epingle["verifier_version"]
    if attendu in requis:
        noter("PASS", "le Space installe la version qu il annonce", attendu)
    else:
        noter("FAIL", "le Space installe la version qu il annonce",
              "`%s` absent de requirements.txt" % attendu)
    if "cryptography" not in requis and "opentimestamps" not in requis:
        noter("PASS", "les extras optionnels restent absents, a dessein",
              "le lecteur voit les memes NOT TESTED qu un `pip install` nu")
    else:
        noter("FAIL", "les extras optionnels restent absents, a dessein",
              "un extra installe ici rendrait PASS une ligne que la carte "
              "annonce NOT TESTED")


def main() -> int:
    cas_carte()
    cas_epinglage()
    cas_ci()
    cas_bilingue()
    cas_aucun_resultat_ecrit()
    cas_commandes_publiees()
    cas_acquisition()
    cas_declarations_du_space()

    reussis = sum(1 for e, _, _ in bilan if e == "PASS")
    echoues = sum(1 for e, _, _ in bilan if e == "FAIL")
    non_eprouves = sum(1 for e, _, _ in bilan if e == "NOT TESTED")
    print()
    print("NON EPROUVE ICI : que le Space TOURNE sur Hugging Face. `gradio`")
    print("n est pas installe dans ce job, et l etat d execution se lit sur le")
    print("Hub. Ce fichier eprouve l epinglage, les declarations et les refus.")
    print()
    print("BILAN : %d PASS, %d FAIL, %d NOT TESTED"
          % (reussis, echoues, non_eprouves))
    return 1 if echoues else 0


if __name__ == "__main__":
    raise SystemExit(main())
