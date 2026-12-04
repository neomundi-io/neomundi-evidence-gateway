"""Le generateur de donnees publiques ne doit laisser passer AUCUN champ
hors liste blanche -- et doit laisser passer TOUT le reste intact.

CE QUE CE FICHIER VERROUILLE

tools/generate_public_data.py transforme les sources PRIVEES
(neomundi-capability-registry) en projections PUBLIQUES
(docs/data/topologies.json, docs/data/capabilities.json). Une liste blanche
qui oublie un champ sensible fuite en silence ; une liste blanche trop etroite
appauvrit la page sans qu on le remarque. Ce fichier eprouve les deux sens.

    python tests/test_generation_publique.py
"""

from __future__ import annotations

import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "tools"))

import generate_public_data as gpd  # noqa: E402

BILAN: list[tuple[str, str, str]] = []


def _dire(etat: str, intitule: str, detail: str = "") -> None:
    BILAN.append((etat, intitule, detail))


# Un echantillon REEL, de forme identique a ce que porte
# neomundi-capability-registry le 2026-12-04 -- pas une forme inventee.
TOPOLOGIE_SOURCE = {
    "id": "TOPO-N8N-HTTP-REQUEST-USAGE-FOURNISSEUR",
    "libelle": "Noeud NeoMundi en aval d un HTTP Request",
    "integration": "n8n",
    "execution": {
        "architecture": "noeud communautaire npm",
        "ou_tourne_le_code": "dans le processus n8n",
        "point_d_accroche": "l item d entree du noeud NeoMundi",
        "runtime": "node",
    },
    "versions": {
        "version_de_mesure_servie": "3.5.0",
        "environnement_de_l_epreuve": "Node 24.22.1 sur Windows, provider ollama llama3.2:3b sur 127.0.0.1",
        "transport": "le transport compile du connecteur",
    },
    "donnees": [
        {"champ": "token_count", "origine": "fournisseur", "provenance": "publiee_par_le_fournisseur",
         "disponibilite": "selon_la_route", "unite": "jetons", "note": "lu dans usage"}
    ],
    "mesure": {"mesure": ["token_count"], "non_mesure": [], "refus_nommes": []},
    "etat_de_qualification": {
        "etat": "demontre", "niveau_de_preuve": "e2",
        "perimetre": "quatre observations", "ne_signifie_pas": "pas un echantillon",
    },
    "preuves": {
        "generation": "demontre", "persistance": "demontre", "relecture": "demontre",
        "integrite": "demontre", "authenticite": "non_teste", "verification_autonome": "non_teste",
        "note": "",
    },
    "limites": ["une seule route eprouvee"],
    "extensions": [],
    "references": {
        "role": "exerce",
        "capacites": ["CAP-MES-SIGNAL-STABILITE"],
        "documents": ["neomundi-technical-architecture:architecture/UN_DOCUMENT_PRIVE.md"],
    },
}

CAPACITE_SOURCE = {
    "id": "CAP-MES-SIGNAL-STABILITE",
    "libelle": "Mesurer la stabilite d une reponse d IA observee",
    "domaine": "moteur_de_mesure",
    "composant": "govern-v3, evaluateurs",
    "voie_de_production": "moteur_de_mesure",
    "sait_faire": "Produire un score de stabilite pour une reponse observee.",
    "donnees_exploitees": "une execution instrumentee",
    "resultats": "observation.observed_signals.stability_score",
    "preuves_produites": "champ du contrat RGC",
    "qualification": "qualifie_sur_contrat_servi",
    "automatisation": "automatique",
    "dependances": ["une instrumentation en place cote client"],
    "temoins": [{"type": "contrat_servi", "fichier": "contrats/rgc-0.1.0.servi.json"}],
    "limites": ["ce n est pas une mesure d exactitude"],
}

CHAMPS_SENSIBLES_TOPOLOGIE = ("environnement_de_l_epreuve",)
CHAMPS_SENSIBLES_CAPACITE = ("composant", "voie_de_production", "resultats", "preuves_produites", "temoins")


def controle_topologie_exclut_les_champs_sensibles() -> None:
    projete = gpd.project_topology(TOPOLOGIE_SOURCE)
    brut = str(projete)
    fautes = [c for c in CHAMPS_SENSIBLES_TOPOLOGIE if c in brut] \
        + (["references.documents"] if "documents" in projete.get("references", {}) or "UN_DOCUMENT_PRIVE" in brut else [])
    if "127.0.0.1" in brut:
        fautes.append("adresse IP privee")
    _dire("FAIL" if fautes else "PASS",
          "la topologie publique n expose ni l environnement de l epreuve ni les documents prives",
          f"{fautes}" if fautes else "0 champ sensible")


def controle_topologie_conserve_le_reste() -> None:
    projete = gpd.project_topology(TOPOLOGIE_SOURCE)
    attendus = ["id", "libelle", "integration", "etat_de_qualification", "limites", "preuves", "mesure"]
    manquants = [c for c in attendus if c not in projete]
    bon_etat = projete.get("etat_de_qualification", {}).get("etat") == "demontre"
    bonne_version = projete.get("versions", {}).get("version_de_mesure_servie") == "3.5.0"
    souci = manquants + ([] if bon_etat else ["etat de qualification perdu"]) \
        + ([] if bonne_version else ["version de mesure perdue"])
    _dire("FAIL" if souci else "PASS",
          "la topologie publique garde l etat de qualification et toute l honnetete qui l accompagne",
          f"{souci}" if souci else "tous les champs attendus presents, intacts")


def controle_capacite_exclut_les_champs_internes() -> None:
    projete = gpd.project_capability(CAPACITE_SOURCE)
    fautes = [c for c in CHAMPS_SENSIBLES_CAPACITE if c in projete]
    _dire("FAIL" if fautes else "PASS",
          "la capacite publique n expose ni temoin interne ni composant ni routage de production",
          f"{fautes}" if fautes else "0 champ interne")


def controle_capacite_conserve_le_reste() -> None:
    projete = gpd.project_capability(CAPACITE_SOURCE)
    attendus = ["id", "libelle", "domaine", "sait_faire", "qualification", "automatisation", "limites"]
    manquants = [c for c in attendus if c not in projete]
    _dire("FAIL" if manquants else "PASS",
          "la capacite publique garde sa description, son domaine et ses limites",
          f"{manquants}" if manquants else "tous les champs attendus presents")


def controle_non_qualifie_declare_et_non_compte() -> None:
    src = {
        "schema_version": 1, "registre_version": "test",
        "capacites": [CAPACITE_SOURCE, {**CAPACITE_SOURCE, "id": "CAP-X", "qualification": "non_qualifie"}],
    }
    import json
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp) / "capacites.json"
        p.write_text(json.dumps(src), encoding="utf-8")
        topo_src_min = {"schema_version": 1, "matrice_version": "test", "topologies": [TOPOLOGIE_SOURCE]}
        tp = Path(tmp) / "topologies.json"
        tp.write_text(json.dumps(topo_src_min), encoding="utf-8")
        topo_doc, cap_doc = gpd.build(tp, p, "2026-12-04")
    ok = (cap_doc["decomptes"]["declarees"] == 2 and cap_doc["decomptes"]["comptabilisees"] == 1)
    _dire("PASS" if ok else "FAIL",
          "une capacite non_qualifie reste DECLAREE mais sort du decompte COMPTABILISE",
          f"declarees={cap_doc['decomptes']['declarees']} comptabilisees={cap_doc['decomptes']['comptabilisees']}")


def main() -> int:
    controle_topologie_exclut_les_champs_sensibles()
    controle_topologie_conserve_le_reste()
    controle_capacite_exclut_les_champs_internes()
    controle_capacite_conserve_le_reste()
    controle_non_qualifie_declare_et_non_compte()

    for etat, intitule, detail in BILAN:
        print(f"[{etat}] {intitule}" + (f" -- {detail}" if detail else ""))
    reussis = sum(1 for e, _, _ in BILAN if e == "PASS")
    echoues = sum(1 for e, _, _ in BILAN if e == "FAIL")
    print(f"\nBILAN : {reussis} PASS, {echoues} FAIL")
    return 1 if echoues else 0


if __name__ == "__main__":
    sys.exit(main())
