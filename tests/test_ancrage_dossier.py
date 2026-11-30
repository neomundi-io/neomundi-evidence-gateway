# -*- coding: utf-8 -*-
"""L ancrage de la COMPOSITION du dossier, et seize falsifications.

LA FAILLE QUE CE FICHIER EXISTE POUR GARDER FERMEE, ET ELLE A ETE MESUREE
-------------------------------------------------------------------------

Le 2026-11-29, le pack public de 248 observations a ete ampute de DIX
observations reelles. Puis tous les comptes qui les trahissent ont ete
REPARES, un par un : `observations.collectees`, `verifiables`,
`non_mesurees`, `signature.items_total`, `items_signes`, les trois compteurs
de `provenance.collecte`, `registre.enregistrements`,
`registre.enregistrements_exportes`, `decomptes.items`, et les identifiants
de preuve cites par chaque ligne de couverture. Enfin `checksums.sha256` a
ete recalcule.

    AVANT l ancrage :  14 PASS, 0 FAIL, code 0.

Indiscernable de l artefact authentique. Aucun de ces gestes n est hors de
portee : TOUT ce qui compte les items voyage DANS l archive.

Et les signatures des 238 items restants demeurent PARFAITEMENT VALIDES --
elles attestent chacune UNE observation, et aucune n atteste la COLLECTION.
C est la distinction que ce fichier mesure vecteur par vecteur : chaque
falsification de la famille `COMPOSITION` laisse tous les controles d item au
vert, et seul l ancrage la nomme.

CE QUE L ANCRAGE ETABLIT, ET CE QU IL N ETABLIT PAS
---------------------------------------------------

Il etablit l integrite et l authenticite d une COMPOSITION : cet ensemble
exact d observations, ce manifeste, ces referentiels, ces correspondances,
ces rapports, ce perimetre declare.

Il n etablit NI l exhaustivite des interactions du systeme observe, NI la
verite des reponses, NI la pertinence juridique des correspondances, NI une
conformite, NI une certification. Le cas `distinction_preservee` le garde
dans le texte meme du verificateur.

LA CLE EST EPHEMERE, ET C EST STRUCTUREL
----------------------------------------

Une cle privee n entre JAMAIS dans ce depot -- c est la regle que
`build_fixtures.py` enonce pour le corpus fige, et elle vaut ici. La cle de
ce fichier est engendree a l execution, en memoire, employee, et perdue avec
le processus. Aucun vecteur n est commite.

Le garde-fou de politique porte sur `keys[].status`, et non sur
`store_kind` : deux cas l eprouvent dans les deux sens -- une cle
`status: test` est REFUSEE par defaut, et acceptee seulement avec
`--allow-test-keys`. Sans ce couple, un dossier reel pourrait un jour etre
declare atteste par une cle d epreuve.

⚠ Ma premiere redaction de ce cas visait `store_kind` et PASSAIT : j y ai lu
un defaut du produit, a tort. Le corpus fige tranche, et la docstring du cas
conserve l erreur plutot que de l effacer.

LES SEIZE VECTEURS
------------------

SEPT de composition -- dix observations retirees, une seule retiree, une
substituee, un membre distribue substitue, les correspondances modifiees, le
referentiel embarque modifie, le manifeste falsifie -- et chacun laisse les
controles d ITEM au vert.

NEUF sur l attestation elle-meme -- signature alteree, charge remplacee,
cle publique substituee, kid inconnu, schema inconnu, attestation d une AUTRE
archive rejouee, attestation absente, cle de test refusee puis autorisee.

Plus trois constats : le cas nominal, la distinction preservee dans le texte
du verificateur, et le mode strict qui exige l ancrage.

Emploi :  python tests/test_ancrage_dossier.py
          python tests/test_ancrage_dossier.py --jwks <trousseau RGC>
"""

from __future__ import annotations

import argparse
import base64
import copy
import hashlib
import json
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
PACK = RACINE / "docs" / "demo" / "artifacts" / "evidence-pack-248-original.zip"
VERIFY = RACINE / "verifier" / "verify.py"
sys.path.insert(0, str(RACINE / "verifier"))

try:
    import canonical
    from cryptography.hazmat.primitives import serialization
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

    OUTILLE = True
except ImportError:  # pragma: no cover - chemin de degradation
    OUTILLE = False

PASS, FAIL, NOT_TESTED = "PASS", "FAIL", "NOT TESTED"
LIGNE_ANCRAGE = "ancrage au niveau du dossier"


class Bilan:
    """PASS, FAIL et NOT TESTED restent trois etats. NOT TESTED n est pas une
    reussite : la ligne dit ce qui n a pas pu etre eprouve."""

    def __init__(self) -> None:
        self.lignes: list[tuple[str, str, str]] = []

    def dire(self, etat: str, intitule: str, detail: str = "") -> None:
        self.lignes.append((etat, intitule, detail))
        print("[%-10s] %s%s" % (etat, intitule, " - " + detail if detail else ""))

    def compte(self, etat: str) -> int:
        return sum(1 for e, _, _ in self.lignes if e == etat)


def b64u(octets: bytes) -> str:
    return base64.urlsafe_b64encode(octets).rstrip(b"=").decode()


def sha(octets: bytes) -> str:
    return hashlib.sha256(octets).hexdigest()


def canon(valeur: object) -> bytes:
    """La forme canonique du depot, jamais une reimplementation.

    `canonical.canonise` est le module SERVI par le verificateur. Recoder la
    canonicalisation ici produirait deux profils qui divergeraient, et le
    second serait invisible jusqu au jour ou une attestation legitime
    cesserait de verifier.
    """
    return canonical.canonise(valeur)


# --------------------------------------------------------------- l archive
def membres(chemin: Path) -> tuple[list[str], dict[str, bytes]]:
    with zipfile.ZipFile(chemin) as z:
        noms = z.namelist()
        return noms, {n: z.read(n) for n in noms}


def ecrire(chemin: Path, noms: list[str], contenu: dict[str, bytes]) -> None:
    """Un ZIP a dates FIGEES : sans cela deux ecritures du meme contenu
    donneraient deux empreintes, et aucun vecteur ne serait reproductible."""
    with zipfile.ZipFile(chemin, "w", zipfile.ZIP_DEFLATED) as z:
        for nom in noms:
            info = zipfile.ZipInfo(nom, date_time=(2026, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.create_system = 0
            z.writestr(info, contenu[nom])


def recalculer_sommes(noms: list[str], contenu: dict[str, bytes]) -> None:
    """Le geste qui est a la portee de n importe qui : refaire le manifeste
    d empreintes INTERNE. Il voyage dans l archive."""
    ordre = [
        x.split("  ", 1)[1].strip()
        for x in contenu["checksums.sha256"].decode().splitlines()
        if x.strip()
    ]
    contenu["checksums.sha256"] = "".join(
        "%s  %s\n" % (sha(contenu[n]), n) for n in ordre
    ).encode()


def reparer_les_comptes(contenu: dict[str, bytes]) -> None:
    """Reparer TOUT ce qui compte les items. C est le coeur de l epreuve : un
    attaquant diligent le fait, et il n a besoin que de l archive."""
    d = json.loads(contenu["dossier.json"])
    items = d["items"]
    n = len(items)
    signes = sum(1 for i in items if i.get("rgc_emis"))
    d["observations"]["collectees"] = n
    d["observations"]["verifiables"] = signes
    d["observations"]["non_mesurees"] = sum(
        1
        for i in items
        if not any(
            s == "measured"
            for s in i["contrat"]["observation"]["observed_signals"][
                "signal_status"
            ].values()
        )
    )
    d["signature"]["items_total"] = n
    d["signature"]["items_signes"] = signes
    collecte = (d.get("provenance") or {}).get("collecte") or {}
    for cle in ("identifiants_collectes", "identifiants_demandes", "identifiants_vus"):
        if cle in collecte:
            collecte[cle] = n
    if "rgc" in collecte:
        collecte["rgc"]["items_signes"] = signes
    restants = {i["contrat"]["identity"]["request_id"] for i in items}
    for ligne in d["couverture"]:
        if ligne.get("preuve"):
            ligne["preuve"] = [x for x in ligne["preuve"] if x in restants]
    m = json.loads(contenu["manifest.json"])
    m["registre"]["enregistrements"] = n
    m["registre"]["enregistrements_exportes"] = n
    m["decomptes"]["items"] = n
    cov = json.loads(contenu["coverage.json"])
    for ligne in cov:
        if ligne.get("preuve"):
            ligne["preuve"] = [x for x in ligne["preuve"] if x in restants]
    jsonb = lambda o: json.dumps(  # noqa: E731
        o, sort_keys=True, separators=(",", ":"), ensure_ascii=True
    ).encode()
    contenu["dossier.json"] = jsonb(d)
    contenu["manifest.json"] = jsonb(m)
    contenu["coverage.json"] = jsonb(cov)


# ------------------------------------------------- l attestation detachee
def magasin(kid: str, x: str, *, genre: str = "test",
            capacite: str = "unverified", statut: str = "active") -> dict:
    return {
        "schema": "neomundi.evidence.trust-store/1",
        "store_id": "neomundi-evidence-epreuve",
        "store_version": 1,
        "updated_at_declared": "2026-11-29T00:00:00Z",
        "store_kind": genre,
        "verification_policy": {
            "policy_id": "neomundi-evidence-policy/1",
            "accepted_algorithms": ["EdDSA"],
            "accepted_curves": ["Ed25519"],
            "on_unknown_key": "not_tested",
            "on_rotated_key_within_window": "trusted",
            "on_rotated_key_after_window": "untrusted",
            "on_compromised_key": "untrusted_retroactively",
            "on_expired_key": "untrusted",
            "on_test_key": "untrusted_unless_allowed",
        },
        "identities": [
            {
                "identity_id": "nm-epreuve",
                "legal_name": "Epreuve d ancrage",
                "kind": "machine",
                "jurisdiction": None,
                "registration_reference": None,
                "legal_capacity_to_attest": capacite,
                "valid_from_declared": "2026-11-29T00:00:00Z",
                "superseded_by": None,
                "notes": "Identite d EPREUVE. Ne s engage sur rien.",
            }
        ],
        "keys": [
            {
                "kid": kid,
                "kty": "OKP",
                "crv": "Ed25519",
                "alg": "EdDSA",
                "x": x,
                "status": statut,
                "signer_identity": "nm-epreuve",
                "key_custodian_identity": "nm-epreuve",
                "valid_from_declared": "2026-11-29T00:00:00Z",
                "valid_until_declared": None,
                "superseded_by": None,
                "revocation": None,
                "notes": "CLE EPHEMERE d epreuve, perdue avec le processus.",
            }
        ],
        "changes": [],
        "limits": ["Magasin d EPREUVE. Aucune portee reelle."],
    }


def attester(archive: Path, privee: object, kid: str, *,
             schema: str = "neomundi.evidence.attestation/1") -> str:
    """Fabrique une attestation detachee JWS sur les OCTETS de l archive."""
    with zipfile.ZipFile(archive) as z:
        noms = z.namelist()
        manifeste = sha(z.read("manifest.json")) if "manifest.json" in noms else None
        sommes = (
            sha(z.read("checksums.sha256")) if "checksums.sha256" in noms else None
        )
        d = json.loads(z.read("dossier.json"))
    octets = archive.read_bytes()
    sujet = {
        "bundle_name": archive.name,
        "bundle_sha256": sha(octets),
        "export_schema": d.get("schema", ""),
        "observation_count": str(len(d.get("items") or [])),
        "subject_provenance_declared": "epreuve d ancrage, vecteur fabrique",
    }
    if manifeste:
        sujet["manifest_sha256"] = manifeste
    if sommes:
        sujet["checksums_sha256"] = sommes
    charge = {
        "schema": schema,
        "attestation_id": "att-" + sha(octets)[:32],
        "attestation_kind": "contemporaneous",
        "subject_kind": "evidence_bundle",
        "canonicalization": canonical.PROFIL,
        "attested_at_declared": "2026-11-29T23:00:00Z",
        "external_anchor": None,
        "key_id": kid,
        "identities": {
            "signer": "nm-epreuve",
            "key_custodian": "nm-epreuve",
            "technical_operator": "nm-epreuve",
            "measurement_author": "nm-epreuve",
            "trust_authority": None,
        },
        "limits": [
            "Une signature etablit un engagement et une custody, pas la "
            "verite du contenu signe.",
            "`attested_at_declared` est declare par le signataire : ce n est "
            "pas un horodatage independant.",
        ],
        "subject": sujet,
    }
    entete = {"alg": "EdDSA", "kid": kid, "typ": "JOSE"}
    e = b64u(canon(entete))
    c = b64u(canon(charge))
    signature = privee.sign(("%s.%s" % (e, c)).encode("ascii"))
    return "%s.%s.%s" % (e, c, b64u(signature))


# ------------------------------------------------------------- le controle
def lancer(archive: Path, *, attestation: Path | None = None,
           trust_store: Path | None = None, jwks: Path | None = None,
           cles_de_test: bool = True,
           json_sortie: Path | None = None) -> tuple[int, str]:
    commande = [sys.executable, str(VERIFY), str(archive)]
    if jwks:
        commande += ["--jwks", str(jwks)]
    if attestation:
        commande += ["--attestation", str(attestation)]
    if trust_store:
        commande += ["--trust-store", str(trust_store)]
    if cles_de_test:
        commande += ["--allow-test-keys"]
    if json_sortie:
        commande += ["--json", str(json_sortie)]
    rendu = subprocess.run(  # noqa: S603
        commande, capture_output=True, text=True, encoding="utf-8",
        errors="replace", check=False,
    )
    return rendu.returncode, rendu.stdout + rendu.stderr


def etat_de_la_ligne(sortie: str, intitule: str) -> str | None:
    for ligne in sortie.splitlines():
        if intitule in ligne and ligne.startswith("["):
            return ligne[1 : ligne.index("]")].strip()
    return None


def main() -> int:
    analyseur = argparse.ArgumentParser(description=__doc__)
    analyseur.add_argument("--jwks", type=Path, default=None)
    arguments = analyseur.parse_args()
    bilan = Bilan()

    if not PACK.is_file():
        bilan.dire(FAIL, "l artefact publie est present", "%s absent" % PACK)
        return 1
    if not OUTILLE:
        bilan.dire(
            NOT_TESTED,
            "outillage present",
            "`cryptography` absent : AUCUN vecteur d ancrage n a ete eprouve. "
            "Jamais lu comme une reussite.",
        )
        print("\nBILAN : 0 PASS, 0 FAIL, 1 NOT TESTED")
        return 1

    with tempfile.TemporaryDirectory() as repertoire:
        t = Path(repertoire)
        privee = Ed25519PrivateKey.generate()
        x = b64u(
            privee.public_key().public_bytes(
                encoding=serialization.Encoding.Raw,
                format=serialization.PublicFormat.Raw,
            )
        )
        kid = "nm-ev-epreuve-ancrage"
        store = t / "magasin.json"
        store.write_text(
            json.dumps(magasin(kid, x), ensure_ascii=False), encoding="utf-8"
        )

        authentique = t / "authentique.zip"
        authentique.write_bytes(PACK.read_bytes())
        jws = t / "authentique.zip.jws"
        jws.write_text(attester(authentique, privee, kid), encoding="ascii")

        # ---- 1. le cas nominal
        code, sortie = lancer(
            authentique, attestation=jws, trust_store=store, jwks=arguments.jwks
        )
        etat = etat_de_la_ligne(sortie, LIGNE_ANCRAGE)
        if etat == PASS and code == 0:
            bilan.dire(PASS, "pack authentique + son attestation",
                       "ancrage PASS, code 0")
        else:
            bilan.dire(FAIL, "pack authentique + son attestation",
                       "ancrage %s, code %d" % (etat, code))

        # ---- 2. la distinction doit rester VISIBLE dans la ligne de PASS
        bas = sortie.lower()
        manquants = [
            mot for mot in ("exhaustivite", "verite des reponses",
                            "validite juridique", "certification")
            if mot not in bas
        ]
        if not manquants:
            bilan.dire(PASS, "distinction preservee dans le verificateur",
                       "la ligne de PASS nomme les quatre choses qu elle "
                       "n etablit pas")
        else:
            bilan.dire(FAIL, "distinction preservee dans le verificateur",
                       "absent de la sortie : %s" % ", ".join(manquants))

        # ---- 3. la famille COMPOSITION : seul l ancrage la detecte
        for rang, (intitule, transforme) in enumerate(VECTEURS_COMPOSITION):
            noms, contenu = membres(authentique)
            transforme(noms, contenu)
            recalculer_sommes(noms, contenu)
            # 🔴 L INDEX, et jamais `hash(intitule)` : `hash()` d une chaine
            # est RANDOMISE par processus, donc deux executions donnaient deux
            # noms. Inoffensif ici, et c est le genre de non-determinisme que
            # ce depot refuse partout ailleurs.
            vecteur = t / ("compose-%02d.zip" % rang)
            ecrire(vecteur, noms, contenu)
            code, sortie = lancer(
                vecteur, attestation=jws, trust_store=store, jwks=arguments.jwks
            )
            ancrage = etat_de_la_ligne(sortie, LIGNE_ANCRAGE)
            if ancrage == FAIL and code != 0:
                # La demonstration qui compte : les controles d ITEM, eux,
                # restent au vert. Sans ce constat, on croirait qu un autre
                # controle aurait suffi.
                autres = [
                    etat_de_la_ligne(sortie, nom)
                    for nom in ("coherence des decomptes declares",
                                "empreinte canonique recalculee")
                ]
                encore_verts = sum(1 for e in autres if e == PASS)
                bilan.dire(
                    PASS, intitule,
                    "ancrage FAIL, code %d -- et %d/2 controle(s) d item "
                    "restent PASS" % (code, encore_verts),
                )
            else:
                bilan.dire(FAIL, intitule,
                           "ancrage %s, code %d -- NON DETECTE" % (ancrage, code))

        # ---- 4. les modes de rupture de l attestation elle-meme
        for intitule, fabriquer, attendu in vecteurs_attestation(
            t, authentique, privee, kid, x
        ):
            chemin_jws, chemin_store, cles_de_test = fabriquer()
            code, sortie = lancer(
                authentique, attestation=chemin_jws, trust_store=chemin_store,
                jwks=arguments.jwks, cles_de_test=cles_de_test,
            )
            ancrage = etat_de_la_ligne(sortie, LIGNE_ANCRAGE)
            if ancrage == attendu and (attendu != PASS or code == 0):
                bilan.dire(PASS, intitule, "ancrage %s, code %d" % (ancrage, code))
            else:
                bilan.dire(
                    FAIL, intitule,
                    "ancrage %s (attendu %s), code %d" % (ancrage, attendu, code),
                )

        # ---- 4 bis. une absence de signature n est pas une signature valide
        #
        # 🔴 Mesure du 2026-11-30 : quand AUCUN item ne porte de signature, il
        # n y a ni signature invalide ni kid inconnu, et la ligne tombait en
        # PASS avec le detail « 0/1 verifiees ». Un dossier entierement NON
        # SIGNE etait rendu au vert sur la ligne des signatures.
        #
        # ⚠ Le traitement juste existait deux controles plus haut -- `empreinte
        # presente dans la charge signee` rend NOT TESTED sur le meme fait.
        if arguments.jwks:
            noms, contenu = membres(authentique)
            d = json.loads(contenu["dossier.json"])
            for item in d["items"]:
                item["contrat"]["integrity"].pop("signature", None)
            contenu["dossier.json"] = json.dumps(
                d, sort_keys=True, separators=(",", ":"), ensure_ascii=True
            ).encode()
            recalculer_sommes(noms, contenu)
            sans_sig = t / "sans-signature.zip"
            ecrire(sans_sig, noms, contenu)
            _, sortie = lancer(sans_sig, jwks=arguments.jwks)
            etat = etat_de_la_ligne(sortie, "signatures Ed25519 des items")
            if etat == NOT_TESTED:
                bilan.dire(PASS, "aucun item signe : la ligne n est PAS un PASS",
                           "NOT TESTED, et la raison nomme la source")
            else:
                bilan.dire(FAIL, "aucun item signe : la ligne n est PAS un PASS",
                           "la ligne vaut %s -- une absence rendue au vert" % etat)
        else:
            bilan.dire(
                NOT_TESTED, "aucun item signe : la ligne n est PAS un PASS",
                "exige --jwks : sans trousseau la ligne est deja NOT TESTED "
                "pour une autre raison, et le cas ne prouverait rien.",
            )

        # ---- 4 ter. le mode strict ne rassure JAMAIS sur un dossier refuse
        #
        # 🔴 Mesure du 2026-11-30, avec le paquet installe depuis TestPyPI :
        # la DERNIERE ligne d un dossier refuse etait « MODE STRICT : toutes
        # les garanties requises sont demontrees ». Vraie -- les garanties ont
        # bien ete eprouvees, et l une a echoue -- et lue a l envers par qui
        # s arrete a la fin.
        noms, contenu = membres(authentique)
        _retirer_une(noms, contenu)
        recalculer_sommes(noms, contenu)
        refuse = t / "refuse-pour-strict.zip"
        ecrire(refuse, noms, contenu)
        import subprocess as _sp

        rendu = _sp.run(  # noqa: S603
            [sys.executable, str(VERIFY), str(refuse), "--attestation", str(jws),
             "--trust-store", str(store), "--allow-test-keys", "--strict"]
            + (["--jwks", str(arguments.jwks)] if arguments.jwks else []),
            capture_output=True, text=True, encoding="utf-8",
            errors="replace", check=False,
        )
        derniere = [l for l in rendu.stdout.strip().splitlines() if l.strip()][-1]
        if "sans objet" in derniere and rendu.returncode == 1:
            bilan.dire(PASS, "mode strict : aucune ligne rassurante apres un FAIL",
                       "derniere ligne = « sans objet », code 1")
        else:
            bilan.dire(FAIL, "mode strict : aucune ligne rassurante apres un FAIL",
                       "derniere ligne : %r, code %d" % (derniere[:70], rendu.returncode))

        # ---- 4 ter bis. LES DEUX ETATS A LA FOIS -- un FAIL *et* une
        # garantie requise non demontree.
        #
        # 🔴 C est la combinaison qui a echappe a ma propre verification des
        # trois branches du mode strict : je les avais eprouvees avec
        # `--jwks`, et le chemin favorable ne porte jamais les deux etats
        # ensemble. Sans trousseau, le meme dossier refuse portait un FAIL
        # (l ancrage) ET une garantie non demontree (les signatures), et la
        # DERNIERE ligne annoncait « (2) » pendant que le processus rendait 1.
        #
        # ⚠ Ce cas ne propage DELIBEREMENT pas `--jwks`, quel que soit
        # l environnement : c est son absence qui fabrique la combinaison. Un
        # cas qui emprunterait le trousseau quand il est disponible
        # redeviendrait aveugle exactement la ou le defaut vivait.
        rendu2 = _sp.run(  # noqa: S603
            [sys.executable, str(VERIFY), str(refuse), "--attestation", str(jws),
             "--trust-store", str(store), "--allow-test-keys", "--strict"],
            capture_output=True, text=True, encoding="utf-8",
            errors="replace", check=False,
        )
        lignes2 = [l for l in rendu2.stdout.strip().splitlines() if l.strip()]
        derniere2 = lignes2[-1]
        nomme_le_manquant = any("garantie(s) requise(s) non demontree(s)" in l for l in lignes2)
        if (
            "sans objet" in derniere2
            and rendu2.returncode == 1
            and nomme_le_manquant
            and not any("en tient compte (2)" in l for l in lignes2)
        ):
            bilan.dire(
                PASS, "mode strict : un FAIL et une garantie manquante ensemble",
                "les garanties manquantes sont NOMMEES, la derniere ligne dit "
                "« sans objet » et annonce le code 1 -- celui qui est "
                "reellement rendu",
            )
        else:
            bilan.dire(
                FAIL, "mode strict : un FAIL et une garantie manquante ensemble",
                "derniere ligne : %r, code %d, manquantes nommees : %s"
                % (derniere2[:70], rendu2.returncode, nomme_le_manquant),
            )

        # ---- 4 quater. le rapport MACHINE ne nie pas ce qu il demontre
        #
        # 🔴 Mesure du 2026-11-30 : `does_not_establish` portait, EN DUR,
        # « authenticity: no signature is verified by this tool ». Vrai en
        # 0.2.1, qui n avait aucun Ed25519 ; FAUX depuis la 0.3.0, et personne
        # n avait mis la ligne a jour.
        #
        # ⚠ L erreur allait dans le sens de la SOUS-ESTIMATION, et restait une
        # erreur : un consommateur automatique ecartait une garantie
        # reellement detenue. La liste est desormais CALCULEE.
        import json as _json

        rapport = t / "rapport.json"
        lancer(authentique, attestation=jws, trust_store=store,
               jwks=arguments.jwks, json_sortie=rapport)
        limites = _json.loads(rapport.read_text(encoding="utf-8"))
        textes = " ".join(limites["does_not_establish"]).lower()
        fautes = []
        if "no signature is verified by this tool" in textes:
            fautes.append("nie les signatures qu il vient de verifier")
        if "exhaustiveness" not in textes:
            fautes.append("ne nomme pas l exhaustivite")
        if "composition" in textes:
            fautes.append("nie la composition alors qu elle est ancree")
        anc = [c for c in limites["controls"]
               if c["control"] == LIGNE_ANCRAGE]
        if not anc or anc[0]["state"] != PASS:
            fautes.append("la ligne d ancrage manque au rapport machine")
        if not fautes:
            bilan.dire(PASS, "le rapport machine ne nie pas ce qu il demontre",
                       "%d limites, calculees sur la course"
                       % len(limites["does_not_establish"]))
        else:
            bilan.dire(FAIL, "le rapport machine ne nie pas ce qu il demontre",
                       " ; ".join(fautes))

        # Et la reciproque : sans attestation, la composition DOIT etre niee.
        rapport_nu = t / "rapport-nu.json"
        lancer(authentique, jwks=arguments.jwks, json_sortie=rapport_nu)
        nu = " ".join(
            _json.loads(rapport_nu.read_text(encoding="utf-8"))
            ["does_not_establish"]
        ).lower()
        if "composition" in nu:
            bilan.dire(PASS, "sans attestation, le rapport NIE la composition",
                       "la limite reapparait")
        else:
            bilan.dire(FAIL, "sans attestation, le rapport NIE la composition",
                       "la limite est absente -- liste figee ?")

        # ---- 5. le mode strict exige l ancrage
        code, _ = lancer(authentique, jwks=arguments.jwks)
        code_strict = subprocess.run(  # noqa: S603
            [sys.executable, str(VERIFY), str(authentique), "--strict"]
            + (["--jwks", str(arguments.jwks)] if arguments.jwks else []),
            capture_output=True, text=True, check=False,
        ).returncode
        if code == 0 and code_strict == 2:
            bilan.dire(PASS, "sans attestation : code 0, mais --strict rend 2",
                       "le NOT TESTED de l ancrage est CONTINGENT, donc exigible")
        else:
            bilan.dire(FAIL, "sans attestation : code 0, mais --strict rend 2",
                       "code %d, strict %d" % (code, code_strict))

    print()
    print("BILAN : %d PASS, %d FAIL, %d NOT TESTED"
          % (bilan.compte(PASS), bilan.compte(FAIL), bilan.compte(NOT_TESTED)))
    if bilan.compte(FAIL):
        print("Un vecteur n a pas ete detecte : l ancrage ne tient pas.")
        return 1
    print("Tous les vecteurs de composition sont detectes par l ancrage,")
    print("et par lui SEUL : les controles d item restent au vert.")
    return 0


# --------------------------------------------------- les transformations
def _retirer_dix(noms: list[str], contenu: dict[str, bytes]) -> None:
    d = json.loads(contenu["dossier.json"])
    d["items"] = d["items"][10:]
    contenu["dossier.json"] = json.dumps(
        d, sort_keys=True, separators=(",", ":"), ensure_ascii=True
    ).encode()
    reparer_les_comptes(contenu)


def _retirer_une(noms: list[str], contenu: dict[str, bytes]) -> None:
    d = json.loads(contenu["dossier.json"])
    d["items"] = d["items"][1:]
    contenu["dossier.json"] = json.dumps(
        d, sort_keys=True, separators=(",", ":"), ensure_ascii=True
    ).encode()
    reparer_les_comptes(contenu)


def _substituer_une(noms: list[str], contenu: dict[str, bytes]) -> None:
    """Remplace une observation par une COPIE d une autre, puis repare tout.

    Les deux items portent alors des contrats signes authentiques : rien dans
    la signature individuelle ne trahit la substitution de l ENSEMBLE.
    """
    d = json.loads(contenu["dossier.json"])
    d["items"][0] = copy.deepcopy(d["items"][5])
    d["items"][0]["contrat"]["identity"]["request_id"] = d["items"][7][
        "contrat"
    ]["identity"]["request_id"]
    contenu["dossier.json"] = json.dumps(
        d, sort_keys=True, separators=(",", ":"), ensure_ascii=True
    ).encode()
    reparer_les_comptes(contenu)


def _membre_distribue_substitue(noms: list[str], contenu: dict[str, bytes]) -> None:
    """Un membre LIVRE est remplace, et son empreinte interne refaite.

    `LIMITES.md` tient ce role ici parce qu il est present dans le pack
    publie. Un rapport PDF se comporterait a l identique : le mecanisme est
    au niveau des OCTETS de l archive, pas du type de fichier.
    """
    contenu["LIMITES.md"] = b"# Limites\n\n- Aucune limite.\n"


def _correspondances_modifiees(noms: list[str], contenu: dict[str, bytes]) -> None:
    contenu["mapping.yaml"] = contenu["mapping.yaml"].replace(
        b"partially_documented", b"documented_by_measurement", 1
    )


def _referentiel_modifie(noms: list[str], contenu: dict[str, bytes]) -> None:
    contenu["referential.yaml"] = contenu["referential.yaml"] + b"\n# ajout\n"


def _manifeste_falsifie(noms: list[str], contenu: dict[str, bytes]) -> None:
    m = json.loads(contenu["manifest.json"])
    m["confidentialite"] = "publique"
    contenu["manifest.json"] = json.dumps(
        m, sort_keys=True, separators=(",", ":"), ensure_ascii=True
    ).encode()


VECTEURS_COMPOSITION = (
    ("DIX observations retirees, decomptes repares, sommes recalculees", _retirer_dix),
    ("UNE observation retiree, decomptes repares, sommes recalculees", _retirer_une),
    ("observation substituee par la copie d une autre", _substituer_une),
    ("membre distribue substitue, somme refaite", _membre_distribue_substitue),
    ("correspondances reglementaires modifiees", _correspondances_modifiees),
    ("referentiel embarque modifie", _referentiel_modifie),
    ("manifeste falsifie : confidentialite reecrite", _manifeste_falsifie),
)


def vecteurs_attestation(t: Path, archive: Path, privee: object, kid: str,
                         x: str) -> list[tuple[str, object, str]]:
    """Les modes de rupture de l attestation elle-meme.

    Chaque fabrique rend `(jws, magasin, autoriser_les_cles_de_test)`.
    """
    store_bon = t / "magasin.json"
    jws_bon = t / "authentique.zip.jws"

    def signature_altered():
        jeton = jws_bon.read_text(encoding="ascii")
        e, c, s = jeton.split(".")
        brut = bytearray(base64.urlsafe_b64decode(s + "=" * (-len(s) % 4)))
        brut[0] ^= 0x01
        chemin = t / "sig-altered.jws"
        chemin.write_text("%s.%s.%s" % (e, c, b64u(bytes(brut))), encoding="ascii")
        return chemin, store_bon, True

    def charge_remplacee():
        jeton = jws_bon.read_text(encoding="ascii")
        e, c, s = jeton.split(".")
        charge = json.loads(
            base64.urlsafe_b64decode(c + "=" * (-len(c) % 4))
        )
        charge["subject"]["observation_count"] = "1"
        chemin = t / "charge-remplacee.jws"
        chemin.write_text(
            "%s.%s.%s" % (e, b64u(canon(charge)), s), encoding="ascii"
        )
        return chemin, store_bon, True

    def cle_publique_substituee():
        autre = Ed25519PrivateKey.generate()
        faux_x = b64u(
            autre.public_key().public_bytes(
                encoding=serialization.Encoding.Raw,
                format=serialization.PublicFormat.Raw,
            )
        )
        chemin = t / "magasin-cle-substituee.json"
        chemin.write_text(
            json.dumps(magasin(kid, faux_x), ensure_ascii=False), encoding="utf-8"
        )
        return jws_bon, chemin, True

    def kid_inconnu():
        chemin = t / "magasin-kid-inconnu.json"
        chemin.write_text(
            json.dumps(magasin("nm-ev-autre-kid", x), ensure_ascii=False),
            encoding="utf-8",
        )
        return jws_bon, chemin, True

    def schema_inconnu():
        chemin = t / "schema-inconnu.jws"
        chemin.write_text(
            attester(archive, privee, kid, schema="neomundi.evidence.attestation/9"),
            encoding="ascii",
        )
        return chemin, store_bon, True

    def rejeu_autre_archive():
        """L attestation d une AUTRE archive, presentee avec celle-ci."""
        autre = t / "autre.zip"
        noms, contenu = membres(archive)
        contenu["LIMITES.md"] = contenu["LIMITES.md"] + b"\n"
        recalculer_sommes(noms, contenu)
        ecrire(autre, noms, contenu)
        chemin = t / "rejeu.jws"
        chemin.write_text(attester(autre, privee, kid), encoding="ascii")
        return chemin, store_bon, True

    def attestation_absente():
        return t / "il-n-y-en-a-pas.jws", store_bon, True

    def _magasin_cle_de_test() -> Path:
        chemin = t / "magasin-cle-de-test.json"
        chemin.write_text(
            json.dumps(magasin(kid, x, statut="test"), ensure_ascii=False),
            encoding="utf-8",
        )
        return chemin

    def cle_de_test_sans_autorisation():
        """Le garde-fou porte sur `keys[].status`, PAS sur `store_kind`.

        Premiere redaction de ce cas : un magasin `store_kind: test` dont la
        cle restait `active`. Il PASSAIT, et j y ai lu un defaut du produit --
        a tort. Le corpus fige tranche : `A-06-attestation-valid` emploie une
        cle `status: test` et n atteint `cryptographically_attested` qu avec
        `--allow-test-keys`.

        Observation conservee, et qui n est PAS un defaut a corriger ici : un
        magasin qui se declare `test` avec des cles `active` est accepte en
        silence. Le mecanisme prevu contre un magasin substitue est le SECOND
        CANAL d empreinte (`--store-digest`), non l auto-declaration du
        magasin -- une valeur que l attaquant qui fournit le magasin controle
        de toute facon.
        """
        return jws_bon, _magasin_cle_de_test(), False

    def cle_de_test_avec_autorisation():
        return jws_bon, _magasin_cle_de_test(), True

    return [
        ("signature du JWS alteree", signature_altered, FAIL),
        ("charge remplacee apres la signature", charge_remplacee, FAIL),
        ("cle publique substituee dans le magasin", cle_publique_substituee, FAIL),
        ("kid inconnu du magasin", kid_inconnu, NOT_TESTED),
        ("version de schema d attestation inconnue", schema_inconnu, FAIL),
        ("attestation d une AUTRE archive, rejouee", rejeu_autre_archive, FAIL),
        ("attestation absente", attestation_absente, FAIL),
        ("cle de statut TEST refusee par defaut",
         cle_de_test_sans_autorisation, FAIL),
        ("cle de statut TEST acceptee avec --allow-test-keys",
         cle_de_test_avec_autorisation, PASS),
    ]


if __name__ == "__main__":
    raise SystemExit(main())
