#!/usr/bin/env python3
"""Qualifier la VÉRIFICATION AUTONOME d'un dossier, et émettre son relevé.

🔴 POURQUOI CE PROGRAMME EXISTE, ET CE QU'IL NE DÉCIDE PAS.

La matrice des topologies (`neomundi-capability-registry`) porte une facette
`verification_autonome` qui valait `non_teste` ou `non_demontre` sur les
**trente-quatre** topologies, et `demontre` sur **aucune**. Un diagnostic en a
conclu que la chaîne manquait. Elle existe : ce programme la conduit et écrit
ce qu'elle établit.

⚠ **Il ne modifie AUCUNE matrice.** La matrice est l'autorité sur l'état des
topologies — « un moteur la CONSOMME ; il ne la redéfinit pas, ne la complète
pas et ne la corrige pas ». Ce programme produit un **relevé**, exactement
comme une campagne d'intégration produit le sien ; c'est la matrice qui décide
ensuite de le citer.

🔴 **Les trois niveaux ne se confondent pas**, et le relevé les sépare :

| niveau | ce qu'il établit |
|---|---|
| **intégrité cryptographique** | ces octets-ci sont ceux qui ont été empreints |
| **exactitude métrologique** | *rien* — une empreinte qui concorde ne dit RIEN de la justesse de la mesure |
| **conformité juridique** | *rien* — aucune vérification technique n'établit une validité juridique |

Confondre les deux premiers est l'erreur la plus facile, et la plus grave : une
signature valide sur un décompte faux reste une signature valide.

## Les critères, déclarés AVANT l'épreuve

Le domaine de la facette est fermé à quatre valeurs — `demontre`,
`non_demontre`, `non_teste`, `sans_objet` — et il n'offre aucun intermédiaire.
Les critères doivent donc être écrits avant, sinon le verdict se négocie après.

* `C1` le dossier est bâti depuis les observations de **cette** topologie ;
* `C2` un vérificateur **indépendant** de l'assembleur l'accepte, sans FAIL ;
* `C3` la racine de confiance est obtenue **hors de l'archive** ;
* `C4` les signatures des **items** sont vérifiées contre cette racine ;
* `C5` les falsifications sont **refusées**, et aucune n'est NON ÉPROUVÉE ;
* `C6` le vérificateur n'exige **aucun secret**.

🔴 `C7` — l'ancrage de la **composition** du dossier — et `C8` — l'ancrage
**externe** de son origine — ne sont PAS des critères de cette facette, et le
relevé déclare explicitement qu'ils restent non établis. Une attestation de
dossier exige une clé de signature ; l'absence d'ancrage de composition
signifie qu'une observation **retirée** laisse les autres signatures valides.

Codes de sortie :
  0  QUALIFIE — les six critères sont satisfaits
  1  NON QUALIFIE — un critère a ÉCHOUÉ
  3  NON TESTE — une pièce manque ; aucune conclusion n'est tirée
"""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
VERIFY = RACINE / "verifier" / "verify.py"
BANC = RACINE / "tests" / "test_dossier_adversarial.py"

if hasattr(sys.stdout, "reconfigure"):
    # La console Windows est en cp1252 et les emoji la font lever.
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

#: 🔴 Les six critères, et leur libellé de phase dans le relevé. Les noms de
#: phase sont ce que la matrice CITE : les changer invaliderait les citations.
CRITERES: tuple[tuple[str, str], ...] = (
    ("C1", "dossier bati depuis les observations de la topologie"),
    ("C2", "verificateur independant sans FAIL"),
    ("C3", "racine de confiance hors de l archive"),
    ("C4", "signatures des items verifiees"),
    ("C5", "falsifications refusees"),
    ("C6", "aucun secret exige du verificateur"),
)

#: Ce que ce relevé N'ÉTABLIT PAS. 🔴 Écrit dans l'artefact, pas seulement ici :
#: un relevé que l'on cite sans ses réserves se lit comme une garantie.
N_ETABLIT_PAS: tuple[str, ...] = (
    "l exactitude METROLOGIQUE des mesures : une empreinte qui concorde ne dit "
    "RIEN de la justesse d un decompte. Une signature valide sur un decompte "
    "faux reste une signature valide.",
    "la validite JURIDIQUE des correspondances reglementaires, hors de portee "
    "de toute verification technique.",
    "l ancrage de la COMPOSITION du dossier : sans attestation detachee, une "
    "observation RETIREE laisse les autres signatures valides et des decomptes "
    "declares REPARES ne la trahissent plus.",
    "l ancrage EXTERNE de l origine et de l horodatage : `recorded_at` est "
    "declare par l appelant, et aucune signature tierce ne le couvre.",
    "l EXHAUSTIVITE des interactions du systeme observe : le dossier porte les "
    "identifiants qu on lui a donnes, et il le declare.",
    "que les DEUX canaux de la racine de confiance soient independants de "
    "NeoMundi : ils protegent d un fichier substitue en transit, et leur "
    "propre README dit qu ils ne font pas de NeoMundi un tiers independant de "
    "lui-meme.",
)


def _empreinte(chemin: Path) -> str:
    return hashlib.sha256(chemin.read_bytes()).hexdigest()


def _lancer(argv: list[str]) -> tuple[int, str]:
    """🔴 `check=False` : le code de sortie EST la mesure."""
    acheve = subprocess.run(
        [sys.executable, *argv],
        cwd=RACINE,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    return acheve.returncode, (acheve.stdout or "") + (acheve.stderr or "")


def _decomptes(sortie: str) -> dict[str, int]:
    """Lire le BILAN d'une sortie de vérificateur, sans le deviner."""
    for ligne in reversed(sortie.splitlines()):
        if "BILAN" in ligne:
            chiffres: dict[str, int] = {}
            for mot, cle in (("PASS", "pass"), ("FAIL", "fail"), ("NOT TESTED", "non_teste")):
                for fragment in ligne.replace("BILAN :", "").split(","):
                    if mot in fragment:
                        nombres = [m for m in fragment.split() if m.isdigit()]
                        if nombres:
                            chiffres[cle] = int(nombres[0])
            return chiffres
    return {}


def main() -> int:
    analyseur = argparse.ArgumentParser(
        description="Qualifier la verification autonome d un dossier de topologie."
    )
    analyseur.add_argument("--topologie", required=True, help="identifiant TOPO-…")
    analyseur.add_argument("--archive", type=Path, required=True)
    analyseur.add_argument(
        "--jwks",
        type=Path,
        required=True,
        help=(
            "trousseau PUBLIC des cles d items, obtenu HORS de l archive. 🔴 Un "
            "trousseau livre dans l archive est refuse par le verificateur, et "
            "c est la bonne conduite."
        ),
    )
    analyseur.add_argument(
        "--origine-de-la-racine",
        required=True,
        help="d ou le trousseau vient, textuellement. Une racine sans origine ecrite ne se conteste pas.",
    )
    analyseur.add_argument("--releve-source", required=True, help="le relevé d intégration cité")
    analyseur.add_argument("--phases", required=True, help="phases citées, séparées par des virgules")
    analyseur.add_argument("--sortie", type=Path, required=True)
    arguments = analyseur.parse_args()

    for piece in (VERIFY, BANC, arguments.archive, arguments.jwks):
        if not piece.is_file():
            print(f"[NON TESTE] piece manquante : {piece}. 🔴 Aucune conclusion.")
            return 3

    # 🔴 GARDE : un trousseau qui porterait du materiel prive n est pas une
    # racine publique. Le verifier ICI evite de publier un relevé qui
    # certifierait une epreuve conduite avec un secret.
    trousseau = arguments.jwks.read_text(encoding="utf-8")
    for interdit in ('"d"', "PRIVATE KEY"):
        if interdit in trousseau:
            print(
                f"[NON TESTE] le trousseau porte {interdit!r} : ce n est pas une "
                "racine PUBLIQUE. 🔴 Aucune conclusion, et rien n est ecrit."
            )
            return 3

    resultats: dict[str, dict[str, object]] = {}

    # --- C2, C3, C4, C6 : le verificateur independant, avec racine externe ---
    code, sortie = _lancer(
        [str(VERIFY), str(arguments.archive), "--jwks", str(arguments.jwks)]
    )
    bilan = _decomptes(sortie)
    sans_fail = code == 0 and bilan.get("fail", 1) == 0
    items_verifies = "[PASS      ] signatures Ed25519 des items" in sortie
    hors_archive = "cle hors de l archive" in sortie

    resultats["C2"] = {"satisfait": sans_fail, "detail": bilan}
    resultats["C3"] = {
        "satisfait": hors_archive,
        "detail": {"origine_declaree": arguments.origine_de_la_racine},
    }
    resultats["C4"] = {"satisfait": items_verifies, "detail": {}}
    # 🔴 C6 est une propriete du verificateur, pas de cette execution : il
    # n accepte aucune cle secrete en entree. Elle est etablie par le fait que
    # l epreuve a reussi avec un trousseau PUBLIC seul, et par la garde ci-dessus.
    resultats["C6"] = {"satisfait": items_verifies and hors_archive, "detail": {}}

    # --- C5 : les falsifications ---
    code_banc, sortie_banc = _lancer(
        [str(BANC), "--archive", str(arguments.archive), "--jwks", str(arguments.jwks)]
    )
    bilan_banc = _decomptes(sortie_banc)
    resultats["C5"] = {
        "satisfait": (
            code_banc == 0
            and bilan_banc.get("fail", 1) == 0
            # 🔴 ET aucun vecteur NON EPROUVE : un vecteur inapplicable
            # paraitrait reussi, et c est exactement la confusion a refuser.
            and bilan_banc.get("non_teste", 1) == 0
        ),
        "detail": bilan_banc,
    }

    # --- C1 : le rattachement, DECLARE et verifiable par un relecteur ---
    phases = [p.strip() for p in arguments.phases.split(",") if p.strip()]
    resultats["C1"] = {
        "satisfait": bool(phases) and bool(arguments.releve_source),
        "detail": {"releve_source": arguments.releve_source, "phases": phases},
        "⚠": (
            "C1 est DECLARE ici et resolu AILLEURS : c est le chargeur de la "
            "matrice qui confronte ces phases aux `records` du relevé source. "
            "🔴 Ce programme ne peut pas le trancher, et ne doit pas le "
            "paraitre."
        ),
    }

    # --- le verdict ---
    manques = [c for c, _ in CRITERES if not resultats[c]["satisfait"]]
    verdict = "qualifie" if not manques else "non_qualifie"

    releve = {
        "proof": "verification_autonome",
        "dry_run": False,
        "topologie": arguments.topologie,
        "archive": {
            "fichier": arguments.archive.name,
            "sha256": _empreinte(arguments.archive),
            "octets": arguments.archive.stat().st_size,
        },
        "racine_de_confiance": {
            "fichier": arguments.jwks.name,
            "sha256": _empreinte(arguments.jwks),
            "origine_declaree": arguments.origine_de_la_racine,
            "materiel": "public seulement -- absence de `d` et de bloc PRIVATE KEY verifiee",
        },
        "verificateur": {
            "programme": "verifier/verify.py",
            "depot": "neomundi-io/neomundi-evidence-gateway",
            "independance": (
                "🔴 INDEPENDANT DE L ASSEMBLEUR : le dossier est assemble par "
                "`neomundi-evidence-dossiers`, et verifie par ce programme-ci. "
                "⚠ Les deux depots sont sous la gouvernance de NeoMundi : "
                "l independance est celle des PROGRAMMES, pas celle des parties."
            ),
        },
        "criteres": [
            {
                "phase": libelle,
                "critere": code_critere,
                "submitted": bool(resultats[code_critere]["satisfait"]),
                "detail": resultats[code_critere].get("detail"),
                **({"⚠": resultats[code_critere]["⚠"]} if "⚠" in resultats[code_critere] else {}),
            }
            for code_critere, libelle in CRITERES
        ],
        # 🔴 `records` porte le MEME contenu que `criteres`, sous le nom que le
        # chargeur de la matrice sait resoudre. ⚠ Ce n est pas une duplication
        # decorative : la matrice resout `phase` + `submitted`, et inventer un
        # second mecanisme de resolution serait le moteur parallele qu on refuse.
        "records": [
            {
                "phase": libelle,
                "submitted": bool(resultats[code_critere]["satisfait"]),
                # 🔴 `status` est EXIGE par le chargeur de la matrice : « une
                # phase sans statut, ou a statuts divergents, ne dit ni un
                # succes ni un refus ». Il a refuse une premiere version de ce
                # relevé qui n en portait pas -- et il avait raison.
                "status": (
                    "critere_satisfait"
                    if resultats[code_critere]["satisfait"]
                    else "critere_non_satisfait"
                ),
            }
            for code_critere, libelle in CRITERES
        ],
        "verdict": verdict,
        "criteres_non_satisfaits": manques,
        "ce_que_ce_releve_N_ETABLIT_PAS": list(N_ETABLIT_PAS),
    }

    arguments.sortie.parent.mkdir(parents=True, exist_ok=True)
    arguments.sortie.write_text(
        json.dumps(releve, ensure_ascii=False, indent=1) + "\n",
        encoding="utf-8",
        newline="\n",
    )

    for code_critere, libelle in CRITERES:
        marque = "PASS      " if resultats[code_critere]["satisfait"] else "ECHEC     "
        print(f"[{marque}] {code_critere} {libelle} -- {resultats[code_critere].get('detail')}")
    print()
    print(f"relevé  : {arguments.sortie}  ({_empreinte(arguments.sortie)[:16]}…)")
    if manques:
        print(f"🔴 NON QUALIFIE : {', '.join(manques)}")
        return 1
    print(f"🟢 QUALIFIE : les {len(CRITERES)} criteres sont satisfaits.")
    print("🔴 Et cela n etablit NI l exactitude des mesures, NI leur validite")
    print("   juridique, NI l ancrage de la COMPOSITION du dossier.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
