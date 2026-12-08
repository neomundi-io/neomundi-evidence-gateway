# Maintaining the EU AI Act Evidence Pack demonstration

**Live:** <https://neomundi-io.github.io/neomundi-evidence-gateway/demo/>
**Source:** `docs/demo/` on `main`. GitHub Pages serves `/docs` from `main`.

This page is **static**. No build step, no framework, no dependency, no
tracking, no account. One HTML file, four JSON files, four downloadable
artifacts.

---

## 1. What is published, and where it came from

| path | origin |
|---|---|
| `index.html` | hand-written; the whole demo — CSS and JS inline |
| `data/integrations.json` | **copied unchanged** from `neomundi-io/neomundi-integrations` → `registry.json` |
| `data/observations.json` | documented **projection** of the 248 items of dossier `eu-ai-act-v1-2026-11` |
| `data/coverage.json` | the 30 requirements, with the **v1** level and the **replayed** level |
| `data/manifest.json` | SHA-256 of every other published file |
| `artifacts/evidence-pack-248-original.zip` | the **original** Evidence Pack, byte-for-byte |
| `artifacts/evidence-pack-248-original.zip.jws` | detached **Ed25519** attestation over the pack's bytes — `EdDSA`, `kid nm-ev-recherche-202611-1`; the only file here that establishes an origin |
| `artifacts/executive-report.pdf` | rendered from that pack's payload, replayed coverage |
| `artifacts/detailed-evidence-report.pdf` | same, requirement by requirement |

🔴 **`manifest.json` is absent from its own list.** A container does not
contain its own digest.

🟢 **The `.jws` is not optional cargo.** It is fingerprinted in
`manifest.json` like every other file, and §2's regeneration script picks it
up automatically (it globs `artifacts/*`). But nothing above told a maintainer
it exists or why — a regeneration that lost it would go unnoticed until the
in-page verifier reported the pack as unattested.

---

## 2. Regenerating the artifacts

The generator lives in the **private** engine repository, not here.

```sh
# in neomundi-evidence-dossiers, with WeasyPrint available
python batir_demo.py <corpus>/dossier.zip . <output>
```

It then copies `output/artifacts/*` and `output/data/*` into `docs/demo/`,
and `registry.json` into `docs/demo/data/integrations.json`.

The 30 requirements in `docs/demo/data/coverage.json` belong to the historical
pack and its replay. The Coverage page uses a separate, allow-listed projection
of the current mapping. Generate it from the mapping and referential at the
same reviewed Dossiers commit:

```sh
python tools/project_current_coverage.py <mapping.yaml> <referential.yaml> docs/data/coverage-current.json
python tools/generate_manifest.py --base docs/data --include . --out docs/data/manifest.json --generated-on <YYYY-MM-DD>
```

The projection uses PyYAML. It publishes only requirement identifiers,
technical and legal-review statuses, and public legal-text locators.

If regenerating the executive PDF for this historical replay, add its
provenance label before regenerating the manifest. The label uses pypdf and
ReportLab. The original signed ZIP and detached attestation are separate.

```sh
python tools/label_executive_replay.py <fresh-executive-report.pdf> docs/demo/artifacts/executive-report.pdf
```

🔴 **Regenerate the manifest last**, and never by hand — this used to be a
heredoc pasted here; it is now a tested, versioned script
(`EVPUBSURF-AUDIT` named the asymmetry: *"the verification is an épreuve, the
generation is prose"*):

```sh
python tools/generate_manifest.py \
  --base docs/demo --include artifacts --include data \
  --out docs/demo/data/manifest.json --generated-on <YYYY-MM-DD>
```

`--generated-on` is required and never read from the clock: two runs against
the same files, on two different days, must agree except on that one stamped
field. `tests/test_generation_manifeste.py` checks that this tool reproduces
the manifest actually published here, byte for byte — a standing regression
test, not a one-time check.

⚠ **A published file missing from the manifest cannot be verified by its
recipient.** The in-page verifier will report it as *unknown file* — which is
correct, and is the symptom to watch for after any update.

---

## 3. Before publishing any new observation data

Run the content audit. It is not optional: a public repository has already
leaked pilot names once.

🟢 **This is now two things, not a heredoc to paste.** `controle_aucun_secret`
in `tests/test_demo_publique.py` already re-checks everything actually
published here, in CI, on every push — it is the backstop, and it predates
this mission. Before projecting a *new* dossier into `data/observations.json`
in the first place, scan the raw `dossier.json` the same way, with the shared
pattern library (`tools/fuite.py`) rather than a one-off regex pasted here:

```sh
python -c "import zipfile,pathlib; pathlib.Path('dossier.json').write_bytes(
    zipfile.ZipFile('<corpus>/dossier.zip').read('dossier.json'))"
python tools/fuite.py dossier.json --check-external-urls
```

`--check-external-urls` is deliberately opt-in everywhere else in this tool —
see `tools/fuite.py`'s own docstring — but it is exactly right **here**: a
freshly-extracted observations dossier is supposed to be self-contained
measurement data, so any external URL in it is suspicious by construction.
Running it against a catalog or a hand-authored page would be the wrong use
of this flag; running it against a dossier about to be projected is the one
case it was built for.

**Expected: zero on every line.** The 248-observation corpus published here
was audited this way on 2026-11-29 — zero on every line. The JWS strings that
a naive scan flags are the **RGC signatures themselves**; their payload holds
only `payload_hash`, `hash_algorithm`, `schema_version`, `request_id` and
`timestamp` — `tools/fuite.py` recognises the JWS compact form explicitly and
skips it, so this no longer needs re-explaining per scan.

🔴 `integrity.retention_reference` is **stripped** from the projection: it
names an internal table and row (`governance_logs:<uuid>`), it sits outside
the attestation (`APIREM-031`), and it teaches a verifier nothing. It stays
intact in the original archive.

---

## 3bis. The verification route answers 403 to a bare script

Checked live on 2026-11-29: every one of a 12-contract sample verifies
`valid`, `signature_valid` and `payload_hash_match` through
`https://api.neomundi.io/v1/rgc/verify/<request_id>`, with no key.

But a script that sends no `User-Agent` gets **403 Forbidden** -- that is
**Cloudflare**, not the route and not a missing key. `curl` sends its own
agent and works, which is why the recipe on the page is a `curl` recipe.

Keep it that way. A Python or `fetch` recipe added here must set an explicit
`User-Agent`, or every visitor who copies it will conclude the verification
route is broken.

## 4. The four notions the page must never merge

Any edit that blurs these is a regression, whatever it looks like.

| notion | established by | and **not** by |
|---|---|---|
| **Integrity** | the SHA-256 manifest | anything about origin |
| **Authenticity** | the Ed25519 signature on each RGC contract | anything about an answer being true |
| **Provenance** | adapter, measurement version, contracts resolved | which text was measured — no digest of the input exists |
| **Regulatory coverage** | the coverage matrix | a compliance rate. It never becomes one |

---

## 5. Things this page must keep saying

Remove any of these and the page stops being honest.

- An Evidence Pack is **not a certification**, not a declaration of
  conformity, not legal advice.
- **No coverage level means “compliant.”**
- The observations are **historical**, measured under version `3.5.0`, and
  **not a live feed**.
- **0 requirements are fully documented by measurement** — and that is the
  result, not a gap in the page.
- **30 / 30 mappings are not reviewed by a lawyer.**
- The **scope is not established**: no route reachable with an API key
  enumerates a period.
- Verification attests **issuance and integrity**, never veracity.

---

## 6. Known limits of the page itself

| | |
|---|---|
| `observations.json` weighs **429 kB** | fine on desktop and 4G, noticeable on a slow link. Split by month if the corpus grows |
| the explorer paginates at **60 rows** | 248 rows at once made the renderer stall during testing |
| coverage is **frozen at generation time** | it is not recomputed in the browser; regenerate the JSON to update it |
| the page is **English only** | the rest of the repository is bilingual |
| no analytics, no cookies | deliberate, and worth keeping |

---

## 7. What must never be added here

- The **private engine**, or any part of it.
- Any **API key**, token, account identifier or customer content.
- A **live call** to the Measurement API — the demo must work with no account
  and no key.
- Any sentence that could read as a **conformity verdict**.
