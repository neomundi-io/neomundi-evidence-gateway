#!/usr/bin/env python3
"""Appel du verificateur PUBLIE, et transmission verbatim de ce qu il rend.

CE QUE CE MODULE FAIT, ET NE FAIT PAS
-------------------------------------

Il ne verifie rien. Il lance `neomundi-evidence`, installe depuis PyPI, en
SOUS-PROCESSUS, et transmet sa sortie et son code de sortie **verbatim**. La
meme discipline que `neomundi_evidence/cli.py` et que le gateway : un
front-end qui reimplementerait un controle serait un second verificateur, avec
ses propres divergences.

Consequence : la ligne de BILAN que le Space affiche est, a l octet, celle que
rend la meme commande sur la machine du lecteur.

🔴 LE PIEGE PAYE UNE FOIS, LE 2026-12-30
----------------------------------------

Lance depuis la racine du depot, `python -c "from neomundi_evidence.cli ..."`
resout `neomundi_evidence` depuis l ARBRE DU DEPOT, dont le `_verifier/` n est
pas materialise. L outil a rendu le code **3** -- « aucune verification n a eu
lieu » -- et il avait raison. Le Space appelle donc le script de console et
fait tourner le sous-processus dans un repertoire NEUTRE, jamais dans un
repertoire qui porte un paquet du meme nom.

CE QUI N EST PAS INSTALLE, ET POURQUOI
--------------------------------------

Ni `cryptography`, ni `opentimestamps`. C est exactement ce qu obtient qui
tape `pip install neomundi-evidence-verify`, et les lignes correspondantes
rendent alors `NOT TESTED` -- jamais `PASS`. Les installer aurait montre
davantage de vert en rendant invisible la lecon qui compte : une absence se
NOMME, elle ne se remplace pas.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass, field
from pathlib import Path

#: Delai au-dela duquel un appel est declare non concluant. Les archives de
#: demonstration tiennent en 20 ko ; un depassement signale un probleme, pas
#: une archive lente.
DELAI = 120

#: Taille maximale acceptee pour une archive deposee par un lecteur.
TAILLE_MAX = 25 * 1024 * 1024


@dataclass
class Resultat:
    """Ce que le verificateur a rendu, sans retouche."""

    ok: bool
    sortie: str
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


def outil() -> list[str] | None:
    """Le script de console publie, s il est atteignable.

    ⚠ `which` seul ne suffit pas : un environnement virtuel non active a bien
    le script, mais pas dans le `PATH`. Mesure du 2026-12-30 -- le diagnostic
    rendait « introuvable » alors que le paquet etait installe a cote de
    l interprete. On regarde donc aussi aupres de `sys.executable`.
    """
    chemin = shutil.which("neomundi-evidence")
    if chemin:
        return [chemin]
    voisin = Path(sys.executable).parent
    for nom in ("neomundi-evidence", "neomundi-evidence.exe"):
        for base in (voisin, voisin / "Scripts", voisin / "bin"):
            candidat = base / nom
            if candidat.is_file():
                return [str(candidat)]
    return None


def diagnostic() -> Resultat:
    """`neomundi-evidence doctor` -- ce que cette installation sait faire."""
    base = outil()
    if base is None:
        return Resultat(
            False, "", None, {}, "neomundi-evidence doctor",
            "`neomundi-evidence` est introuvable. Le paquet "
            "`neomundi-evidence-verify` n est pas installe dans cet "
            "environnement.",
        )
    return _lancer(base + ["doctor"])


def verifier(
    archive: Path,
    langue: str = "en",
    strict: bool = False,
) -> Resultat:
    """Joue `neomundi-evidence verify` sur `archive` et rend tout tel quel."""
    base = outil()
    if base is None:
        return Resultat(
            False, "", None, {}, "neomundi-evidence verify",
            "`neomundi-evidence` est introuvable : aucune verification n a "
            "eu lieu, et ce Space ne presente aucun resultat sans elle.",
        )

    if not archive.is_file():
        return Resultat(
            False, "", None, {}, "neomundi-evidence verify",
            "archive introuvable : %s" % archive.name,
        )

    taille = archive.stat().st_size
    if taille > TAILLE_MAX:
        return Resultat(
            False, "", None, {}, "neomundi-evidence verify",
            "archive de %.1f Mo : au-dela des %d Mo acceptes par ce Space. "
            "Jouez la commande chez vous, sans limite."
            % (taille / 1048576, TAILLE_MAX // 1048576),
        )

    # 🔴 Le sous-processus tourne dans le repertoire de l archive, et l archive
    # y est nommee par son seul nom de fichier. Deux raisons, et la seconde est
    # la vraie : la sortie affichee ne porte alors aucun chemin de conteneur,
    # et elle est donc celle que le lecteur obtiendra chez lui sur le meme
    # fichier. Ce repertoire est un temporaire : il ne porte aucun paquet
    # `neomundi_evidence` susceptible d occulter celui qui est installe.
    travail = archive.parent
    rapport = travail / "report.json"
    commande = base + ["verify", "--lang", langue, "--json", rapport.name]
    if strict:
        commande.append("--strict")
    commande.append(archive.name)

    try:
        resultat = _lancer(commande, travail)
        if rapport.is_file():
            try:
                resultat.rapport = json.loads(rapport.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                resultat.rapport = {}
        return resultat
    finally:
        rapport.unlink(missing_ok=True)


def _lancer(commande: list[str], travail: Path | None = None) -> Resultat:
    """Lance la commande dans un repertoire NEUTRE et transmet sa sortie."""
    neutre = str(travail) if travail else tempfile.mkdtemp(
        prefix="evidence-lab-cwd-")
    jetable = travail is None
    lisible = "neomundi-evidence " + " ".join(
        _abreger(a) for a in commande[1:]
    )
    try:
        acheve = subprocess.run(
            commande,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=DELAI,
            cwd=neutre,
            env={**os.environ, "PYTHONIOENCODING": "utf-8"},
        )
    except subprocess.TimeoutExpired:
        return Resultat(
            False, "", None, {}, lisible,
            "le verificateur n a pas rendu la main en %d s : aucun verdict "
            "n est presente." % DELAI,
        )
    except OSError as erreur:
        return Resultat(False, "", None, {}, lisible, str(erreur))
    finally:
        if jetable:
            shutil.rmtree(neutre, ignore_errors=True)

    sortie = (acheve.stdout or "") + (acheve.stderr or "")
    return Resultat(True, sortie.rstrip("\n"), acheve.returncode, {}, lisible)


def _abreger(argument: str) -> str:
    """Un chemin absolu de conteneur n apprend rien au lecteur."""
    if argument.endswith(".json") and ("/" in argument or "\\" in argument):
        return "report.json"
    if argument.endswith(".zip"):
        return Path(argument).name
    return argument


def main() -> int:
    """Imprime le diagnostic de cette installation. Sert au controle local."""
    resultat = diagnostic()
    if not resultat.ok:
        print("[FAIL      ] %s" % resultat.raison)
        return 1
    print(resultat.sortie)
    print("code de sortie : %s" % resultat.code)
    return 0 if resultat.code == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
