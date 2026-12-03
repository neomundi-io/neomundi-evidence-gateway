# -*- coding: utf-8 -*-
"""Le dossier publie, et sept falsifications fabriquees contre lui.

🔴 L epreuve centrale : un tiers modifie le dossier **et recalcule tous les
checksums internes**. `checksums.sha256` voyage DANS l archive, donc ce geste
est a la portee de n importe qui. Le verificateur doit quand meme detecter la
rupture -- parce que l ancrage n est pas le manifeste interne, c est la
signature Ed25519 de chaque item sur une empreinte canonique RECALCULABLE,
verifiee avec une cle qui ne vient PAS de l archive.

Les vecteurs ne sont pas commites : ils sont FABRIQUES a l execution depuis
`docs/demo/artifacts/evidence-pack-248-original.zip`, l artefact reellement
publie. Deux raisons, et la seconde est la plus importante :

  * aucun binaire de plus dans le depot ;
  * 🔴 **l epreuve porte sur l artefact PUBLIE, pas sur une copie figee.**
    Le defaut EVPACK-001 puis EVPACK-P0-01 a la meme cause : rien ne
    soumettait l artefact frais au verificateur distribue. Un test qui
    compare le verificateur a une copie de musee aurait rate les deux.

Emploi :  python tests/test_dossier_adversarial.py
          python tests/test_dossier_adversarial.py --jwks <trousseau>

Sans `--jwks`, les liaisons sont eprouvees et les deux vecteurs qui ne se
detectent QUE par la signature sont declares NON EPROUVES -- jamais reussis.
"""

from __future__ import annotations

import argparse
import copy
import hashlib
import json
import subprocess
import sys
import zipfile
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
#: 🔴 Le dossier PUBLIE reste le defaut : le banc existait pour eprouver
#: l artefact reellement distribue, et `--archive` ne doit pas affaiblir cela.
PACK = RACINE / "docs" / "demo" / "artifacts" / "evidence-pack-248-original.zip"
VERIFY = RACINE / "verifier" / "verify.py"

try:
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

    CRYPTO = True
except ImportError:  # pragma: no cover
    CRYPTO = False


#: La source que `fabrique` recopie. 🔴 Une cellule, et non un parametre de
#: plus : `fabrique` est appelee par des lambdas fermees sur leurs resultats,
#: et lui ajouter un parametre obligerait a retoucher chaque appel -- un
#: perimetre de correction plus large que le defaut lui-meme.
_SOURCE: list[Path] = [PACK]


def b64e(octets: bytes) -> str:
    import base64

    return base64.urlsafe_b64encode(octets).rstrip(b"=").decode()


def empreinte_canonique(contrat: dict) -> str:
    charge = {c: v for c, v in contrat.items() if c != "integrity"}
    return hashlib.sha256(
        json.dumps(charge, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode()
    ).hexdigest()


def fabrique(destination: Path, transforme, membre_en_plus: tuple | None = None) -> Path:
    """Ecrit une archive falsifiee, checksums internes INTEGRALEMENT recalcules."""
    with zipfile.ZipFile(_SOURCE[0]) as entree:
        contenus = {i.filename: entree.read(i.filename) for i in entree.infolist()}
    dossier = transforme(json.loads(contenus["dossier.json"].decode("utf-8")))
    contenus["dossier.json"] = json.dumps(dossier, ensure_ascii=False, indent=2).encode()
    if membre_en_plus:
        contenus[membre_en_plus[0]] = membre_en_plus[1]
    # 🔴 Le geste de l adversaire : il refait le manifeste interne en entier.
    couverts = [
        ligne.partition("  ")[2].strip()
        for ligne in contenus["checksums.sha256"].decode().splitlines()
        if ligne.strip()
    ]
    if membre_en_plus:
        couverts.append(membre_en_plus[0])
    contenus["checksums.sha256"] = (
        "\n".join("%s  %s" % (hashlib.sha256(contenus[n]).hexdigest(), n) for n in couverts) + "\n"
    ).encode()
    with zipfile.ZipFile(destination, "w", zipfile.ZIP_DEFLATED) as sortie:
        for nom, octets in contenus.items():
            sortie.writestr(nom, octets)
    return destination


# ------------------------------------------------------------------ vecteurs


def v_signal(d: dict) -> dict:
    d["items"][0]["contrat"]["observation"]["observed_signals"]["coherence_score"] = 0.99
    return d


def v_empreinte(d: dict) -> dict:
    d["items"][0]["contrat"]["integrity"]["payload_hash"] = "0" * 64
    return d


def v_supprimee(d: dict) -> dict:
    # 🔴 Le DERNIER, et non le sixieme : `pop(5)` etait ecrit pour les 248
    # items du pack publie et levait `IndexError` sur un dossier de 4. Un
    # index fige dans un vecteur de falsification est un FAIT dans le
    # vecteur, et il perime des que le banc sert ailleurs.
    d["items"].pop()
    d["signature"]["items_total"] = len(d["items"])
    d["signature"]["items_signes"] = len(d["items"])
    return d


def v_dupliquee(d: dict) -> dict:
    d["items"].append(copy.deepcopy(d["items"][0]))
    d["signature"]["items_total"] = len(d["items"])
    return d

def v_substituee(d: dict) -> dict:
    """Une observation remplacee par une autre du meme dossier, rang conserve."""
    # 🔴 Le premier prend la place du dernier : deux index distincts qui
    # existent des qu il y a DEUX items, la ou 3 et 9 exigeaient dix.
    d["items"][-1] = copy.deepcopy(d["items"][0])
    return d


def v_manifeste(d: dict) -> dict:
    d["signature"]["items_total"] = 999
    return d


def v_correspondance(d: dict) -> tuple:
    """🔴 `mapping.yaml` retouche : la correspondance reglementaire elle-meme.

    Le dossier declare le `sha256` de ce fichier. Retoucher le fichier sans
    retoucher la declaration rompt la concordance -- et c est le seul endroit
    ou une correspondance falsifiee se voit.
    """
    falsifie = b"# FALSIFIE par le corpus adversarial" + bytes([10])
    return d, ("mapping.yaml", falsifie)


def v_cle_substituee(d: dict) -> tuple:
    """🔴 Archive, manifeste ET cle publique substitues en meme temps.

    L adversaire signe avec SA cle, reprend le `kid` legitime, et livre son
    trousseau DANS l archive. Seule une cle obtenue ailleurs le trahit.
    """
    fausse = Ed25519PrivateKey.generate()
    contrat = d["items"][0]["contrat"]
    contrat["observation"]["observed_signals"]["coherence_score"] = 0.99
    neuve = empreinte_canonique(contrat)
    contrat["integrity"]["payload_hash"] = neuve
    entete = b64e(
        json.dumps(
            {"alg": "EdDSA", "kid": "neomundi-rgc-2026-01", "typ": "JWT"}, separators=(",", ":")
        ).encode()
    )
    charge = b64e(
        json.dumps(
            {
                "payload_hash": neuve,
                "hash_algorithm": "sha256",
                "schema_version": "0.1.0",
                "request_id": contrat["identity"]["request_id"],
                "timestamp": contrat["identity"]["timestamp"],
            },
            separators=(",", ":"),
        ).encode()
    )
    signature = b64e(fausse.sign(("%s.%s" % (entete, charge)).encode()))
    contrat["integrity"]["signature"] = "%s.%s.%s" % (entete, charge, signature)
    trousseau = {
        "keys": [
            {
                "kty": "OKP",
                "crv": "Ed25519",
                "x": b64e(fausse.public_key().public_bytes_raw()),
                "kid": "neomundi-rgc-2026-01",
                "use": "sig",
                "alg": "EdDSA",
            }
        ]
    }
    return d, ("jwks.json", json.dumps(trousseau, ensure_ascii=False).encode())


#: Chaque vecteur, et le controle qui doit le NOMMER. `jwks` dit si la
#: detection exige le trousseau independant.
VECTEURS = (
    ("signal modifie, checksums recalcules", v_signal, "empreinte canonique", False),
    ("empreinte declaree remplacee", v_empreinte, "empreinte canonique", False),
    ("observation supprimee", v_supprimee, "decomptes declares", False),
    ("observation dupliquee", v_dupliquee, "aucun item en double", False),
    ("observation substituee", v_substituee, "aucun item en double", False),
    ("decompte du manifeste falsifie", v_manifeste, "decomptes declares", False),
    ("mapping.yaml retouche", v_correspondance, "referentiels livres", False),
    ("archive + manifeste + cle substitues", v_cle_substituee, "signatures Ed25519", True),
)


def joue(chemin: Path, jwks: Path | None) -> tuple[int, str]:
    commande = [sys.executable, str(VERIFY), str(chemin)]
    if jwks:
        commande += ["--jwks", str(jwks)]
    r = subprocess.run(commande, capture_output=True, text=True, encoding="utf-8", errors="replace")
    return r.returncode, r.stdout or ""


def main() -> int:
    analyseur = argparse.ArgumentParser()
    analyseur.add_argument("--jwks", type=Path, default=None)
    analyseur.add_argument(
        "--archive",
        type=Path,
        default=None,
        help=(
            "dossier a eprouver. 🔴 Defaut : l artefact PUBLIE. Le banc existe "
            "pour eprouver ce qui est reellement distribue, et un autre "
            "dossier ne remplace pas cette epreuve -- il s y ajoute."
        ),
    )
    arguments = analyseur.parse_args()

    archive = arguments.archive or PACK
    _SOURCE[0] = archive
    if not archive.is_file():
        print("[FAIL      ] le dossier a eprouver est present - %s introuvable" % archive)
        return 1
    if arguments.archive is not None:
        # ⚠ Le dire : un verdict lu sans savoir SUR QUOI il porte ne vaut rien.
        print("⚠ Banc lance sur %s, et NON sur l artefact publie." % archive.name)

    atelier = RACINE / ".adversarial"
    atelier.mkdir(exist_ok=True)
    pass_, fail, non_eprouves = 0, 0, 0

    # 1. l artefact authentique doit PASSER
    code, sortie = joue(archive, arguments.jwks)
    if code == 0 and "0 FAIL" in sortie:
        print("[PASS      ] le dossier soumis est accepte - code 0, aucun FAIL")
        pass_ += 1
    else:
        print("[FAIL      ] le dossier soumis est accepte - code %d" % code)
        fail += 1

    # 2. chaque falsification doit etre REFUSEE, et par le bon controle
    for intitule, transforme, controle, exige_jwks in VECTEURS:
        if exige_jwks and not CRYPTO:
            print("[NOT TESTED] %s - `cryptography` absente" % intitule)
            non_eprouves += 1
            continue
        if exige_jwks and arguments.jwks is None:
            print("[NOT TESTED] %s - exige --jwks, non fourni" % intitule)
            non_eprouves += 1
            continue
        cible = atelier / ("%s.zip" % intitule.replace(" ", "-").replace(",", ""))
        resultat = transforme(json.loads(zipfile.ZipFile(archive).read("dossier.json").decode()))
        if isinstance(resultat, tuple):
            fabrique(cible, lambda _d, r=resultat[0]: r, resultat[1])
        else:
            fabrique(cible, lambda _d, r=resultat: r)
        code, sortie = joue(cible, arguments.jwks)
        lignes_fail = [l for l in sortie.splitlines() if l.startswith("[FAIL")]
        if code == 0 or not lignes_fail:
            print("[FAIL      ] %s - NON DETECTE, code %d" % (intitule, code))
            fail += 1
            continue
        if controle and not any(controle in l for l in lignes_fail):
            print(
                "[FAIL      ] %s - detecte, mais par un autre controle que %r"
                % (intitule, controle)
            )
            fail += 1
            continue
        print("[PASS      ] %s - refuse, code %d" % (intitule, code))
        pass_ += 1

    # 3. 🔴 la cle de l archive ne doit JAMAIS servir de racine de confiance
    if CRYPTO:
        resultat = v_cle_substituee(json.loads(zipfile.ZipFile(archive).read("dossier.json").decode()))
        cible = fabrique(
            atelier / "cle-dans-l-archive.zip", lambda _d, r=resultat[0]: r, resultat[1]
        )
        code, sortie = joue(cible, None)  # aucun trousseau externe
        if "cle de confiance hors de l archive" in sortie and "REFUSE" in sortie:
            print("[PASS      ] la cle livree dans l archive est refusee - la ligne le dit")
            pass_ += 1
        else:
            print("[FAIL      ] la cle livree dans l archive est refusee - ligne absente")
            fail += 1

    # 4. retrocompatibilite : un export Station doit rendre le MEME bilan
    station = (
        RACINE / "verifier/conformance/fixtures/A-valid/A-05-archive-valid/archive.zip"
    )
    if station.is_file():
        code, sortie = joue(station, None)
        if code == 0 and "17 PASS, 0 FAIL, 4 NOT TESTED" in sortie:
            print("[PASS      ] retrocompatibilite Station - 17 PASS, 0 FAIL, 4 NOT TESTED")
            pass_ += 1
        else:
            print("[FAIL      ] retrocompatibilite Station - bilan change")
            fail += 1
    else:
        print("[NOT TESTED] retrocompatibilite Station - vecteur absent du poste")
        non_eprouves += 1

    print()
    print("BILAN : %d PASS, %d FAIL, %d NOT TESTED" % (pass_, fail, non_eprouves))
    if fail:
        print("🔴 Un vecteur non detecte est un ancrage qui ne tient pas.")
    return 1 if fail else 0


if __name__ == "__main__":
    sys.exit(main())
