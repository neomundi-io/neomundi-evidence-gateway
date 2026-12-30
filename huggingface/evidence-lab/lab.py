#!/usr/bin/env python3
"""Le banc, en Python -- il tourne dans le navigateur du lecteur, et en CI.

CE QUE CE MODULE FAIT
---------------------

Trois choses, et aucune n est une verification :

  1. il confronte aux empreintes epinglees les octets qu on lui remet, et
     REFUSE si une seule diverge ;
  2. il deballe la roue `neomundi-evidence-verify` telle que PyPI la publie,
     apres avoir confronte son empreinte a celle que PyPI DECLARE ;
  3. il lance `verify.py` -- le verificateur lui-meme, celui de la roue -- et
     transmet sa sortie et son code de sortie VERBATIM.

🔴 POURQUOI IL TOURNE DANS LE NAVIGATEUR, ET CE QUE CELA CHANGE
---------------------------------------------------------------

Un Space Gradio ou Docker sous une ORGANISATION exige un plan payant chez
Hugging Face ; un Space statique est gratuit pour tout le monde. Mesure du
2026-12-30 : `create_repo(space_sdk="gradio")` sur `neomundi-research` rend
**402 Payment Required**, et le message nomme la cause. Le banc tourne donc
chez le lecteur, par Pyodide.

⚠ Et c est mieux pour ce que ce banc demontre, pas seulement moins cher :
aucun de nos serveurs n intervient entre la question et la reponse. Le lecteur
peut ouvrir la console de son navigateur et voir sa propre machine faire le
travail.

🔴 CE QUI DIFFERE DU CHEMIN EN LIGNE DE COMMANDE, ET QUI EST DIT AU LECTEUR
---------------------------------------------------------------------------

En ligne de commande, `neomundi-evidence verify` est un front-end qui LANCE
`verify.py` en sous-processus. Pyodide n a pas de sous-processus : ce module
execute donc `verify.py` dans le meme interprete, avec `sys.argv` pose et la
sortie capturee. **Le fichier execute est le meme**, a l octet, et son code de
sortie est celui qu il rend lui-meme. Mesure du 2026-12-30, les deux chemins
sur les deux archives : memes lignes, memes decomptes, memes codes 0, 1 et 2.

⚠ Ce qui n est donc PAS eprouve ici : les codes **3** et **4**, qui
appartiennent au front-end et non au verificateur. Ils sont nommes sur la page
comme ce qu ils sont -- des codes du paquet installe en ligne de commande.

HORS NAVIGATEUR
---------------

Aucune fonction de ce module ne connait Pyodide. Les octets lui sont REMIS :
par `fetch` dans le navigateur, par le disque en integration continue. C est ce
qui rend `tests/test_space_evidence_lab.py` capable d eprouver exactement le
chemin que le lecteur parcourt.
"""

from __future__ import annotations

import contextlib
import hashlib
import io
import json
import runpy
import sys
import zipfile
from dataclasses import dataclass, field
from pathlib import Path

PASS = "PASS"
FAIL = "FAIL"

#: Taille maximale acceptee pour une archive deposee par un lecteur.
#:
#: 🔴 Ce plafond avait DISPARU au passage du banc en statique : il vivait dans
#: le `runner.py` de la version Gradio, retire avec elle. Sans lui, une archive
#: de plusieurs gigaoctets est ecrite dans le systeme de fichiers en memoire de
#: Pyodide, et l onglet du lecteur se fige sans un mot. Une limite qui refuse
#: en le disant vaut mieux qu un navigateur qui meurt.
#:
#: ⚠ Il protege le lecteur de lui-meme, et rien d autre : tout se passe dans
#: SON navigateur, et aucun de nos serveurs n est exposé.
TAILLE_MAX = 25 * 1024 * 1024


def empreinte(octets: bytes) -> str:
    return hashlib.sha256(octets).hexdigest()


def charger_epingle(source) -> dict:
    """Lit `PINNED.json` depuis un chemin, un texte ou un objet deja lu."""
    if isinstance(source, dict):
        return source
    if isinstance(source, (str, bytes)) and not str(source).endswith(".json"):
        return json.loads(source)
    return json.loads(Path(source).read_text(encoding="utf-8"))


@dataclass
class Acquisition:
    """Le materiau, ou la RAISON de son absence. Jamais un entre-deux."""

    ok: bool
    raison: str = ""
    controles: list[tuple[str, str, dict]] = field(default_factory=list)
    empreintes: dict[str, str] = field(default_factory=dict)
    racine: Path | None = None

    def chemin(self, cle: str) -> Path:
        if self.racine is None:
            raise RuntimeError("aucune acquisition : %s" % self.raison)
        return self.racine / cle


def _refus(controles, raison) -> Acquisition:
    controles = list(controles) + [(FAIL, "refus", {"raison": raison})]
    return Acquisition(False, raison, controles)


def acquerir(octets_par_cle: dict, epingle: dict,
             racine: str | Path = "/lab/corpus") -> Acquisition:
    """Confronte les octets remis a l epinglage, et les ecrit -- ou refuse.

    `octets_par_cle` : {cle de `PINNED.files` -> octets}. Les cles absentes
    sont un refus, pas un avertissement.
    """
    controles: list[tuple[str, str, dict]] = []
    racine = Path(racine)
    racine.mkdir(parents=True, exist_ok=True)
    empreintes: dict[str, str] = {}

    # --- controle 1 : chaque piece porte l empreinte epinglee ---------------
    for cle, piece in epingle["files"].items():
        octets = octets_par_cle.get(cle)
        if octets is None:
            return _refus(controles, "%s n a pas pu etre lu." % piece["path"])
        octets = bytes(octets)
        obtenue = empreinte(octets)
        empreintes[cle] = obtenue
        if obtenue != piece["sha256"]:
            return _refus(controles,
                          "empreinte divergente pour %s -- attendue %s, "
                          "obtenue %s. Aucune verification n est presentee sur "
                          "des octets non identifies."
                          % (piece["path"], piece["sha256"], obtenue))
        if len(octets) != piece["bytes"]:
            return _refus(controles,
                          "taille divergente pour %s -- attendue %d octets, "
                          "obtenue %d."
                          % (piece["path"], piece["bytes"], len(octets)))
        cible = racine / cle
        cible.parent.mkdir(parents=True, exist_ok=True)
        cible.write_bytes(octets)

    controles.append((PASS, "pieces", {"n": len(epingle["files"])}))

    # --- controle 2 : l epinglage est celui que le corpus DECLARE -----------
    declare: dict[str, str] = {}
    for ligne in (racine / "SHA256SUMS").read_text(
            encoding="utf-8").splitlines():
        if "  " in ligne:
            somme, _, chemin = ligne.partition("  ")
            declare[chemin.strip()] = somme.strip()

    for chemin, attendue in epingle["cross_checks"]["sha256sums_declares"].items():
        vue = declare.get(chemin)
        if vue is None:
            return _refus(controles,
                          "le SHA256SUMS du corpus ne declare aucune empreinte "
                          "pour %s. L epinglage ne peut donc pas etre "
                          "confronte a la source." % chemin)
        if vue != attendue:
            return _refus(controles,
                          "le SHA256SUMS du corpus declare %s pour %s, la ou "
                          "ce banc epingle %s. Le banc refuse plutot que de "
                          "presenter un verdict sur des octets inattendus."
                          % (vue, chemin, attendue))

    controles.append((PASS, "sha256sums",
                      {"n": len(epingle["cross_checks"]["sha256sums_declares"])}))

    # --- controle 3 : la version du corpus est celle qui est epinglee -------
    version = (racine / "VERSION").read_text(encoding="utf-8").strip()
    if version != epingle["corpus_version"]:
        return _refus(controles,
                      "le corpus lu annonce la version %s, la ou ce banc "
                      "epingle %s." % (version, epingle["corpus_version"]))

    controles.append((PASS, "corpus_version",
                      {"lue": version, "epinglee": epingle["corpus_version"]}))

    return Acquisition(True, "", controles, empreintes, racine)


@dataclass
class Installation:
    """La roue deballee, ou la raison de son refus."""

    ok: bool
    raison: str = ""
    controles: list[tuple[str, str, dict]] = field(default_factory=list)
    verificateur: Path | None = None
    empreinte_roue: str = ""
    empreinte_verify: str = ""


def installer_roue(octets: bytes, epingle: dict,
                   racine: str | Path = "/lab/outil") -> Installation:
    """Deballe la roue de PyPI -- apres avoir confronte SON empreinte.

    🔴 L empreinte attendue n est pas la notre : c est celle que PyPI DECLARE
    pour ce fichier, dans `/pypi/<paquet>/<version>/json`. Le banc etablit donc
    qu il fait tourner l artefact publie sous ce numero de version, et pas un
    fichier qui lui ressemble.
    """
    controles: list[tuple[str, str, dict]] = []
    roue = epingle["wheel"]
    octets = bytes(octets)
    obtenue = empreinte(octets)

    if obtenue != roue["sha256"]:
        return Installation(
            False,
            "empreinte de la roue divergente -- PyPI declare %s, obtenue %s. "
            "Aucun verificateur n est lance sur une roue non identifiee."
            % (roue["sha256"], obtenue), controles)
    if len(octets) != roue["bytes"]:
        return Installation(
            False,
            "taille de la roue divergente -- PyPI declare %d octets, obtenue "
            "%d." % (roue["bytes"], len(octets)), controles)

    controles.append((PASS, "roue_empreinte",
                      {"court": obtenue[:16] + "...",
                       "fichier": roue["filename"]}))

    racine = Path(racine)
    racine.mkdir(parents=True, exist_ok=True)
    chemin = racine / roue["filename"]
    chemin.write_bytes(octets)
    site = racine / "site"
    with zipfile.ZipFile(io.BytesIO(octets)) as archive:
        membres = archive.namelist()
        archive.extractall(site)

    verificateur = site / "neomundi_evidence" / "_verifier"
    attendus = ("verify.py", "i18n.py", "verify_attestation.py",
                "canonical.py", "timestamp.py")
    absents = [n for n in attendus if not (verificateur / n).is_file()]
    if absents:
        return Installation(
            False,
            "la roue ne porte pas %s : aucune verification n a lieu."
            % ", ".join(absents), controles)

    controles.append((PASS, "roue_fichiers",
                      {"membres": len(membres), "fichiers": len(attendus)}))

    empreinte_verify = empreinte((verificateur / "verify.py").read_bytes())
    if empreinte_verify != roue["verify_py_sha256"]:
        return Installation(
            False,
            "le `verify.py` deballe rend %s, la ou ce banc epingle %s pour "
            "cette version de la roue."
            % (empreinte_verify, roue["verify_py_sha256"]), controles)

    controles.append((PASS, "verify_empreinte",
                      {"court": empreinte_verify[:16] + "...",
                       "version": roue["version"]}))

    if str(site) not in sys.path:
        sys.path.insert(0, str(site))

    return Installation(True, "", controles, verificateur, obtenue,
                        empreinte_verify)


@dataclass
class Resultat:
    """Ce que le verificateur a rendu, sans retouche."""

    ok: bool
    sortie: str = ""
    code: int | None = None
    rapport: dict = field(default_factory=dict)
    commande: str = ""
    raison: str = ""

    @property
    def comptes(self) -> dict:
        return self.rapport.get("counts", {})

    @property
    def verdict(self) -> str:
        return str(self.rapport.get("verdict", ""))


def verifier(verificateur: Path, archive: Path, langue: str = "en",
             strict: bool = False) -> Resultat:
    """Lance `verify.py` et transmet sa sortie et son code VERBATIM.

    ⚠ `sys.argv`, `sys.path` et les flux sont restaures dans `finally` : deux
    appels successifs ne doivent pas se contaminer. Sans cela, le second appel
    heriterait du `--strict` du premier -- c est exactement le genre de fuite
    qui ferait afficher un code de sortie appartenant a un autre appel.
    """
    if not Path(archive).is_file():
        return Resultat(False, raison="archive introuvable : %s"
                                      % Path(archive).name)

    taille = Path(archive).stat().st_size
    if taille > TAILLE_MAX:
        return Resultat(
            False,
            raison="archive de %.1f Mo : au-dela des %d Mo que ce banc lit "
                   "dans un navigateur. Rien n a ete tente. Jouez la commande "
                   "chez vous, ou elle n a pas de limite."
                   % (taille / 1048576, TAILLE_MAX // 1048576))

    rapport = Path(archive).parent / "rapport.json"
    arguments = ["--lang", langue, "--json", rapport.name]
    if strict:
        arguments.append("--strict")
    arguments.append(Path(archive).name)
    lisible = "neomundi-evidence verify " + " ".join(arguments)

    tampon = io.StringIO()
    vieux_argv, vieux_path = sys.argv, list(sys.path)
    vieux_cwd = Path.cwd()
    code: int | None = 0
    try:
        import os
        os.chdir(Path(archive).parent)
        sys.argv = ["verify.py", *arguments]
        sys.path.insert(0, str(verificateur))
        try:
            with contextlib.redirect_stdout(tampon), \
                    contextlib.redirect_stderr(tampon):
                runpy.run_path(str(Path(verificateur) / "verify.py"),
                               run_name="__main__")
        except SystemExit as sortie:
            code = sortie.code if isinstance(sortie.code, int) else 0
    except Exception as erreur:  # noqa: BLE001
        return Resultat(False, tampon.getvalue(), None, {}, lisible,
                        "le verificateur a leve %s : %s"
                        % (type(erreur).__name__, erreur))
    finally:
        sys.argv = vieux_argv
        sys.path[:] = vieux_path
        import os
        os.chdir(vieux_cwd)

    charge = {}
    if rapport.is_file():
        try:
            charge = json.loads(rapport.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            charge = {}
        rapport.unlink(missing_ok=True)

    return Resultat(True, tampon.getvalue().rstrip("\n"), code, charge, lisible)


def lecteur_disque(racine: str | Path):
    """Un lecteur qui prend les octets sur le DISQUE. Sert a la CI."""
    racine = Path(racine)

    def lire(epingle: dict) -> dict:
        return {cle: (racine / piece["path"]).read_bytes()
                for cle, piece in epingle["files"].items()
                if (racine / piece["path"]).is_file()}

    return lire
