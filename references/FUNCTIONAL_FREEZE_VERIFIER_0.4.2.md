# Functional freeze — public verifier `0.4.2`

**Frozen on 2026-11-30.** This document states what the published verifier is,
what it was measured to do, and what changing it costs. It is the reference a
third party — or a future session — reads before touching the verifier.

🔴 **A freeze is not a claim of perfection.** It is a commitment: the surface
below does not move without a version that says so, and the residual defects
in §8 are declared rather than discovered later.

---

## 1. What is published

| | |
|---|---|
| package | `neomundi-evidence-verify` on [PyPI](https://pypi.org/project/neomundi-evidence-verify/) |
| version | **`0.4.2`**, published 2026-11-30 |
| wheel | `neomundi_evidence_verify-0.4.2-py3-none-any.whl` · **128 683 bytes** · `sha256 ea727289a3a7472f619874962645279759927c4cbebbea8ad33a86ff6cb08a64` |
| sdist | `neomundi_evidence_verify-0.4.2.tar.gz` · **163 946 bytes** · `sha256 f03f0b6d576f5e2c0200f53b4142cf4b2e82344741f0ea0e1ae9b2d12f3a641a` |
| source revision | **`5cec57a690c291a5e7fc055c9264a0ebffe30b46`**, tagged **`v0.4.2`** |
| protocol revision | `1.0.0-rc.1` |
| frozen conformance corpus | `1.3.0` — **unchanged** by this release |
| licence | Apache-2.0 · Python ≥ 3.11 · **no mandatory dependency** |

🟢 **The wheel served by the index carries this tree.** The six verifier files
inside the wheel **downloaded from PyPI** are byte-identical to
`verifier/*.py` at `5cec57a`, and no private file is in it — 16 entries,
measured 2026-11-30.

### Install

```sh
pip install "neomundi-evidence-verify[attestations]"
neomundi-evidence --version     # neomundi-evidence 0.4.2 (protocole 1.0.0-rc.1, corpus 1.3.0)
```

🔴 **The extra is not decorative.** Without `cryptography`, no signature is
checked: both signature lines read `NOT TESTED` — never `PASS` — and strict
mode returns exit `2`. Measured in an empty virtualenv: `13 PASS, 0 FAIL,
4 NOT TESTED` instead of `15 PASS, 0 FAIL, 2 NOT TESTED`.

---

## 2. The frozen command surface

| | frozen value |
|---|---|
| subcommands | `verify`, `attest`, `timestamp`, `submission`, `doctor` |
| `verify` options | `--corpus`, `--jwks`, `--attestation`, `--trust-store`, `--allow-test-keys`, `--strict`, `--json`, `--lang` |
| machine report | `neomundi.evidence.verification-report/1` — fields `schema`, `archive`, `archive_sha256`, `corpus`, `controls`, `counts`, `verdict`, `strict`, `required_not_demonstrated`, `exit_code`, `does_not_establish` |

### The five exit codes — part of the contract, not an implementation detail

| code | meaning | measured on |
|---|---|---|
| `0` | no control FAILED | the public pack, and `A-05-archive-valid` |
| `1` | **a control FAILED** | `D-10-archive-member-tampered`, and the falsified pack |
| `2` | `--strict`, and a **required guarantee was not demonstrated** | `A-05` with `--strict` |
| `3` | the verifier is **absent** | `doctor` surface |
| `4` | **incorrect usage** | a path that does not exist |

🔴 **Changing the meaning of a flag or of an exit code is a breaking change
and takes a major version.** `0.4.2` already paid this rule once: `0.4.0` was
not `0.3.1`, because one verdict changed on a format already supported.

🟢 **Codes and verdicts concord.** Measured from the index on 2026-11-30:
code `0` with zero `[FAIL]` lines; code `1` with exactly one; code `2` with
zero `[FAIL]` but one announced missing guarantee; code `4` with **no**
`BILAN` line at all — nothing was verified, and the output does not pretend
otherwise.

---

## 3. The seventeen control lines, on the published pack

Measured with the package installed **from PyPI** in an empty virtualenv, on
`evidence-pack-248-original.zip` downloaded from the public demonstration.

```
[PASS      ]  1 aucun membre ne sort du repertoire cible
[PASS      ]  2 integrite interne du ZIP
[PASS      ]  3 membres attendus par le schema neomundi.evidence.dossier/1
[PASS      ]  4 empreintes des 6 membres declares
[PASS      ]  5 chaque membre est couvert par une empreinte
[PASS      ]  6 concordance manifeste / dossier
[PASS      ]  7 coherence des decomptes declares          248 items, 5 decomptes
[PASS      ]  8 referentiels livres conformes aux declares 2 empreintes
[PASS      ]  9 empreinte canonique recalculee            248/248
[PASS      ] 10 empreinte presente dans la charge signee  248/248
[PASS      ] 11 identifiant de requete concordant         248 items
[PASS      ] 12 aucun item en double                      248 distincts
[PASS      ] 13 signatures Ed25519 des items              248/248, cle hors archive
[NOT TESTED] 14 relecture juridique des correspondances   0 relue sur 30
[PASS      ] 15 ancrage au niveau du dossier              attestation detachee verifiee
[PASS      ] 16 aucun secret ni chemin de machine dans l archive
[NOT TESTED] 17 origine et horodatage de l archive        aucune signature tierce

BILAN : 15 PASS, 0 FAIL, 2 NOT TESTED          exit 0
MODE STRICT : toutes les garanties requises sont demontrees.
```

🔴 **`NOT TESTED` is a third state, and it is never a soft pass.** Lines 14
and 17 name what no local check can establish. Two of them are **required**
guarantees when the material is supplied, so `--strict` reports them.

---

## 4. The central ordeal — and it is the reason this version exists

Before `0.3.0`/`0.4.x`, a dossier's **composition** was not anchored.

| the artefact | what the verifier said |
|---|---|
| authentic pack | `15 PASS, 0 FAIL, 2 NOT TESTED` · exit `0` |
| **ten observations removed, every declared count repaired, `checksums.sha256` recomputed, verified WITHOUT the attestation** | `14 PASS, **0 FAIL**, 3 NOT TESTED` · exit **`0`** |
| the same falsified copy, **with** the attestation | `14 PASS, **1 FAIL**, 2 NOT TESTED` · exit **`1`** |

In the falsified case the declared counts are coherent (238 items, 5 counts
concord) and **238/238 signatures verify**. **Only `ancrage au niveau du
dossier` refuses.** Each signature attests one observation; none attests the
collection.

```
MODE STRICT : sans objet -- un controle a ECHOUE, et c est lui qui decide du code de sortie (1).
```

---

## 5. The trust material — obtained elsewhere, always

| | |
|---|---|
| key ring | `GET https://api.neomundi.io/v1/rgc/jwks` — keyless, free |
| trust store | [`trust/trust-store.json`](../trust/trust-store.json) · 3038 bytes · `sha256 dac94e8ad4baf0a48fe94b8006a238d970d242cdc52b8d9dd51294777751598d`, published on a second channel |
| attestation | `evidence-pack-248-original.zip.jws` · 1939 bytes · `sha256 6afe2787dc11d30651e51a7a9d9e8b80db33e613d7cb0746072e690c26e9367c` |
| attestation key | `nm-ev-recherche-202611-1`, identity `nm-recherche`, `legal_capacity_to_attest: experimental` |

🔴 **A key delivered inside the archive is never a root of trust** — it would
answer the question it poses. Both `--jwks` and `--trust-store` name files
obtained outside the archive, and the verifier says so when they are missing.

---

## 6. What holds the freeze — the permanent cross-checks

A freeze held by memory is not held. These are CI steps.

| guard | what it refuses |
|---|---|
| `tests/test_dossier_adversarial.py` | a format change that the verifier would no longer read — run on the **really published** pack |
| `tests/test_ancrage_dossier.py` | a composition falsification passing; **24 cases**, 16 vectors, each also asserting that item controls stay green |
| `tests/planchers.py` | **a control going green by deletion** — 129 cases over 9 suites, with a measured floor each |
| `tests/test_options_documentees.py` | an option documented on a public surface and absent from the **distributed** wheel, and a signature command published without naming its extra |
| `publish.yml` · pre-upload | a public command published without having been executed with the wheel about to be uploaded |
| `publish.yml` · job `index` | a publication not followed by verification of **what the index actually serves** |
| the frozen corpus `1.3.0` | a verdict silently changing on 50 cases in 7 families |

🔴 **A control must never be turned green by deleting its test.** That is what
the ratchet exists for, and its reciprocal is measured: one case removed from
a six-case suite leaves that suite at `5 PASS, 0 FAIL` — **green** — and the
ratchet reports `5 cases < floor 6`.

---

## 7. What this verifier does **not** establish

Reproduced from the machine report, which computes it rather than hard-coding
it:

- **exhaustiveness** — nothing establishes that the observed interactions are
  all of them, nor what share of real use they represent;
- **origin and date** — no trusted clock, no external anchor: declared
  timestamps stay declared;
- **that the execution took place**, and that any answer was true;
- **legal validity of the regulatory mappings** — a matching digest
  establishes none. The 30 EU AI Act and 65 ISO 42001 mappings are
  `not_reviewed`, and **no signature will ever validate them**.

🔴 **No compliance, no certification, no conformity verdict.** The anchoring
establishes the integrity and authenticity of a **composition**: this exact
set of observations, this manifest, this referential, these mappings, these
reports, this declared scope.

🔴 **And the review is not independent.** The author of the verifier, of the
falsification vectors and of their review is the same. What was performed is
an **adversarial self-review** — it found five real defects, and it is not
independence. An independent replay remains open.

---

## 8. Residual defects, declared

| | state |
|---|---|
| 🔴 **the wheel is not byte-reproducible** | `0.4.2` on PyPI and `0.4.2` on TestPyPI have different digests. Measured: the **16 members have identical content**, and **all 16 ZIP timestamps differ**. The served code is the same; the build is not deterministic, so a third party cannot rebuild the wheel and compare. The anchor remains the digest published by the index. `SOURCE_DATE_EPOCH` is honoured by the **dossier engine**, not by the wheel build |
| 🔴 **248 internal retention references** inside the published archive | declared debt. They equal `governance_logs:` plus the already-public `request_id`, so they expose the internal table name and nothing more. Removing all 248 leaves **248/248 signatures valid** — measured. The correction belongs to the **next pack generation**: touching the archive would change its digest, the site synchronisation **and** the attestation posted over it. The demonstration's own checker reports this `NOT TESTED` — never `PASS` — while they are there |
| 🔴 **the official surface does not serve the attestation** | `https://neomundi.io/.../artifacts/evidence-pack-248-original.zip.jws` returns **404**, so step 4 cannot be run from neomundi.io. Its manifest declares 6 files; the GitHub demonstration declares 7, and **7/7 digests concord**. Handover item for the neomundi.io session |
| ⚠ **earlier releases were never tagged** | `v0.4.2` is the repository's **first** tag. `0.1.0`, `0.2.0` and `0.2.1` are on the index without a tag naming the revision they were built from. Not retro-fitted here: a wrong tag would be worse than none |
| ⚠ **unbounded detailed report** | the detailed evidence report has no page cap (266 pages at 248 observations). Open by design |
| ⚠ **`confidentialite: "privee"` hard-coded** | in the dossier engine, a separate repository. Open |

---

## 9. What breaking this freeze costs

| change | what it requires |
|---|---|
| a new control line, or a line changing state on a supported format | a **minor** version, and a version block naming **who is affected** |
| the meaning of a flag, or an exit code | a **major** version — the five codes are the contract |
| the report schema | a new `neomundi.evidence.verification-report/N`, the old one kept readable |
| a change to the frozen corpus | a new corpus `VERSION`, its digests regenerated, and the reason recorded |
| a dossier format change | must be run against **this** verifier before merging |
| a verifier change | must be run against the **existing** dossiers and the frozen corpus |
| any artefact publication | must trigger verification of **what is actually distributed** |

---

## 10. Reproduce this freeze yourself

🔴 **A freeze that names a version number freezes nothing — a number can be
republished.** Every byte this procedure fetches is pinned below, and the four
digests in §1 and §5 are what "frozen" means here.

| what you fetch | bytes | sha256 |
|---|---|---|
| the wheel | 128 683 | `ea727289a3a7472f619874962645279759927c4cbebbea8ad33a86ff6cb08a64` |
| the pack | 1 831 471 | `9912647a59df83b0ecf9969c216e4e4e244fc3b5005a9e51b94a3fe2477d0d1d` |
| the attestation | 1 939 | `6afe2787dc11d30651e51a7a9d9e8b80db33e613d7cb0746072e690c26e9367c` |
| the trust store | 3 038 | `dac94e8ad4baf0a48fe94b8006a238d970d242cdc52b8d9dd51294777751598d` |

```sh
python -m venv v && v/bin/pip install "neomundi-evidence-verify[attestations]==0.4.2"
v/bin/neomundi-evidence --version

curl -o pack.zip https://neomundi-io.github.io/neomundi-evidence-gateway/demo/artifacts/evidence-pack-248-original.zip
curl -o pack.zip.jws https://neomundi-io.github.io/neomundi-evidence-gateway/demo/artifacts/evidence-pack-248-original.zip.jws
curl -o jwks.json https://api.neomundi.io/v1/rgc/jwks
curl -o trust-store.json https://raw.githubusercontent.com/neomundi-io/neomundi-evidence-gateway/v0.4.2/trust/trust-store.json

v/bin/neomundi-evidence verify pack.zip \
  --jwks jwks.json --attestation pack.zip.jws \
  --trust-store trust-store.json --strict
# 15 PASS, 0 FAIL, 2 NOT TESTED -- exit 0
```

Then break it: re-zip the archive with one observation removed and every
declared count repaired. Every item control stays green, and the anchor
refuses with exit `1`. **That contrast is the product.**
