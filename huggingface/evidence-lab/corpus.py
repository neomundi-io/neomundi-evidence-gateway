#!/usr/bin/env python3
"""Acquisition du corpus de conformite, epinglee et verifiee -- ou refusee.

CE QUE CE MODULE FAIT
---------------------

Il procure au Space les deux archives de demonstration et leurs fiches de cas,
LUES a un commit fige du depot public, et il REFUSE de les rendre si une seule
empreinte ne concorde pas. Il n y a pas de mode degrade : un Space qui
afficherait un verdict obtenu sur des octets non identifies publierait une
mesure qui n en est pas une.

CE QU IL NE FAIT PAS
--------------------

Il ne redistribue rien. Les pieces ne sont pas versionnees dans le Space ;
elles sont telechargees dans un repertoire ephemere a chaque demarrage.
`NOTICE` du depot reserve les droits sur `verifier/conformance/` : lire, jouer
et s en servir pour controler nos chiffres est permis, redistribuer ne l est
pas. Le telechargement par le lecteur se fait depuis GitHub, pas depuis nous.

TROIS CONTROLES, ET AUCUN N EST FACULTATIF
------------------------------------------

  1. chaque piece telechargee porte l empreinte epinglee dans `PINNED.json` ;
  2. le `SHA256SUMS` du corpus, telecharge lui aussi, DECLARE les memes
     empreintes pour les deux archives -- un epinglage qui ne serait confronte
     qu a lui-meme ne prouverait rien ;
  3. le `VERSION` du corpus telecharge est bien la version epinglee.

🔴 CE QUE CHACUN ETABLIT, ET CE QU IL N ETABLIT PAS
---------------------------------------------------

Le premier etablit que les octets lus sont ceux que `PINNED.json` designe. Il
ne dit rien de la JUSTESSE de cet epinglage.

Le deuxieme ferme exactement ce trou : il confronte les empreintes epinglees
pour les deux archives a celles que le `SHA256SUMS` du corpus DECLARE. Un
epinglage perime, ou une empreinte recopiee de travers, est refuse la.
⚠ Il ne detecte PAS une source qui bouge -- `SHA256SUMS` est lui-meme epingle,
donc un corpus modifie echoue des le premier controle. Les deux repondent a des
questions differentes, et aucun ne remplace l autre.

Le troisieme refuse un corpus dont la version n est pas celle annoncee, meme si
toutes les empreintes concordent.

⚠ Les trois sont EPROUVES dans les deux sens par
`tests/test_space_evidence_lab.py` : chacun est mis en echec pour de bon, parce
qu un controle dont on n a jamais vu l echec n est pas un controle.

HORS LIGNE
----------

`EVIDENCE_LAB_CORPUS_DIR` designe un clone local du depot. Les trois controles
sont alors joues a l identique, sur les octets du disque. C est ce que fait
l integration continue, et c est ce que fait quiconque rejoue le Space chez
lui sans reseau.
"""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path

ICI = Path(__file__).resolve().parent

#: Un agent nomme, pour qu une limite de debit soit attribuable.
AGENT = "neomundi-ai-evidence-lab (+https://github.com/neomundi-io/neomundi-evidence-gateway)"

DELAI = 30


def charger_epingle(chemin: Path | None = None) -> dict:
    """Lit `PINNED.json`. Une piece absente de ce fichier n est pas acquise."""
    return json.loads((chemin or (ICI / "PINNED.json")).read_text(encoding="utf-8"))


@dataclass
class Acquisition:
    """Le resultat, et la RAISON quand il n y en a pas.

    `ok` vaut vrai seulement si les trois controles ont ete joues et ont tous
    repondu. `raison` nomme le premier qui a refuse, avec les deux valeurs en
    presence -- jamais un message generique.
    """

    ok: bool
    raison: str = ""
    source: str = ""
    repertoire: Path | None = None
    empreintes: dict[str, str] = field(default_factory=dict)
    controles: list[tuple[str, str, str]] = field(default_factory=list)

    def chemin(self, nom: str) -> Path:
        if self.repertoire is None:
            raise RuntimeError("aucune acquisition : %s" % self.raison)
        return self.repertoire / nom


def _empreinte(octets: bytes) -> str:
    return hashlib.sha256(octets).hexdigest()


def _lire_reseau(url: str) -> bytes:
    requete = urllib.request.Request(url, headers={"User-Agent": AGENT})
    with urllib.request.urlopen(requete, timeout=DELAI) as reponse:
        return reponse.read()


def acquerir(destination: Path, epingle: dict | None = None) -> Acquisition:
    """Procure les pieces epinglees, ou refuse en nommant pourquoi."""
    epingle = epingle or charger_epingle()
    controles: list[tuple[str, str, str]] = []
    clone = os.environ.get("EVIDENCE_LAB_CORPUS_DIR", "").strip()

    if clone:
        racine = Path(clone).resolve()
        source = "clone local %s" % racine
        if not racine.is_dir():
            return Acquisition(
                False,
                "EVIDENCE_LAB_CORPUS_DIR designe %s, qui n est pas un "
                "repertoire." % racine,
                source,
            )
    else:
        racine = None
        source = "%s/%s" % (epingle["base_url"], epingle["commit"][:12])

    destination.mkdir(parents=True, exist_ok=True)
    empreintes: dict[str, str] = {}

    # --- controle 1 : chaque piece porte l empreinte epinglee ---------------
    for nom, piece in epingle["files"].items():
        cible = destination / nom
        cible.parent.mkdir(parents=True, exist_ok=True)
        try:
            if racine is not None:
                octets = (racine / piece["path"]).read_bytes()
            else:
                octets = _lire_reseau("%s/%s/%s" % (
                    epingle["base_url"], epingle["commit"], piece["path"]))
        except (OSError, urllib.error.URLError) as erreur:
            return Acquisition(
                False,
                "%s n a pas pu etre lu : %s" % (piece["path"], erreur),
                source,
                controles=controles,
            )

        obtenue = _empreinte(octets)
        empreintes[nom] = obtenue
        if obtenue != piece["sha256"]:
            return Acquisition(
                False,
                "empreinte divergente pour %s -- attendue %s, obtenue %s. "
                "Aucune verification n est presentee sur des octets non "
                "identifies." % (piece["path"], piece["sha256"], obtenue),
                source,
                controles=controles,
            )
        if len(octets) != piece["bytes"]:
            return Acquisition(
                False,
                "taille divergente pour %s -- attendue %d octets, obtenue %d."
                % (piece["path"], piece["bytes"], len(octets)),
                source,
                controles=controles,
            )
        cible.write_bytes(octets)

    controles.append((
        "PASS",
        "empreintes des %d pieces epinglees" % len(epingle["files"]),
        "chacune concorde avec PINNED.json, en octets et en taille",
    ))

    # --- controle 2 : le SHA256SUMS du corpus declare les memes empreintes --
    declare: dict[str, str] = {}
    for ligne in (destination / "SHA256SUMS").read_text(
            encoding="utf-8").splitlines():
        if "  " in ligne:
            somme, _, chemin = ligne.partition("  ")
            declare[chemin.strip()] = somme.strip()

    for chemin, attendue in epingle["cross_checks"]["sha256sums_declares"].items():
        vue = declare.get(chemin)
        if vue is None:
            return Acquisition(
                False,
                "le SHA256SUMS du corpus ne declare aucune empreinte pour %s. "
                "L epinglage ne peut donc pas etre confronte a la source."
                % chemin,
                source,
                controles=controles,
            )
        if vue != attendue:
            return Acquisition(
                False,
                "le SHA256SUMS du corpus declare %s pour %s, la ou ce Space "
                "epingle %s. La source a bouge : le Space refuse plutot que "
                "de presenter un verdict sur des octets inattendus."
                % (vue, chemin, attendue),
                source,
                controles=controles,
            )

    controles.append((
        "PASS",
        "confrontation au SHA256SUMS publie par le corpus",
        "les %d archives sont declarees par la source avec les memes "
        "empreintes" % len(epingle["cross_checks"]["sha256sums_declares"]),
    ))

    # --- controle 3 : la version du corpus est celle qui est epinglee -------
    version = (destination / "VERSION").read_text(encoding="utf-8").strip()
    if version != epingle["corpus_version"]:
        return Acquisition(
            False,
            "le corpus lu annonce la version %s, la ou ce Space epingle %s."
            % (version, epingle["corpus_version"]),
            source,
            controles=controles,
        )

    controles.append((
        "PASS",
        "version du corpus de conformite",
        "lue %s, epinglee %s" % (version, epingle["corpus_version"]),
    ))

    return Acquisition(True, "", source, destination, empreintes, controles)


def nettoyer(repertoire: Path) -> None:
    shutil.rmtree(repertoire, ignore_errors=True)


def main() -> int:
    """Joue l acquisition et imprime son bilan. Sert a l integration continue."""
    import tempfile

    epingle = charger_epingle()
    temporaire = Path(tempfile.mkdtemp(prefix="evidence-lab-corpus-"))
    try:
        acquisition = acquerir(temporaire, epingle)
        for etat, intitule, detail in acquisition.controles:
            print("[%-10s] %s - %s" % (etat, intitule, detail))
        if not acquisition.ok:
            print("[FAIL      ] acquisition refusee - %s" % acquisition.raison)
            return 1
        print("source : %s" % acquisition.source)
        # Les trois decomptes se COMPTENT. Les deux zeros etaient ecrits en
        # dur : un controle rendant NOT TESTED aurait ete annonce a zero.
        etats = [etat for etat, _, _ in acquisition.controles]
        print("BILAN : %d PASS, %d FAIL, %d NOT TESTED" % (
            etats.count("PASS"), etats.count("FAIL"),
            etats.count("NOT TESTED")))
        return 0
    finally:
        nettoyer(temporaire)


if __name__ == "__main__":
    raise SystemExit(main())
