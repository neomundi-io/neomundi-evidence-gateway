#!/usr/bin/env python3
"""Le cliquet : un controle ne doit JAMAIS passer au vert par suppression de
son epreuve.

🔴 LE DEFAUT QUE CE FICHIER EMPECHE. Toutes les portes de cette chaine sont
des epreuves qui rougissent. Aucune d elles ne remarque sa propre
DISPARITION : supprimez un cas, et la suite reste verte -- avec un cas de
moins. Supprimez un fichier d epreuve entier, et l etape de l integration
continue qui l appelait rougit, oui ; retirez aussi cette etape, et tout
redevient vert. Le vert ne mesure alors plus rien du tout.

Ce fichier porte une table FERMEE : pour chaque suite, le nombre de cas
qu elle a reellement rendus le jour ou le plancher a ete pose. Il rejoue
chaque suite, lit sa propre ligne `BILAN`, et exige
`PASS + FAIL + NOT TESTED >= plancher`.

🔴 Monter un plancher est le geste NORMAL : on ajoute des cas. Le baisser
exige de dire POURQUOI dans le message de commit -- une fusion de deux cas en
un seul, par exemple. Il n y a aucune raison legitime de le baisser en
silence.

⚠ Ce cliquet ne juge pas la QUALITE d un cas. Un cas vide compterait pour un.
Il ferme une seule porte, et c est deja celle qui etait grande ouverte : on
ne peut plus faire disparaitre une epreuve sans que le compte ne le dise.

⚠ Il ne remplace aucune etape : les suites gardent leurs propres etapes, qui
rendent un echec LISIBLE. Celle-ci ne rend qu un compte.
"""

from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]

#  suite                        plancher  prealable                  arguments
#  ----------------------------------------------------------------------------
# Planchers MESURES le 2026-11-30, sur `evpack/ancrage-du-dossier-complet`.
SUITES: tuple[tuple[str, int, str | None, tuple[str, ...]], ...] = (
    ("tests/test_ancrage_dossier.py", 24, None, ()),
    ("tests/test_corpus_public.py", 12, None, ()),
    ("tests/test_demo_publique.py", 16, None, ()),
    ("tests/test_dossier_adversarial.py", 11, None, ()),
    ("tests/test_gateway.py", 27, None, ()),
    ("tests/test_no_verification_logic.py", 7, None, ()),
    ("tests/test_options_documentees.py", 12, None, ()),
    ("tests/test_paquet_pip.py", 14, "dist", ()),
    # Plancher MESURE le 2026-12-30, sur `hf/evidence-lab-20261230`.
    ("tests/test_space_evidence_lab.py", 30, None, ()),
    ("tests/test_trust_store.py", 6, None, ()),
)

# `test_gateway.py` ne joue ses cinq scenarios que si le moteur -- ou la
# surface publique de verification, qui en tient lieu -- est designe.
ENV_PAR_SUITE = {
    "tests/test_gateway.py": {"EVIDENCE_ENGINE_HOME": str(RACINE / "verifier")},
}

LIGNE_BILAN = re.compile(
    r"^BILAN\s*:\s*(\d+)\s+PASS,\s*(\d+)\s+FAIL,\s*(\d+)\s+NOT TESTED", re.M
)


def joue(chemin: str, args: tuple[str, ...]) -> tuple[int, int, str]:
    """Rend (total des cas, code de sortie, derniere ligne BILAN)."""
    env = dict(os.environ)
    env.update(ENV_PAR_SUITE.get(chemin, {}))
    r = subprocess.run(  # noqa: S603
        [sys.executable, str(RACINE / chemin), *args],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
        env=env, cwd=RACINE, check=False,
    )
    trouves = LIGNE_BILAN.findall(r.stdout)
    if not trouves:
        return -1, r.returncode, ""
    reussis, echoues, non_eprouves = (int(x) for x in trouves[-1])
    return (
        reussis + echoues + non_eprouves,
        r.returncode,
        "%d PASS, %d FAIL, %d NOT TESTED" % (reussis, echoues, non_eprouves),
    )


def main() -> int:
    analyseur = argparse.ArgumentParser(description=__doc__)
    analyseur.add_argument(
        "--jwks",
        help="trousseau a transmettre aux suites qui l acceptent. Son absence "
             "ne baisse aucun plancher : une suite qui rend moins de cas sans "
             "trousseau doit les rendre en NOT TESTED, pas les supprimer.",
    )
    analyseur.add_argument(
        "--tolerer-absents", action="store_true",
        help="ne pas echouer quand le prealable d une suite manque. Pour un "
             "poste de travail SEULEMENT : l integration continue appelle ce "
             "cliquet APRES la construction du paquet, et doit tout jouer.",
    )
    arguments = analyseur.parse_args()

    echecs: list[str] = []
    absents: list[str] = []
    total_cas = 0

    print("CLIQUET -- aucun controle ne passe au vert par suppression\n")
    for chemin, plancher, prealable, args in SUITES:
        fichier = RACINE / chemin
        if not fichier.is_file():
            # 🔴 Le cas le plus grave : le fichier d epreuve a DISPARU.
            echecs.append("%s : le fichier d epreuve a DISPARU" % chemin)
            print("[FAIL      ] %-42s fichier absent" % chemin)
            continue
        if prealable and not (RACINE / prealable).exists():
            absents.append("%s : prealable `%s` absent" % (chemin, prealable))
            print("[NOT TESTED] %-42s prealable `%s` absent" % (chemin, prealable))
            continue

        passants = args
        # 🔴 Ne pas se contenter de TROUVER la chaine `--jwks` dans le
        # fichier : `tests/test_options_documentees.py` la cite -- c est son
        # sujet -- et ne l ACCEPTE pas. La premiere redaction de ce cliquet
        # la lui passait, argparse rendait 2, et le cliquet concluait
        # << aucune ligne BILAN >> : un faux rouge qui accuse la suite au lieu
        # de l appelant. Ce qui compte est la DECLARATION de l argument.
        declare = 'add_argument("--jwks"' in fichier.read_text(encoding="utf-8")
        if arguments.jwks and declare:
            passants = (*args, "--jwks", arguments.jwks)

        total, code, dit = joue(chemin, passants)
        if total < 0:
            echecs.append("%s : aucune ligne BILAN (code %d)" % (chemin, code))
            print("[FAIL      ] %-42s aucune ligne BILAN, code %d" % (chemin, code))
            continue
        total_cas += total
        if total < plancher:
            echecs.append(
                "%s : %d cas rendus, plancher %d -- %d cas ont DISPARU"
                % (chemin, total, plancher, plancher - total)
            )
            print("[FAIL      ] %-42s %2d cas < plancher %2d  (%s)"
                  % (chemin, total, plancher, dit))
        elif code != 0:
            echecs.append("%s : code de sortie %d (%s)" % (chemin, code, dit))
            print("[FAIL      ] %-42s code %d  (%s)" % (chemin, code, dit))
        else:
            marque = "" if total == plancher else "  (+%d depuis le plancher)" % (
                total - plancher
            )
            print("[PASS      ] %-42s %2d cas >= %2d%s" % (chemin, total, plancher, marque))

    print("\n%d cas joues au total, sur %d suites." % (total_cas, len(SUITES)))
    for a in absents:
        print("NON EPROUVE : %s" % a)
    for e in echecs:
        print("FAIL : %s" % e)

    if absents and not arguments.tolerer_absents:
        print("\nCLIQUET : INCOMPLET -- une suite n a pas ete jouee, et un "
              "cliquet incomplet ressemble a un cliquet complet.")
        return 1
    if echecs:
        print("\nCLIQUET : ROMPU.")
        return 1
    print("\nCLIQUET : tenu.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
