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


def _pick(obj: dict | None, keys: tuple[str, ...]) -> dict:
    if not isinstance(obj, dict):
        return {}
    return {k: obj[k] for k in keys if k in obj}


def project_topology(t: dict) -> dict:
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
    return out


def project_capability(c: dict) -> dict:
    return _pick(c, CAPABILITY_FIELDS)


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

    topologies = [project_topology(t) for t in topo_src.get("topologies", [])]
    capabilities = [project_capability(c) for c in cap_src.get("capacites", [])]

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
