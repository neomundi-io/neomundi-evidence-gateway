#!/usr/bin/env python3
"""Toute option NOMMEE dans une surface publique doit exister dans l outil
reellement DISTRIBUE.

🔴 LE DEFAUT MESURE -- EVPACK-063, le 2026-11-30. L ancrage du dossier vivait
dans `verifier/verify.py`, il etait eprouve, il etait documente, et
`neomundi-evidence verify --help` du paquet installe depuis la roue ne nommait
NI `--attestation`, NI `--trust-store`, NI `--allow-test-keys`. La capacite
etait inatteignable pour qui installait le paquet. Le cablage manquait dans
`cli.py`, et rien ne l avait dit : le depot etait vert.

🔴 Et le defaut SYMETRIQUE, celui que ce fichier ferme dans l autre sens :
documenter une commande que l outil distribue ne sait pas executer. C est
exactement ce qu il est interdit d annoncer -- « une capacite presente
seulement dans `main` ne doit pas etre presentee comme disponible depuis
PyPI ».

Ce fichier lit les surfaces publiques, en extrait chaque option longue citee
dans un bloc de commande, et exige que l outil la connaisse. L outil juge est
donne par `--cli` : l integration continue y passe le script de console de
l environnement VIERGE, donc la roue. A defaut, le module du depot.

⚠ Ce qu il n etablit pas : qu une option documentee fasse ce que la phrase qui
l entoure promet. Il etablit qu elle EXISTE. L epreuve de ce qu elle fait est
ailleurs -- `tests/test_ancrage_dossier.py`.
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]

# Surfaces publiques FERMEES : celles qui offrent une commande a un tiers.
SURFACES = (
    "verifier/README.md",
    "verifier/README.fr.md",
    "docs/demo/index.html",
    "README.md",
    "README.fr.md",
    # Ajoutee le 2026-12-30. La carte du Space Hugging Face offre des commandes
    # a un tiers exactement comme les autres : elle est donc jugee par la meme
    # porte. Une option qu elle nommerait sans que la ROUE la connaisse serait
    # inatteignable pour qui installe le paquet.
    "huggingface/evidence-lab/README.md",
)

# Les outils cites par ces surfaces. L option doit exister dans l UN d eux.
#
# 🔴 Les sous-commandes de la CLI ne sont PAS une liste figee ici : elles se
# LISENT dans l aide de l outil juge. Ma premiere redaction en portait trois
# en dur -- `verify`, `doctor`, et la racine -- et ce fichier a aussitot
# accuse `--subject` d etre inconnue alors qu elle appartient a
# `neomundi-evidence timestamp`. Une liste d outils recopiee devient fausse
# exactement comme une constante recopiee : elle juge l aide d hier.
AUTRES_OUTILS = (
    # le banc de conformite, cite par les deux README du verificateur
    ("verifier/conformance/runners/run.py", ("--help",)),
    ("verifier/verify_attestation.py", ("--help",)),
    ("verifier/verify.py", ("--help",)),
)
SOUS_COMMANDES = re.compile(r"\{([a-z,]+)\} \.\.\.")

# Options qui ne sont pas des options de NOS outils : elles appartiennent aux
# commandes tierces citees dans les memes blocs. Table FERMEE et JUSTIFIEE.
ETRANGERES = {
    "--help",            # universelle
    "--index-url", "--extra-index-url", "--no-cache-dir", "--target",
    "--no-index", "--no-deps", "--upgrade", "--quiet",   # pip
    "--print-to-pdf", "--headless",                      # chromium
    "--max-time", "--fail",                              # curl
    "--no-profile", "--command",                         # powershell
    "--check",                                           # sha256sum
    # Ajoutee le 2026-12-30 : la carte du Space fige le corpus par
    # `git clone --depth 1` puis `git fetch --depth 1 origin <sha>` dans le
    # meme bloc que la commande de verification. Sans cette entree, une option
    # de GIT est imputee a notre outil -- premier faux positif de cette porte,
    # et il n etait apparu qu une fois un bloc melant les deux commandes.
    "--depth",                                           # git
}

BLOC_MD = re.compile(r"```[a-z]*\n(.*?)```", re.S)
BLOC_HTML = re.compile(r"<code>(.*?)</code>", re.S)
OPTION = re.compile(r"(?<![\w-])--[a-z][a-z0-9-]+")
NOS_COMMANDES = ("neomundi-evidence", "verify.py", "verify_attestation.py")


def options_de(surface: Path) -> dict[str, list[str]]:
    """Rend {option: [extraits ou elle apparait]} pour NOS commandes seules."""
    texte = surface.read_text(encoding="utf-8")
    blocs = BLOC_MD.findall(texte) + BLOC_HTML.findall(texte)
    trouvees: dict[str, list[str]] = {}
    for bloc in blocs:
        if not any(c in bloc for c in NOS_COMMANDES):
            continue
        for opt in OPTION.findall(bloc):
            if opt in ETRANGERES:
                continue
            trouvees.setdefault(opt, []).append(bloc.strip().splitlines()[0][:60])
    return trouvees


def _lance(cmd: list[str]) -> str:
    r = subprocess.run(  # noqa: S603
        cmd, capture_output=True, text=True, encoding="utf-8",
        errors="replace", cwd=RACINE, check=False,
    )
    return r.stdout + r.stderr


def _cli(cli: str | None, args: tuple[str, ...]) -> list[str]:
    if cli:
        return [cli, *args]
    return [sys.executable, "-c",
            "import sys;from neomundi_evidence import cli;"
            "sys.exit(cli.main(sys.argv[1:]))", *args]


def aide(cli: str | None) -> tuple[str, list[str]]:
    """Le texte d aide de TOUS les outils, et la liste des sous-commandes."""
    racine = _lance(_cli(cli, ("--help",)))
    morceaux = [racine]
    trouve = SOUS_COMMANDES.search(racine)
    sous = sorted(set(trouve.group(1).split(","))) if trouve else []
    for s_cmd in sous:
        morceaux.append(_lance(_cli(cli, (s_cmd, "--help"))))
    for chemin, args in AUTRES_OUTILS:
        morceaux.append(_lance([sys.executable, str(RACINE / chemin), *args]))
    return "\n".join(morceaux), sous


def main() -> int:
    analyseur = argparse.ArgumentParser(description=__doc__)
    analyseur.add_argument(
        "--cli",
        help="script de console a interroger -- celui de l environnement "
             "VIERGE, donc la roue reellement distribuee. A defaut, le module "
             "du depot, ce qui n etablit RIEN sur le paquet publie.",
    )
    arguments = analyseur.parse_args()

    bilan: list[tuple[str, str, str]] = []

    def noter(etat: str, intitule: str, detail: str = "") -> None:
        bilan.append((etat, intitule, detail))
        print("[%-10s] %s%s" % (etat, intitule, " - " + detail if detail else ""))

    texte_aide, sous = aide(arguments.cli)
    if not texte_aide.strip():
        noter("FAIL", "l outil repond a --help", "aucune sortie")
        print("\nBILAN : 0 PASS, 1 FAIL, 0 NOT TESTED")
        return 1
    if sous:
        noter("PASS", "les sous-commandes se LISENT dans l aide",
              "%d interrogee(s) : %s" % (len(sous), ", ".join(sous)))
    else:
        noter("FAIL", "les sous-commandes se LISENT dans l aide",
              "aucune sous-commande trouvee dans l aide de la racine : le "
              "jugement porterait sur la racine seule, et toute option de "
              "sous-commande serait accusee a tort")

    if arguments.cli:
        noter("PASS", "l outil juge est le paquet DISTRIBUE", arguments.cli)
    else:
        # 🔴 Jamais un PASS : sans la roue, ce fichier n etablit rien sur ce
        # qu un tiers installe.
        noter("NOT TESTED", "l outil juge est le paquet DISTRIBUE",
              "aucun --cli : juge sur le module du depot. Ce qui est "
              "documente peut exister ICI et manquer dans la roue -- c est "
              "exactement EVPACK-063.")

    total = 0
    for nom in SURFACES:
        surface = RACINE / nom
        if not surface.is_file():
            noter("FAIL", "surface %s" % nom, "fichier absent")
            continue
        trouvees = options_de(surface)
        if not trouvees:
            noter("NOT TESTED", "surface %s" % nom,
                  "aucune option longue citee dans un bloc de commande")
            continue
        manquantes = {o: e for o, e in trouvees.items() if o not in texte_aide}
        total += len(trouvees)
        if manquantes:
            noter("FAIL", "surface %s" % nom,
                  "%d option(s) documentee(s) que l outil ne connait PAS : %s"
                  % (len(manquantes), ", ".join(sorted(manquantes))))
        else:
            noter("PASS", "surface %s" % nom,
                  "%d option(s) citee(s), toutes connues : %s"
                  % (len(trouvees), ", ".join(sorted(trouvees))))

    # Le sens INVERSE : les trois arguments de l ancrage doivent etre nommes
    # par au moins une surface publique. Une capacite servie et non
    # documentee est une capacite que personne n utilisera -- mesure du
    # 2026-11-30 : `docs/demo/index.html` ne nommait ni l attestation ni le
    # magasin, et le `.jws` etait pourtant publie et telechargeable.
    citees = set()
    for nom in SURFACES:
        surface = RACINE / nom
        if surface.is_file():
            citees |= set(options_de(surface))
    attendues = {"--attestation", "--trust-store", "--jwks", "--strict"}
    absentes = sorted(attendues - citees)
    if absentes:
        noter("FAIL", "les options de l ancrage sont DOCUMENTEES",
              "jamais citees dans une surface publique : " + ", ".join(absentes))
    else:
        noter("PASS", "les options de l ancrage sont DOCUMENTEES",
              "les quatre sont citees dans une surface publique")

    # La DEPENDANCE d une commande publiee, et non seulement ses options.
    #
    # 🔴 Mesure du 2026-11-30, avec la 0.4.1 installee depuis l index dans un
    # environnement virtuel REELLEMENT vide : la commande d ancrage que les
    # trois surfaces publiaient rendait `13 PASS, 0 FAIL, 4 NOT TESTED` et le
    # code 2, pas les `15 PASS ... code 0` annonces. La cause n est pas un
    # defaut : `cryptography` n est pas une dependance obligatoire, et sans
    # elle aucune signature n est eprouvee. Les surfaces promettaient donc un
    # resultat que l environnement vierge ne peut pas reproduire.
    #
    # ⚠ Mon premier `--target` avait rendu le bon chiffre -- il heritait de la
    # `cryptography` du poste. Un environnement << vierge >> qui voit les
    # paquets de la machine n est pas vierge, et c est exactement ce qu il
    # fallait pour ne rien voir.
    for nom in SURFACES:
        surface = RACINE / nom
        if not surface.is_file():
            continue
        texte = surface.read_text(encoding="utf-8")
        cite_signature = "--attestation" in texte or "--jwks" in texte
        if not cite_signature:
            continue
        if "[attestations]" in texte:
            noter("PASS", "surface %s nomme sa dependance" % nom,
                  "elle cite --jwks ou --attestation, et nomme l extra "
                  "[attestations] sans lequel ces lignes restent NOT TESTED")
        else:
            noter("FAIL", "surface %s nomme sa dependance" % nom,
                  "elle publie une commande de signature sans nommer l extra "
                  "[attestations] : un environnement vierge rendra "
                  "NOT TESTED, et en mode strict le code 2")

    reussis = sum(1 for e, _, _ in bilan if e == "PASS")
    echoues = sum(1 for e, _, _ in bilan if e == "FAIL")
    non_eprouves = sum(1 for e, _, _ in bilan if e == "NOT TESTED")
    print("\n%d option(s) documentee(s) confrontee(s) a l aide de l outil." % total)
    print("BILAN : %d PASS, %d FAIL, %d NOT TESTED" % (reussis, echoues, non_eprouves))
    return 1 if echoues else 0


if __name__ == "__main__":
    raise SystemExit(main())
