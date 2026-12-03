# -*- coding: utf-8 -*-
"""Verificateur autonome d'un dossier de preuve NeoMundi Evidence.

Emploi :  python verify.py <archive.zip>
          python verify.py <archive.zip> --corpus <repertoire du corpus d entree>
          python verify.py <dossier.zip> --jwks <jwks obtenu INDEPENDAMMENT>

BIBLIOTHEQUE STANDARD SEULE pour tout controle LIANT. Aucun code NeoMundi,
aucun appel reseau, aucune ecriture. Il est fait pour etre lu de bout en bout
avant d'etre execute : c'est la condition d'une verification independante.

UNE SEULE EXCEPTION, et elle est dite : la verification des signatures Ed25519
des items d'un dossier importe `cryptography` si elle est installee. Sans
elle, ce controle rend NOT TESTED -- JAMAIS PASS -- exactement comme `attest`.
Tous les controles qui LIENT le contenu a sa signature (recalcul de l empreinte
canonique, concordance avec la charge signee, decomptes, doublons) restent en
bibliotheque standard seule : ce sont eux qui detectent une reecriture
coherente, et ils n ont besoin d aucune dependance.

Chaque controle rend PASS, FAIL ou NOT TESTED. Un controle qui ne peut pas
etre fait ici rend NOT TESTED avec sa raison. Aucun echec n'est jamais
remplace par une valeur favorable.

## Ce que ce verificateur ne fait PAS, et pourquoi

Il ne recalcule PAS le chainage du registre. Le refaire ici serait une seconde
implementation des regles de chainage : deux implementations qui divergent ne
prouvent rien, et celle qui a produit l'archive serait toujours la reference.
Le chainage se verifie avec `station ledger verify`, sur le registre d'origine.

Ce qu'il verifie, en revanche, est entierement a sa portee : que les fichiers
livres sont ceux que le manifeste annonce, que les enregistrements se joignent,
que les absences declarees sont reelles, et que les empreintes que les
enregistrements portent sur leurs propres entrees se recalculent.
"""

from __future__ import annotations

import argparse
import base64
import csv
import contextlib
import hashlib
import io
import json
import sys
import zipfile
import zlib
from pathlib import Path

# La traduction est OPTIONNELLE, et c est voulu : les 21 controles ne
# doivent jamais dependre d elle. Sans `i18n.py` a cote, l outil tourne,
# rend exactement les memes verdicts et le meme code de sortie -- en
# francais. Un auditeur peut donc copier ce seul fichier.
#: 🔴 La SEULE dependance optionnelle de ce fichier, et elle ne sert qu a UN
#: controle : verifier une signature Ed25519. Absente, `controle_dossier_ancrage`
#: rend NOT TESTED sur la signature -- jamais PASS -- et conserve tous ses
#: autres controles, qui sont ceux qui detectent une reecriture coherente.
try:  # pragma: no cover - presence dependante de l environnement
    from cryptography.exceptions import InvalidSignature
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    _ED25519 = True
except ImportError:  # pragma: no cover - chemin de degradation
    _ED25519 = False

try:
    import i18n
except ImportError:  # pragma: no cover - chemin de degradation
    class i18n:  # type: ignore[no-redef]
        """Repli sans traduction. Rend tout tel quel."""

        FR = "fr"
        EN = "en"
        LANGUES = ("fr",)

        @staticmethod
        def traduire(texte: str, langue: str) -> str:
            return texte

        @staticmethod
        def traduire_format(format_fr: str, langue: str) -> str:
            return format_fr

#: Les versions de schema d'export que ce verificateur sait lire. Une archive
#: `/1` reste lisible : ses cinq membres sont un sous-ensemble des huit.
#:
#: `neomundi.evidence.med-demo/1` est un artefact DERIVE, produit par
#: `tools/med_demo_build.py` : il porte moins de membres parce que les
#: evaluations de reference en ont ete ecartees, et son manifeste dit lui-meme
#: lesquelles et pourquoi. Les controles qui portent sur un membre absent
#: rendent NOT TESTED, comme pour toute archive incomplete.
SCHEMAS_CONNUS = (
    "station.export.campagne/1",
    "station.export.campagne/2",
    "station.export.campagne/3",
    "station.export.campagne/4",
    "neomundi.evidence.med-demo/1",
    "neomundi.evidence.dossier/1",
)

#: EVPACK-001 -- pourquoi `/4` est ajoute ici, et pourquoi c est le
#: verificateur qui change et non le producteur.
#:
#: La Station a adopte `station.export.campagne/4` le 2026-11-25 pour verser
#: `measurement_absences.jsonl` : la mesure DEMANDEE qui n a pas eu lieu, et
#: le nom de la classe d exception qui l a refusee. Sans ce membre, le
#: destinataire voyait une observation sans mesure sans pouvoir distinguer
#: << pas encore mesuree >> de << refusee >>.
#:
#: Ce verificateur est reste a `/3`, et `controle_schema` rend FAIL sur un
#: schema inconnu -- premier controle, donc tout le rapport s effondre
#: derriere. Resultat mesure le 2026-11-27 sur une archive REELLE produite
#: par la Station a `afd8506f` : `2 PASS, 1 FAIL, 0 NOT TESTED`, code 1, sur
#: les TROIS surfaces (moteur, copie republiee de la passerelle, et paquet
#: PyPI `neomundi-evidence-verify` 0.1.0, dont le `verify.py` embarque est
#: identique a l octet : sha256 `886170547eab7d766a1b...`, 44 394 octets).
#:
#: 🔴 Trois corrections ont ete examinees, et DEUX sont refusees :
#:
#:   * **retrograder la Station a `/3`** -- refuse. Le membre existe et porte
#:     une information qu aucun autre ne porte ; une archive `/4` renommee
#:     `/3` serait indiscernable d une `/3` qui n a genuinement aucune
#:     absence a declarer. Ce serait effacer une distinction, pas reparer une
#:     incompatibilite.
#:   * **accepter tout `station.export.campagne/N`** -- refuse. `MEMBRES_PAR_SCHEMA`
#:     ne saurait alors plus quoi attendre, et `tests/test_adversarial.py`
#:     eprouve precisement qu un `/99` fabrique est REFUSE. Une liste fermee
#:     est une defense, pas une rigidite.
#:
#: La correction juste est donc la troisieme : nommer `/4` explicitement,
#: avec ses membres. Le producteur a suivi la convention de `/2` -> `/3`
#: (un membre de plus, les autres inchanges) ; c est ce verificateur qui
#: n avait pas suivi.
#:
#: ⚠ Et le DEFAUT DURABLE n est pas cette ligne : c est qu aucune integration
#: continue ne soumettait une archive FRAICHEMENT PRODUITE au verificateur
#: DISTRIBUE. Les deux depots etaient verts chacun de son cote pendant que la
#: chaine entre eux etait rompue. Le test d interoperabilite ajoute avec cette
#: correction est la vraie reparation ; cette ligne n est que le symptome
#: traite.

#: EVPACK-P0-01 -- pourquoi `neomundi.evidence.dossier/1` est ajoute ici.
#:
#: Le moteur Evidence Dossiers produit ce schema depuis le 2026-11-28, et la
#: demonstration publique le distribue. Ce verificateur ne le connaissait pas :
#: `controle_schema` rendait FAIL des le premier controle, donc `2 PASS, 1 FAIL`
#: et le code 1 sur l artefact que notre propre page offrait a telecharger.
#:
#: 🔴 C est la MEME cause que EVPACK-001, a six jours d intervalle : aucune
#: integration continue ne soumet une archive FRAICHEMENT PRODUITE au
#: verificateur DISTRIBUE. Les deux depots etaient verts chacun de son cote.
#: La ligne ci-dessous traite le symptome ; la reparation durable est le
#: controle croise inter-composants.
#:
#: ⚠ Un dossier n est PAS un export de campagne. Ses controles propres vivent
#: dans `controle_dossier_*` et ne tournent que pour ce schema ; les controles
#: Station ne tournent pas pour lui, car leurs membres n existent pas ici et
#: un NOT TESTED par membre absent n apprendrait rien a personne.

#: Les membres attendus par version de schema.
MEMBRES_PAR_SCHEMA = {
    "neomundi.evidence.dossier/1": (
        "dossier.json",
        "manifest.json",
        "referential.yaml",
        "mapping.yaml",
        "coverage.json",
        "LIMITES.md",
        "checksums.sha256",
    ),
    "station.export.campagne/1": (
        "observations.csv",
        "observations.jsonl",
        "manifest.json",
        "rapport.md",
        "checksums.sha256",
    ),
    "station.export.campagne/2": (
        "observations.csv",
        "observations.jsonl",
        "measurements.jsonl",
        "reference_evaluations.jsonl",
        "replay_provenance.jsonl",
        "manifest.json",
        "rapport.md",
        "checksums.sha256",
    ),
    # `/3` ajoute UN membre a `/2` : la provenance instrumentale, telle que
    # l API la sert et sans interpretation. Un membre de plus, et aucun
    # changement aux sept autres -- une archive `/2` reste donc lisible, et
    # les controles de provenance y rendent NOT TESTED plutot que FAIL.
    "station.export.campagne/3": (
        "observations.csv",
        "observations.jsonl",
        "measurements.jsonl",
        "measurement_coverage.jsonl",
        "reference_evaluations.jsonl",
        "replay_provenance.jsonl",
        "manifest.json",
        "rapport.md",
        "checksums.sha256",
    ),
    # `/4` ajoute UN membre a `/3` : la mesure DEMANDEE qui n a pas eu lieu,
    # et le nom de la classe d exception qui l a refusee. Meme convention que
    # `/2` -> `/3` : un membre de plus, les neuf autres inchanges -- une
    # archive `/3` reste donc lisible, et les controles qui portent sur un
    # membre absent rendent NOT TESTED plutot que FAIL.
    "station.export.campagne/4": (
        "observations.csv",
        "observations.jsonl",
        "measurements.jsonl",
        "measurement_coverage.jsonl",
        "measurement_absences.jsonl",
        "reference_evaluations.jsonl",
        "replay_provenance.jsonl",
        "manifest.json",
        "rapport.md",
        "checksums.sha256",
    ),
    "neomundi.evidence.med-demo/1": (
        "observations.jsonl",
        "measurements.jsonl",
        "manifest.json",
        "report.md",
        "checksums.sha256",
    ),
}

#: Motifs qui ne doivent jamais apparaitre dans une archive remise a un tiers.
MOTIFS_INTERDITS = (
    ("cle ou jeton", ("Authorization", "Bearer ", "api_key", "api-key", "X-API-Key", "sk-")),
    ("chemin d utilisateur", ("/home/", "C:\\Users", "/Users/", "/mnt/c/Users")),
    ("chemin de serveur", ("/opt/", "/var/log/", "/etc/")),
)

PASS, FAIL, NOT_TESTED = "PASS", "FAIL", "NOT TESTED"


def _dis(langue: str, format_fr: str, *arguments: object) -> None:
    """Imprime une ligne de prose, dans `langue`.

    Les etats, les empreintes et les decomptes passent par les arguments :
    ils ne sont jamais traduits, seul le modele l est.
    """
    modele = i18n.traduire_format(format_fr, langue)
    print(modele % arguments if arguments else modele)


class Bilan:
    """Les resultats, et rien d'autre : aucun etat n'est deduit, chacun est dit."""

    def __init__(self, langue: str = i18n.FR) -> None:
        #: La langue d AFFICHAGE, et rien de plus. `self.lignes` stocke
        #: toujours le francais : c est ce qui garantit que le mode strict,
        #: le code de sortie et le rapport JSON ne dependent pas de la
        #: langue, puisque tous trois lisent `self.lignes`.
        self.langue = langue
        self.lignes: list[tuple[str, str, str]] = []
        #: Index des lignes dont le NOT TESTED est CONTINGENT -- celles qui
        #: deviendraient PASS si l appelant fournissait ce qui manque. On
        #: retient l index et non l intitule : plusieurs intitules sont
        #: construits, donc un ensemble de noms serait fragile.
        self.requis: list[int] = []

    def dire(self, etat: str, controle: str, detail: str = "",
             requis: bool = False) -> None:
        """Inscrit une ligne. `requis` ne change NI l etat NI l affichage.

        Il ne sert qu au code de sortie en mode strict : marquer une ligne
        requise dit que son `NOT TESTED` serait evitable si l appelant
        fournissait ce qui manque.
        """
        if requis:
            self.requis.append(len(self.lignes))
        self.lignes.append((etat, controle, detail))
        # L etat n est JAMAIS traduit : `PASS`, `FAIL` et `NOT TESTED` sont
        # des termes du contrat. Seules la prose de l intitule et celle du
        # detail changent de langue.
        vu = i18n.traduire(controle, self.langue)
        vu_detail = i18n.traduire(detail, self.langue)
        print("[%-10s] %s%s" % (etat, vu, " - " + vu_detail if vu_detail else ""))

    def requises_non_demontrees(self) -> list[str]:
        """Les garanties requises qui ne sont pas `PASS`."""
        return [self.lignes[i][1] for i in self.requis if self.lignes[i][0] != PASS]

    def compte(self, etat: str) -> int:
        return sum(1 for ligne in self.lignes if ligne[0] == etat)

    def code_de_sortie(self, strict: bool = False) -> int:
        """0 sain, 1 au moins un FAIL, 2 garantie requise non demontree.

        Un `FAIL` l emporte : c est l enonce le plus fort, et un
        consommateur qui ne distingue pas les codes non nuls n est pas
        induit en erreur pour autant.
        """
        if self.compte(FAIL):
            return 1
        if strict and self.requises_non_demontrees():
            return 2
        return 0


def sha256(octets: bytes) -> str:
    return hashlib.sha256(octets).hexdigest()


def sha256_fichier(chemin: Path) -> str:
    h = hashlib.sha256()
    with chemin.open("rb") as f:
        for bloc in iter(lambda: f.read(1 << 20), b""):
            h.update(bloc)
    return h.hexdigest()


def jcs(obj: object) -> bytes:
    """Forme canonique JCS pour les objets de ces archives.

    Les objets haches par la Station ne portent ici que des chaines et des
    structures : cles triees, aucun espace, UTF-8 suffisent. Un objet portant
    des flottants demanderait une implementation JCS complete, et ce
    verificateur le dirait plutot que de rendre un resultat douteux.
    """
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode(
        "utf-8"
    )


class EntreeIllisible(Exception):
    """Une entree de l archive n a pas la forme attendue.

    Un verificateur ne plante pas : il rend un verdict. Toute lecture
    structuree leve cette exception plutot qu une exception de la
    bibliotheque standard, et l appelant la convertit en FAIL motive.
    """


def texte(archive: zipfile.ZipFile, nom: str, encodage: str = "utf-8") -> str:
    """Decode un membre, ou dit pourquoi il n est pas decodable."""
    octets = archive.read(nom)
    try:
        return octets.decode(encodage)
    except UnicodeDecodeError as erreur:
        raise EntreeIllisible(
            "%s n est pas decodable en %s : %s" % (nom, encodage, erreur)
        ) from erreur


def objet_json(octets: bytes, quoi: str) -> dict[str, object]:
    """Un objet JSON, ou la raison pour laquelle ce n en est pas un."""
    try:
        valeur = json.loads(octets)
    except (json.JSONDecodeError, UnicodeDecodeError) as erreur:
        raise EntreeIllisible("%s n est pas du JSON lisible : %s" % (quoi, erreur)) from erreur
    if not isinstance(valeur, dict):
        raise EntreeIllisible(
            "%s devrait etre un objet JSON ; recu %s" % (quoi, type(valeur).__name__)
        )
    return valeur


def lignes_jsonl(octets: bytes, quoi: str = "un membre JSONL") -> list[dict[str, object]]:
    """Les objets d un JSONL, ou la premiere ligne qui n en est pas un.

    Le numero de ligne est celui du fichier, lignes vides comprises : c est
    celui qu un lecteur verra dans son editeur.
    """
    enregistrements = []
    for numero, ligne in enumerate(octets.splitlines(), start=1):
        if not ligne.strip():
            continue
        try:
            valeur = json.loads(ligne)
        except (json.JSONDecodeError, UnicodeDecodeError) as erreur:
            raise EntreeIllisible(
                "%s, ligne %d : JSON illisible (%s)" % (quoi, numero, erreur)
            ) from erreur
        if not isinstance(valeur, dict):
            raise EntreeIllisible(
                "%s, ligne %d : attendu un objet, recu %s"
                % (quoi, numero, type(valeur).__name__)
            )
        enregistrements.append(valeur)
    return enregistrements


def charge(enregistrement: dict[str, object]) -> dict[str, object]:
    """Le bloc metier d'une ligne de registre."""
    valeur = enregistrement.get("payload")
    return valeur if isinstance(valeur, dict) else {}


# --------------------------------------------------------------------------
# Les controles
# --------------------------------------------------------------------------


def controle_schema(bilan: Bilan, manifeste: dict[str, object], noms: list[str]) -> str | None:
    schema = manifeste.get("schema")
    if not isinstance(schema, str) or schema not in SCHEMAS_CONNUS:
        bilan.dire(
            FAIL,
            "schema d'export reconnu",
            "schema %r inconnu de ce verificateur ; connus : %s"
            % (schema, ", ".join(SCHEMAS_CONNUS)),
        )
        return None
    # A-04 de l audit du 5 novembre : la forme du manifeste etait non verifiee.
    # Un `decomptes` au mauvais type faisait echouer un controle ULTERIEUR par
    # accident, et le lecteur du rapport l imputait a la preuve plutot qu au
    # document. Aucune ligne PASS n est ajoutee ici : les decomptes publies de
    # 21 et 18 lignes sont cites par des documents figes.
    malformes = []
    # `fichiers` est une LISTE de noms dans les deux schemas, pas une table :
    # l avoir suppose dict faisait echouer les deux archives valides.
    for cle, type_attendu in (("decomptes", dict), ("fichiers", list), ("absences", dict)):
        valeur = manifeste.get(cle)
        if valeur is not None and not isinstance(valeur, type_attendu):
            malformes.append(
                "%s : attendu %s, recu %s" % (cle, type_attendu.__name__, type(valeur).__name__)
            )
    decomptes = manifeste.get("decomptes")
    if isinstance(decomptes, dict):
        malformes += [
            "decomptes.%s : attendu un entier, recu %s" % (c, type(v).__name__)
            for c, v in sorted(decomptes.items())
            if not isinstance(v, int) or isinstance(v, bool)
        ]
    if malformes:
        bilan.dire(FAIL, "forme du manifeste", "; ".join(malformes[:5]))

    attendus = MEMBRES_PAR_SCHEMA[schema]
    manquants = [m for m in attendus if m not in noms]
    surplus = [n for n in noms if n not in attendus]
    if manquants:
        bilan.dire(FAIL, "membres attendus par le schema %s" % schema, "manquants : %s" % manquants)
    else:
        detail = "membres en surplus : %s" % surplus if surplus else ""
        bilan.dire(PASS, "membres attendus par le schema %s" % schema, detail)
    return schema


def controle_checksums(bilan: Bilan, archive: zipfile.ZipFile, noms: list[str]) -> None:
    if "checksums.sha256" not in noms:
        bilan.dire(FAIL, "checksums.sha256 present", "membre absent")
        return
    lignes = texte(archive, "checksums.sha256").splitlines()
    declares = {}
    for ligne in lignes:
        if not ligne.strip():
            continue
        attendu, _, nom = ligne.partition("  ")
        declares[nom] = attendu
    divergents, absents = [], []
    for nom, attendu in declares.items():
        if nom not in noms:
            absents.append(nom)
        elif sha256(archive.read(nom)) != attendu:
            divergents.append(nom)
    non_couverts = [n for n in noms if n not in declares and n != "checksums.sha256"]
    if divergents or absents:
        bilan.dire(
            FAIL,
            "empreintes des %d membres declares" % len(declares),
            "divergents : %s ; annonces et absents : %s" % (divergents or "aucun", absents or "aucun"),
        )
    else:
        bilan.dire(PASS, "empreintes des %d membres declares" % len(declares))
    if non_couverts:
        bilan.dire(
            FAIL,
            "chaque membre est couvert par une empreinte",
            "hors manifeste de sommes : %s" % non_couverts,
        )
    else:
        bilan.dire(PASS, "chaque membre est couvert par une empreinte")


def controle_cardinalites(
    bilan: Bilan, archive: zipfile.ZipFile, noms: list[str], manifeste: dict[str, object]
) -> None:
    observations = lignes_jsonl(archive.read("observations.jsonl"), "observations.jsonl")
    ids = {charge(e).get("observation_id") for e in observations}
    decomptes = manifeste.get("decomptes")
    decomptes = decomptes if isinstance(decomptes, dict) else {}

    if decomptes.get("observations") != len(observations):
        bilan.dire(
            FAIL,
            "le manifeste compte les observations livrees",
            "manifeste %s, lignes %d" % (decomptes.get("observations"), len(observations)),
        )
    else:
        bilan.dire(PASS, "le manifeste compte les observations livrees (%d)" % len(observations))

    for membre, cle in (
        ("measurements.jsonl", "mesures"),
        ("reference_evaluations.jsonl", "evaluations"),
        ("replay_provenance.jsonl", "provenances_de_rejeu"),
    ):
        if membre not in noms:
            bilan.dire(
                NOT_TESTED,
                "jointure de %s" % membre,
                "ce membre n est pas dans l archive. Le manifeste doit dire pourquoi.",
            )
            continue
        enregistrements = lignes_jsonl(archive.read(membre), membre)
        if decomptes.get(cle) != len(enregistrements):
            bilan.dire(
                FAIL,
                "le manifeste compte les enregistrements de %s" % membre,
                "manifeste %s, lignes %d" % (decomptes.get(cle), len(enregistrements)),
            )
        else:
            bilan.dire(
                PASS,
                "le manifeste compte les enregistrements de %s (%d)" % (membre, len(enregistrements)),
            )
        orphelins = sorted(
            str(charge(e).get("observation_id"))
            for e in enregistrements
            if charge(e).get("observation_id") not in ids
        )
        if orphelins:
            bilan.dire(
                FAIL,
                "aucun orphelin dans %s" % membre,
                "%d sans observation livree : %s" % (len(orphelins), orphelins[:3]),
            )
        else:
            bilan.dire(PASS, "aucun orphelin dans %s" % membre)


def controle_absences(
    bilan: Bilan, archive: zipfile.ZipFile, noms: list[str], manifeste: dict[str, object]
) -> None:
    """Les absences que le manifeste declare sont-elles reellement absentes ?

    C'est le controle qui separe un dossier honnete d'un dossier plausible : une
    absence annoncee doit se constater sur les fichiers livres, et une absence
    non annoncee doit ne pas exister.
    """
    absences = manifeste.get("absences")
    if not isinstance(absences, dict):
        bilan.dire(
            NOT_TESTED,
            "les absences declarees sont reelles",
            "le manifeste ne declare aucune rubrique d absences",
        )
        return
    observations = {
        charge(e).get("observation_id")
        for e in lignes_jsonl(archive.read("observations.jsonl"), "observations.jsonl")
    }
    ecarts = []
    for membre, cle in (
        ("measurements.jsonl", "observations_sans_mesure"),
        ("reference_evaluations.jsonl", "observations_sans_evaluation"),
    ):
        if membre not in noms:
            continue
        couverts = {
            charge(e).get("observation_id") for e in lignes_jsonl(archive.read(membre), membre)
        }
        constate = sorted(str(o) for o in observations - couverts)
        declare = sorted(str(o) for o in absences.get(cle, []))
        if constate != declare:
            ecarts.append("%s : declare %s, constate %s" % (cle, declare[:3], constate[:3]))
    if ecarts:
        bilan.dire(FAIL, "les absences declarees sont reelles", " ; ".join(ecarts))
    else:
        bilan.dire(PASS, "les absences declarees sont reelles")


def controle_nulls(bilan: Bilan, archive: zipfile.ZipFile, noms: list[str]) -> None:
    """Aucun signal `null` du registre n'est devenu un zero quelque part."""
    if "measurements.jsonl" not in noms:
        bilan.dire(
            NOT_TESTED, "aucun signal null rendu comme zero", "aucun membre de mesures dans cette archive"
        )
        return
    mesures = lignes_jsonl(archive.read("measurements.jsonl"), "measurements.jsonl")
    nuls = values = 0
    incoherences = []
    for enregistrement in mesures:
        payload = charge(enregistrement)
        signaux = payload.get("signals")
        signaux = signaux if isinstance(signaux, dict) else {}
        mesures_declarees = payload.get("measured_signals")
        mesures_declarees = mesures_declarees if isinstance(mesures_declarees, list) else []
        for nom, valeur in signaux.items():
            if valeur is None:
                nuls += 1
                # Un signal null declare mesure serait la contradiction que le
                # dossier doit refuser de livrer en silence.
                if nom in mesures_declarees:
                    incoherences.append(
                        "%s : signal %s null mais declare mesure"
                        % (payload.get("measurement_id"), nom)
                    )
            else:
                values += 1
    if incoherences:
        bilan.dire(
            FAIL,
            "aucun signal null declare mesure (%d null, %d values)" % (nuls, values),
            " ; ".join(incoherences[:3]),
        )
    else:
        bilan.dire(
            PASS, "aucun signal null declare mesure (%d null, %d values)" % (nuls, values)
        )


def controle_regime(bilan: Bilan, archive: zipfile.ZipFile, manifeste: dict[str, object]) -> None:
    """Un regime hors ligne porte-t-il sa garde de lecture ?"""
    regimes = manifeste.get("regimes_d_execution")
    if not isinstance(regimes, list):
        bilan.dire(
            NOT_TESTED,
            "un regime hors ligne porte sa garde",
            "le manifeste ne declare aucun regime d execution",
        )
        return
    hors_ligne = [r for r in regimes if r != "live"]
    gardes = manifeste.get("gardes_de_lecture")
    gardes = gardes if isinstance(gardes, list) else []
    rapport = texte(archive, "rapport.md")
    if hors_ligne and not gardes:
        bilan.dire(
            FAIL,
            "un regime hors ligne porte sa garde",
            "regimes %s sans aucune garde de lecture" % hors_ligne,
        )
        return
    if hors_ligne and "Regime d'execution" not in rapport.replace("é", "e"):
        bilan.dire(
            FAIL,
            "un regime hors ligne porte sa garde",
            "le rapport ne porte aucune section de regime",
        )
        return
    detail = "regimes : %s" % (", ".join(regimes) or "aucun")
    bilan.dire(PASS, "un regime hors ligne porte sa garde", detail)


def controle_confidentialite(bilan: Bilan, archive: zipfile.ZipFile, noms: list[str]) -> None:
    trouves = []
    for nom in noms:
        contenu = archive.read(nom).decode("utf-8", "replace")
        for etiquette, motifs in MOTIFS_INTERDITS:
            for motif in motifs:
                if motif in contenu:
                    trouves.append("%s : %s (%s)" % (nom, etiquette, motif))
    if trouves:
        bilan.dire(FAIL, "aucun secret ni chemin de machine dans l archive", " ; ".join(trouves[:4]))
    else:
        bilan.dire(PASS, "aucun secret ni chemin de machine dans l archive")


#: Les premiers caracteres qu un tableur interprete comme une formule.
#: `-` n y est PAS : un nombre negatif est une valeur legitime. Le producteur
#: le prefixe quand meme, donc il est plus conservateur que ce controle -- et
#: c est le bon sens de l ecart.
AMORCES_FORMULE = ("=", "+", "@", "	")

#: Un `response_text` de production depasse largement la limite par defaut de
#: 131 072 caracteres du module `csv`. Sans ce relevement, `csv.reader` leve
#: `_csv.Error: field larger than field limit` sur une archive saine.
TAILLE_CHAMP_CSV = 16 * 1024 * 1024


def controle_csv(bilan: Bilan, archive: zipfile.ZipFile, noms: list[str]) -> None:
    """Les cellules a risque de formule sont-elles neutralisees ?

    Le membre peut etre absent : une archive derivee n'en porte pas forcement,
    et une archive abimee non plus. Lire sans garde ferait PLANTER le
    verificateur au lieu de rendre un resultat — et un verificateur qui plante
    ne rend ni PASS, ni FAIL, ni NOT TESTED.

    LE DEFAUT QUE CETTE FONCTION CORRIGE -- EVPACK-023
    --------------------------------------------------

    Le controle lisait des LIGNES PHYSIQUES et coupait sur `;`. Trois fautes
    qui se composent, et un CSV valide suffit a les declencher toutes :

      1. `splitlines()` coupe AUSSI a l interieur d un champ entre guillemets.
         Un `response_text` qui porte des sauts de ligne -- toute reponse de
         modele un peu longue -- devient des dizaines de fausses lignes ;
      2. `split(";")` ignore les guillemets : un `;` dans une reponse coupe
         une cellule en deux, et la seconde moitie commence par n importe
         quoi ;
      3. `strip('"')` retire les guillemets aux DEUX bouts, ce qui peut
         exposer un caractere qui etait a l interieur.

    MESURE SUR UNE ARCHIVE REELLE DE PRODUCTION, le 2026-11-27 -- export de
    la campagne `barometre-metier-v1-anthropic-v3`, 1 156 004 octets :

        observations.csv                              1 584 587 octets
        lignes selon splitlines()                        13 172
        lignes selon split(CRLF)                            122
        enregistrements CSV reels                           121
        lignes PHYSIQUES commencant par une amorce         4 339
        CELLULES commencant par une amorce                    0

    Les 4 339 lignes sont des listes markdown -- `- Les flux sont...` -- a
    l interieur de champs entre guillemets, et l une commence par
    `+35 pb sur toute la duree`. Le controle rendait donc FAIL sur une archive
    SAINE, dont le producteur avait neutralise toutes les cellules.

    🔴 Ce qui rend ce defaut grave : une liste a tirets est ubiquitaire dans
    une reponse de modele. PRESQUE TOUTE archive portant de la prose reelle
    echouait, et un tiers en concluait que l archive etait fautive.

    La correction analyse le CSV et juge des CELLULES -- ce que le producteur
    protege, et la seule chose qu un tableur interprete.

    """
    if "observations.csv" not in noms:
        bilan.dire(
            NOT_TESTED,
            "aucune cellule CSV interpretable comme formule",
            "aucun membre CSV dans cette archive",
        )
        return
    contenu = texte(archive, "observations.csv", "utf-8-sig")
    ancienne_limite = csv.field_size_limit()
    try:
        csv.field_size_limit(TAILLE_CHAMP_CSV)
        enregistrements = list(csv.reader(io.StringIO(contenu), delimiter=";"))
    except (csv.Error, ValueError) as erreur:
        # Un CSV qui ne s analyse pas EST un defaut de l archive : le dire,
        # plutot que de retomber sur une lecture par lignes qui redonnerait
        # exactement le faux positif que cette fonction corrige.
        bilan.dire(
            FAIL,
            "aucune cellule CSV interpretable comme formule",
            "le membre `observations.csv` ne s analyse pas comme un CSV : %s" % erreur,
        )
        return
    finally:
        csv.field_size_limit(ancienne_limite)

    suspectes = []
    for numero, enregistrement in enumerate(enregistrements):
        for colonne, cellule in enumerate(enregistrement):
            if cellule[:1] in AMORCES_FORMULE:
                suspectes.append(
                    "enregistrement %d, colonne %d : %r" % (numero + 1, colonne, cellule[:24])
                )
    if suspectes:
        bilan.dire(
            FAIL,
            "aucune cellule CSV interpretable comme formule",
            " ; ".join(suspectes[:3]),
        )
    else:
        bilan.dire(
            PASS,
            "aucune cellule CSV interpretable comme formule",
            "%d cellule(s) analysee(s) sur %d enregistrement(s)"
            % (sum(len(e) for e in enregistrements), len(enregistrements)),
        )


def controle_entrees(
    bilan: Bilan, archive: zipfile.ZipFile, noms: list[str], corpus: Path | None
) -> None:
    """Les empreintes que les provenances portent sur leurs entrees se recalculent-elles ?"""
    if "replay_provenance.jsonl" not in noms:
        bilan.dire(
            NOT_TESTED,
            "empreintes des entrees rejouees",
            "aucun enregistrement de provenance : corpus de regime live, ou membre absent",
        )
        return
    provenances = [
        charge(e)
        for e in lignes_jsonl(archive.read("replay_provenance.jsonl"), "replay_provenance.jsonl")
    ]
    if not provenances:
        bilan.dire(
            NOT_TESTED, "empreintes des entrees rejouees", "aucun enregistrement de provenance"
        )
        return
    if corpus is None:
        # La SEULE ligne contingente de cet outil : l appelant peut la faire
        # passer en fournissant `--corpus`. Les autres NOT TESTED d ici sont
        # des limites PERMANENTES -- chainage du registre, origine de
        # l archive, membre absent -- et les exiger rendrait le mode strict
        # toujours rouge, donc inutile.
        bilan.dire(
            NOT_TESTED,
            "empreintes des entrees rejouees (%d a verifier)" % len(provenances),
            "le corpus d entree n est pas dans l archive. Le fournir avec --corpus "
            "<repertoire> pour que ce controle soit fait.",
            requis=True,
        )
        return
    bons = divergents = absents = 0
    for p in provenances:
        chemin = corpus / str(p.get("recording_path"))
        if not chemin.is_file():
            absents += 1
        elif sha256_fichier(chemin) == p.get("recording_sha256"):
            bons += 1
        else:
            divergents += 1
    if divergents or absents:
        bilan.dire(
            FAIL,
            "empreintes des entrees rejouees (%d conformes)" % bons,
            "divergents %d, absents %d" % (divergents, absents),
        )
    else:
        bilan.dire(PASS, "empreintes des entrees rejouees (%d/%d conformes)" % (bons, bons))

    manifeste_corpus = corpus / "manifest.json"
    if not manifeste_corpus.is_file():
        bilan.dire(
            NOT_TESTED, "bundle_sha256 re-derive", "le corpus fourni n a pas de manifest.json"
        )
        return
    m = objet_json(manifeste_corpus.read_bytes(), "le manifeste du corpus")
    entrees = m.get("entries", [])
    recs = sorted(
        (
            {
                "path": "responses/" + e["recording"],
                "sha256": sha256_fichier(corpus / "responses" / e["recording"]),
            }
            for e in entrees
        ),
        key=lambda r: r["path"],
    )
    recalcule = hashlib.sha256(
        jcs(
            {
                "bundle_id": m.get("bundle_id"),
                "regime": m.get("regime"),
                "origin": m.get("origin"),
                "recordings": recs,
            }
        )
    ).hexdigest()
    attestes = {str(p.get("bundle_sha256")) for p in provenances}
    if recalcule in attestes:
        bilan.dire(PASS, "bundle_sha256 re-derive depuis les entrees", recalcule[:32] + "...")
    else:
        bilan.dire(
            FAIL,
            "bundle_sha256 re-derive depuis les entrees",
            "recalcule %s ; atteste %s" % (recalcule[:16], ", ".join(a[:16] for a in sorted(attestes))),
        )


def controle_chaine(bilan: Bilan, manifeste: dict[str, object]) -> None:
    """Le chainage reste hors de portee, mais on rapporte ce que l'archive declare.

    Deux formes de declaration existent : `registre` (un seul registre, archive
    de campagne) et `registres` (plusieurs, artefact derive). Ne lire que la
    premiere ferait dire « inconnue » a une archive qui declare pourtant ses
    empreintes de tete — un verificateur ne doit pas rapporter une absence qui
    n'existe pas.
    """
    un = manifeste.get("registre")
    plusieurs = manifeste.get("registres")
    if isinstance(un, dict):
        declares = [un]
    elif isinstance(plusieurs, list):
        declares = [r for r in plusieurs if isinstance(r, dict)]
    else:
        declares = []

    if not declares:
        bilan.dire(
            NOT_TESTED,
            "chainage JCS du registre d origine",
            "hors de portee, et l archive ne declare aucune empreinte de tete a confronter.",
        )
        return
    tetes = ", ".join(str(r.get("empreinte_de_tete"))[:16] + "..." for r in declares)
    # R-8 : `sorted(map(str, ...))` imprimait un conteneur Python -- << L
    # archive declare ['True'] >>. Un auditeur ne peut rien en faire, et la
    # ligne se lit comme un defaut de l outil. On dit la valeur.
    etats = [r.get("chaine_verifiee", r.get("chaine_verifiee_par_cet_outil"))
             for r in declares]
    if all(e is True for e in etats):
        dit = "chaine verifiee par son instrument"
    elif all(e is False for e in etats):
        dit = "chaine NON verifiee par son instrument"
    elif all(e is None for e in etats):
        dit = "rien sur la verification de sa chaine"
    else:
        dit = "des etats differents selon le registre (%s)" % ", ".join(
            "verifiee" if e is True else ("non verifiee" if e is False else "non dit")
            for e in etats)
    bilan.dire(
        NOT_TESTED,
        "chainage JCS de %d registre(s) d origine" % len(declares),
        "hors de portee : le recalculer ici serait une seconde implementation du "
        "registre. L archive declare %s, et les empreintes de tete %s. A confronter "
        "avec : station ledger verify --path <registre>" % (dit, tetes),
    )


def controle_completude(
    bilan: Bilan, archive: zipfile.ZipFile, noms: list[str], manifeste: dict[str, object]
) -> None:
    """L archive dit-elle ce que son registre portait, et ce qu elle n exporte pas ?

    C est la question que l integrite ne pose pas. Une archive peut etre
    parfaitement coherente avec elle-meme et ne livrer qu une PARTIE de son
    registre -- l evaluation ODA3 du 6 novembre a mesure 151 enregistrements
    de 6 types au registre pour 120 de 4 types a l export, et un manifeste
    annoncant 151. Les 31 retenus n etaient nommes nulle part.

    Le contrat verifie ici :

        enregistrements = enregistrements_exportes + somme(types_exclus)
        enregistrements_exportes = somme(decomptes des membres exportes)

    Une archive qui ne declare pas ce contrat rend `NOT TESTED`. Elle n est
    pas fautive -- le contrat est neuf -- mais sa completude n est pas
    etablie, et le dire est tout l objet de cette ligne.
    """
    registre = manifeste.get("registre")
    registre = registre if isinstance(registre, dict) else {}
    total = registre.get("enregistrements")
    exportes = registre.get("enregistrements_exportes")
    exclus = registre.get("types_exclus")
    exclus = exclus if isinstance(exclus, dict) else None

    if not isinstance(exportes, int) or exclus is None:
        bilan.dire(
            NOT_TESTED,
            "completude de l export",
            "l archive ne declare pas de contrat de completude : il lui manque "
            "`registre.enregistrements_exportes` et `registre.types_exclus`. Son "
            "integrite interne peut etre entiere et son export partiel -- une chaine "
            "valide ne dit rien de ce qui n a pas ete exporte. Non marque requis : "
            "c est au PRODUCTEUR de l archive de declarer ce contrat, pas a "
            "l appelant de le fournir.",
        )
        return

    # Les decomptes des membres effectivement livres.
    decomptes = manifeste.get("decomptes")
    decomptes = decomptes if isinstance(decomptes, dict) else {}
    # EVPACK-014 -- ce tableau etait incomplet, et le contrat en devenait
    # INSATISFIABLE.
    #
    # Il nomme les membres livres EN OCTETS D ORIGINE, dont les decomptes
    # doivent totaliser `enregistrements_exportes`. Il s etait arrete a
    # quatre membres, ceux de `/2`. Or `/3` a ajoute
    # `measurement_coverage.jsonl` et `/4` `measurement_absences.jsonl` :
    # deux membres que `MEMBRES_PAR_SCHEMA` declare, qui portent de vrais
    # enregistrements du registre, et que ce tableau ne comptait pas.
    #
    # Consequence mesuree le 2026-11-27 sur une archive `/4` REELLE portant
    # une couverture : registre 4 enregistrements, 3 reellement livres en
    # octets d origine, et `somme_livres` n en voyait que 2. Le producteur
    # n avait alors que deux issues, toutes deux fausses -- declarer
    # `enregistrements_exportes = 2` et ranger dans `types_exclus` une
    # couverture qu il a POURTANT LIVREE, ou declarer 3 et echouer au
    # controle. Un contrat qu on ne peut honorer qu en mentant n est pas un
    # contrat.
    #
    # ⚠ Les membres absents d une archive ancienne contribuent 0 : le filtre
    # `if nom in noms` ci-dessous le garantit, et une archive `/1` ou `/2`
    # se lit donc exactement comme avant.
    livres = {
        "observations.jsonl": decomptes.get("observations"),
        "measurements.jsonl": decomptes.get("mesures"),
        "measurement_coverage.jsonl": decomptes.get("couvertures"),
        "measurement_absences.jsonl": decomptes.get("absences_de_mesure"),
        "reference_evaluations.jsonl": decomptes.get("evaluations"),
        "replay_provenance.jsonl": decomptes.get("provenances_de_rejeu"),
    }
    somme_livres = sum(v for nom, v in livres.items()
                       if nom in noms and isinstance(v, int))
    somme_exclus = sum(v for v in exclus.values() if isinstance(v, int))

    ecarts = []
    if isinstance(total, int) and total != exportes + somme_exclus:
        ecarts.append(
            "le registre annonce %d enregistrement(s), or %d exporte(s) + %d retenu(s) "
            "font %d" % (total, exportes, somme_exclus, exportes + somme_exclus))
    if exportes != somme_livres:
        ecarts.append(
            "le contrat annonce %d enregistrement(s) exporte(s), les decomptes des "
            "membres en totalisent %d" % (exportes, somme_livres))

    if ecarts:
        bilan.dire(FAIL, "completude de l export", " ; ".join(ecarts))
        return

    nommes = ", ".join("%s (%d)" % (t, n) for t, n in sorted(exclus.items())) or "aucun"
    bilan.dire(
        PASS,
        "completude de l export",
        "%d enregistrement(s) au registre, %d exporte(s), %d retenu(s) : %s. Les "
        "decomptes s additionnent. Ce qui est retenu est NOMME, donc l absence est "
        "une exclusion declaree et non un manque silencieux."
        % (total if isinstance(total, int) else exportes + somme_exclus,
           exportes, somme_exclus, nommes),
    )


# --------------------------------------------------------------------- dossier
#
# 🔴 Ce que ces quatre controles etablissent, et ce qu ils n etablissent pas.
#
# Un item de dossier porte un contrat RGC complet : son contenu, son empreinte
# canonique declaree (`integrity.payload_hash`), et un JWS Ed25519 emis par
# l API de mesure sur une charge qui CONTIENT cette empreinte.
#
# 🟢 L ancrage est donc deja la, et il ne vient pas de l archive :
#    1. l empreinte canonique se RECALCULE depuis le contrat tel que l archive
#       le porte -- sha256 de la charge canonique privee d `integrity` ;
#    2. elle doit egaler `integrity.payload_hash` ;
#    3. elle doit egaler le `payload_hash` DANS la charge signee ;
#    4. la signature se verifie avec une cle obtenue INDEPENDAMMENT.
#
# 🔴 D ou le refus central : une cle fournie DANS l archive n est jamais
# acceptee. `--jwks` designe un fichier que l appelant s est procure ailleurs.
# Sans lui, la signature rend NOT TESTED, et les liaisons 1 a 3 tournent quand
# meme -- ce sont elles qui attrapent une reecriture coherente des checksums.
#
# 🔴 Et ce qu aucun de ces controles n etablit : la COMPLETUDE. Aucune
# signature d item ne dit que l ensemble est entier. Une observation retiree
# laisse les autres signatures valides. Seuls les decomptes DECLARES la
# trahissent, et un adversaire qui les corrige tous passe. Fermer cela exige
# une signature au niveau du DOSSIER -- une attestation DETACHEE, fournie
# avec `--attestation` et `--trust-store`. Elle existe, et elle PASSE sur
# l artefact publie.
#
# ⚠ `signature.dossier_signe: false` n est PAS ce qui l empeche, et la
# justification precedente -- EVPACK-009, une cle de statut `test` -- etait
# FAUSSE : la cle publiee est `active` dans un magasin `production`.
#
# 🔴 Ce champ vaut `false` par necessite STRUCTURELLE : l attestation
# s engage sur `bundle_sha256`, donc un `true` ecrit DANS le dossier
# changerait les octets de l archive apres la signature et romprait
# l attestation. Mesure le 2026-12-03 : 9912647a… devient 3c75530d….
# L attestation se fournit donc TOUJOURS hors de l archive, et une
# attestation livree DEDANS est refusee.

#: Le champ du contrat NON couvert par l empreinte canonique signee :
#: `integrity`, qui porte l empreinte et la signature elles-memes.
#: Mesure le 2026-11-29 sur les 248 items du dossier `eu-ai-act-v1-2026-11` :
#: 248/248 concordent. La canonicalisation est celle que le contrat declare,
#: `sorted-json-utf8`, et `ensure_ascii=True` en fait partie -- un `False`
#: rendrait 248 empreintes fausses.
CHAMP_NON_COUVERT = "integrity"


def _empreinte_canonique(contrat: dict) -> str:
    """`sha256` de la charge canonique, recalculee depuis l archive."""
    charge = {c: v for c, v in contrat.items() if c != CHAMP_NON_COUVERT}
    canonique = json.dumps(
        charge, sort_keys=True, separators=(",", ":"), ensure_ascii=True
    )
    return hashlib.sha256(canonique.encode("utf-8")).hexdigest()


def _b64url(valeur: str) -> bytes:
    return base64.urlsafe_b64decode(valeur + "=" * (-len(valeur) % 4))


def _dossier(archive: zipfile.ZipFile, noms: list[str]) -> dict | None:
    if "dossier.json" not in noms:
        return None
    try:
        return objet_json(archive.read("dossier.json"), "dossier.json")
    except EntreeIllisible:
        return None


def controle_dossier_forme(
    bilan: Bilan, archive: zipfile.ZipFile, noms: list[str], manifeste: dict
) -> None:
    """Le manifeste et le dossier disent-ils la meme chose."""
    dossier = _dossier(archive, noms)
    if dossier is None:
        bilan.dire(FAIL, "dossier.json lisible", "membre absent ou illisible")
        return
    ecarts = []
    for cle in ("schema", "dossier_id", "genere_le"):
        attendu, recu = manifeste.get(cle), dossier.get(cle)
        if attendu != recu:
            ecarts.append("%s : manifeste %r, dossier %r" % (cle, attendu, recu))
    annonces = manifeste.get("fichiers")
    if isinstance(annonces, list):
        manquants = [m for m in annonces if m not in noms]
        if manquants:
            ecarts.append("fichiers annonces et absents : %s" % manquants)
    if ecarts:
        bilan.dire(FAIL, "concordance manifeste / dossier", "; ".join(ecarts[:5]))
    else:
        bilan.dire(PASS, "concordance manifeste / dossier")


def controle_dossier_decomptes(
    bilan: Bilan, archive: zipfile.ZipFile, noms: list[str], manifeste: dict
) -> None:
    """Tous les decomptes DECLARES, confrontes aux items reellement presents.

    ⚠ Ce sont des decomptes DECLARES : ce controle hausse le cout d une
    suppression, il ne la rend pas impossible. Un adversaire qui les corrige
    tous passe. Le dire est le controle ; le taire serait la faute.
    """
    dossier = _dossier(archive, noms)
    if dossier is None:
        bilan.dire(NOT_TESTED, "coherence des decomptes declares", "dossier.json illisible")
        return
    items = dossier.get("items")
    if not isinstance(items, list):
        bilan.dire(FAIL, "coherence des decomptes declares", "`items` n est pas une liste")
        return
    reel = len(items)
    signature = dossier.get("signature") or {}
    observations = dossier.get("observations") or {}
    decomptes = manifeste.get("decomptes") or {}
    registre = manifeste.get("registre") or {}
    declares = {
        "signature.items_total": signature.get("items_total"),
        "manifeste.decomptes.items": decomptes.get("items"),
        "manifeste.registre.enregistrements": registre.get("enregistrements"),
        "manifeste.registre.enregistrements_exportes": registre.get("enregistrements_exportes"),
        "observations.collectees": observations.get("collectees"),
    }
    ecarts = [
        "%s = %r, items presents = %d" % (nom, valeur, reel)
        for nom, valeur in sorted(declares.items())
        if isinstance(valeur, int) and not isinstance(valeur, bool) and valeur != reel
    ]
    if ecarts:
        bilan.dire(FAIL, "coherence des decomptes declares", "; ".join(ecarts))
    else:
        combien = sum(
            1 for v in declares.values()
            if isinstance(v, int) and not isinstance(v, bool)
        )
        bilan.dire(
            PASS,
            "coherence des decomptes declares",
            "%d items, et %d decompte(s) declare(s) concordent" % (reel, combien),
        )


def controle_dossier_ancrage(
    bilan: Bilan, archive: zipfile.ZipFile, noms: list[str], jwks: object
) -> None:
    """L ancrage cryptographique des items, et la cle qui n est pas dans l archive."""
    dossier = _dossier(archive, noms)
    if dossier is None:
        bilan.dire(NOT_TESTED, "ancrage cryptographique des items", "dossier.json illisible")
        return
    items = dossier.get("items")
    if not isinstance(items, list) or not items:
        bilan.dire(NOT_TESTED, "ancrage cryptographique des items", "aucun item dans le dossier")
        return

    # 🔴 Une cle livree DANS l archive n est jamais une racine de confiance.
    dans_archive = [n for n in noms if n.endswith(("jwks.json", "keys.json"))]

    confiance: dict = {}
    source_cle = None
    if jwks is not None and Path(jwks).is_file():
        try:
            trousseau = json.loads(Path(jwks).read_text(encoding="utf-8"))
            for cle in trousseau.get("keys", []):
                if cle.get("kty") == "OKP" and cle.get("crv") == "Ed25519" and cle.get("x"):
                    confiance[cle.get("kid")] = cle["x"]
            source_cle = str(jwks)
        except (OSError, ValueError, AttributeError) as erreur:
            bilan.dire(FAIL, "trousseau de confiance lisible", "%s : %s" % (jwks, erreur))
            return

    liaison_ko: list = []
    #: 🔴 Une empreinte OBLIGATOIRE et manquante. Elle l est des que l item
    #: porte une signature : le JWS signe une charge qui CONTIENT l empreinte,
    #: donc une signature sans empreinte est un artefact incoherent.
    #: ⚠ A ne jamais confondre avec le cas ci-dessous.
    liaison_obligatoire_absente: list = []
    #: 🟢 Une empreinte LEGITIMEMENT absente : aucun item ne porte ni empreinte
    #: ni signature. C est l etat normal d un dossier assemble depuis une
    #: campagne SANS mesure -- l empreinte canonique et le JWS sont emis par
    #: l API de mesure, et rien ne les remplace.
    sans_empreinte = 0
    charge_ko: list = []
    rid_ko: list = []
    doublons: list = []
    sans_signature = 0
    kid_inconnus: set = set()
    sig_ok = sig_ko = 0
    vus: set = set()

    for rang, item in enumerate(items):
        contrat = item.get("contrat") if isinstance(item, dict) else None
        if not isinstance(contrat, dict):
            liaison_ko.append("item %d sans contrat" % rang)
            continue
        integrite = contrat.get("integrity") or {}
        identite = contrat.get("identity") or {}
        request_id = identite.get("request_id")
        if request_id in vus:
            doublons.append(str(request_id))
        vus.add(request_id)

        calculee = _empreinte_canonique(contrat)
        declaree = integrite.get("payload_hash")
        jws = integrite.get("signature")
        signe = isinstance(jws, str) and jws.count(".") == 2

        # 🔴 TROIS cas, et les confondre est le defaut que ce bloc corrige.
        #
        # ⚠ La premiere version n en connaissait que DEUX -- concordante ou non --
        # et une empreinte ABSENTE tombait donc dans « non concordante », puisque
        # toute empreinte differe de `None`. Un dossier sain sortait `FAIL`.
        if declaree is None:
            if signe:
                # 🔴 Obligatoire et manquante : le JWS signe une charge qui
                # CONTIENT l empreinte. Une signature sans empreinte declaree est
                # un artefact incoherent, et c est bien un FAIL.
                liaison_obligatoire_absente.append(str(request_id))
            else:
                # 🟢 Legitimement absente : ni empreinte, ni signature. Rien n a
                # ete mesure, donc rien ne pouvait en emettre.
                sans_empreinte += 1
        elif calculee != declaree:
            # 🔴 Declaree ET divergente : le contenu livre ne produit pas
            # l empreinte annoncee. C est le seul cas qui puisse signaler une
            # ALTERATION, et c est pour lui que ce controle existe.
            liaison_ko.append(str(request_id))

        if not signe:
            sans_signature += 1
            continue
        entete_b64, charge_b64, signature_b64 = jws.split(".")
        try:
            entete = json.loads(_b64url(entete_b64))
            charge_signee = json.loads(_b64url(charge_b64))
        except (ValueError, TypeError):
            charge_ko.append(str(request_id))
            continue
        if charge_signee.get("payload_hash") != calculee:
            charge_ko.append(str(request_id))
        if charge_signee.get("request_id") != request_id:
            rid_ko.append(str(request_id))
        kid = entete.get("kid")
        if not confiance:
            continue
        x = confiance.get(kid)
        if x is None:
            kid_inconnus.add(str(kid))
            continue
        if not _ED25519:
            continue
        try:
            Ed25519PublicKey.from_public_bytes(_b64url(x)).verify(
                _b64url(signature_b64), ("%s.%s" % (entete_b64, charge_b64)).encode("ascii")
            )
            sig_ok += 1
        except InvalidSignature:
            sig_ko += 1
        except (ValueError, TypeError):
            sig_ko += 1

    total = len(items)

    # 1. la liaison contenu -> empreinte declaree. Bibliotheque standard seule.
    #
    # 🔴 QUATRE issues, et le premier correctif de ce fichier n en rendait que
    # deux. L ordre compte : une divergence est plus grave qu une absence
    # obligatoire, qui est elle-meme plus grave qu une absence legitime.
    if liaison_ko:
        bilan.dire(
            FAIL,
            "empreinte canonique recalculee depuis l archive",
            "%d item(s) sur %d DIVERGENT : le contenu livre ne produit pas "
            "l empreinte declaree ; premiers : %s"
            % (len(liaison_ko), total, liaison_ko[:3]),
        )
    elif liaison_obligatoire_absente:
        bilan.dire(
            FAIL,
            "empreinte canonique recalculee depuis l archive",
            "%d item(s) sur %d portent une SIGNATURE sans empreinte declaree. "
            "🔴 Le JWS signe une charge qui contient l empreinte : une signature "
            "sans elle est un artefact incoherent ; premiers : %s"
            % (len(liaison_obligatoire_absente), total,
               liaison_obligatoire_absente[:3]),
        )
    elif sans_empreinte == total:
        # 🟢 Le traitement juste, deja applique deux controles plus bas aux
        # signatures. ⚠ Une absence legitime rendue `FAIL` fait conclure a un
        # tiers que l artefact est fautif -- l inverse exact de ce que ce paquet
        # existe pour etablir.
        bilan.dire(
            NOT_TESTED,
            "empreinte canonique recalculee depuis l archive",
            "aucun item ne porte d empreinte declaree. 🔴 Ce n est PAS une "
            "divergence : l empreinte canonique est emise par l API de mesure, et "
            "ce dossier n en porte aucune. La liaison contenu -> empreinte n est "
            "donc ni tenue ni rompue -- elle est SANS OBJET.",
        )
    elif sans_empreinte:
        bilan.dire(
            PASS,
            "empreinte canonique recalculee depuis l archive",
            "%d/%d items concordent ; %d sans empreinte declaree, et leur "
            "liaison est SANS OBJET -- aucun ne porte de signature qui "
            "l exigerait"
            % (total - sans_empreinte, total, sans_empreinte),
        )
    else:
        bilan.dire(
            PASS,
            "empreinte canonique recalculee depuis l archive",
            "%d/%d items : le contenu livre produit l empreinte declaree" % (total, total),
        )

    # 2. la liaison empreinte declaree -> charge SIGNEE. Bibliotheque standard seule.
    if charge_ko:
        bilan.dire(
            FAIL,
            "empreinte presente dans la charge signee",
            "%d item(s) sur %d : la charge signee porte une autre empreinte ; premiers : %s"
            % (len(charge_ko), total, charge_ko[:3]),
        )
    elif sans_signature == total:
        bilan.dire(
            NOT_TESTED,
            "empreinte presente dans la charge signee",
            "aucun item ne porte de signature",
        )
    else:
        bilan.dire(
            PASS,
            "empreinte presente dans la charge signee",
            "%d/%d items" % (total - sans_signature, total),
        )

    if rid_ko:
        bilan.dire(
            FAIL,
            "identifiant de requete concordant",
            "%d item(s) : le JWS nomme une autre requete ; premiers : %s"
            % (len(rid_ko), rid_ko[:3]),
        )
    else:
        bilan.dire(PASS, "identifiant de requete concordant", "%d items" % total)

    if doublons:
        bilan.dire(
            FAIL,
            "aucun item en double",
            "%d doublon(s) ; premiers : %s" % (len(doublons), doublons[:3]),
        )
    else:
        bilan.dire(PASS, "aucun item en double", "%d identifiants distincts" % len(vus))

    # 3. la signature elle-meme. Exige une cle venue d AILLEURS.
    if dans_archive:
        bilan.dire(
            NOT_TESTED,
            "cle de confiance hors de l archive",
            "l archive porte %s : REFUSE comme racine de confiance. Une cle "
            "livree avec ce qu elle atteste n atteste rien. Fournir --jwks."
            % dans_archive[:2],
        )
    if not confiance:
        bilan.dire(
            NOT_TESTED,
            "signatures Ed25519 des items",
            "aucun trousseau de confiance fourni. Le procurer INDEPENDAMMENT, "
            "puis le passer avec --jwks <fichier>. Sans lui, les liaisons "
            "ci-dessus tiennent, mais aucune ORIGINE n est etablie.",
            requis=True,
        )
    elif not _ED25519:
        bilan.dire(
            NOT_TESTED,
            "signatures Ed25519 des items",
            "`cryptography` n est pas installee ; "
            "l extra [attestations] l apporte",
            requis=True,
        )
    elif kid_inconnus and sig_ok == 0:
        bilan.dire(
            FAIL,
            "signatures Ed25519 des items",
            "aucune cle du trousseau ne correspond ; kid vus : %s" % sorted(kid_inconnus)[:3],
        )
    elif sig_ko or kid_inconnus:
        bilan.dire(
            FAIL,
            "signatures Ed25519 des items",
            "%d valide(s), %d INVALIDE(s), %d kid inconnu(s), trousseau %s"
            % (sig_ok, sig_ko, len(kid_inconnus), source_cle),
        )
    elif sig_ok == 0:
        # 🔴 UNE ABSENCE QUI RESSEMBLAIT A UN SUCCES, et elle a ete mesuree.
        #
        # Quand AUCUN item ne porte de signature, il n y a ni signature
        # invalide ni kid inconnu : les deux branches ci-dessus ne tirent pas,
        # et la ligne tombait en PASS avec le detail « 0/1 verifiees ». Un
        # dossier entierement NON SIGNE etait donc rendu au vert sur la ligne
        # des signatures.
        #
        # Mesure du 2026-11-30, sur un dossier ISO issu d une archive de
        # campagne synthetique :
        #
        #     [PASS] signatures Ed25519 des items - 0/1 verifiees
        #
        # ⚠ Le traitement juste existait DEJA, deux controles plus haut :
        # `empreinte presente dans la charge signee` rend NOT TESTED quand
        # `sans_signature == total`. Il n avait pas ete applique ici.
        bilan.dire(
            NOT_TESTED,
            "signatures Ed25519 des items",
            "aucun item ne porte de signature : il n y a rien a verifier, et "
            "l absence de signature INVALIDE n est pas une signature VALIDE. "
            "Un trousseau a bien ete fourni (%s) ; c est la source qui ne "
            "porte aucun contrat signe." % source_cle,
            requis=True,
        )
    else:
        bilan.dire(
            PASS,
            "signatures Ed25519 des items",
            "%d/%d verifiees avec une cle hors de l archive (%s)"
            % (sig_ok, total, source_cle),
        )


def controle_dossier_referentiels(
    bilan: Bilan, archive: zipfile.ZipFile, noms: list[str]
) -> None:
    """Le referentiel et les correspondances livres sont-ils ceux declares.

    Le dossier declare le `sha256` de `referential.yaml` et de `mapping.yaml`.
    Ce controle les recalcule : une correspondance reglementaire retouchee
    change l empreinte du fichier, et le dossier la dementit.

    🔴 Ce qu il n etablit PAS. Ces deux empreintes sont DECLAREES dans
    `dossier.json`, qu aucune signature ne couvre. Un adversaire qui retouche
    `mapping.yaml` ET les deux lignes qui l annoncent passe -- c est la meme
    limite que les decomptes, et c est la meme fermeture qui manque : une
    signature au niveau du dossier. Ce controle hausse le cout, il ne clot pas.

    🔴 Et il ne dit rien de la VALIDITE JURIDIQUE d une correspondance. Le
    dossier publie `relecture_juridique` : sur le dossier de demonstration,
    `not_reviewed: 30`, `reviewed: 0`. Une correspondance intacte et non relue
    reste une correspondance non relue.
    """
    dossier = _dossier(archive, noms)
    if dossier is None:
        bilan.dire(NOT_TESTED, "referentiels livres conformes aux declares",
                   "dossier.json illisible")
        return
    paires = (
        ("referential.yaml", (dossier.get("referentiel") or {}).get("sha256"), "referentiel"),
        ("mapping.yaml", (dossier.get("correspondances") or {}).get("sha256"), "correspondances"),
    )
    ecarts, verifies, sans_declaration = [], 0, []
    for membre, declare, quoi in paires:
        if membre not in noms:
            sans_declaration.append("%s absent de l archive" % membre)
            continue
        if not isinstance(declare, str) or len(declare) != 64:
            sans_declaration.append("%s n annonce aucune empreinte" % quoi)
            continue
        reel = sha256(archive.read(membre))
        if reel != declare:
            ecarts.append("%s : declare %s, livre %s" % (membre, declare[:16], reel[:16]))
        else:
            verifies += 1
    if ecarts:
        bilan.dire(FAIL, "referentiels livres conformes aux declares", "; ".join(ecarts))
        return
    if verifies == 0:
        bilan.dire(NOT_TESTED, "referentiels livres conformes aux declares",
                   "; ".join(sans_declaration) or "aucune empreinte declaree")
        return
    detail = "%d empreinte(s) recalculee(s)" % verifies
    if sans_declaration:
        detail += " ; non eprouve : %s" % "; ".join(sans_declaration)
    bilan.dire(PASS, "referentiels livres conformes aux declares", detail)


def controle_dossier_relecture(
    bilan: Bilan, archive: zipfile.ZipFile, noms: list[str]
) -> None:
    """🔴 L etat de la relecture juridique, dit tel qu il est.

    Une correspondance dont l empreinte concorde n est pas une correspondance
    valide en droit. Le dossier publie le decompte ; ce controle le REPETE a
    cote des PASS, pour qu aucun lecteur ne prenne l integrite pour un avis.
    """
    dossier = _dossier(archive, noms)
    relecture = ((dossier or {}).get("correspondances") or {}).get("relecture_juridique")
    if not isinstance(relecture, dict):
        bilan.dire(NOT_TESTED, "relecture juridique des correspondances",
                   "le dossier n en declare aucune")
        return
    relues = relecture.get("reviewed") or 0
    total = sum(v for v in relecture.values() if isinstance(v, int) and not isinstance(v, bool))
    bilan.dire(
        NOT_TESTED,
        "relecture juridique des correspondances",
        "%d relue(s) sur %d. Hors de portee de toute verification technique : "
        "une empreinte qui concorde n etablit AUCUNE validite juridique."
        % (relues, total),
    )


#: LA FAILLE QUE CETTE LIGNE EXISTE POUR FERMER, ET ELLE A ETE MESUREE.
#:
#: Le 2026-11-29, le pack public de 248 observations a ete ampute de DIX
#: observations reelles. Puis, un a un, tous les comptes qui les trahissent
#: ont ete REPARES -- `observations.collectees`, `verifiables`,
#: `non_mesurees`, `signature.items_total`, `items_signes`, les trois
#: compteurs de `provenance.collecte`, `registre.enregistrements`,
#: `registre.enregistrements_exportes`, `decomptes.items`, et les
#: identifiants de preuve cites par chaque ligne de couverture. Enfin
#: `checksums.sha256` a ete recalcule.
#:
#: Resultat : 14 PASS, 0 FAIL, code 0. Indiscernable de l artefact
#: authentique.
#:
#: Aucun de ces gestes n est hors de portee : TOUT ce qui compte les items
#: voyage DANS l archive. Les signatures des items restants, elles, demeurent
#: parfaitement valides -- elles attestent chacune UNE observation, et aucune
#: n atteste la COLLECTION.
#:
#: Le remede ne cree aucune infrastructure : une attestation DETACHEE
#: Ed25519/JWS sur les OCTETS de l archive, deja specifiee par
#: `neomundi.evidence.attestation/1`, deja produite par `sign.py attest`,
#: deja verifiee par `verify_attestation.py`, et deja rattachee a une
#: identite par `trust/trust-store.json`. Retirer une observation change les
#: octets de l archive, donc rompt l attestation.
#:
#: Pourquoi les octets de l ARCHIVE, et non un manifeste recalcule : les
#: octets couvrent d un seul geste l identite du dossier, son schema, sa
#: version, le manifeste canonique, l ENSEMBLE EXACT des observations, les
#: empreintes des artefacts, le referentiel et les correspondances EMBARQUES
#: avec leur version, les rapports livres, et le perimetre declare. Un
#: manifeste recalcule par le verificateur n aurait couvert que ce que le
#: verificateur sait recalculer.
#:
#: CE QUE L ATTESTATION N ETABLIT PAS, et la distinction doit rester visible
#: partout : ni l EXHAUSTIVITE des interactions du systeme observe, ni la
#: VERITE des reponses, ni la pertinence juridique des correspondances, ni
#: une conformite, ni une certification. Elle etablit l integrite et
#: l authenticite d une COMPOSITION, et rien de plus.
INTITULE_ANCRAGE_DOSSIER = "ancrage au niveau du dossier"


def controle_dossier_signature_globale(
    bilan: Bilan, archive: zipfile.ZipFile, noms: list[str],
    attestation: object = None, trust_store: object = None,
    allow_test_keys: bool = False, chemin_archive: object = None,
) -> None:
    """L ancrage au niveau du DOSSIER : dit tel qu il est, jamais suppose.

    AUCUNE LOGIQUE DE VERIFICATION N EST REECRITE ICI. Les trois piliers --
    la signature, l identite de confiance et la concordance avec l archive --
    appartiennent a `verify_attestation.py`, qui les tient deja et qui expose
    `arguments_de_verification()` precisement pour un appelant interne. Les
    reimplementer creerait un second moteur de verification, et deux moteurs
    divergent.
    """
    dossier = _dossier(archive, noms)
    signature = (dossier or {}).get("signature") or {}

    if attestation is None:
        # Chemin INCHANGE, et il reste exact : sans attestation fournie,
        # aucune signature ne couvre l ensemble. Marque `requis` parce que ce
        # NOT TESTED est CONTINGENT -- l appelant peut le lever en fournissant
        # l attestation, contrairement aux limites permanentes.
        if signature.get("dossier_signe") is True:
            bilan.dire(
                NOT_TESTED,
                INTITULE_ANCRAGE_DOSSIER,
                "le dossier se declare signe, et aucune attestation n a ete "
                "fournie. La fournir avec --attestation <fichier.jws> et "
                "--trust-store <magasin>. Ne pas lire cette ligne comme une "
                "validation.",
                requis=True,
            )
            return
        bilan.dire(
            NOT_TESTED,
            INTITULE_ANCRAGE_DOSSIER,
            "aucune attestation fournie -- AUCUNE signature ne couvre donc "
            "l ENSEMBLE des items. Chaque item est ancre individuellement ; "
            "la COMPLETUDE de l ensemble ne l est pas. Une observation "
            "retiree laisse les autres signatures valides, et des decomptes "
            "declares REPARES ne la trahissent plus. Fournir "
            "--attestation <fichier.jws> et --trust-store <magasin> pour "
            "eprouver la composition.",
            requis=True,
        )
        return

    try:
        import verify_attestation as att
    except ImportError as erreur:  # pragma: no cover - chemin de degradation
        bilan.dire(
            NOT_TESTED,
            INTITULE_ANCRAGE_DOSSIER,
            "`verify_attestation.py` n est pas importable (%s) : "
            "l attestation fournie n a PAS ete eprouvee. Jamais lue comme "
            "valide." % type(erreur).__name__,
            requis=True,
        )
        return

    arguments = att.arguments_de_verification(
        attestation=Path(str(attestation)),
        archive=Path(str(chemin_archive)) if chemin_archive else None,
        trust_store=Path(str(trust_store)) if trust_store else None,
        allow_test_keys=bool(allow_test_keys),
        lang=bilan.langue,
    )
    # La sortie de l autre outil est CAPTUREE, et non melee a celle-ci : ses
    # quinze lignes au milieu d un rapport de dossier rendraient les deux
    # illisibles. Le rapport complet reste obtenable en lancant
    # `verify_attestation.py` directement, et la documentation le dit.
    tampon = io.StringIO()
    with contextlib.redirect_stdout(tampon):
        bilan_attestation, niveau, _ = att.verifier(arguments)

    echecs = [
        intitule for etat, intitule, _ in bilan_attestation.lignes
        if etat == FAIL
    ]
    if echecs:
        bilan.dire(
            FAIL,
            INTITULE_ANCRAGE_DOSSIER,
            "l attestation fournie ne tient pas : %s. La composition du "
            "dossier n est donc PAS etablie, et les signatures des items, "
            "meme toutes valides, n y changent rien : elles attestent chacune "
            "UNE observation, jamais la COLLECTION. Rapport detaille : "
            "`verify_attestation.py <jws> --archive <zip> "
            "--trust-store <magasin>`." % ", ".join(echecs),
        )
        return

    if niveau == att.ATTESTE:
        bilan.dire(
            PASS,
            INTITULE_ANCRAGE_DOSSIER,
            "attestation detachee Ed25519/JWS verifiee : la signature, "
            "l identite de confiance et la concordance avec les octets de "
            "l archive sont les trois PASS. La COMPOSITION du dossier est "
            "donc etablie -- retirer, substituer ou ajouter une observation "
            "change les octets de l archive et rompt cette attestation, quels "
            "que soient les decomptes declares. N etablit NI l exhaustivite "
            "des interactions du systeme observe, NI la verite des reponses, "
            "NI la validite juridique des correspondances, NI aucune "
            "conformite ou certification.",
        )
        return

    non_eprouves = [
        intitule for etat, intitule, _ in bilan_attestation.lignes
        if etat == NOT_TESTED
    ]
    # 🔴 LA CAUSE PREMIERE, QUAND C EST UNE BIBLIOTHEQUE QUI MANQUE.
    #
    # Mesure du 2026-11-30, avec le paquet 0.4.1 installe depuis TestPyPI dans
    # un environnement VRAIMENT vierge -- un venv, pas un `--target` qui
    # heritait de la `cryptography` du poste :
    #
    #     [NOT TESTED] signatures Ed25519 des items - `cryptography` n est pas
    #                  installee ; l extra [attestations] l apporte
    #     [NOT TESTED] ancrage au niveau du dossier - ... les trois piliers ne
    #                  sont pas tous demontres : empreinte du magasin
    #                  confrontee; signature cryptographique; ...
    #
    # La premiere ligne dit QUOI INSTALLER. La seconde enumerait des piliers
    # et laissait le lecteur deviner. Deux lignes, la MEME cause, et une seule
    # la nommait. Une cause enoncee une fois sur deux est une cause qu on
    # cherche ailleurs.
    if not _ED25519:
        bilan.dire(
            NOT_TESTED,
            INTITULE_ANCRAGE_DOSSIER,
            "`cryptography` n est pas installee ; l extra [attestations] "
            "l apporte. Sans elle, AUCUNE signature n est eprouvee : "
            "l attestation est lue, et la composition du dossier reste "
            "NON ETABLIE.",
            requis=True,
        )
        return
    bilan.dire(
        NOT_TESTED,
        INTITULE_ANCRAGE_DOSSIER,
        "l attestation fournie n a FAILLI sur aucun controle, et les trois "
        "piliers ne sont pas tous demontres : %s. Ne pas lire cette ligne "
        "comme une validation. Rapport detaille : `verify_attestation.py`."
        % ("; ".join(non_eprouves[:4]) or "aucun detail"),
        requis=True,
    )


def controle_origine(bilan: Bilan) -> None:
    bilan.dire(
        NOT_TESTED,
        "origine et horodatage de l archive",
        "hors de portee de toute verification locale : aucune signature tierce, aucun "
        "ancrage exterieur. `recorded_at` est declare par l appelant.",
    )


def _ce_qui_n_est_pas_etabli(bilan: Bilan) -> list[str]:
    """Ce que CETTE course n a pas etabli -- calcule, jamais fige.

    Trois limites sont PERMANENTES : aucune horloge de confiance, aucun
    ancrage exterieur, et rien ici n etablit qu une execution a eu lieu ni
    que les interactions observees soient EXHAUSTIVES.

    Les deux autres sont CONDITIONNELLES, et c est tout l interet : elles
    disparaissent quand la course les a demontrees, et reapparaissent quand
    l appelant n a pas fourni de quoi les eprouver. Une liste figee aurait
    continue de nier une garantie reellement detenue -- ce qu elle a fait
    pendant une version entiere.
    """
    limites = [
        "exhaustiveness: nothing here establishes that the observed "
        "interactions are all of them, nor what share of real use they "
        "represent",
        "origin and date: no trusted clock, no external anchor -- declared "
        "timestamps stay declared",
        "that the execution took place, and that any answer was true",
        "legal validity of the regulatory mappings -- a matching digest "
        "establishes none",
    ]
    def _au_vert(intitule: str) -> bool:
        return any(e == PASS and c == intitule for e, c, _ in bilan.lignes)

    if not _au_vert("signatures Ed25519 des items"):
        limites.insert(
            0,
            "authenticity of the individual observations: their signatures "
            "were not verified in this run",
        )
    if not _au_vert(INTITULE_ANCRAGE_DOSSIER):
        limites.insert(
            0,
            "the COMPOSITION of the dossier: no attestation covers this exact "
            "set of observations in this run, so removing one of them -- with "
            "the declared counts repaired -- would not be detected",
        )
    return limites


def membre_abusif(nom: str) -> bool:
    r"""Le nom de ce membre d archive sort-il du repertoire cible ?

    Docstring BRUTE : elle cite des noms a antislash, et `\s` n est pas une
    sequence d echappement valide -- Python en avertissait a l import.

    LE DEFAUT QUE CETTE FONCTION CORRIGE
    ------------------------------------

    Le controle etait ecrit en ligne :

        n.startswith("/") or ".." in Path(n).parts

    et `pathlib.Path` INTERPRETE les separateurs selon la plateforme.
    Mesure du 11 novembre 2026, le MEME code sur les deux systemes :

        nom de membre          Windows    Linux
        `..\secret.txt`        refuse     ACCEPTE
        `a\..\..\etc\passwd`   refuse     ACCEPTE
        `../ok.txt`            refuse     refuse
        `/abs.txt`             refuse     refuse

    La CI tourne sous Linux. La ligne
    `[PASS] aucun membre ne sort du repertoire cible` n etablissait donc PAS
    LA MEME CHOSE selon la machine -- et un lecteur n avait aucun moyen de
    savoir laquelle. C est la meme famille de defaut que C-09 : un enonce
    qu un lecteur de bonne foi ne peut pas lire correctement.

    CE QUI EST APPLIQUE, ET POURQUOI C EST AUTORISE
    -----------------------------------------------

    Le separateur d un membre ZIP est `/` -- l APPNOTE le prescrit. La
    decomposition se fait donc sur `/`, et l antislash est REFUSE au lieu
    d etre interprete, exactement comme `adapters/ingest.py::chemin_sur` et
    `verifier-rs/src/chemins.rs::chemin_sur` le font deja pour un chemin de
    soumission. Les deux verificateurs Rust etaient DEJA conformes et
    independants de la plateforme ; seul ce chemin-ci ne l etait pas.

    Aucun contrat n est touche. Compatibilite mesuree avant d appliquer :
    18 archives suivies, 128 membres, **0** concerne.

    Le sens du refus ne change pas non plus sous Windows : la correction
    aligne Linux sur ce que Windows refusait deja.
    """
    if not nom:
        return True
    if "\\" in nom:          # un membre ZIP s ecrit en `/`, jamais en `\`
        return True
    if nom.startswith("/"):
        return True
    segments = nom.split("/")
    return ".." in segments


def execute(bilan: Bilan, intitule: str, controle, *arguments: object) -> object:
    """Lance un controle en l isolant de ses voisins.

    Un controle qui ne peut pas lire son entree rend un FAIL motive, et les
    autres controles continuent. Sans cela, un seul membre malforme empeche
    l outil de rendre le moindre verdict -- et son code de sortie 1 devient
    indistinguable d un FAIL legitime.

    `Exception` est rattrapee largement et volontairement : tout defaut
    imprevu de l outil doit sortir comme un FAIL nomme, jamais comme une
    trace d appels. Le type de l exception est dit, pour que le defaut reste
    diagnosticable.
    """
    try:
        return controle(bilan, *arguments)
    except EntreeIllisible as erreur:
        bilan.dire(FAIL, intitule, str(erreur))
    except Exception as erreur:  # noqa: BLE001 - voir la docstring
        bilan.dire(
            FAIL,
            intitule,
            "controle interrompu par un defaut de l outil : %s: %s"
            % (type(erreur).__name__, erreur),
        )
    return None


def deroule(bilan: Bilan, arguments: argparse.Namespace) -> None:
    """La sequence de controles. Peut rendre la main a tout moment.

    Elle n imprime jamais le bilan : c est `main` qui le fait, sur tous les
    chemins. Un `return` ici veut dire << impossible d aller plus loin >>,
    pas << pas de verdict >>.
    """
    if not arguments.archive.is_file():
        bilan.dire(FAIL, "archive lisible", "%s introuvable" % arguments.archive)
        return

    _dis(bilan.langue, "Dossier de preuve : %s", arguments.archive)
    _dis(bilan.langue, "empreinte de l archive : %s",
         sha256_fichier(arguments.archive))
    print()

    try:
        archive = zipfile.ZipFile(arguments.archive)
    except zipfile.BadZipFile as erreur:
        bilan.dire(FAIL, "archive lisible", str(erreur))
        return

    with archive:
        abusifs = [n for n in archive.namelist() if membre_abusif(n)]
        if abusifs:
            bilan.dire(
                FAIL,
                "aucun membre ne sort du repertoire cible",
                "chemins abusifs : %s" % abusifs[:3],
            )
            return
        bilan.dire(PASS, "aucun membre ne sort du repertoire cible")

        try:
            corrompu = archive.testzip()
        except (zlib.error, zipfile.BadZipFile, EOFError) as erreur:
            # `testzip()` RELEVE au lieu de rendre un nom quand le flux
            # compresse est invalide : il ne constate un CRC faux qu APRES
            # avoir decompresse, et un flux illisible ne se decompresse pas.
            #
            # Sans ce rattrapage, l exception remontait jusqu a `main`, aucun
            # BILAN n etait imprime, et le code 1 devenait indistinguable d un
            # refus motive -- exactement le defaut que la sentinelle
            # `CRASH_NO_REPORT` de `tests/test_ingestion_robustesse.py` existe
            # pour interdire. Trouve par le cas C-09 du corpus public.
            #
            # Les trois types sont NOMMES, et `Exception` est ecarte a dessein :
            # ici, un defaut de l outil doit rester visible. Il reste couvert en
            # aval par le filet d `execute`, qui le nomme pour ce qu il est.
            bilan.dire(FAIL, "integrite interne du ZIP",
                       "un membre est illisible : %s" % erreur)
            return
        if corrompu is not None:
            bilan.dire(FAIL, "integrite interne du ZIP", "un membre est corrompu")
            return
        bilan.dire(PASS, "integrite interne du ZIP")

        noms = archive.namelist()
        if "manifest.json" not in noms:
            bilan.dire(FAIL, "manifest.json present", "sans manifeste, rien n est verifiable")
            return
        try:
            manifeste = objet_json(archive.read("manifest.json"), "manifest.json")
        except EntreeIllisible as erreur:
            # Le manifeste conditionne tous les autres controles : lui seul
            # interrompt la sequence, et il le dit.
            bilan.dire(FAIL, "manifest.json lisible", str(erreur))
            return
        # Aucune ligne PASS ici, volontairement : un manifeste lisible est la
        # premisse des controles qui suivent, pas un controle de plus. En
        # ajouter une decalerait les decomptes publies (21 lignes sur
        # GROUNDED-S1, 18 sur MED) que des documents figes citent.

        schema = execute(bilan, "schema d'export reconnu", controle_schema, manifeste, noms)
        if schema is None:
            return
        execute(bilan, "empreintes des membres", controle_checksums, archive, noms)

        # 🔴 Un dossier n est pas un export de campagne. Les controles Station
        # qui suivent portent sur des membres qu il n a pas : les faire tourner
        # rendrait huit NOT TESTED qui n apprennent rien, et noieraient les
        # quatre lignes qui portent reellement l ancrage. La sequence BIFURQUE,
        # et les deux branches gardent les trois controles communs deja faits :
        # chemins abusifs, integrite du ZIP, empreintes des membres.
        if schema == "neomundi.evidence.dossier/1":
            execute(bilan, "concordance manifeste / dossier",
                    controle_dossier_forme, archive, noms, manifeste)
            execute(bilan, "coherence des decomptes declares",
                    controle_dossier_decomptes, archive, noms, manifeste)
            execute(bilan, "referentiels livres conformes aux declares",
                    controle_dossier_referentiels, archive, noms)
            execute(bilan, "ancrage cryptographique des items",
                    controle_dossier_ancrage, archive, noms, arguments.jwks)
            execute(bilan, "relecture juridique des correspondances",
                    controle_dossier_relecture, archive, noms)
            execute(bilan, "ancrage au niveau du dossier",
                    controle_dossier_signature_globale, archive, noms,
                    arguments.attestation, arguments.trust_store,
                    arguments.allow_test_keys, arguments.archive)
            execute(bilan, "absence de secrets et de chemins",
                    controle_confidentialite, archive, noms)
            execute(bilan, "origine de l archive", controle_origine)
            return

        execute(bilan, "cardinalites", controle_cardinalites, archive, noms, manifeste)
        execute(bilan, "absences declarees", controle_absences, archive, noms, manifeste)
        execute(bilan, "coherence des signaux nuls", controle_nulls, archive, noms)
        execute(bilan, "garde de regime", controle_regime, archive, manifeste)
        execute(bilan, "neutralisation des formules CSV", controle_csv, archive, noms)
        execute(bilan, "absence de secrets et de chemins", controle_confidentialite, archive, noms)
        execute(bilan, "empreintes des entrees", controle_entrees, archive, noms, arguments.corpus)
        execute(bilan, "completude de l export", controle_completude,
                archive, noms, manifeste)
        execute(bilan, "chainage du registre", controle_chaine, manifeste)
        execute(bilan, "origine de l archive", controle_origine)


def main() -> int:
    analyseur = argparse.ArgumentParser(
        description="Verifie un dossier de preuve NeoMundi Evidence, sans aucune dependance."
    )
    analyseur.add_argument("archive", type=Path, help="l archive ZIP a verifier")
    analyseur.add_argument(
        "--lang",
        choices=("fr", "en"),
        default="fr",
        help="langue de la PROSE. Ne change aucun verdict, aucun code de "
             "sortie, aucun nom de champ et aucune empreinte.",
    )
    analyseur.add_argument(
        "--corpus",
        type=Path,
        default=None,
        help="repertoire du corpus d entree, pour verifier les empreintes des entrees rejouees",
    )
    analyseur.add_argument(
        "--jwks",
        type=Path,
        default=None,
        metavar="FICHIER",
        help="trousseau de cles publiques au format JWKS, obtenu INDEPENDAMMENT "
        "de l archive. 🔴 Une cle livree dans l archive n est jamais acceptee : "
        "elle n atteste rien. Sans cet argument, les liaisons entre le contenu, "
        "son empreinte et la charge signee sont verifiees, mais aucune ORIGINE "
        "n est etablie.",
    )
    analyseur.add_argument(
        "--attestation",
        type=Path,
        default=None,
        metavar="FICHIER.jws",
        help="attestation DETACHEE Ed25519/JWS sur les octets de l archive. "
        "C est elle qui ancre la COMPOSITION du dossier : sans elle, chaque "
        "observation est signee individuellement et retirer l une d elles, "
        "en reparant les decomptes declares et en recalculant "
        "`checksums.sha256`, ne se detecte PAS. Mesure du 2026-11-29 sur le "
        "pack public : dix observations retirees, 14 PASS, 0 FAIL, code 0. "
        "Exige --trust-store pour etablir une origine.",
    )
    analyseur.add_argument(
        "--trust-store",
        type=Path,
        default=None,
        metavar="FICHIER",
        help="magasin de confiance public, obtenu INDEPENDAMMENT de "
        "l archive. Une cle livree dans l archive n atteste rien : elle "
        "repond a la question qu elle pose. Confronter aussi son empreinte "
        "par un second canal -- `verify_attestation.py --store-digest`.",
    )
    analyseur.add_argument(
        "--allow-test-keys",
        action="store_true",
        help="accepter un magasin ou une cle declares `test`. Pour eprouver "
        "le mecanisme, JAMAIS pour juger un dossier reel : la politique du "
        "magasin les refuse par defaut (`on_test_key: "
        "untrusted_unless_allowed`).",
    )
    analyseur.add_argument(
        "--json",
        type=Path,
        default=None,
        metavar="FICHIER",
        help="ecrire aussi un rapport lisible par machine. La sortie texte reste "
        "identique : ce fichier s ajoute, il ne remplace rien.",
    )
    analyseur.add_argument(
        "--strict",
        action="store_true",
        help="sortir en code 2 si une garantie REQUISE n est pas demontree. "
        "TROIS le sont : les empreintes des entrees rejouees, qui exigent "
        "--corpus ; les signatures des items d un dossier, qui exigent "
        "--jwks ; et l ancrage de la COMPOSITION du dossier, qui exige "
        "--attestation et --trust-store. Ne change AUCUN verdict.",
    )
    arguments = analyseur.parse_args()

    bilan = Bilan(arguments.lang)

    deroule(bilan, arguments)

    # Un seul point de sortie : le bilan est rendu meme quand la sequence
    # s est arretee tot. Sans cela, un code de sortie 1 sans ligne BILAN est
    # indistinguable d un plantage de l outil.
    print()
    _dis(bilan.langue, "BILAN : %d PASS, %d FAIL, %d NOT TESTED",
         bilan.compte(PASS), bilan.compte(FAIL), bilan.compte(NOT_TESTED))
    if bilan.compte(FAIL):
        _dis(bilan.langue, "Ce dossier ne doit pas etre presente comme verifie.")

    manquantes = bilan.requises_non_demontrees()
    if arguments.strict:
        if manquantes:
            print()
            _dis(bilan.langue,
                 "MODE STRICT : %d garantie(s) requise(s) non demontree(s) :",
                 len(manquantes))
            for m in manquantes:
                # `manquantes` porte les intitules FRANCAIS, parce que
                # `self.lignes` les stocke ainsi. Ils se traduisent ici,
                # comme a l impression d une ligne de controle.
                print("  - %s" % i18n.traduire(m, bilan.langue))
            # 🔴 CETTE LIGNE ANNONCAIT « (2) » EN DERNIERE POSITION PENDANT QUE
            # LE PROCESSUS RENDAIT 1. Mesure du 2026-11-30 : un dossier ampute
            # d une observation, eprouve SANS `--jwks`, porte a la fois un FAIL
            # (l ancrage) et une garantie requise non demontree (les
            # signatures). Les deux etaient vrais, et la derniere ligne
            # nommait le code que `code_de_sortie` ne rend PAS -- un FAIL
            # l emporte toujours.
            #
            # ⚠ Ce defaut a survecu a ma propre verification des trois
            # branches, parce que je les avais eprouvees avec `--jwks` : le
            # chemin favorable ne porte jamais les deux etats a la fois.
            # L epreuve qui l a trouve est celle qui n a PAS fourni le
            # trousseau.
            if not bilan.compte(FAIL):
                _dis(bilan.langue,
                     "Aucun verdict n a change : seul le code de sortie en tient compte (2).")
        if bilan.compte(FAIL):
            # 🔴 UNE LIGNE RASSURANTE EN DERNIERE POSITION, SUR UN DOSSIER
            # REFUSE. Mesure du 2026-11-30, avec le paquet installe depuis
            # TestPyPI, sur le pack ampute de dix observations :
            #
            #     BILAN : 14 PASS, 1 FAIL, 2 NOT TESTED
            #     Ce dossier ne doit pas etre presente comme verifie.
            #
            #     MODE STRICT : toutes les garanties requises sont demontrees.
            #
            # La phrase etait VRAIE -- les garanties requises ont bien ete
            # eprouvees, et l une d elles a echoue -- et elle etait la
            # DERNIERE LIGNE. Un lecteur qui s arrete a la fin lit l inverse
            # du verdict.
            #
            # ⚠ Le defaut est ANTERIEUR a l ancrage ; l ancrage l a seulement
            # rendu courant, en ajoutant une garantie requise de plus.
            #
            # Le mode strict ne decide que du code de sortie, et un FAIL rend
            # deja 1 : son verdict est donc SANS OBJET ici, et le dire est
            # plus juste que de le taire.
            print()
            _dis(bilan.langue,
                 "MODE STRICT : sans objet -- un controle a ECHOUE, et c est "
                 "lui qui decide du code de sortie (1).")
        elif not manquantes:
            print()
            _dis(bilan.langue,
                 "MODE STRICT : toutes les garanties requises sont demontrees.")

    if arguments.json:
        # Les trois etats restent trois champs distincts : un consommateur qui
        # ne lirait que `pass` et `fail` croirait a une couverture complete.
        rapport = {
            "schema": "neomundi.evidence.verification-report/1",
            "archive": str(arguments.archive),
            "archive_sha256": (
                sha256_fichier(arguments.archive) if arguments.archive.is_file() else None
            ),
            "corpus": str(arguments.corpus) if arguments.corpus else None,
            "controls": [
                {"state": etat, "control": intitule, "detail": detail}
                for etat, intitule, detail in bilan.lignes
            ],
            "counts": {
                "pass": bilan.compte(PASS),
                "fail": bilan.compte(FAIL),
                "not_tested": bilan.compte(NOT_TESTED),
            },
            "verdict": "fail" if bilan.compte(FAIL) else "no_failure",
            "strict": bool(arguments.strict),
            "required_not_demonstrated": manquantes,
            "exit_code": bilan.code_de_sortie(arguments.strict),
            # 🔴 CETTE LISTE AFFIRMAIT UNE CHOSE FAUSSE, DANS UN RAPPORT
            # MACHINE, ET PERSONNE NE L AVAIT VUE.
            #
            # Elle portait, en dur : « authenticity: no signature is verified
            # by this tool ». C etait vrai en 0.2.1, qui n avait aucun
            # Ed25519. C est devenu FAUX en 0.3.0, quand les signatures des
            # items sont arrivees, et personne n a mis la ligne a jour.
            #
            # ⚠ L erreur va dans le sens de la SOUS-ESTIMATION, et elle reste
            # une erreur : un consommateur automatique qui lit ce champ
            # ecartait une garantie que l outil detient reellement -- 248
            # signatures verifiees avec une cle hors de l archive, plus
            # l ancrage de la composition.
            #
            # 🔴 Une liste FIGEE de « ce que nous n etablissons pas » se
            # perime des que l outil gagne une capacite. Celle-ci est donc
            # CALCULEE sur ce que la course a reellement demontre, et elle
            # nomme en plus l EXHAUSTIVITE -- que rien ici n etablit, et qui
            # est la limite la plus souvent lue a l envers.
            "does_not_establish": _ce_qui_n_est_pas_etabli(bilan),
        }
        arguments.json.write_text(
            json.dumps(rapport, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        _dis(bilan.langue, "rapport lisible par machine : %s", arguments.json)

    return bilan.code_de_sortie(arguments.strict)


if __name__ == "__main__":
    sys.exit(main())
