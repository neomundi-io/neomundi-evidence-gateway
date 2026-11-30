# `EVPACK-074` — handover to the NeoMundi.io session

**Written 2026-11-30, from the Evidence Gateway session.** Everything below is
measured, not retyped from a document. Nothing on NeoMundi.io has been touched
from here: the GTM consolidation owns that surface.

🔴 **One sentence.** The official demonstration serves the Evidence Pack but
**not its attestation**, so the one control that establishes the pack's
completeness **cannot be run from neomundi.io** — and the page still says the
published verifier cannot read this format, which stopped being true on
2026-11-30.

---

## 1. The gap, measured

| measurement, 2026-11-30 | result |
|---|---|
| `GET …/assets/evidence/eu-ai-act-v1-2026-11/artifacts/evidence-pack-248-original.zip` | **200**, 1 831 471 bytes |
| `GET …/artifacts/evidence-pack-248-original.zip.jws` | 🔴 **404** |
| files declared by `…/data/manifest.json` | **6** |
| files declared by the GitHub demonstration manifest | **7** |
| digests of the 6 files you serve, against your own manifest | 🟢 **6/6 concord** — size **and** digest |
| your pack against the GitHub pack | 🟢 **byte-identical** (`9912647a…`) |

🟢 **What you serve is correct.** Nothing you publish is wrong — one file is
**missing**, and the page's claims about the verifier have been overtaken.

---

## 2. The seven artefacts — exact sizes and digests

Source of truth: `docs/demo/data/manifest.json` at the pinned revision in §3.
`manifest.json` is absent from its own list, by design: a container does not
contain its own digest.

| published path | bytes | sha256 |
|---|---|---|
| `artifacts/evidence-pack-248-original.zip` | 1 831 471 | `9912647a59df83b0ecf9969c216e4e4e244fc3b5005a9e51b94a3fe2477d0d1d` |
| 🔴 `artifacts/evidence-pack-248-original.zip.jws` | **1 939** | `6afe2787dc11d30651e51a7a9d9e8b80db33e613d7cb0746072e690c26e9367c` |
| `artifacts/executive-report.pdf` | 149 106 | `289866db44099fde7c81209430f59d0d5ab60d68b552f86f8174dc6f525628a3` |
| `artifacts/detailed-evidence-report.pdf` | 902 953 | `31e50a543e0abd191d6bfb0e2cc3d40a85692f515dba5f473f5cb4ec65d3e46d` |
| `data/observations.json` | 439 081 | `78ac748246f7fa659cb693fc9be3bfd9db168d93b9eb9c5013b26bf86ccab1a1` |
| `data/coverage.json` | 21 659 | `7c4b2da21562d600fe67a036255ade67107193ffd953123cd1e3524e55c0fcf6` |
| `data/integrations.json` | 47 138 | `a3c5dff2a1864bf6997791392068524cf1cbd9f9da3c5985c3e6942b3ede4f34` |

For reference, the manifest that declares them:
`manifest.json` · `sha256 742de3ea1fb8d0fcda37bad07237c911be738db3a83f23e497adf28313638525`.

🔴 **The `.jws` is the only file here that establishes an **origin**, and the
only one that anchors the pack's **composition**.** The other six are
established by digest alone: anyone holding a file computes the same digest,
which proves integrity and says nothing about where it came from.

### 🔴 How to transfer the `.jws` — and why a text edit would destroy it

Measured on the file: **1 939 bytes · exactly one `LF`, at the end · zero
`CR` · zero byte above 127 · compact JWS, two dots, one line.**

🔴 **If that single `LF` becomes a `CRLF`, the file is 1 940 bytes and its
digest is no longer `6afe2787…`.** Your manifest would then declare a digest
the served file does not produce, and your own page's drop-zone checker would
report *altered*. The attestation would be useless for the dumbest possible
reason.

This is not hypothetical on that surface: the site serves bytes in `CRLF`
where the repository copies are `LF`, and the editing channel refuses
multi-line edits (`422`).

- publish it as a **binary file upload** — never through a text edit;
- **verify after deployment**:
  `curl -s <url>/evidence-pack-248-original.zip.jws | sha256sum` must return
  `6afe2787dc11d30651e51a7a9d9e8b80db33e613d7cb0746072e690c26e9367c`, and
  `curl -sI` must announce **1939**;
- 🔴 **if the channel cannot carry 1 939 bytes verbatim, do not publish the
  file at all.** An altered `.jws` is **worse** than an absent one: absence
  renders `NOT TESTED`, alteration renders `FAIL`, and a reader will conclude
  the pack is forged.

⚠ Same family as every line-ending trap in this chain: **a verifier can accuse
the evidence because of the reader's platform.** In this repository it is
closed by `.gitattributes` — `-text` on every digest-bearing tree, and
measured: all **197** such files have a git object **byte-identical** to the
working copy. On your surface the upload channel is the link to watch.

---

## 3. The revision to pin

| | |
|---|---|
| pin **this** | **`0206b2386bd7b58470d777b6320eb78720edeced`** — `neomundi-io/neomundi-evidence-gateway`, `main` |
| you currently pin | `154a88d3100580ee176bfb4f322b7684733a0695` — it predates the attestation |
| verifier release | tag **`v0.4.2`** → `5cec57a690c291a5e7fc055c9264a0ebffe30b46` |

⚠ **Two different things, and they are not interchangeable.** `0206b23` is the
revision that carries **the seven artefacts and the corrected page text**.
`v0.4.2` is the revision the **published wheel** was built from. Pin the first
for your synchronisation; cite the second when you name a verifier version.

🟢 **What re-pinning does NOT change, measured between the two revisions.**
Compared as git objects, `154a88d3` → `main`:

| file | |
|---|---|
| `data/coverage.json` | **unchanged** — same object |
| `data/observations.json` | **unchanged** |
| `data/integrations.json` | **unchanged** |
| `data/manifest.json` | **changed** — and it is the only one, because it is where the 7ᵗʰ file is declared |

So a consumer that reads the three data files and recomputes from them — the
home page's indicator band does exactly that — **cannot be disturbed by this
re-pin**. The only thing that moves is the file that declares the attestation.

⚠ That is true of *this* re-pin, not of re-pinning in general. Keep the habit
of looking at any page that recomputes from these files after a
synchronisation: six missing indicators mean a data file moved.

🔴 **Never pin a branch.** A branch moves, and your `sync-evidence.py` would
no longer be able to demonstrate what it synchronised.

⚠ **And read that SHA from `git`, never from this table.** The first draft of
this very document carried a **mistyped** SHA — the rule exists because the
mistake is easy:

```sh
git ls-remote https://github.com/neomundi-io/neomundi-evidence-gateway main
```

`0206b2386bd7b58470d777b6320eb78720edeced` is the revision that carries the **seven artefacts and the
corrected page text**. Later commits on `main` are documentation only and
change **no artefact** — if you pin a newer one, confirm the seven digests in
§2 still hold.

---

## 4. The statements that are no longer true

Measured on `https://neomundi.io/demo-euai-act/`, 2026-11-30: `0.2.1` appears
**three times**, `0.4.2` **zero**, `attestation` **zero**, `--jwks` **zero**.

| your page says | what is true |
|---|---|
| “**The published package does not yet verify the pack above**, and we will not pretend otherwise.” | PyPI serves **`0.4.2`** since 2026-11-30, **and it reads `neomundi.evidence.dossier/1`.** |
| “PyPI serves `0.2.1`, which reads Evidence *archives* …” | correct **about `0.2.1`**, and `0.2.1` is no longer what the index serves |
| “🔴 **It is not on PyPI yet**, and until it is, the commands above are what a third party can run.” | it is on PyPI, and the anchoring command is runnable |

### 🔴 Do not delete those sentences — **date** them

A pinned `0.2.1` still returns `FAIL — schema inconnu` and exit `1` on this
dossier, and **that refusal is correct**: a verifier declining to vouch for a
format it cannot read. Erasing the sentence would lose a true and useful fact.
The GitHub demonstration took this exact route, and the wording it now uses is
available to copy:

> 🟢 **The published package verifies this pack.** PyPI serves `0.4.2` since
> 2026-11-30. On the 248 items of this artifact it checks the canonical digest
> **recomputed from the archive**, its match with the digest **inside the
> signed payload**, and the **Ed25519 signature** of each item against a key
> obtained **independently** of the archive — `248/248` on all three — and,
> with step 4, the **anchoring of the whole composition**.
>
> ⚠ **Until 2026-11-30 this page said the opposite**, and it was true then:
> PyPI served `0.2.1`, which does not know `neomundi.evidence.dossier/1` and
> returns `FAIL · schema unknown` with exit code `1` on this dossier — a
> verifier refusing to vouch for a format it cannot read, which is the correct
> answer. 🔴 **So check what you installed**: `neomundi-evidence --version`.

---

## 5. Making strict verification playable from your surface

Four files are needed, and **two of them must not come from your site** —
that is the point of the control, not an inconvenience.

| file | where it must come from |
|---|---|
| the pack | 🟢 your surface |
| the attestation `.jws` | 🟢 your surface — **this is what is missing** |
| the key ring | `GET https://api.neomundi.io/v1/rgc/jwks` — keyless, free |
| the trust store | `https://raw.githubusercontent.com/neomundi-io/neomundi-evidence-gateway/v0.4.2/trust/trust-store.json` · 3 038 bytes · `sha256 dac94e8ad4baf0a48fe94b8006a238d970d242cdc52b8d9dd51294777751598d` |

🔴 **Do not mirror the trust store on neomundi.io.** A root of trust served by
the same host as the artefact answers the question it poses. Link to it; the
digest above is published on a second channel so a reader can confront them.

### The command to publish, once the `.jws` is served

```sh
pip install "neomundi-evidence-verify[attestations]"

curl -O https://neomundi.io/<your-path>/artifacts/evidence-pack-248-original.zip
curl -O https://neomundi.io/<your-path>/artifacts/evidence-pack-248-original.zip.jws
curl -o jwks.json        https://api.neomundi.io/v1/rgc/jwks
curl -o trust-store.json https://raw.githubusercontent.com/neomundi-io/neomundi-evidence-gateway/v0.4.2/trust/trust-store.json

neomundi-evidence verify evidence-pack-248-original.zip \
  --jwks jwks.json \
  --attestation evidence-pack-248-original.zip.jws \
  --trust-store trust-store.json \
  --strict
```

**Expected, and measured from your own pack on 2026-11-30:**

```
BILAN : 15 PASS, 0 FAIL, 2 NOT TESTED
MODE STRICT : toutes les garanties requises sont demontrees.          exit 0
```

🔴 **The extra is not optional.** Without `cryptography`: `13 PASS, 0 FAIL,
4 NOT TESTED` and exit `2`. **Never publish a figure next to a bare
`pip install`** — both signature lines then read `NOT TESTED`, never `PASS`.

### The contrast that is the demonstration

Re-zip the archive with ten observations removed, **every declared count
repaired** and `checksums.sha256` recomputed, then run the same command:

```
[PASS] coherence des decomptes declares  - 238 items, et 5 decompte(s) concordent
[PASS] signatures Ed25519 des items      - 238/238 verifiees
[FAIL] ancrage au niveau du dossier      - concordance avec l archive
                                                                      exit 1
```

**Every item-level control stays green. Only the anchor refuses.** And without
the attestation that same falsified copy returns `14 PASS, 0 FAIL`, exit `0`
— which is exactly what the world saw before this release.

---

## 6. What to verify **after** deployment

🔴 A deployment is not a measurement. Run these, and keep the output.

```sh
B=https://neomundi.io/<your-path>

# 1. the seven files are served, and their digests are the published ones
curl -s $B/data/manifest.json -o m.json
python - <<'PY'
import hashlib, json, urllib.request
B = "https://neomundi.io/<your-path>"
m = json.load(open("m.json"))
print("files declared:", len(m["files"]))
for f in m["files"]:
    o = urllib.request.urlopen(B + "/" + f["file"]).read()
    ok = hashlib.sha256(o).hexdigest() == f["sha256"] and len(o) == f["bytes"]
    print(("OK   " if ok else "ECART"), f["file"])
PY

# 2. the attestation is really served, and is the right one
curl -sI $B/artifacts/evidence-pack-248-original.zip.jws | head -1
curl -s  $B/artifacts/evidence-pack-248-original.zip.jws | sha256sum
# expected: 6afe2787dc11d30651e51a7a9d9e8b80db33e613d7cb0746072e690c26e9367c

# 3. the command the page publishes, executed from the page's own files
#    (the §5 command) -> 15 PASS, 0 FAIL, 2 NOT TESTED, exit 0

# 4. the page no longer claims the opposite
curl -s $B/ | grep -c "does not yet verify"   # expected 0
curl -s $B/ | grep -c "0.4.2"                 # expected >= 1
```

**Checklist to close `EVPACK-074`:** seven files served · `7/7` digests
concord · `.jws` digest is `6afe2787…` **and its size is exactly 1 939
bytes** · the §5 command returns exit `0` with `15 PASS` · the stale sentences
are **dated, not deleted** · the pinned revision is `0206b238` · no trust
store mirrored on the site · and any page that recomputes from
`data/*.json` still renders.

---

## 7. Boundaries — what this handover does not ask for

- 🔴 **no change to the verifier or to its contract.** `0.4.2` is **frozen**:
  [`FUNCTIONAL_FREEZE_VERIFIER_0.4.2.md`](FUNCTIONAL_FREEZE_VERIFIER_0.4.2.md).
  Five exit codes, five subcommands, eight `verify` options, one report
  schema. A change there is a version, not an edit.
- 🔴 **no regeneration of the pack.** Touching the archive would change its
  digest, break your synchronisation **and** invalidate the attestation posted
  over its bytes. The 248 internal retention references stay a **declared
  debt**, to be fixed at the **next generation** of the pack.
- 🔴 **no new demonstration, no subdomain.** The official journey is yours;
  the GitHub demonstration remains a technical surface.
- ⚠ **no independence is claimed here.** The verifier, the falsification
  vectors, the guards and their review were written by the same author. An
  adversarial self-review found five real defects — it is not independence. A
  third party can replay everything from public surfaces alone:
  [`INDEPENDENT_QUALIFICATION_PROTOCOL.md`](INDEPENDENT_QUALIFICATION_PROTOCOL.md).

---

## 8. Wording that stays forbidden, in all three languages

| forbidden | why |
|---|---|
| “certified”, “compliant”, “compliance verified”, “ISO certified” | nothing here establishes a conformity verdict, and no signature ever will |
| “audited by” | no third party has audited this |
| “independently verified” **without naming the version** | the sentence is true of the signatures and false of the mappings |
| a coverage figure called a “compliance rate” | it is a share of a referential **documented by measurement**, and it does not become compliance by being high |
| “tamper-proof” | the correct claim is **tamper-evident**: falsification is **detected**, not prevented |
| a timestamp presented as trusted | `attested_at` and `genere_le` are **declared by us**; there is no third-party clock |

### 🟢 One thing the list does NOT forbid: a denial

A **denial is not a claim**, and it does real work — it blocks the wrong
reading instead of inviting it. « *Not compliance: 10 of 18 are documented in
part* » is allowed, and better than silence, because a decision maker who is
not told will assume.

🔴 **Two conditions, and they are what makes it safe.** A hostile or careless
reader quotes half a sentence.

1. **The word must never be severable from its negation.** Not in a heading,
   not in an `alt`, not in an `aria-label` or `title` attribute, not in a
   bullet that ends before the negation, not in a `meta` tag or a social
   preview. If a `<b>` wraps it, the bold must contain the negation too — so
   that an excerpt keeping only the bold is still a denial.
2. **Put the negation first.** « *Not compliance: 10 of 18 are documented in
   part* » rather than « *10 of 18 are documented in part, not compliant* ».
   A sentence whose first word is the negation **cannot be truncated into a
   claim**.

⚠ And check it rather than intend it: sweep the whole template for the family
*conforme / conformité / compliant / compliance / conformidad* and confirm
every occurrence carries its negation **in the same clause**. On the official
demonstration that sweep found **seven** occurrences across three languages,
all negation-first, none in a heading or an attribute — measured on
2026-11-30, not assumed.

The full EN/FR/ES wording set is in
[`HANDOVER_NEOMUNDI_IO_2026-11-30.md`](HANDOVER_NEOMUNDI_IO_2026-11-30.md) §10,
unchanged by this handover.
