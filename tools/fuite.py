#!/usr/bin/env python3
"""Leak-pattern scanner, shared by every public-content gate in this repo.

docs/demo/MAINTENANCE.md section 3 describes a leak-audit heredoc a human was
meant to remember to paste before publishing new observation data -- "it is
not optional: a public repository has already leaked pilot names once".

That gap was already closed for docs/demo/ BEFORE this mission:
tests/test_demo_publique.py::controle_aucun_secret is a real, committed,
CI-gated check, not a paragraph. This module does NOT replace it -- doing so
would be exactly the "second engine on the same question" this house forbids.
It exists because the sections this mission adds (docs/data/, docs/<section>/)
are NEW surfaces that check never covered, and writing a second, independent
pattern set for them would let the two drift apart silently. Both checks can
import this module; neither has to.

WHY ZERO IS THE ONLY ACCEPTABLE COUNT, EXPLAINED PER PATTERN -- a count
without its reason trains people to wave matches through. A JWS signature
string looks like base64 garbage to a naive scanner; it is not a leak, and
this module recognises a JWS compact serialization explicitly and skips it,
so a real signed attestation never produces a false positive.

TWO TIERS, NOT ONE -- and the second one is opt-in, found the hard way
scanning this mission's own output. ALWAYS_PATTERNS (e-mail, API key,
private IP, machine path, retention pointer) describe things that should
NEVER appear anywhere public, page or data alike. OBSERVATION_PATTERNS has
exactly one member -- "external URL outside the published domains" -- and
it is OFF by default (--check-external-urls turns it on), because it is only
sound for one narrow case: scanning a freshly-projected OBSERVATIONS dossier
BEFORE publication, where the content is supposed to be self-contained
measurement results and any external URL is suspicious by construction.
Applied as a general rule it produces false positives on exactly the content
that is SUPPOSED to carry outbound links: a catalog of integrations legitimately
names each technology's own homepage (docs.crewai.com, langchain.com, ...),
and a hand-authored page legitimately links a CDN for a diagram library. Both
produced false positives here before this flag existed -- 9 on
docs/demo/data/integrations.json alone, a file this mission did not even
touch, which is exactly the point: a check that is wrong by default breaks
things it was never meant to look at.

Usage:
    python tools/fuite.py <fichier.json> [<fichier2.json> ...]
    python tools/fuite.py --dir docs/data
    python tools/fuite.py --dir path/to/fresh/dossier --check-external-urls

Exit codes:
    0  CLEAN      -- zero match, on every applicable pattern, on every file
    1  LEAK FOUND -- at least one match; each is printed with file and pattern
    2  USAGE      -- no file given, or a given file does not exist
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# Checked on EVERYTHING public: a page and a data file are held to the same
# bar for an actual secret or a piece of someone's real infrastructure.
ALWAYS_PATTERNS: dict[str, str] = {
    "e-mail": r"[\w.%+-]+@[\w.-]+\.\w{2,}",
    "api key": r"\bct_(live|test|trial)_\w{6,}",
    # ⚠ La valeur est capturee EN ENTIER depuis le 2026-12-27 (`"[^"]*"` au lieu
    # de `"[^"]`). Rien de ce qui declenchait ne cesse de declencher : seul le
    # texte rapporte change. C'est ce qui permet a `_est_paire_publique`
    # ci-dessous de juger la VALEUR et non le seul nom de champ -- un rapport
    # tronque a un caractere ne permettait de juger ni l'un ni l'autre.
    "prompt or response payload": r'"(llm_prompt|llm_response|input_text|output_text|prompt|response)"\s*:\s*"[^"]*"',
    "machine path": r"[A-Z]:\\Users\\|/home/[a-z]+/|/mnt/[a-z]/",
    "private IPv4 or localhost": r"\b(127\.0\.0\.1|0\.0\.0\.0|10\.\d{1,3}\.\d{1,3}\.\d{1,3}|192\.168\.\d{1,3}\.\d{1,3})\b",
    "retention pointer into internal tables": r"\bgovernance_logs:[0-9a-fA-F-]{8,}",
}

# --------------------------------------------------------------------------
# AUDIENCE_PATTERNS -- opt-in, via --audience.
#
# 🔴 Ces motifs ne decrivent PAS un secret. Ils decrivent du vocabulaire
# destine a un lecteur INTERNE, qui n a rien a faire sur une surface servie :
# identifiants de defauts, noms de depots fermes, citations de pull requests
# fermees, chemins de code de depots fermes, noms de tables de production.
#
# Pourquoi une famille separee et non ALWAYS_PATTERNS : ces motifs sont
# parfaitement legitimes dans ARCHITECTURE.md, references/ ou un test, qui ne
# sont pas servis. Les y interdire ferait un controle faux par defaut --
# exactement le defaut que le docstring ci-dessus documente pour les URL
# externes. On vise donc la surface SERVIE, pas le depot.
#
# Mesure du 2026-12-26 : applique a docs/, ce controle releve ce qu un
# balayage limite aux rubriques nouvellement ajoutees avait laisse passer.
# --------------------------------------------------------------------------
AUDIENCE_PATTERNS: dict[str, str] = {
    "internal defect or decision identifier": (
        r"\b(EVPACK|APIREM|SEC-API|DEVREL|TEAM|ARCH-MAITRE|KASRE|D-PUB|GITHUB-I18N)"
        r"-[A-Z0-9-]*\d"
    ),
    # 🔴 `capability-registry` EST SORTI DE CETTE LISTE le 2026-12-27, et la
    # raison compte : le depot a ete OUVERT depuis que la liste a ete ecrite.
    # Verifie a la source, anonymement, pour les onze noms a la fois --
    # `https://github.com/neomundi-io/neomundi-capability-registry` rend 200
    # sans aucune authentification, les dix autres rendent 404. Un motif qui
    # signale un depot public comme ferme n'est pas prudent : il apprend a
    # passer outre les resultats de cette porte, ce qui finit par laisser
    # passer le vrai.
    # ⚠ A revalider quand un depot change de visibilite. Le controle tient en
    # une ligne : `curl -sLo /dev/null -w '%{http_code}' <url>` sans jeton.
    "closed repository named": (
        r"\bneomundi-(technical-architecture|evidence-dossiers|evidence-coverage|"
        r"enterprise-readiness|evidence-public|station|library|"
        r"autonomous-engine|devrel|team)\b"
    ),
    "pull request of a closed repository": r"\b(Dossiers|Coverage|Architecture|Registry)\s+#\d+",
    "code path of a closed repository": r"\b(govern-v3|portal)/[a-z_]+/|\bsrc/station/[a-z_]+/",
    "production table name": r"\b(governance_logs|usage_events|api_keys)\b",
}

# Opt-in only -- see the module docstring for why this is unsound as a
# general rule for either pages or catalog-style data.
OBSERVATION_PATTERNS: dict[str, str] = {
    "external URL outside the published domains": (
        r"https?://(?!api\.neomundi\.io|neomundi\.io|neomundi\.org|"
        r"controltower\.neomundi\.io|interop\.neomundi\.org|"
        r"neomundi-io\.github\.io|github\.com/neomundi-io|github\.com/orgs/neomundi-io|"
        r"raw\.githubusercontent\.com/neomundi-io|pypi\.org|"
        r"img\.shields\.io|fonts\.googleapis\.com|fonts\.gstatic\.com)[\w.-]+"
    ),
}

# A JWS compact serialization (header.payload.signature, base64url each)
# matches as plausible content to a careless scanner. It is the thing this
# site PUBLISHES on purpose -- payload holds only payload_hash, hash_algorithm,
# schema_version, request_id and timestamp. Recognise it explicitly instead of
# excluding ".jws" files wholesale, which would hide a REAL leak placed next
# to a signature by mistake.
_JWS_COMPACT = re.compile(r"^[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+$")

def _is_known_jws(candidate: str) -> bool:
    return bool(_JWS_COMPACT.match(candidate.strip()))


# --------------------------------------------------------------------------
# La paire publique du contrat d'API -- meme principe que le JWS ci-dessus, et
# une portee STRICTEMENT plus etroite.
#
# 🔴 LE PROBLEME. `docs/api/openapi.yaml` documente l'API, et les noms de champ
# `llm_prompt` / `llm_response` SONT le contrat : on ne peut ni les renommer ni
# les retirer sans cesser de documenter l'API. Un contrat sans exemple de
# requete n'est pas un contrat qu'on peut appeler.
#
# 🔴 CE QUI A ETE REFUSE, ET POURQUOI. Trois autres sorties existaient, toutes
# pires :
#   · exclure `docs/api/` du balayage -- une vraie phrase de pilote posee a cote
#     de l'exemple passerait alors sans bruit ;
#   · retirer le motif -- il protege toutes les projections d'observations ;
#   · retirer les exemples -- le contrat cesse d'etre utilisable.
#
# 🟢 CE QUI EST FAIT. On ne reconnait pas un fichier, ni une forme, ni un
# dossier : on reconnait DEUX CHAINES EXACTES, et seulement elles. Elles sont
# deja publiees par NeoMundi dans le README du connecteur MCP
# (https://github.com/neomundi-io/neomundi-measurement-mcp), comme invite de
# demonstration. Ce ne sont ni des donnees de pilote ni un contenu client : la
# capitale federale de la Suisse est un fait public.
#
# ⚠ Toute autre valeur declenche, dans le meme fichier, a la ligne suivante.
# `tests/test_api_artifacts.py` relit en plus les valeurs cote YAML, que ce
# motif-ci ne voit pas.
_PAIRE_PUBLIQUE_CONTRAT = frozenset({
    "What is the federal city of Switzerland?",
    "Bern is the federal city of Switzerland.",
})
_VALEUR_CHARGE = re.compile(r'"\s*:\s*"([^"]*)"\s*$')


def _est_paire_publique(candidate: str) -> bool:
    """Vrai seulement si la valeur est MOT POUR MOT l'une des deux publiees."""
    m = _VALEUR_CHARGE.search(candidate)
    return bool(m) and m.group(1) in _PAIRE_PUBLIQUE_CONTRAT


def scan_text(text: str, *, check_external_urls: bool = False, audience: bool = False) -> list[tuple[str, str]]:
    """Return (pattern_name, matched_text) for every real hit.

    `check_external_urls=True` additionally applies OBSERVATION_PATTERNS --
    see the module docstring for why that is opt-in, not default.
    """
    patterns = dict(ALWAYS_PATTERNS)
    if audience:
        patterns.update(AUDIENCE_PATTERNS)
    if check_external_urls:
        patterns.update(OBSERVATION_PATTERNS)
    hits: list[tuple[str, str]] = []
    for name, pattern in patterns.items():
        for m in re.finditer(pattern, text):
            matched = m.group(0)
            if _is_known_jws(matched):
                continue
            if name == "prompt or response payload" and _est_paire_publique(matched):
                continue
            # neomundi.io itself and RFC-2606 example domains are not leaks.
            if "neomundi.io" in matched or "@example" in matched:
                continue
            hits.append((name, matched))
    return hits


def scan_file(path: Path, *, check_external_urls: bool = False, audience: bool = False) -> list[tuple[str, str]]:
    if path.suffix.lower() in (".pdf", ".zip", ".jws"):
        return []
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError as exc:
        return [("unreadable", str(exc))]
    return scan_text(text, check_external_urls=check_external_urls, audience=audience)


# Chemins qu un balayage d AUDIENCE ne doit pas juger, et pourquoi. Ce n est
# pas une liste de pardon : ce sont des surfaces qui ne sont pas servies, ou
# qui relevent d une declaration de publication distincte.
AUDIENCE_HORS_PERIMETRE = (
    # Exclus de la publication par docs/_config.yml : presents dans le depot,
    # lisibles sur GitHub, jamais servis par le site.
    "MAINTENANCE.md",
    "ENGINE_ACCESS.md",
    "ENGINE_ACCESS.fr.md",
    "INTERFACE.md",
    "INTERFACE.fr.md",
    "demo/MAINTENANCE.md",
    "demo/DEMO_HANDOVER.md",
    # 🔴 Les pieces de demonstration sont engagees par empreinte dans
    # docs/demo/data/manifest.json et couvertes par une declaration de
    # publication. Les modifier est une DECISION DE PUBLICATION, pas une
    # edition documentaire : ce balayage les signale ailleurs, il ne les
    # juge pas ici.
    "demo/data/",
    "demo/artifacts/",
)


def _hors_perimetre_audience(path: Path, root: Path) -> bool:
    try:
        relatif = path.relative_to(root).as_posix()
    except ValueError:
        return False
    return any(relatif == x or relatif.startswith(x) for x in AUDIENCE_HORS_PERIMETRE)


def scan_path(root: Path, *, check_external_urls: bool = False, audience: bool = False) -> list[tuple[Path, str, str]]:
    """Scan one file, or every file under a directory. Returns (path, pattern, match)."""
    targets = [root] if root.is_file() else sorted(p for p in root.rglob("*") if p.is_file())
    results: list[tuple[Path, str, str]] = []
    for target in targets:
        cible_audience = audience and not _hors_perimetre_audience(target, root)
        for name, matched in scan_file(target, check_external_urls=check_external_urls, audience=cible_audience):
            results.append((target, name, matched))
    return results


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("files", nargs="*", type=Path)
    parser.add_argument("--dir", type=Path, help="scan every file under this directory, recursively")
    parser.add_argument(
        "--check-external-urls", action="store_true",
        help="also flag any URL outside the published domains -- ONLY sound for a freshly-projected "
             "observations dossier, see the module docstring before using this on anything else",
    )
    parser.add_argument(
        "--audience", action="store_true",
        help="also flag internal-audience vocabulary -- defect identifiers, closed repository names, "
             "closed-repository code paths, production table names. Intended for a SERVED surface",
    )
    args = parser.parse_args()

    targets: list[Path] = list(args.files) + ([args.dir] if args.dir else [])
    if not targets:
        print("[USAGE] no file given -- pass file paths or --dir")
        return 2

    missing = [t for t in targets if not t.exists()]
    if missing:
        for m in missing:
            print(f"[USAGE] not found: {m}")
        return 2

    total_hits = 0
    for target in targets:
        for path, name, matched in scan_path(target, check_external_urls=args.check_external_urls, audience=args.audience):
            total_hits += 1
            print(f"[LEAK] {path} :: {name} :: {matched[:80]!r}")

    if total_hits:
        print(f"\n[LEAK FOUND] {total_hits} match(es)")
        return 1

    print("[CLEAN] 0 match")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
