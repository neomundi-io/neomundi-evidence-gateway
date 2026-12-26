#!/usr/bin/env python3
"""Project private source JSON into the public, allow-listed data files
served by this site under ``docs/data/``.

🔴 This is a PURE PROJECTION. It builds, joins and publishes nothing new: the
topologies and capabilities it reads already exist, qualified, in
``neomundi-capability-registry`` (private). It does not recompute a single
qualification state, score or count — it keeps or drops fields, verbatim.

🔴 WHY AN ALLOW-LIST AND NOT AN EXCLUDE-LIST. An exclude-list leaks the next
field someone adds upstream without anyone noticing. An allow-list fails
closed: a new private field stays private until a human adds it here on
purpose. This is the same asymmetry the publication contract itself requires
for its own ``publiable`` block — see
``neomundi-evidence-coverage/contrat-publication/neomundi.publication-1.contrat.json``.

What is deliberately NOT carried over, and why:
  - ``versions.environnement_de_l_epreuve`` (topologies) — names a specific
    local host, a local IP address and a specific local model. It describes
    HOW a probe was run on someone's workstation, not what NeoMundi can do.
  - ``references.documents`` (topologies) — cites paths inside PRIVATE repos
    by path. A public reader cannot open them, and citing an unreachable path
    reads as a broken promise rather than a limitation.
  - ``temoins`` / ``preuves_produites`` / ``composant`` / ``voie_de_production``
    (capabilities) — internal witness pointers, service names and production
    routing. None of this helps a public reader judge the capability; all of
    it is free information about internal architecture.

Usage:
    python tools/generate_public_data.py \
        --topologies <path/to/private/topologies.json> \
        --capacites  <path/to/private/capacites.json> \
        --generated-on 2026-12-04 \
        --out-dir docs/data

🔴 ``--generated-on`` is REQUIRED and is never read from the clock. A script
that stamped `date.today()` would make two runs on two different days of the
same input produce two different outputs — which breaks the one property
this tool is supposed to guarantee: the same input yields the same, diffable
output. See [[la-date-d-un-constat-se-declare-jamais-l-horloge]].
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# --------------------------------------------------------------------------
# The allow-lists. Nothing outside these keys survives the projection.
# --------------------------------------------------------------------------

TOPOLOGY_EXECUTION_FIELDS = ("architecture", "ou_tourne_le_code", "point_d_accroche", "runtime")
TOPOLOGY_VERSION_FIELDS = ("version_de_mesure_servie",)  # environnement_de_l_epreuve excluded
TOPOLOGY_DONNEE_FIELDS = ("champ", "origine", "provenance", "disponibilite", "unite", "note")
TOPOLOGY_MESURE_FIELDS = ("mesure", "non_mesure", "refus_nommes")
TOPOLOGY_ETAT_FIELDS = ("etat", "niveau_de_preuve", "perimetre", "ne_signifie_pas")
TOPOLOGY_PREUVES_FIELDS = (
    "generation", "persistance", "relecture", "integrite", "authenticite",
    "verification_autonome", "note",
)
TOPOLOGY_TOP_FIELDS = (
    "id", "libelle", "integration", "execution", "versions", "donnees",
    "mesure", "etat_de_qualification", "preuves", "limites", "extensions",
)
# references.documents excluded: cites paths inside private repos.
TOPOLOGY_REFERENCE_FIELDS = ("role", "capacites")

CAPABILITY_FIELDS = (
    "id", "libelle", "domaine", "sait_faire", "qualification",
    "automatisation", "limites", "dependances",
)


# --------------------------------------------------------------------------
# 🔴 THE FREE-TEXT GUARD. The allow-list keeps a FIELD; it says nothing about
# what that field CONTAINS. `limites` is allow-listed and carries prose
# written for an internal reader — and that is how, on 2026-12-26, the public
# site came to publish an internal defect identifier, a production table name,
# a row count of client content, and an API route with its authentication
# tier. None of it was a leak of a secret; all of it was a leak of AUDIENCE.
#
# So free text gets the same asymmetry as the field list: anything matching a
# forbidden pattern FAILS THE GENERATION unless a human has written, here, the
# public phrasing that replaces it. Fail closed, never strip silently — a
# silently stripped limit would publish a capability without its boundary,
# which is worse than publishing nothing.
# --------------------------------------------------------------------------

MOTIFS_INTERDITS = (
    (r"\b(EVPACK|APIREM|SEC-API|DEVREL|TEAM|ARCH-MAITRE|COV|KASRE)-[A-Z0-9-]*\d", "identifiant de defaut ou de decision interne"),
    (r"\bgovernance_logs\b|\busage_events\b|\bapi_keys\b", "nom de table de production"),
    (r"\bnode_modules\b|(?<![\w/])tests?/[a-z_]+\.py|(?<![\w/])tools/[a-z_]+\.py", "chemin de code interne"),
    (r"/v1/[a-z/-]+\b.{0,40}\bJWT\b|\bJWT\b.{0,40}/v1/[a-z/-]+", "route d API associee a son palier d authentification"),
    (r"\b\d[\d  ]{3,}\s*lignes?\b.{0,60}contenu client", "volumetrie de contenu client"),
    (r"\bOuvert\.|\bOUVERT\b", "statut de suivi interne"),
    (r"\b(Windows|Linux|macOS)\b|\bNode \d+\.\d+|\bPython 3\.\d+", "systeme ou execution du poste de sonde"),
)

# Reformulations publiques, ecrites une fois et relues. Clé : (id, index).
# 🔴 Chacune garde la LIMITE et perd la mecanique interne. Une limite qui
# disparaitrait ici serait une regression, pas une correction.
LIMITES_PUBLIQUES: dict[tuple[str, int], str] = {
    ("CAP-MES-ABSENCE-PAR-SIGNAL", 0):
        "\U0001f534 C est la propriete la plus distinctive du dispositif, et elle est tenue par le contrat "
        "d interface plutot que par l absence d exception : un ecart a deja ete constate en exploitation et "
        "corrige. L etat de chaque signal se lit dans la reponse, jamais par deduction.",
    ("CAP-MES-AGREGAT-INVARIANT-AU-DECOUPAGE", 0):
        "\U0001f534 Deux echelles d agregat ont coexiste par le passe sans se declarer. Un dossier qui "
        "melangerait des observations produites sous des echelles differentes serait faux : la version de "
        "mesure se lit sur chaque observation, et deux versions ne se comparent pas sans qualification.",
    ("CAP-API-LISTE-BLANCHE-D-EXPORT", 0):
        "⚠ La difficulte reelle n est pas ce qui a ete exporte hier, mais la decision qui gouverne ce qui "
        "le sera demain : la liste des champs exportes est une decision de publication, revue, pas un effet de bord.",
    ("CAP-API-LISTE-BLANCHE-D-EXPORT", 1):
        "\U0001f534 La liste exacte des champs exportes n est pas publiee ; elle est communiquee sur demande "
        "dans le cadre d une revue d integration.",
    ("CAP-API-PALIER-D-ACCES", 0):
        "\U0001f534 Un porteur de cle ne peut pas enumerer ses observations depuis le moteur de mesure. Un "
        "dossier se construit a partir d identifiants que vous conservez : il constitue un echantillon declare "
        "comme tel, jamais une periode exhaustive.",
    ("CAP-TRAC-EMPREINTE-D-OBSERVATION", 0):
        "\U0001f534 L empreinte identifie un enregistrement sans en conserver le texte. Les enregistrements "
        "anterieurs a sa mise en service suivent un plan de mise en conformite distinct, arrete "
        "contractuellement avant tout raccordement.",
    ("CAP-PROV-BORNE-TEMPORELLE", 0):
        "⚠ La borne temporelle porte sur un enregistrement, pas sur une serie : aucune affirmation de "
        "serie ne s en deduit sans une campagne qui la constitue explicitement.",
    ("CAP-CONS-EFFACEMENT-SANS-RESIDU", 0):
        "\U0001f534 Les durees de conservation ne sont pas publiees de facon generique : elles se fixent par "
        "finalite dans l accord de traitement, avant tout raccordement. Supprimer un enregistrement ancien "
        "invalide le certificat qui en depend, ce qui fait de la purge une operation a cadrer.",
    ("CAP-EVIDENCE-SIGNATURE-DETACHEE", 0):
        "⚠ La cle d attestation de dossier a eu un statut d epreuve et une duree de vie courte : le "
        "statut de la cle se lit dans le magasin de confiance public, et une cle d epreuve y est refusee par "
        "defaut.",
    ("CAP-VERIF-SANS-CLE-HORS-LIGNE", 0):
        "\U0001f534 Une version distribuee du verificateur a deja refuse des archives saines. Un cas de "
        "conformite present n empeche pas une regression dans le paquet publie : verifiez la version de votre "
        "verificateur avant de conclure a une alteration.",
    ("CAP-SDK-MESURER-SANS-JAMAIS-LEVER", 0):
        "\U0001f534 Le SDK est qualifie sur le chemin REST contre la version de mesure servie ; sa "
        "qualification contre le contrat d interface lui-meme est en cours d extension.",
    ("CAP-INTEG-SPAN-SANS-AFFIRMER-LE-SERVI", 0):
        "⚠ Cette capacite est mutualisee dans le connecteur de telemetrie ouverte plutot que recopiee "
        "dans chaque cadre applicatif : c est une decision d architecture, et elle borne ce qu un connecteur "
        "specifique ajoute.",
    ("CAP-CT-AFFICHER-LE-NORMALISE-ET-PAS-LE-BRUT", 0):
        "\U0001f534 La console affiche la valeur normalisee ; la valeur brute n est pas atteignable depuis "
        "l interface, y compris lorsque la valeur normalisee est absente.",
    ("CAP-CT-AFFICHER-LE-NORMALISE-ET-PAS-LE-BRUT", 1):
        "⚠ Deux echelles d agregat ont coexiste par le passe. L affichage normalise est la reponse "
        "apportee, pas la preuve que toute trace de l ancienne echelle a disparu partout.",
    ("CAP-API-ENUMERER-UNE-PERIODE", 0):
        "\U0001f534 Capacite inexistante, inscrite pour qu elle se voie. Enumerer une periode depuis le "
        "porteur de cle n est pas une capacite du moteur de mesure : un dossier se construit a partir "
        "d identifiants conserves de votre cote.",
    ("CAP-CONSERVATION-ETABLIE", 0):
        "\U0001f534 Capacite inexistante, inscrite pour qu elle se voie. Aucune politique de conservation "
        "generique n est etablie : les durees se fixent par finalite dans l accord de traitement.",
    # --- topologies : meme regle, memes bornes conservees ---
    ("TOPO-N8N-HTTP-REQUEST-USAGE-FOURNISSEUR", "donnees[3].note"):
        "\U0001f534 Le chemin de mesure n emet pas de contrat de preuve : les quatre identifiants mesures "
        "le 2026-12-01 ne se verifient pas sur la route publique. La mesure est persistee et relisible ; "
        "l attestation detachee, elle, n est pas emise sur ce chemin.",
    ("TOPO-N8N-HTTP-REQUEST-USAGE-FOURNISSEUR", "etat_de_qualification.perimetre"):
        "la forme d item que n8n ecrit quand le fournisseur publie son propre bloc usage ; n8n 2.50.5, "
        "un seul fournisseur, QUATRE observations relues",
    ("TOPO-ADK-LITELLM-RAPPELS-DE-MODELE", "etat_de_qualification.perimetre"):
        "un agent reel sur execution en memoire, via LiteLLM, google-adk 2.15.1 ; DEUX tours simples, "
        "QUATRE observations relues comme persistees, aucun tour refuse",
    ("TOPO-ADK-LITELLM-RAPPELS-DE-MODELE", "preuves.note"):
        "4/4 relues comme persistees. \U0001f534 Les quatre identifiants ne rendent pas d attestation "
        "detachee sur la route publique -- mesure le 2026-11-30 : la mesure est acquise, l attestation ne "
        "l est pas sur ce chemin.",
    ("TOPO-CREWAI-BUS-D-EVENEMENTS", "preuves.note"):
        "\U0001f534 Le niveau d execution reelle n est pas atteignable aujourd hui, quel que soit l hote : "
        "la cinquieme capacite exigee -- la verifiabilite par un tiers -- est bloquee en amont par une "
        "decision d architecture encore ouverte.",
    ("TOPO-CREWAI-BUS-D-EVENEMENTS", "extensions[0].qualifiable_comment"):
        "quatre des cinq capacites sont qualifiables aujourd hui ; la cinquieme attend la levee d une "
        "decision d architecture. Declarer le niveau d execution reelle avant serait faux",
    ("TOPO-CREWAI-FOURNISSEUR-REEL", "etat_de_qualification.perimetre"):
        "aucune epreuve reelle. Et le niveau d execution reelle n est pas atteignable tant qu une decision "
        "d architecture gele la verifiabilite par un tiers",
    ("TOPO-LANGFUSE-VIA-LANGCHAIN-NEOMUNDI", "etat_de_qualification.perimetre"):
        "compose sur la classe reelle, hors ligne : seul le resume est ecrit. La limite est surveillee par "
        "une epreuve dediee, qui echouera des que le connecteur exposera son resultat complet",
    ("TOPO-LITELLM-ROUTE-OPENAI-COMPATIBLE", "etat_de_qualification.perimetre"):
        "UNE route -- OpenAI-compatible -- UN fournisseur, QUATRE observations relues comme persistees",
    ("TOPO-OTEL-INTERACTION-DECLAREE", "etat_de_qualification.perimetre"):
        "QUATRE interactions reelles par le client `openai` instrumente par la bibliotheque de telemetrie "
        "ouverte, contre un point d entree OpenAI-compatible, avec declaration explicite de l interaction",
}


def assainir_arbre(identifiant: str, noeud, chemin: str, refus: list[str]):
    """Applique la garde a TOUT texte libre projete, pas au seul champ `limites`."""
    import re as _re
    if isinstance(noeud, dict):
        return {k: assainir_arbre(identifiant, v, f"{chemin}.{k}" if chemin else k, refus)
                for k, v in noeud.items()}
    if isinstance(noeud, list):
        return [assainir_arbre(identifiant, v, f"{chemin}[{i}]", refus)
                for i, v in enumerate(noeud)]
    if not isinstance(noeud, str):
        return noeud
    touche = [quoi for motif, quoi in MOTIFS_INTERDITS if _re.search(motif, noeud)]
    if not touche:
        return noeud
    cle_indexee = LIMITES_PUBLIQUES.get((identifiant, chemin))
    if cle_indexee is not None:
        return cle_indexee
    # compatibilite : les limites sont adressees par (id, index)
    m = _re.fullmatch(r"limites\[(\d+)\]", chemin)
    if m:
        remplacement = LIMITES_PUBLIQUES.get((identifiant, int(m.group(1))))
        if remplacement is not None:
            return remplacement
    refus.append(f"{identifiant} {chemin} : {', '.join(sorted(set(touche)))}")
    return noeud


def assainir_limites(identifiant: str, limites: list, refus: list[str]) -> list:
    """Remplace une limite sensible par sa reformulation publique, ou refuse."""
    import re
    sorties = []
    for index, limite in enumerate(limites):
        if not isinstance(limite, str):
            sorties.append(limite)
            continue
        touche = [quoi for motif, quoi in MOTIFS_INTERDITS if re.search(motif, limite)]
        if not touche:
            sorties.append(limite)
            continue
        remplacement = LIMITES_PUBLIQUES.get((identifiant, index))
        if remplacement is None:
            refus.append(f"{identifiant} limites[{index}] : {', '.join(sorted(set(touche)))}")
            continue
        sorties.append(remplacement)
    return sorties


def _pick(obj: dict | None, keys: tuple[str, ...]) -> dict:
    if not isinstance(obj, dict):
        return {}
    return {k: obj[k] for k in keys if k in obj}


def project_topology(t: dict, refus: list[str] | None = None) -> dict:
    out = _pick(t, TOPOLOGY_TOP_FIELDS)
    out["execution"] = _pick(t.get("execution"), TOPOLOGY_EXECUTION_FIELDS)
    out["versions"] = _pick(t.get("versions"), TOPOLOGY_VERSION_FIELDS)
    out["donnees"] = [_pick(d, TOPOLOGY_DONNEE_FIELDS) for d in t.get("donnees", []) if isinstance(d, dict)]
    out["mesure"] = _pick(t.get("mesure"), TOPOLOGY_MESURE_FIELDS)
    out["etat_de_qualification"] = _pick(t.get("etat_de_qualification"), TOPOLOGY_ETAT_FIELDS)
    out["preuves"] = _pick(t.get("preuves"), TOPOLOGY_PREUVES_FIELDS)
    out["extensions"] = t.get("extensions", [])
    ref = t.get("references")
    if isinstance(ref, dict):
        out["references"] = _pick(ref, TOPOLOGY_REFERENCE_FIELDS)
    return assainir_arbre(t.get("id", "?"), out, "", refus if refus is not None else [])


def project_capability(c: dict, refus: list[str] | None = None) -> dict:
    out = _pick(c, CAPABILITY_FIELDS)
    return assainir_arbre(c.get("id", "?"), out, "", refus if refus is not None else [])


def _domain_counts(items: list[dict], key: str) -> dict:
    counts: dict[str, int] = {}
    for item in items:
        value = item.get(key)
        if value is None:
            continue
        counts[str(value)] = counts.get(str(value), 0) + 1
    return dict(sorted(counts.items()))


def build(topologies_path: Path, capacites_path: Path, generated_on: str) -> tuple[dict, dict]:
    topo_src = json.loads(topologies_path.read_text(encoding="utf-8"))
    cap_src = json.loads(capacites_path.read_text(encoding="utf-8"))

    refus: list[str] = []
    topologies = [project_topology(t, refus) for t in topo_src.get("topologies", [])]
    capabilities = [project_capability(c, refus) for c in cap_src.get("capacites", [])]
    if refus:
        lignes = ("\n  ").join(refus)
        raise SystemExit(
            "\n🔴 GENERATION REFUSEE -- du texte libre destine a un lecteur "
            "interne atteindrait la surface publique." + "\n\n  " + lignes + "\n\n"
            "Pour chacune : ecrire la reformulation publique dans LIMITES_PUBLIQUES "
            "de ce fichier, ou corriger le texte en amont dans le registre canonique." + "\n"
            "🔴 Ne jamais se contenter de supprimer la limite : une capacite "
            "publiee sans sa borne est pire qu une capacite non publiee." + "\n"
        )

    # 🔴 A capability declared `non_qualifie` is DECLARED and NOT COUNTED — the
    # source document says so explicitly. The public projection keeps that
    # distinction visible rather than silently rendering a flat count.
    qualified = [c for c in capabilities if c.get("qualification") != "non_qualifie"]

    topologies_doc = {
        "document": "neomundi.topologies.public-1",
        "schema_version": 1,
        "generated_on": generated_on,
        "source_schema_version": topo_src.get("schema_version"),
        "source_matrice_version": topo_src.get("matrice_version"),
        "ce_que_ce_fichier_est": (
            "Projection publique, allow-listée, des topologies qualifiées par "
            "NeoMundi — générée par tools/generate_public_data.py, jamais "
            "éditée à la main."
        ),
        "ce_que_ce_fichier_N_EST_PAS": [
            "Un calcul : aucun état de qualification n'est recalculé ici.",
            "Une promesse de support : un état 'non_supporte' ou 'non_teste' "
            "reste affiché comme tel, jamais masqué.",
        ],
        "decomptes": {
            "total": len(topologies),
            "par_etat": _domain_counts(
                [t.get("etat_de_qualification", {}) for t in topologies], "etat"
            ),
        },
        "topologies": topologies,
    }

    capabilities_doc = {
        "document": "neomundi.capabilities.public-1",
        "schema_version": 1,
        "generated_on": generated_on,
        "source_schema_version": cap_src.get("schema_version"),
        "source_registre_version": cap_src.get("registre_version"),
        "ce_que_ce_fichier_est": (
            "Projection publique, allow-listée, du registre canonique des "
            "capacités NeoMundi — générée par tools/generate_public_data.py, "
            "jamais éditée à la main."
        ),
        "ce_que_ce_fichier_N_EST_PAS": [
            "Un catalogue d'intentions : voir CAP-… comme un fait, pas une "
            "promesse de roadmap.",
            "Une preuve en soi : le niveau de qualification renvoie à un "
            "témoin, que cette projection ne reproduit pas — voir "
            "docs/verify/ pour vérifier indépendamment.",
        ],
        "decomptes": {
            "declarees": len(capabilities),
            "comptabilisees": len(qualified),
            "par_domaine": _domain_counts(capabilities, "domaine"),
            "par_qualification": _domain_counts(capabilities, "qualification"),
        },
        "capacites": capabilities,
    }

    return topologies_doc, capabilities_doc


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--topologies", required=True, type=Path)
    parser.add_argument("--capacites", required=True, type=Path)
    parser.add_argument("--generated-on", required=True)
    parser.add_argument("--out-dir", required=True, type=Path)
    args = parser.parse_args()

    topologies_doc, capabilities_doc = build(args.topologies, args.capacites, args.generated_on)

    args.out_dir.mkdir(parents=True, exist_ok=True)
    # newline="\n" is NOT optional on Windows: Path.write_text() otherwise
    # translates every "\n" to the platform default (CRLF), silently, with
    # no error -- a known house trap, paid again while building this tool.
    (args.out_dir / "topologies.json").write_text(
        json.dumps(topologies_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n"
    )
    (args.out_dir / "capabilities.json").write_text(
        json.dumps(capabilities_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n"
    )

    print(f"[OK] {len(topologies_doc['topologies'])} topologies -> {args.out_dir / 'topologies.json'}")
    print(f"[OK] {len(capabilities_doc['capacites'])} capabilities -> {args.out_dir / 'capabilities.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
