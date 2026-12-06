"""Le dictionnaire de traduction des donnees ne doit JAMAIS alterer le
francais source, et ne doit JAMAIS manquer une chaine que les pages
rendent reellement.

CE QUE CE FICHIER VERROUILLE

docs/assets/i18n/data-translations.json porte le FR (copie verifiee de la
source canonique) et l EN (traduction) pour chaque champ de prose que les
pages du hub rendent reellement -- pas tout le registre prive, seulement ce
qui est AFFICHE. Une evolution qui ajoute une topologie, une capacite ou une
exigence sans l ajouter ici doit rougir, pas afficher silencieusement du
francais sur la page anglaise ou une chaine vide sur la page francaise.

    python tests/test_i18n_data.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
DICO = RACINE / "docs" / "assets" / "i18n" / "data-translations.json"

BILAN: list[tuple[str, str, str]] = []


def _dire(etat: str, intitule: str, detail: str = "") -> None:
    BILAN.append((etat, intitule, detail))


def _attendues() -> tuple[dict[str, str], dict[str, str]]:
    """Returns (fr_is_canonical, en_is_canonical) -- two maps, because the
    canonical language differs by source. topologies/capabilities/coverage
    are authored in French (the private registry's own language); the
    integrations catalog is authored in English (neomundi-integrations).
    Checking everything against a single assumed language would have let
    the integrations entries drift silently.
    """
    t = json.loads((RACINE / "docs" / "data" / "topologies.json").read_text(encoding="utf-8"))["topologies"]
    c = json.loads((RACINE / "docs" / "data" / "capabilities.json").read_text(encoding="utf-8"))["capacites"]
    cov = json.loads((RACINE / "docs" / "demo" / "data" / "coverage.json").read_text(encoding="utf-8"))["requirements"]
    integ = json.loads((RACINE / "docs" / "demo" / "data" / "integrations.json").read_text(encoding="utf-8"))["integrations"]

    fr_canonical: dict[str, str] = {}
    for topo in t:
        rid = topo["id"]
        fr_canonical[f"{rid}::libelle"] = topo.get("libelle", "")
        fr_canonical[f"{rid}::perimetre"] = topo.get("etat_de_qualification", {}).get("perimetre", "")
    for cap in c:
        rid = cap["id"]
        fr_canonical[f"{rid}::libelle"] = cap.get("libelle", "")
        fr_canonical[f"{rid}::sait_faire"] = cap.get("sait_faire", "")
        for i, l in enumerate(cap.get("limites", [])):
            fr_canonical[f"{rid}::limites.{i}"] = l
    for r in cov:
        rid = r["requirement"]
        v = r.get("method")
        if v:
            fr_canonical[f"{rid}::method"] = v

    en_canonical: dict[str, str] = {}
    for i in integ:
        en_canonical[f"{i['slug']}::what_it_is"] = i.get("technology", {}).get("what_it_is", "")

    return fr_canonical, en_canonical


def main() -> int:
    dic_raw = json.loads(DICO.read_text(encoding="utf-8"))
    dic = {k: v for k, v in dic_raw.items() if not k.startswith("_")}
    fr_canonical, en_canonical = _attendues()
    expected = {**fr_canonical, **en_canonical}

    missing = sorted(set(expected) - set(dic))
    extra = sorted(set(dic) - set(expected))
    mismatched_fr = sorted(k for k in fr_canonical if k in dic and dic[k]["fr"] != fr_canonical[k])
    mismatched_en = sorted(k for k in en_canonical if k in dic and dic[k]["en"] != en_canonical[k])
    missing_translation = sorted(
        k for k, v in dic.items()
        if (k in fr_canonical and not v.get("en")) or (k in en_canonical and not v.get("fr"))
    )
    # Spanish (2026-12-06, GTM Gateway phase 2): added on TOP of the existing
    # FR/EN mechanism, not a third canonical source -- every real key must
    # carry a non-empty "es", whichever of FR/EN is canonical for it.
    missing_es = sorted(k for k, v in dic.items() if not v.get("es"))

    _dire("FAIL" if missing else "PASS",
          "toute chaine reellement rendue par les pages a une entree dans le dictionnaire",
          f"{len(missing)} manquante(s) : {missing[:5]}" if missing else f"{len(expected)} cles")

    _dire("FAIL" if extra else "PASS",
          "le dictionnaire ne porte aucune cle orpheline (source disparue ou renommee)",
          f"{len(extra)} orpheline(s) : {extra[:5]}" if extra else "0 orpheline")

    _dire("FAIL" if mismatched_fr else "PASS",
          "AUCUN francais (topologies/capacites/couverture) ne diverge de la source canonique, a l octet",
          f"{len(mismatched_fr)} altere(s) : {mismatched_fr[:5]}" if mismatched_fr else f"{len(fr_canonical)} cles identiques")

    _dire("FAIL" if mismatched_en else "PASS",
          "AUCUN anglais (integrations) ne diverge de la source canonique, a l octet",
          f"{len(mismatched_en)} altere(s) : {mismatched_en[:5]}" if mismatched_en else f"{len(en_canonical)} cles identiques")

    _dire("FAIL" if missing_translation else "PASS",
          "chaque entree porte sa traduction dans l autre langue, non vide",
          f"{len(missing_translation)} incomplete(s) : {missing_translation[:5]}" if missing_translation else f"{len(dic)} entrees completes")

    _dire("FAIL" if missing_es else "PASS",
          "chaque entree porte sa traduction espagnole, non vide",
          f"{len(missing_es)} incomplete(s) : {missing_es[:5]}" if missing_es else f"{len(dic)} entrees completes")

    for etat, intitule, detail in BILAN:
        print(f"[{etat}] {intitule}" + (f" -- {detail}" if detail else ""))
    reussis = sum(1 for e, _, _ in BILAN if e == "PASS")
    echoues = sum(1 for e, _, _ in BILAN if e == "FAIL")
    print(f"\nBILAN : {reussis} PASS, {echoues} FAIL")
    return 1 if echoues else 0


if __name__ == "__main__":
    sys.exit(main())
