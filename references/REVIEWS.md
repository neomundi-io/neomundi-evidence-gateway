<sub>🇬🇧 <b>English</b> · 🇫🇷 <a href="REVIEWS.fr.md">Français</a> · <a href="../README.md">← README</a></sub>

# Independent reviews — attributions and technical references

Three external reviewers examined NeoMundi Evidence in November 2026. Each
review changed the product. This page records **what each person actually
did**, and keeps the technical trace reachable whatever the visibility of the
engine repository.

> **Why this page exists.** Each technical reference below points into the
> Evidence **engine** repository, `neomundi-io/neomundi-evidence-public`.
> Access to that repository is **granted, not assumed** — see
> [`LIMITS.md`](LIMITS.md) for its current status. Nothing has been deleted
> and no history has been rewritten: the pull requests, their diffs and their
> merge commits exist unchanged. But an attribution must not depend on who
> can open a link, so every identifier, date, merge commit and measured
> figure is recorded here in full.

---

## Mark Mocnaj — Project Petunia × Judicator (OGS)

**Scope reviewed.** Interoperability and ingestion: the OGS B-3 v2 submission
was used to test Evidence ingestion, schema compatibility, artifact integrity
and deterministic replay.

**What the review found.** Four ingestion discrepancies, each a real defect in
the adapter rather than in the submission:

| | Discrepancy | Cause in the adapter |
|---|---|---|
| A | execution-kind representation | an **emptiness** test instead of a membership test — any non-empty string passed, while the message itself said "absent" |
| B | declared-timestamp format | **no control at all**, not even a type check: seven JSON shapes were accepted |
| C | missing artifact role | an optional read that returned `None` without objecting |
| D | list-valued pilot metadata | a guard that did not protect against a **non-empty list** → crash, and **no report at all** |

**What changed.** The adapter was corrected and regression-tested; the four
rules now reject with exit code 1, and case D rejects **with** a report. The
structural cause was addressed too: the adapter had been re-implementing the
schema rules by hand, giving two sources of truth. **No file in `schemas/` was
modified — the `/2` contract was not touched**, and the 25 existing profiles
kept their verdicts.

The unchanged candidate then passed the documented technical ingestion
checks, including **19 artifact hashes and byte counts** and **five
deterministic replay cases**.

**Limit.** This establishes bounded ingestion compatibility — not upstream
claim certification, not general production readiness, not complete
scientific validation.

**Technical reference.** Engine pull request **#24**, *"fix(ingestion) : le
code applique les regles que le contrat /2 publie"* — merged
**2026-11-11T11:21:23Z**, merge commit **`330ecb03`**, head `4be3fca9`,
7 commits, 13 files, +3457/−35. **Archived in the engine repository.**

**Attribution status.** 🟢 **Approved.** Published with this contributor's
approval in [`neomundi-use-cases`](https://github.com/neomundi-io/neomundi-use-cases)
on 2026-11-14.

---

## Dennis Christie — ASIN-HHC / CP8

**Scope reviewed.** Reproducibility and execution evidence. The reviewer
examined NeoMundi measurement receipts and evidence-verification boundaries
using an existing controlled CP8 execution packet and reconciliation
materials.

**What the review found.**

- a reported **AI measurement** is a different object from the underlying
  **external tool execution**, and the two were not being distinguished
  clearly enough;
- a raw aggregate (**0.3863**) against an older normalised dashboard display
  (**0.594**) — **two NeoMundi representations of the same thing, not
  conflicting measurements from two parties**.

**What changed.** Stronger digest-coverage handling, a clearer separation
between declared and independently verified relationships, additional
regression checks, and documentation corrections. The consolidation also
found, while acting on the review, that **three declared contract fields were
dead** — `byte_length_declared`, `declared_by`, `issuer_declared`: their
schema prose stated the correct rule while no code enforced it. Falsified on
real material: a declared length of `999999` bytes on a 1416-byte file
returned **VERIFIED**. It now returns **CONTRADICTORY**.

**Limits.** External execution is **not yet** cryptographically or
operationally bound to the separate AI measurement. A SHA-256 digest is not a
signature and does not authenticate an issuer. Issuer authentication and
excerpt retention remain open. This is a bounded methodological review — not
independent end-to-end validation, not performance certification, not an
endorsement of the platform.

**Technical reference.** Engine pull request **#38**, *"Consolidation après
audit externe : trois champs déclarés cessent d'être des champs morts"* —
merged **2026-11-13T16:03:04Z**, merge commit **`439d1549`**, head
`ef66edca`, 6 commits, 17 files, +2010/−43. **Archived in the engine repository.**

**Attribution status.** 🟢 **Approved.** Published with this contributor's
approval in [`neomundi-use-cases`](https://github.com/neomundi-io/neomundi-use-cases)
on 2026-11-14.

---

## An external reviewer — conformance corpus and strict mode

🟡 **No named acknowledgment is made on this page**, and that is deliberate.
One was drafted in engine pull request **#40**, which carries an explicit
publication gate — *"DO NOT MERGE without the reviewer's approval of their
name and exact wording"* — and which **remains open and unmerged**.
Presenting a pending attribution as approved would be the one thing this page
must not do. The slot is reserved; the acknowledgment will be made when, and
only when, that approval exists.

⚠ **One distinction, stated rather than left to be noticed.** The reviewer
**is** named in [`../verifier/conformance/CHANGELOG.md`](../verifier/conformance/CHANGELOG.md)
and in two comments of `../verifier/conformance/runners/run.py`, as the
**reporter** of the observations below — exactly as the engine recorded it
when those changes were merged on 13 November. Publishing the conformance
corpus brought that record with it, verbatim. Removing a reporter credit in
order to republish a frozen corpus would have been worse than keeping it: it
would have edited a dated record and stripped an attribution. So the record
stands, and the *acknowledgment* stays pending. Those are two different
things, and this page does not merge them.

**Scope reviewed.** An independent verification of the then-public engine
repository, carried out on **13 November 2026**.

**What the reviewer actually reported — two observations, both reproduced to
the line.**

1. `verify_attestation.py` exiting **0** on a tampered signature when **no
   trust store** is supplied;
2. **five additional corpus failures** in an environment without the optional
   `cryptography` dependency.

**What the two observations turned out to be.**

- the first was **intentional and already documented**: exit code 0 means "no
  control failed", and a missing trust store yields `NOT TESTED`, not a
  failure. But `docs/ATTESTATION.md` still presented strict mode as a *future
  need*, which is very likely what prompted the recommendation to build it.
  The documentation was wrong, not the behaviour;
- the second was **real at the bench level**: a missing dependency was
  reported as *"undeclared failures — regression"*, naming the dependency
  nowhere.

**What must not be attributed to this reviewer.** Neither observation was
about `exit_code_strict`. **Investigating them** is what uncovered a separate
defect — the conformance harness appended `--strict` to only **five of its
seven** command paths, so three wrong expected values could not surface and
CI stayed green on a claim it was not testing. That finding, and the three
corrected sheets, are **not** this reviewer's claims. They are what the
review caused to be looked for.

**What did not change** in corpus 1.3.0: **121 fixture files, 0 modified** —
same bytes, same digests; and 50 cases, 7 families, 40 normative + 10
ambiguous, all unchanged.

**Technical reference.** Engine pull request **#39**, *"Audit externe : le
banc ne transmettait pas --strict, et une dependance absente passait pour une
regression"* — merged **2026-11-13T22:07:50Z**, merge commit **`3391c768`**,
head `1c248d02`, 69 files, +1334/−348. Pull request **#40** (named
acknowledgment) **open, unmerged**, head `cc5f3223`. Both **archived in the engine repository**.

**Attribution status.** 🟡 **Pending the reviewer's approval.** Not approved,
and not presented as approved.

---

## Farzad Abbasi — AEGIS — external replay of the qualification protocol

> **First known external replay of the published NeoMundi Evidence
> verification protocol — all eight controls.**
>
> Farzad Abbasi — AEGIS — 30 November 2026. Replayed at our invitation, on his
> own machine, from the public package and the public artefacts. Every verdict
> and every exit code reproduced, including the falsification contrast, which
> he rebuilt from scratch. No disagreement reported. Establishes integrity and
> authenticity within the scope tested — not exhaustiveness, not the truth of
> any answer, not compliance.

🔴 **For clarity, the replay establishes verification by an external party, not
independence of the signing authority: the trust root remains a NeoMundi key
with experimental attestation capacity.**

**The report, as received.** Published here unmodified, with its digest, so the
citation has something to point at:

| | |
| --- | --- |
| Report | **[`AEGIS_Independent_Qualification_Replay_0.4.2.md`](AEGIS_Independent_Qualification_Replay_0.4.2.md)** |
| Bytes | **3 899** |
| SHA-256 | **`4b57473eff2662de5630934f6750566fc48cc232a665624a245fe03e3b617585`** |
| Line endings | **CRLF**, 61 — preserved by `-text` in `.gitattributes`, because normalising them would change the digest above |
| Modifications | **none** — not reformatted, not corrected, not normalised |

**What was replayed.** The published qualification protocol of
`neomundi-evidence-verify` **0.4.2** (protocol `1.0.0-rc.1`, corpus `1.3.0`),
on **30 November 2026**, at NeoMundi's invitation. Windows, Python 3.12.0,
clean virtual environment, installed from PyPI with the `[attestations]`
extra. No network call to NeoMundi, no API key, no access to any private
repository. The protocol he followed is
[`INDEPENDENT_QUALIFICATION_PROTOCOL.md`](INDEPENDENT_QUALIFICATION_PROTOCOL.md);
the surface it exercises is frozen by
[`FUNCTIONAL_FREEZE_VERIFIER_0.4.2.md`](FUNCTIONAL_FREEZE_VERIFIER_0.4.2.md).

**All eight controls reproduced, each matching the protocol's stated
expectations.**

| # | Control | Result |
| --- | --- | --- |
| 1 | frozen corpus integrity | `SHA256SUMS` 172/172, 0 failed |
| 2 | conformance bench | 40 PASS, 10 AMBIGUOUS, 0 code-versus-verdict discrepancy |
| 3 | contractual exit codes | 0, 1, 2 and 4, each agreeing with its printed output |
| 4 | published pack, `--strict` | 15 PASS, 0 FAIL, 2 NOT TESTED, exit 0 |
| 5 | key-free observation check | `valid`, `payload_hash_match`, `signature_valid` all true |
| 6 | nothing supplied | 13 PASS, 0 FAIL, 4 NOT TESTED, exit 0; `does_not_establish` 6 |
| 7 | falsification contrast | without the anchor exit 0; with it exit 1 |
| 8 | artefact digests | three digests exact; manifest 7 declared / 7 OK |

**The control that matters most is number 7, and he rebuilt it himself.** Ten
observations removed from a 248-item dossier, every declared count repaired,
every internal checksum recomputed. The forgery then passes **every per-item
control** — exit 0, and all 238 remaining item signatures still valid — and is
refused **only** by the dossier-level anchor. A per-item signature attests one
record; it never attests the collection. That is the whole reason the detached
attestation exists, and it has now been exercised by a hand that did not write
it.

**Disagreements reported: none. No issue opened.**

**What NeoMundi did with it.** The report was not taken on trust. All eight
controls were replayed internally on the same day, in a separate clean
environment (Python 3.12.10), and every figure matched. Both PyPI digests —
sizes included — the three artefact digests, and the `v0.4.2` commit were
re-verified against their public sources.

⚠ **One divergence was found in the report, and it is recorded here rather
than corrected.** The tag-object hash is given with **41 hex characters**
instead of 40: `4c21ce3d573abe5d36dcb0eceeb0f5c42b02b8d76`. The repository
value is `4c21ce3d573abe5d36dcb0eceb0f5c42b02b8d76`. 🟢 The error is
*detectably* malformed — a 41-character string is not a valid object name, so
`git rev-parse --verify` refuses it instead of resolving it silently — and the
pointer that carries authority, the commit
`5cec57a690c291a5e7fc055c9264a0ebffe30b46`, is exact. ⚠ A substitution of
**one character in forty** would have been well-formed, and would have failed
in silence; a wrong *length* is the better failure mode. The divergence was
reported for correction at source. **We do not edit a third party's document:
the file above is the report as received.**

Read the revision for yourself, by command rather than by copying a digest:

```sh
git ls-remote https://github.com/neomundi-io/neomundi-evidence-gateway "refs/tags/v0.4.2*"
```

**Limits — part of the attribution, not a disclaimer appended to it.**

- this is a **solicited** replay of a **published protocol**. It is not
  spontaneous third-party adoption, it is not a scientific validation of the
  method, and it is **not** a certification under the EU AI Act, ISO 42001 or
  any other scheme;
- it establishes **integrity and authenticity** within the scope tested. It
  does not establish exhaustiveness of the observed scope, the truth of any
  answer, or the legal validity of the 30 requirement mappings — **0 of 30
  have been legally reviewed**, and that control remains `NOT TESTED`;
- it establishes **no issuer independence**. The documented requirement is
  that the keyring and the trust store come from **elsewhere than the
  archive**, and that requirement is fully met. But three of the four inputs
  are served by NeoMundi infrastructure, and the trust root is a NeoMundi key
  whose own store declares `legal_capacity_to_attest: experimental` and records
  that its powers were never verified. Hosting the trust store on GitHub
  changes the host, not the issuer;
- the wheel is **not byte-reproducible**, as the protocol declares: the anchor
  for the package is the digest the index publishes, not a local rebuild;
- "first" means **first known to us**. We cannot prove no one else has run it.

**Attribution status.** 🟢 **Approved by Farzad Abbasi** — his name, the
AEGIS attribution, the hosting of his report on NeoMundi infrastructure, and
the wording quoted above.

**Reproduce it yourself.** Twenty minutes, no account, no key, no access to any
private repository: [`INDEPENDENT_QUALIFICATION_PROTOCOL.md`](INDEPENDENT_QUALIFICATION_PROTOCOL.md).
🟢 **A disagreeing result is as publishable as an agreeing one**, and the
protocol is written to say so.

---

## What this page is not

- it is **not** a certification, an endorsement, or a partnership claim by or
  of any reviewer;
- no reviewer is presented as NeoMundi's certification body, and none
  inherits any authority from NeoMundi;
- a review establishes what it examined, inside the scope it examined. The
  per-review *Limits* above are part of the attribution, not a disclaimer
  appended to it;
- corrective code authorship is **NeoMundi's**, and is distinct from the
  reviewer contributions recorded here.

See also [`VERIFICATION_RESULTS.md`](VERIFICATION_RESULTS.md) for what was
measured, and [`LIMITS.md`](LIMITS.md) for what the engine going private
costs.
