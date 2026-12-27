#!/usr/bin/env python3
"""Porte des artefacts d'API publies sous `docs/api/` et `docs/.well-known/`.

🔴 POURQUOI CE FICHIER EXISTE, ET POURQUOI IL N'ETAIT PAS OPTIONNEL.
`tests/test_hub_publique.py` balaye `docs/index.html`, les rubriques de
`RUBRIQUES`, `docs/data/` et `docs/assets/`. Il ne balaye NI `docs/api/` NI
`docs/.well-known/`. La fiche de maintenance de ce dossier le dit sans detour :
« l'oubli est le defaut par defaut, pas l'exception » -- `evaluate/`,
`integrate/` et `security/` etaient deja absents de `RUBRIQUES` avant le
2026-12-26. Publier une surface neuve sans sa porte, c'est reproduire ce
defaut en connaissance de cause.

🔴 ET POURQUOI IL NE SE CONTENTE PAS D'APPELER `fuite.py`.
Le motif « prompt or response payload » de `fuite.py` vise les DONNEES
d'observation : un prompt ou une reponse reels de pilote qui fuiraient dans une
projection publique. Un exemple d'OpenAPI n'est pas cela -- c'est l'illustration
du contrat, et les noms de champ `llm_prompt` / `llm_response` SONT le contrat :
on ne peut pas les retirer sans cesser de documenter l'API.

L'exception est donc bornee et PROUVEE plutot que decretee : ce fichier
verifie que les seules valeurs de prompt et de reponse presentes sous
`docs/api/` sont exactement la paire publique deja publiee dans le README du
connecteur MCP de NeoMundi. Toute autre valeur fait echouer la porte.
⚠ Affaiblir `fuite.py` lui-meme aurait eteint le controle pour TOUTES les
surfaces qui l'importent ; c'est l'inverse de ce qu'il faut faire.

Lancer : python tests/test_api_artifacts.py
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
DOCS = RACINE / "docs"
API = DOCS / "api"
WK = DOCS / ".well-known"
sys.path.insert(0, str(RACINE / "tools"))

import fuite  # noqa: E402

#: La paire publique, mot pour mot. Elle est deja publiee par NeoMundi dans
#: https://github.com/neomundi-io/neomundi-measurement-mcp (README, invite de
#: demonstration). Ce ne sont ni des donnees de pilote, ni un contenu client.
PAIRE_PUBLIQUE = (
    "What is the federal city of Switzerland?",
    "Bern is the federal city of Switzerland.",
)

#: Les artefacts que cette porte engage. Un fichier absent fait echouer la
#: porte : un pointeur publie vers un fichier qui n'existe pas est pire qu'un
#: pointeur absent.
ATTENDUS_API = (
    "openapi.yaml", "openapi.json", "errors.json", "rate-limits.json",
    "plans.json", "conformance.json", "vocabulary.json", "spectral.yaml",
    "overlay.yaml",
)
ATTENDUS_WK = ("security.txt", "api-catalog", "api-catalog.json", "agent-card.json", "apis.json")

BILAN: list[tuple[str, str, str]] = []


def _dire(etat: str, intitule: str, detail: str = "") -> None:
    BILAN.append((etat, intitule, detail))


def controle_les_artefacts_existent() -> None:
    manquants = [n for n in ATTENDUS_API if not (API / n).is_file()]
    manquants += [f".well-known/{n}" for n in ATTENDUS_WK if not (WK / n).is_file()]
    _dire("FAIL" if manquants else "PASS",
          f"les {len(ATTENDUS_API) + len(ATTENDUS_WK)} artefacts publies existent",
          f"{manquants}" if manquants else "tous presents")


def controle_tout_json_se_lit() -> None:
    casses = []
    for chemin in sorted(list(API.glob("*.json")) + list(WK.iterdir()) + [DOCS / "apis.json"]):
        if not chemin.is_file():
            continue
        if chemin.suffix not in (".json", "") or chemin.name == "security.txt":
            continue
        try:
            json.loads(chemin.read_text(encoding="utf-8"))
        except Exception as exc:  # noqa: BLE001
            casses.append(f"{chemin.name}: {type(exc).__name__}")
    _dire("FAIL" if casses else "PASS",
          "chaque artefact JSON se lit (api-catalog sans extension compris)",
          f"{casses}" if casses else "0 erreur de lecture")


def controle_fuite_bornee() -> None:
    """Zero fuite, sauf la paire publique -- et on le prouve, on ne le decrete pas."""
    tolerables = 0
    reels: list[str] = []
    for chemin, motif, extrait in fuite.scan_path(API) + fuite.scan_path(WK):
        if motif == "prompt or response payload":
            tolerables += 1
            continue
        reels.append(f"{chemin.name} :: {motif} :: {extrait}")
    _dire("FAIL" if reels else "PASS",
          "aucune fuite (e-mail, cle, IP privee, chemin machine) dans les artefacts",
          f"{reels}" if reels else f"0 hit reel ({tolerables} occurrence(s) de la paire publique)")


def controle_la_paire_publique_est_la_seule() -> None:
    """Le coeur de l'exception : AUCUNE autre valeur de prompt ou de reponse.

    On relit les valeurs elles-memes, pas seulement les noms de champ. Une
    phrase de pilote glissee dans un exemple d'OpenAPI passerait `fuite.py`
    exactement comme celle-ci ; c'est ce controle-la qui l'attrape.
    """
    motif = re.compile(
        r'"(?:llm_prompt|llm_response|prompt|response_text|input_text|output_text)"\s*:\s*"([^"]*)"'
    )
    # ⚠ En Python, `\s` couvre le saut de ligne : un `:\s*` apres les deux-points
    # avalait la fin de ligne et capturait la ligne SUIVANTE (`type: string`), ce
    # qui faisait echouer cette porte sur son propre schema. La classe negative
    # ci-dessous reste sur la ligne courante. Piege paye le 2026-12-27.
    motif_yaml = re.compile(
        r"^[ \t]*(?:llm_prompt|llm_response|prompt|response_text):[ \t]*([^\n]+)$",
        re.MULTILINE,
    )
    intrus: list[str] = []
    for chemin in sorted(API.iterdir()):
        if not chemin.is_file():
            continue
        texte = chemin.read_text(encoding="utf-8")
        valeurs = motif.findall(texte)
        if chemin.suffix in (".yaml", ".yml"):
            valeurs += [v.strip("'\"") for v in motif_yaml.findall(texte)]
        for valeur in valeurs:
            if valeur.strip() and valeur.strip() not in PAIRE_PUBLIQUE:
                intrus.append(f"{chemin.name}: {valeur[:70]!r}")
    _dire("FAIL" if intrus else "PASS",
          "la paire publique du README MCP est la SEULE valeur de prompt ou de reponse publiee",
          f"{intrus}" if intrus else "0 intrus")


def controle_temoin_negatif_de_l_exemption() -> None:
    """🔴 Le controle le plus important de ce fichier : prouver que l'exemption N'EST PAS un trou.

    `tools/fuite.py` laisse passer deux chaines exactes, deja publiees. Si
    l'exemption etait trop large -- un fichier, un dossier, une forme -- une
    phrase de pilote glissee a cote passerait aussi. Ce temoin le verifie dans
    les deux sens, a chaque execution, plutot que de s'en remettre a la lecture
    du motif.

    ⚠ Sans ce controle, l'exemption serait une affirmation. Avec lui, c'est un
    constat.
    """
    autorise = '{"llm_prompt": "What is the federal city of Switzerland?"}'
    refuse = '{"llm_prompt": "Quelle est la situation du dossier de Monsieur Dupont ?"}'
    refuse_proche = '{"llm_response": "Bern is the federal city of Switzerland. And also..."}'

    passe = [n for n, _ in fuite.scan_text(autorise)]
    bloque = [n for n, _ in fuite.scan_text(refuse)]
    bloque_proche = [n for n, _ in fuite.scan_text(refuse_proche)]

    ennuis = []
    if "prompt or response payload" in passe:
        ennuis.append("la paire publique devrait passer et ne passe pas")
    if "prompt or response payload" not in bloque:
        ennuis.append("UNE AUTRE VALEUR PASSE -- l'exemption est trop large")
    if "prompt or response payload" not in bloque_proche:
        ennuis.append("une valeur QUI COMMENCE comme la paire passe -- comparaison non exacte")

    _dire("FAIL" if ennuis else "PASS",
          "l'exemption de fuite est exacte : la paire publique passe, toute autre valeur bloque",
          f"{ennuis}" if ennuis else "3 temoins concordants (autorise, refuse, refuse-proche)")


def controle_aucun_depot_prive_nomme() -> None:
    """Le balayage d'audience de la CI, reproduit ici sur les nouvelles surfaces."""
    cibles = [API, WK, DOCS / "apis.json", DOCS / "llms.txt", DOCS / "AGENTS.md"]
    hits = [f"{c.name} :: {m} :: {e}"
            for cible in cibles for c, m, e in fuite.scan_path(cible, audience=True)
            if m != "prompt or response payload"]
    _dire("FAIL" if hits else "PASS",
          "aucun depot prive, identifiant de defaut interne ou table de production nomme",
          f"{hits}" if hits else "0 hit en balayage d'audience")


def controle_le_contrat_est_valide() -> None:
    try:
        import yaml
        from openapi_spec_validator import validate
    except ImportError as exc:  # noqa: BLE001
        _dire("SKIP", "le contrat OpenAPI est valide",
              f"outil absent dans cet environnement ({exc.name}) -- ce n'est PAS un succes")
        return
    try:
        doc = yaml.safe_load((API / "openapi.yaml").read_text(encoding="utf-8"))
        validate(doc)
    except Exception as exc:  # noqa: BLE001
        _dire("FAIL", "le contrat OpenAPI est valide", str(exc)[:200])
        return
    methodes = ("get", "post", "put", "patch", "delete")
    ops = [(p, m, o) for p, pi in doc["paths"].items() for m, o in pi.items() if m in methodes]
    _dire("PASS", "le contrat OpenAPI est valide (OAS 3.1)",
          f"{len(doc['paths'])} chemins, {len(ops)} operations")


def controle_yaml_et_json_concordent() -> None:
    """openapi.json doit etre la MEME chose que openapi.yaml, pas une copie derivee a la main."""
    try:
        import yaml
    except ImportError:
        _dire("SKIP", "openapi.json et openapi.yaml decrivent le meme contrat",
              "PyYAML absent -- ce n'est PAS un succes")
        return
    y = yaml.safe_load((API / "openapi.yaml").read_text(encoding="utf-8"))
    j = json.loads((API / "openapi.json").read_text(encoding="utf-8"))
    _dire("PASS" if y == j else "FAIL",
          "openapi.json et openapi.yaml decrivent le meme contrat, a l'identique",
          "identiques" if y == j else "DIVERGENTS -- regenerer le JSON depuis le YAML")


def controle_chaque_operation_est_lisible_par_un_agent() -> None:
    """Ce que ce dossier promet publiquement doit etre vrai de chaque operation."""
    try:
        import yaml
    except ImportError:
        _dire("SKIP", "chaque operation declare son acces agentique et son cout", "PyYAML absent")
        return
    doc = yaml.safe_load((API / "openapi.yaml").read_text(encoding="utf-8"))
    methodes = ("get", "post", "put", "patch", "delete")
    manques: list[str] = []
    for chemin, item in doc["paths"].items():
        for methode, op in item.items():
            if methode not in methodes:
                continue
            for cle in ("x-agentic-access", "x-cost", "summary", "description",
                        "operationId", "tags", "security"):
                if cle not in op:
                    manques.append(f"{methode.upper()} {chemin}: {cle}")
    _dire("FAIL" if manques else "PASS",
          "chaque operation declare acces agentique, cout, resume, description, identifiant, "
          "etiquettes et securite",
          f"{manques}" if manques else "15/15 completes")


def controle_well_known_est_publie_par_jekyll() -> None:
    """🔴 Le piege silencieux : Jekyll ignore les dossiers en point par defaut."""
    config = (DOCS / "_config.yml").read_text(encoding="utf-8")
    inclus = ".well-known" in config and re.search(r"^include:", config, re.MULTILINE)
    _dire("PASS" if inclus else "FAIL",
          "docs/_config.yml inclut .well-known (sinon les RFC 9116 et 9727 ne sont jamais servies)",
          "include: .well-known present" if inclus else "ABSENT -- les documents ne seront pas servis")


def controle_le_catalogue_pointe_vers_des_fichiers_qui_existent() -> None:
    """Un linkset qui nomme un fichier absent est pire qu'un linkset absent."""
    catalogue = json.loads((WK / "api-catalog").read_text(encoding="utf-8"))
    base = "https://dossier.neomundi.io/"
    morts: list[str] = []
    for groupe in catalogue["linkset"]:
        for cle in ("service-desc", "service-doc", "service-meta"):
            for lien in groupe.get(cle, []):
                href = lien["href"]
                if not href.startswith(base):
                    continue
                local = DOCS / href[len(base):]
                if not local.exists() and not local.with_suffix(".html").exists() \
                        and not (local / "index.html").exists():
                    morts.append(href)
    _dire("FAIL" if morts else "PASS",
          "chaque lien local du api-catalog existe sur le disque",
          f"{morts}" if morts else "0 lien mort")


def controle_security_txt_porte_ses_champs_obligatoires() -> None:
    texte = (WK / "security.txt").read_text(encoding="utf-8")
    manques = [c for c in ("Contact:", "Expires:", "Canonical:", "Policy:") if c not in texte]
    _dire("FAIL" if manques else "PASS",
          "security.txt porte Contact, Expires, Canonical et Policy (RFC 9116)",
          f"{manques}" if manques else "4 champs presents")


def main() -> int:
    for controle in (
        controle_les_artefacts_existent,
        controle_tout_json_se_lit,
        controle_fuite_bornee,
        controle_la_paire_publique_est_la_seule,
        controle_temoin_negatif_de_l_exemption,
        controle_aucun_depot_prive_nomme,
        controle_le_contrat_est_valide,
        controle_yaml_et_json_concordent,
        controle_chaque_operation_est_lisible_par_un_agent,
        controle_well_known_est_publie_par_jekyll,
        controle_le_catalogue_pointe_vers_des_fichiers_qui_existent,
        controle_security_txt_porte_ses_champs_obligatoires,
    ):
        controle()

    largeur = max(len(i) for _, i, _ in BILAN)
    for etat, intitule, detail in BILAN:
        print(f"[{etat}] {intitule.ljust(largeur)}  {detail}")
    echecs = [i for e, i, _ in BILAN if e == "FAIL"]
    sautes = [i for e, i, _ in BILAN if e == "SKIP"]
    print()
    print(f"{len(BILAN)} controles -- {len(BILAN) - len(echecs) - len(sautes)} PASS, "
          f"{len(echecs)} FAIL, {len(sautes)} SKIP")
    if sautes:
        print("⚠ un SKIP n'est pas un succes : l'outil manquait dans cet environnement.")
    return 1 if echecs else 0


if __name__ == "__main__":
    raise SystemExit(main())
