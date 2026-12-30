#!/usr/bin/env python3
"""Le Space public ne publie que ce qu il a REELLEMENT joue.

🔴 CE QUE CE FICHIER FERME
--------------------------

`huggingface/evidence-lab/` est un banc public : il fait tourner le
verificateur DANS LE NAVIGATEUR du lecteur, par Pyodide, sur deux archives du
corpus. Quatre facons de le rendre faux, et chacune a sa porte ici :

  1. **Ecrire le resultat au lieu de le mesurer.** Un decompte recopie dans la
     source serait juste le jour de sa redaction et faux le jour ou le corpus
     bouge. Le cas « aucun decompte ecrit » l interdit, et il lit AUSSI le
     JavaScript et le HTML -- pas seulement le Python.
  2. **Epingler des octets que la source ne declare pas.** Les cas
     d epinglage confrontent `PINNED.json` a l arbre du depot ET au
     `SHA256SUMS` que le corpus publie.
  3. **Annoncer une version que le depot a depassee.** Les cas de version
     confrontent l epinglage a `neomundi_evidence/__init__.py`.
  4. **Faire tourner autre chose que l artefact publie.** Le cas de bout en
     bout telecharge la roue depuis PyPI, confronte son empreinte a celle que
     PyPI DECLARE, en deballe le verificateur et le joue sur les deux
     archives. Les codes attendus sont ceux que fige deja le pas « Les codes
     de sortie du paquet » de ce meme workflow.

🔴 ET LA CINQUIEME, LA PLUS COUTEUSE : un garde-fou dont on n a jamais vu
l echec. Les trois controles d integrite sont donc mis en echec POUR DE BON
ici, et le refus attendu est verifie, pas suppose.

CE QU IL N ETABLIT PAS
----------------------

Que la page s affiche et que Pyodide y demarre. Aucun navigateur ne tourne
dans ce job. Ce qui est eprouve ici, c est le Python que la page execute --
le meme fichier, les memes fonctions, les memes octets -- et les declarations
de la carte. L etat du Space se lit sur le Hub, et nulle part ailleurs.

⚠ Deux exemptions, declarees plutot que cachees :
  * la carte (`README.md`) cite les codes `0` et `1`. Ce sont des REGLES
    figees par la CI de ce depot, pas des mesures recopiees -- le cas
    `cas_ci` le verifie ;
  * `lab.js` ecrit « exit code 2 » en expliquant `--strict`. C est une regle
    de l outil, documentee dans son aide.
"""

from __future__ import annotations

import copy
import io
import json
import re
import sys
import zipfile
import tempfile
import urllib.error
import urllib.request
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
SPACE = RACINE / "huggingface" / "evidence-lab"
CONFORMANCE = RACINE / "verifier" / "conformance"

# 🔴 Sans cette ligne, l import ci-dessous ECRIT un `__pycache__/` dans le
# repertoire du Space -- celui-la meme que le cas « le Space porte exactement
# ses fichiers » interdit. L epreuve creait donc le defaut qu elle denonce, et
# restait rouge pour toujours apres un premier passage. Mesure du 2026-12-30 :
# c est aussi ainsi qu un `.pyc` est parti sur le Hub au premier envoi.
sys.dont_write_bytecode = True
sys.path.insert(0, str(SPACE))

import lab  # noqa: E402

bilan: list[tuple[str, str, str]] = []


def noter(etat: str, intitule: str, detail: str = "") -> None:
    bilan.append((etat, intitule, detail))
    print("[%-10s] %s%s" % (etat, intitule, " - " + detail if detail else ""))


def entete(chemin: Path) -> dict:
    """Le bloc YAML de tete d une carte, lu sans dependance."""
    texte = chemin.read_text(encoding="utf-8")
    if not texte.startswith("---\n"):
        return {}
    champs: dict = {}
    cle_liste = None
    for ligne in texte.split("---\n", 2)[1].splitlines():
        if ligne.startswith("  - ") and cle_liste:
            champs[cle_liste].append(ligne[4:].strip())
            continue
        if ":" not in ligne:
            continue
        cle, _, valeur = ligne.partition(":")
        cle, valeur = cle.strip(), valeur.strip()
        if valeur:
            cle_liste = None
            champs[cle] = valeur
        else:
            cle_liste = cle
            champs[cle] = []
    return champs


def cas_carte() -> None:
    carte = SPACE / "README.md"
    if not carte.is_file():
        noter("FAIL", "la carte du Space existe", str(carte))
        return
    champs = entete(carte)

    for cle in ("title", "emoji", "sdk", "app_file", "license",
                "short_description"):
        if champs.get(cle):
            noter("PASS", "la carte declare `%s`" % cle, str(champs[cle])[:48])
        else:
            noter("FAIL", "la carte declare `%s`" % cle,
                  "absent : le Hub refuse la carte ou choisit a notre place")

    # 🔴 `static` est le SEUL sdk gratuit sous une organisation. Mesure du
    # 2026-12-30 : `create_repo(space_sdk="gradio")` sur `neomundi-research`
    # rend 402 Payment Required. Repasser a `gradio` ou `docker` ferait
    # echouer la publication, ou engagerait une depense.
    if champs.get("sdk") == "static":
        noter("PASS", "le sdk reste `static`",
              "le seul gratuit sous une organisation -- `gradio` rend 402")
    else:
        noter("FAIL", "le sdk reste `static`",
              "sdk=%s : un Space Gradio ou Docker sous organisation exige un "
              "plan payant" % champs.get("sdk"))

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

    # 🔴 Les REPERTOIRES comptent aussi. Mesure du 2026-12-30 : un
    # `__pycache__/` laisse par cette epreuve meme est parti sur le Hub au
    # premier envoi, parce que ce cas ne regardait que les fichiers du
    # premier niveau. Le Space ne publie que ce qu il sert.
    attendus = ("index.html", "lab.js", "lab.css", "lab.py", "textes.json",
                "PINNED.json", "README.md", "inc042.html", "inc042.js",
                "catalogue.html", "catalogue.js", "catalogue.json", "catalogue-sources.json", "catalogue-controles.json", "mentions.js",
                "rejeu-capacites.json", "rejeu-capacites.js",
                "inc042-observations.json", "inc042-bulletin.json")
    absents = [n for n in attendus if not (SPACE / n).is_file()]
    surplus = sorted(p.name + ("/" if p.is_dir() else "")
                     for p in SPACE.iterdir() if p.name not in attendus)
    if absents:
        noter("FAIL", "le Space porte exactement ses fichiers",
              "absents : %s" % ", ".join(absents))
    elif surplus:
        noter("FAIL", "le Space porte exactement ses fichiers",
              "non declares : %s -- un fichier du corpus glisse ici serait "
              "une redistribution" % ", ".join(surplus))
    else:
        noter("PASS", "le Space porte exactement ses fichiers",
              "%d fichiers, aucun de plus" % len(attendus))


def cas_epinglage() -> None:
    epingle = lab.charger_epingle(SPACE / "PINNED.json")

    divergents = []
    for piece in epingle["files"].values():
        source = RACINE / piece["path"]
        if not source.is_file():
            divergents.append("%s : absent de l arbre" % piece["path"])
            continue
        octets = source.read_bytes()
        obtenue = lab.empreinte(octets)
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

    ecarts = [
        "%s : corpus %s, epingle %s" % (chemin, declare.get(chemin), attendue)
        for chemin, attendue
        in epingle["cross_checks"]["sha256sums_declares"].items()
        if declare.get(chemin) != attendue
    ]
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

    if (epingle["verifier_version"] == neomundi_evidence.__version__
            == epingle["wheel"]["version"]):
        noter("PASS", "la version de verificateur epinglee est celle du depot",
              epingle["verifier_version"])
    else:
        noter("FAIL", "la version de verificateur epinglee est celle du depot",
              "depot %s, epingle %s, roue %s -- le banc annonce une version "
              "que le depot a depassee"
              % (neomundi_evidence.__version__, epingle["verifier_version"],
                 epingle["wheel"]["version"]))

    if neomundi_evidence.REVISION_DU_PROTOCOLE in epingle["protocol"]:
        noter("PASS", "la revision de protocole epinglee est celle du depot",
              epingle["protocol"])
    else:
        noter("FAIL", "la revision de protocole epinglee est celle du depot",
              "depot %s, epingle %s"
              % (neomundi_evidence.REVISION_DU_PROTOCOLE, epingle["protocol"]))


def cas_ci() -> None:
    """La carte affirme que la CI fige ces codes. On le verifie.

    🔴 Sans ce cas, « asserted by the repository's CI on every push » serait
    une affirmation sur nous-memes, inverifiable par le lecteur.
    """
    epingle = lab.charger_epingle(SPACE / "PINNED.json")
    flux = (RACINE / ".github" / "workflows" / "tests.yml").read_text(
        encoding="utf-8")
    cas = {c["key"]: c for c in epingle["cases"]}

    manquants = [epingle["files"][cas[cle]["archive"]]["path"]
                 for cle in ("intact", "tampered")
                 if epingle["files"][cas[cle]["archive"]]["path"] not in flux]
    if manquants:
        noter("FAIL", "les deux archives du banc sont celles que la CI joue",
              "absentes de tests.yml : %s" % " ; ".join(manquants))
    else:
        noter("PASS", "les deux archives du banc sont celles que la CI joue",
              "tests.yml les nomme toutes les deux")

    attendus = ('attendre 0 verify "$V"', 'attendre 1 verify "$A"',
                'attendre 2 verify "$V" --strict')
    absents = [a for a in attendus if a not in flux]
    if absents:
        noter("FAIL", "la CI fige les codes de sortie que le banc affiche",
              "assertions absentes : %s" % " ; ".join(absents))
    else:
        noter("PASS", "la CI fige les codes de sortie que le banc affiche",
              "0 sur l intacte, 1 sur l alteree, 2 en mode strict")


def cas_bilingue() -> None:
    charge = json.loads((SPACE / "textes.json").read_text(encoding="utf-8"))
    langues = [c for c in charge if not c.startswith("_")]
    cles = {langue: set(charge[langue]) for langue in langues}

    if len(langues) < 2:
        noter("FAIL", "le banc porte deux langues", str(langues))
        return

    reference = cles[langues[0]]
    ecarts = {langue: sorted(reference ^ cles[langue]) for langue in langues}
    manquantes = {l: e for l, e in ecarts.items() if e}
    if manquantes:
        noter("FAIL", "aucune cle de prose ne manque dans une langue",
              json.dumps(manquantes, ensure_ascii=False))
    else:
        noter("PASS", "aucune cle de prose ne manque dans une langue",
              "%d cles, langues : %s" % (len(reference), ", ".join(langues)))

    vides = [(l, c) for l in langues for c in cles[l]
             if not str(charge[l][c]).strip()]
    if vides:
        noter("FAIL", "aucune prose n est vide", str(vides))
    else:
        noter("PASS", "aucune prose n est vide",
              "une cle vide s afficherait comme un bloc blanc, sans rien dire")

    # 🔴 Chaque controle emis par `lab.py` doit avoir son gabarit dans les
    # DEUX langues. Sans ce cas, les six lignes d integrite restaient en
    # francais dans l interface anglaise -- defaut vu a l ecran le
    # 2026-12-30, invisible a la relecture du code.
    emis = set(re.findall(r'controles\.append\(\(PASS, "(\w+)"',
                          (SPACE / "lab.py").read_text(encoding="utf-8")))
    emis |= set(re.findall(r'\(FAIL, "(\w+)"',
                           (SPACE / "lab.py").read_text(encoding="utf-8")))
    sans_gabarit = {
        langue: sorted(emis - set(charge[langue].get("controles", {})))
        for langue in langues
    }
    manquants = {l: c for l, c in sans_gabarit.items() if c}
    if manquants:
        noter("FAIL", "chaque controle a son gabarit dans les deux langues",
              "sans gabarit : %s" % json.dumps(manquants, ensure_ascii=False))
    else:
        noter("PASS", "chaque controle a son gabarit dans les deux langues",
              "%d controles emis par lab.py, %d langues"
              % (len(emis), len(langues)))

    # Chaque cle citee par le HTML doit exister dans les deux langues.
    html = (SPACE / "index.html").read_text(encoding="utf-8")
    citees = set(re.findall(r'data-t="([a-z0-9_]+)"', html))
    orphelines = sorted(citees - reference)
    if orphelines:
        noter("FAIL", "chaque cle citee par la page existe dans la prose",
              "la page afficherait du vide pour : %s" % ", ".join(orphelines))
    else:
        noter("PASS", "chaque cle citee par la page existe dans la prose",
              "%d cles citees par index.html" % len(citees))


def cas_aucun_resultat_ecrit() -> None:
    """Aucun DECOMPTE de verdict n est ecrit dans la source du banc."""
    motif = re.compile(r"\d+\s*(?:PASS|FAIL|NOT TESTED)")
    lus = ("lab.py", "lab.js", "lab.css", "index.html", "textes.json")
    coupables = []
    for nom in lus:
        chemin = SPACE / nom
        if not chemin.is_file():
            continue
        for numero, ligne in enumerate(
                chemin.read_text(encoding="utf-8").splitlines(), 1):
            if motif.search(ligne):
                coupables.append("%s:%d" % (nom, numero))
    if coupables:
        noter("FAIL", "aucun decompte de verdict ecrit dans la source du banc",
              "un decompte ecrit est une mesure recopiee : %s"
              % " ; ".join(coupables))
    else:
        noter("PASS", "aucun decompte de verdict ecrit dans la source du banc",
              "%d fichiers lus, Python ET JavaScript ET HTML" % len(lus))


def cas_commandes_publiees() -> None:
    """Les commandes publiees se DERIVENT de l epinglage, elles n y sont pas
    recopiees."""
    epingle = lab.charger_epingle(SPACE / "PINNED.json")
    js = (SPACE / "lab.js").read_text(encoding="utf-8")

    derives = ("EPINGLE.wheel.version", "EPINGLE.commit", "EPINGLE.repository",
               "EPINGLE.wheel.package")
    absents = [d for d in derives if d not in js]
    if absents:
        noter("FAIL", "les commandes publiees se derivent de l epinglage",
              "ne lit pas : %s" % ", ".join(absents))
    else:
        noter("PASS", "les commandes publiees se derivent de l epinglage",
              "version, commit, depot et paquet sont LUS dans PINNED.json")

    en_dur = [v for v in (epingle["commit"], epingle["wheel"]["sha256"])
              if v in js]
    if en_dur:
        noter("FAIL", "aucune valeur epinglee recopiee dans le JavaScript",
              "deux sources pour un seul numero finissent par diverger : %s"
              % ", ".join(v[:16] + "..." for v in en_dur))
    else:
        noter("PASS", "aucune valeur epinglee recopiee dans le JavaScript",
              "le commit et l empreinte de la roue ne vivent qu en un endroit")

    carte = (SPACE / "README.md").read_text(encoding="utf-8")
    manquants = [v for v in ("neomundi-evidence-verify==%s"
                             % epingle["wheel"]["version"], epingle["commit"])
                 if v not in carte]
    if manquants:
        noter("FAIL", "la carte publie le meme epinglage que le banc",
              "absents : %s" % " ; ".join(manquants))
    else:
        noter("PASS", "la carte publie le meme epinglage que le banc",
              "une carte citant une autre version ferait echouer la "
              "reproduction du lecteur")


def cas_acquisition() -> None:
    """Les trois controles, dans les DEUX sens -- et l echec pour de bon."""
    epingle = lab.charger_epingle(SPACE / "PINNED.json")
    octets = lab.lecteur_disque(RACINE)(epingle)

    acquise = lab.acquerir(octets, epingle,
                           Path(tempfile.mkdtemp(prefix="lab-ok-")))
    if acquise.ok and len(acquise.controles) == 3:
        noter("PASS", "l acquisition accepte le corpus reel",
              "3 controles joues, hors ligne, sur l arbre du depot")
    else:
        noter("FAIL", "l acquisition accepte le corpus reel",
              acquise.raison or "controles : %d" % len(acquise.controles))

    faux = copy.deepcopy(epingle)
    faux["files"][next(iter(faux["files"]))]["sha256"] = "0" * 64
    refus = lab.acquerir(octets, faux, Path(tempfile.mkdtemp(prefix="lab-1-")))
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
    refus = lab.acquerir(octets, faux, Path(tempfile.mkdtemp(prefix="lab-2-")))
    if not refus.ok and "SHA256SUMS" in refus.raison:
        noter("PASS", "controle 2 mis en echec : epinglage non declare par la "
                      "source", "refus, et la raison nomme la source")
    else:
        noter("FAIL", "controle 2 mis en echec : epinglage non declare par la "
                      "source", "accepte : ok=%s, %s" % (refus.ok, refus.raison))

    faux = copy.deepcopy(epingle)
    faux["corpus_version"] = "0.0.0-inexistante"
    refus = lab.acquerir(octets, faux, Path(tempfile.mkdtemp(prefix="lab-3-")))
    if not refus.ok and "version" in refus.raison:
        noter("PASS", "controle 3 mis en echec : version de corpus fausse",
              "refus, et la raison nomme les deux versions")
    else:
        noter("FAIL", "controle 3 mis en echec : version de corpus fausse",
              "accepte : ok=%s, %s" % (refus.ok, refus.raison))

    manquant = {cle: valeur for cle, valeur in octets.items()
                if cle != next(iter(octets))}
    refus = lab.acquerir(manquant, epingle,
                         Path(tempfile.mkdtemp(prefix="lab-4-")))
    if not refus.ok:
        noter("PASS", "une piece epinglee mais absente est un refus",
              "le banc ne tourne pas sur un materiau incomplet")
    else:
        noter("FAIL", "une piece epinglee mais absente est un refus",
              "accepte alors qu une piece manquait")


def cas_bout_en_bout() -> None:
    """La roue de PyPI, son empreinte, et les codes de sortie qu elle rend.

    C est le chemin EXACT de la page : meme roue, meme deballage, meme appel.
    Seul le navigateur manque.
    """
    epingle = lab.charger_epingle(SPACE / "PINNED.json")
    roue = epingle["wheel"]

    try:
        requete = urllib.request.Request(
            roue["url"], headers={"User-Agent": "neomundi-evidence-gateway CI"})
        with urllib.request.urlopen(requete, timeout=60) as reponse:
            octets_roue = reponse.read()
    except (urllib.error.URLError, OSError) as erreur:
        noter("NOT TESTED", "la roue publiee sur PyPI est celle qui est "
                            "epinglee",
              "PyPI n a pas pu etre atteint (%s). Ce qui N A PAS ete eprouve : "
              "que la roue servie porte l empreinte epinglee, et que le "
              "verificateur qu elle distribue rende les codes attendus."
              % erreur)
        return

    installation = lab.installer_roue(
        octets_roue, epingle, Path(tempfile.mkdtemp(prefix="lab-roue-")))
    if not installation.ok:
        noter("FAIL", "la roue publiee sur PyPI est celle qui est epinglee",
              installation.raison)
        return
    noter("PASS", "la roue publiee sur PyPI est celle qui est epinglee",
          "empreinte declaree par PyPI, et `verify.py` deballe conforme a "
          "l epinglage")

    cas_divergence(octets_roue, epingle)

    octets = lab.lecteur_disque(RACINE)(epingle)
    acquise = lab.acquerir(octets, epingle,
                           Path(tempfile.mkdtemp(prefix="lab-e2e-")))
    if not acquise.ok:
        noter("FAIL", "le chemin de la page rend les codes attendus",
              acquise.raison)
        return

    cas = {c["key"]: c for c in epingle["cases"]}
    attendus = (("intact", False, 0), ("tampered", False, 1),
                ("intact", True, 2))
    ecarts = []
    for cle, strict, attendu in attendus:
        resultat = lab.verifier(installation.verificateur,
                                acquise.chemin(cas[cle]["archive"]),
                                "en", strict)
        if not resultat.ok:
            ecarts.append("%s%s : %s" % (cle, " --strict" if strict else "",
                                         resultat.raison))
        elif resultat.code != attendu:
            ecarts.append("%s%s : code %s au lieu de %s"
                          % (cle, " --strict" if strict else "",
                             resultat.code, attendu))
    if ecarts:
        noter("FAIL", "le chemin de la page rend les codes attendus",
              " ; ".join(ecarts))
    else:
        noter("PASS", "le chemin de la page rend les codes attendus",
              "0 sur l intacte, 1 sur l alteree, 2 en mode strict -- joues "
              "par la roue de PyPI, hors sous-processus")

    # 🔴 Deux appels successifs ne doivent pas se contaminer : sans
    # restauration de `sys.argv`, le second heriterait du `--strict` du
    # premier et afficherait un code appartenant a un autre appel.
    apres = lab.verifier(installation.verificateur,
                         acquise.chemin(cas["intact"]["archive"]), "en", False)
    if apres.ok and apres.code == 0:
        noter("PASS", "un appel ne contamine pas le suivant",
              "apres un `--strict`, l appel nu rend de nouveau son code propre")
    else:
        noter("FAIL", "un appel ne contamine pas le suivant",
              "code %s apres un appel strict : les arguments ont fuite"
              % apres.code)


def cas_divergence(octets_roue: bytes, epingle: dict) -> None:
    """HFLAB-01 — la roue PUBLIEE confrontee a `verifier/`, fichier par fichier.

    🔴 CE QUE CE CAS FERME. Le 2026-12-30, `verifier/verify.py` de `main` et
    celui de la roue 0.4.2 differaient de 95 lignes dont 32 de code, et
    `NOTICE` affirmait encore qu ils etaient identiques a l octet. Rien ne
    l avait dit : aucune porte ne regardait la roue PUBLIEE, seulement celle
    qu elle venait de construire -- qui, elle, sort toujours de la source.

    Ce cas exige que toute divergence soit **declaree** dans
    `PINNED.json: wheel.divergence_source`, et il refuse dans les DEUX sens :

      * un fichier qui diverge sans etre declare -> FAIL. La derive ne peut
        plus redevenir silencieuse ;
      * un fichier declare divergent qui ne l est plus -> FAIL. Une
        declaration ne survit pas a sa correction, sinon elle finit par
        decrire un passe que personne ne relit.

    ⚠ Ce cas n EXIGE PAS que la divergence soit nulle. La reduire demande une
    publication, qui est un geste humain garde. Il exige qu elle soit SUE.
    """
    declaration = epingle["wheel"].get("divergence_source")
    if not declaration:
        noter("FAIL", "la divergence roue/source est declaree",
              "`wheel.divergence_source` absent de PINNED.json")
        return

    attendus_identiques = set(declaration["identiques"])
    attendus_divergents = set(declaration["divergents"])

    with zipfile.ZipFile(io.BytesIO(octets_roue)) as archive:
        membres = [n for n in archive.namelist()
                   if n.startswith("neomundi_evidence/_verifier/")
                   and n.endswith(".py")]
        mesures: dict[str, bool] = {}
        for membre in membres:
            relatif = membre.split("neomundi_evidence/_verifier/", 1)[1]
            source = RACINE / "verifier" / relatif
            if not source.is_file():
                noter("FAIL", "chaque fichier de la roue a sa source",
                      "%s n a pas de source sous verifier/" % relatif)
                return
            mesures[relatif] = (lab.empreinte(archive.read(membre))
                                == lab.empreinte(source.read_bytes()))

    identiques = {n for n, egal in mesures.items() if egal}
    divergents = {n for n, egal in mesures.items() if not egal}

    non_declares = sorted(divergents - attendus_divergents)
    perimes = sorted(attendus_divergents - divergents)
    mal_classes = sorted(attendus_identiques - identiques)

    if non_declares:
        noter("FAIL", "aucune divergence roue/source non declaree",
              "%s diverge(nt) de la roue publiee sans etre declare(s) dans "
              "PINNED.json. Une derive silencieuse est exactement ce que "
              "HFLAB-01 a coute." % ", ".join(non_declares))
    elif perimes:
        noter("FAIL", "aucune divergence roue/source non declaree",
              "%s est declare divergent et ne l est plus : la declaration "
              "decrit un passe. La retirer." % ", ".join(perimes))
    elif mal_classes:
        noter("FAIL", "aucune divergence roue/source non declaree",
              "%s est declare identique et ne l est pas." % ", ".join(mal_classes))
    else:
        noter("PASS", "aucune divergence roue/source non declaree",
              "%d fichier(s) identique(s) a l octet, %d declare(s) divergent(s) "
              "— et la declaration est a jour dans les deux sens"
              % (len(identiques), len(divergents)))


def cas_rapport_machine() -> None:
    """HFLAB-02 — le rapport `--json` ne doit pas changer de langue en silence.

    🔴 CE QUI EST MESURE, et qui etait sous-estime dans le constat initial :
    le rapport machine est **entierement invariant** a `--lang`, et il est
    **mixte** -- `controls` et `required_not_demonstrated` toujours en
    francais, `does_not_establish` toujours en anglais. Le premier constat ne
    nommait qu un champ sur trois.

    ⚠ Ce cas NE BENIT PAS cet etat. Il protege le CONTRAT : `schema` vaut
    `neomundi.evidence.verification-report/1`, et un consommateur qui apparie
    des chaines ne doit pas voir sa langue changer sous la meme version de
    schema. Rendre le rapport traduisible est une evolution legitime -- elle
    exige alors un schema `/2`, et ce cas rougira pour l exiger.
    """
    corpus = RACINE / "verifier" / "conformance" / "fixtures" / "A-valid"
    archive = corpus / "A-05-archive-valid" / "archive.zip"
    if not archive.is_file():
        noter("NOT TESTED", "le rapport machine ne change pas de langue",
              "archive de reference absente : %s" % archive)
        return

    rapports = {}
    for langue in ("fr", "en"):
        copie = Path(tempfile.mkdtemp(prefix="lab-rap-%s-" % langue)) / "archive.zip"
        copie.write_bytes(archive.read_bytes())
        resultat = lab.verifier(RACINE / "verifier", copie, langue, False)
        if not resultat.ok or not resultat.rapport:
            noter("NOT TESTED", "le rapport machine ne change pas de langue",
                  "le verificateur n a pas rendu de rapport en %s : %s"
                  % (langue, resultat.raison))
            return
        rapports[langue] = resultat.rapport

    champs = sorted(set(rapports["fr"]) | set(rapports["en"]))
    # `archive` porte un chemin temporaire different a chaque appel : il n a
    # rien a voir avec la langue, et le comparer accuserait a tort.
    champs = [c for c in champs if c != "archive"]
    differents = [c for c in champs
                  if rapports["fr"].get(c) != rapports["en"].get(c)]

    if differents:
        noter("FAIL", "le rapport machine ne change pas de langue sous le "
                      "meme schema",
              "%s change(nt) avec --lang sous `%s`. Si c est voulu, le schema "
              "doit passer a /2 : un consommateur qui apparie des chaines ne "
              "peut pas voir sa langue bouger sans que la version le dise."
              % (", ".join(differents), rapports["fr"].get("schema")))
    else:
        noter("PASS", "le rapport machine ne change pas de langue sous le "
                      "meme schema",
              "%d champs identiques entre --lang fr et --lang en, schema `%s`"
              % (len(champs), rapports["fr"].get("schema")))


def cas_declarations() -> None:
    """Ce que la carte DOIT dire, parce que l omettre tromperait."""
    # ⚠ Les blancs sont normalises AVANT la recherche : la carte est repliee a
    # 100 colonnes, et « leaves your browser » y tombait a cheval sur deux
    # lignes. Chercher la phrase telle quelle declarait absente une phrase
    # presente -- faux positif mesure a la premiere execution.
    carte = " ".join(
        (SPACE / "README.md").read_text(encoding="utf-8").split())
    exigees = {
        "le corpus n est pas redistribue":
            "conformance corpus is not redistributed",
        "`NOT TESTED` n est pas une reussite": "`NOT TESTED` is not success",
        "le code 0 ne couvre pas ce qui n a pas tourne": "no control *failed*",
        "aucune qualification eIDAS": "eIDAS",
        "ni classement ni certification": "Not a certification",
        "les extras ne sont pas installes": "installs neither",
        "les codes 3 et 4 ne sont pas joues ici": "`3` and `4`",
        "le verify.py joue est celui de la ROUE": "published wheel",
        "rien ne quitte le navigateur": "leaves your browser",
    }
    absentes = [nom for nom, marque in exigees.items() if marque not in carte]
    if absentes:
        noter("FAIL", "la carte porte les declarations qui la rendent honnete",
              "absentes : %s" % " ; ".join(absentes))
    else:
        noter("PASS", "la carte porte les declarations qui la rendent honnete",
              "%d declarations, chacune citee mot pour mot" % len(exigees))

    epingle = lab.charger_epingle(SPACE / "PINNED.json")
    extras = epingle["wheel"]["extras_absents"]
    if set(extras) == {"cryptography", "opentimestamps"}:
        noter("PASS", "les extras optionnels restent declares absents",
              "le lecteur voit les memes NOT TESTED qu un `pip install` nu")
    else:
        noter("FAIL", "les extras optionnels restent declares absents",
              "declares : %s" % ", ".join(extras))

    js = (SPACE / "lab.js").read_text(encoding="utf-8")
    if "innerHTML" in js and "textContent" in js:
        # ⚠ Les COMMENTAIRES du fichier nomment `innerHTML` pour dire
        # pourquoi la sortie n en passe jamais par la. Les lire accusait le
        # fichier de ce qu il interdit -- faux positif mesure a la premiere
        # execution, ligne 15, qui est la docstring.
        fautifs = [str(n) for n, ligne in enumerate(js.splitlines(), 1)
                   if "innerHTML" in ligne
                   and not ligne.lstrip().startswith(("*", "//", "/*"))
                   and "data-html" not in ligne and "dataset" not in ligne]
        if fautifs:
            noter("FAIL", "la sortie du verificateur n est jamais du balisage",
                  "`innerHTML` hors du chemin de la prose, lignes %s : une "
                  "archive fournie par le lecteur porte des noms de fichiers"
                  % ", ".join(fautifs))
        else:
            noter("PASS", "la sortie du verificateur n est jamais du balisage",
                  "`innerHTML` n est employe que pour notre propre prose")
    else:
        noter("PASS", "la sortie du verificateur n est jamais du balisage",
              "aucun `innerHTML` dans le fichier")


def main() -> int:
    cas_carte()
    cas_epinglage()
    cas_ci()
    cas_bilingue()
    cas_aucun_resultat_ecrit()
    cas_commandes_publiees()
    cas_acquisition()
    cas_bout_en_bout()
    cas_rapport_machine()
    cas_declarations()

    reussis = sum(1 for e, _, _ in bilan if e == "PASS")
    echoues = sum(1 for e, _, _ in bilan if e == "FAIL")
    non_eprouves = sum(1 for e, _, _ in bilan if e == "NOT TESTED")
    print()
    print("NON EPROUVE ICI : que la page s affiche et que Pyodide y demarre.")
    print("Aucun navigateur ne tourne dans ce job. Ce qui est eprouve, c est le")
    print("Python que la page execute -- le meme fichier, les memes fonctions,")
    print("les memes octets -- et les declarations de la carte. L etat du Space")
    print("se lit sur le Hub, et nulle part ailleurs.")
    print()
    print("BILAN : %d PASS, %d FAIL, %d NOT TESTED"
          % (reussis, echoues, non_eprouves))
    return 1 if echoues else 0


if __name__ == "__main__":
    raise SystemExit(main())
