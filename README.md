<div align="center">

[![English](https://img.shields.io/badge/EN-English-2563eb?style=flat-square)](README.md) · [![Français](https://img.shields.io/badge/FR-Fran%C3%A7ais-2563eb?style=flat-square)](README.fr.md)

# NeoMundi Evidence

**Connect your existing AI stack.**  
**Measure AI behavior continuously.**  
**Generate verifiable evidence on demand.**

**[→ NeoMundi Technical and Documentation Portal](https://neomundi-io.github.io/neomundi-evidence-gateway/)** — intended primarily for CIOs, CTOs, architects and technical teams who want to explore NeoMundi's infrastructure, capabilities, qualified configurations, regulatory coverage and integration options.

**From AI operations to verifiable evidence.**

The Evidence Gateway provides independent verification of supported measurement records and archives. This verification layer supports the Evidence Pack approach, starting with EU AI Act documentation; it is not the dossier generator or a compliance assessment.

**Your AI produced an output. Can you prove what happened?**

Preserve and verify the integrity of evidence derived from instrumented executions. Verification establishes record integrity, not the factual truth of an AI output.

**INSTALL → TRACE → MEASURE → VERIFY → ACT**

[Product architecture](https://github.com/neomundi-io/.github/blob/main/docs/PRODUCT_ARCHITECTURE.md) · [Capability audit](https://github.com/neomundi-io/.github/blob/main/docs/V2_FUNCTIONAL_AUDIT_2026-11-15.md) · [All components](https://github.com/orgs/neomundi-io/repositories)

### Give customers and auditors evidence they can check — not claims they must trust.

[![EU AI Act Evidence Pack](https://img.shields.io/badge/EU_AI_Act-Evidence_Pack_demonstration-D4A545?style=flat-square)](https://neomundi-io.github.io/neomundi-evidence-gateway/demo/) [![Interactive demonstration](https://img.shields.io/badge/Interactive_demonstration-248_real_observations-2563eb?style=flat-square)](https://neomundi-io.github.io/neomundi-evidence-gateway/demo/) [![Independent verifier](https://img.shields.io/badge/Independent_verifier-public-0f766e?style=flat-square)](verifier/README.md)

[![PyPI](https://img.shields.io/pypi/v/neomundi-evidence-verify?style=flat-square&label=PyPI&color=0f766e)](https://pypi.org/project/neomundi-evidence-verify/) [![Status](https://img.shields.io/badge/Status-experimental-a16207?style=flat-square)](#maturity--read-this-before-quoting-anything) [![Dependencies](https://img.shields.io/badge/Dependencies-Python_stdlib-0f766e?style=flat-square)](#requirements) [![License](https://img.shields.io/badge/License-Apache_2.0-0f766e?style=flat-square)](LICENSE)

**Measurement → Station → Evidence → Gateway**

[![Measurement](https://img.shields.io/badge/Measurement-Measure-2563eb?style=flat-square)](https://github.com/neomundi-io/neomundi-runtime-measurement)
[![Integrations](https://img.shields.io/badge/Integrations-Catalogue-7c3aed?style=flat-square)](https://github.com/neomundi-io/neomundi-integrations)
[![Station](https://img.shields.io/badge/Station-Observe-0f766e?style=flat-square)](https://github.com/neomundi-io/neomundi-station-public)
[![Evidence](https://img.shields.io/badge/Evidence-Verify-D4A545?style=flat-square)](verifier/README.md)
[![Gateway](https://img.shields.io/badge/Gateway-Integrate-475569?style=flat-square)](https://github.com/neomundi-io/neomundi-evidence-gateway)

**[Open the interactive demonstration (248 real observations) →](https://neomundi-io.github.io/neomundi-evidence-gateway/demo/)** · **[Download & verify](https://neomundi-io.github.io/neomundi-evidence-gateway/demo/#verify)**

**[Install verifier](#install-the-public-verifier)** · **[Reproduce the checks](#verify-a-proof-in-three-commands)** · **[Verification limits](references/LIMITS.md)**

**[neomundi.io](https://neomundi.io/)**

**Sophisticated technology.**  
**Simple experience.**  
**Verifiable evidence.**

[Try the measurement API](https://controltower.neomundi.io/welcome)

</div>

---


**Already running LangChain, LiteLLM, MLflow, OpenTelemetry, Langfuse, Google ADK, the OpenAI Agents SDK or the Microsoft Agent Framework?** The observations this page is about can be produced from the hook your framework already gives you — published packages, each with an evidence level computed from a committed proof: **[integration library](https://github.com/neomundi-io/neomundi-integrations)**.

## EU AI Act Evidence Pack — the public demonstration

**[Open the interactive demonstration (248 real observations) →](https://neomundi-io.github.io/neomundi-evidence-gateway/demo/)** · **[Download & verify →](https://neomundi-io.github.io/neomundi-evidence-gateway/demo/#verify)**

A real Evidence Pack, built from **248 instrumented observations** of dossier
`eu-ai-act-v1-2026-11`, measured under measurement version `3.5.0`. No account,
no API key, no billed call, no live feed. The engine that produced it stays
private; what is published is the dossier, its manifest and the instructions to
check it.

| Artifact | Bytes | SHA-256 (first 16) |
| --- | --- | --- |
| [Executive report (PDF)](https://neomundi-io.github.io/neomundi-evidence-gateway/demo/artifacts/executive-report.pdf) | 149 106 | `289866db44099fde` |
| [Detailed evidence report (PDF)](https://neomundi-io.github.io/neomundi-evidence-gateway/demo/artifacts/detailed-evidence-report.pdf) | 902 953 | `31e50a543e0abd19` |
| [Evidence Pack, 248 items (ZIP)](https://neomundi-io.github.io/neomundi-evidence-gateway/demo/artifacts/evidence-pack-248-original.zip) | 1 831 471 | `9912647a59df83b0` |
| [SHA-256 manifest](https://neomundi-io.github.io/neomundi-evidence-gateway/demo/data/manifest.json) | 1 366 | — *a container does not contain its own digest* |

🔴 **An Evidence Pack supports audit and documentation work. It is not a
certification, a declaration of conformity or a legal opinion.** **0 of the 30
requirements are fully documented by measurement**, and **none of the 30
mappings has been reviewed by a lawyer**. Those are results, not omissions.

⚠ **This is a demonstration pack, not a client offer.** It shows the deliverable
on a frozen, documented dossier. A client engagement requires its own scope,
its own instrumentation and its own qualification.

### What you can check yourself, and with what

| # | Route | Establishes | Status, measured 2026-11-29 |
| --- | --- | --- | --- |
| 1 | `sha256sum -c checksums.sha256` inside the archive | internal consistency of the members | 🟢 6/6 OK. 🔴 **Not an anchor** — alter a member *and* recompute that file and it passes |
| 2 | the SHA-256 published on the demonstration page | that the bytes you hold are the bytes published | 🟢 catches both a naive alteration and a coherent rewrite |
| 3 | `GET /v1/rgc/verify/{request_id}` — **no key, no account** | that the record was emitted by this instrument and is unaltered | 🟢 `valid`, `payload_hash_match`, `signature_valid`, `key_id neomundi-rgc-2026-01` |
| 4 | `neomundi-evidence verify <archive.zip>` | integrity of an Evidence **archive** | 🟢 **covers this dossier since `0.4.2`** — see below |

🟢 **The independent verifier does verify this pack.** PyPI has served
`neomundi-evidence-verify` **`0.4.2`** since 2026-11-30, and that version reads
**`neomundi.evidence.dossier/1`** — the schema this dossier declares — in
addition to Evidence *archives* declaring `station.export.campagne/1` … `/4`
or `neomundi.evidence.med-demo/1`. On the 248 items of this exact pack it
checks the canonical digest recomputed from the archive, its match inside the
signed payload, and the Ed25519 signature of each item against a key obtained
independently of the archive — see
[Verify the EU AI Act Evidence Pack](#verify-the-eu-ai-act-evidence-pack--the-four-links-and-the-key-that-is-not-in-the-archive)
below for the exact commands.

🔴 **Anything before `0.3.0` does not read it.** A pinned `0.2.1` returns
`FAIL · schema unknown` and exit code `1` on its very first control — a
verifier refusing to vouch for a format it cannot read, which was the correct
behaviour at the time, not a defect of the archive. Check what you actually
installed — `neomundi-evidence --version` — before concluding anything.

🟢 **The verifier is real, and it is easy to see it work** — on a format it
supports: [a valid and a tampered conformance vector](#verify-a-proof-in-three-commands).

---

<div align="center">

## Independent Qualification

**Externally reproduced. Publicly verifiable.**

[![Externally reproduced](https://img.shields.io/badge/Externally_reproduced-8%2F8_controls-0f766e?style=flat-square)](references/REVIEWS.md#farzad-abbasi--aegis--external-replay-of-the-qualification-protocol) [![Report](https://img.shields.io/badge/Report-published_unmodified-475569?style=flat-square)](references/AEGIS_Independent_Qualification_Replay_0.4.2.md) [![Reproduce](https://img.shields.io/badge/Reproduce-20_minutes%2C_no_account-2563eb?style=flat-square)](references/INDEPENDENT_QUALIFICATION_PROTOCOL.md)

**November 30, 2026 — Farzad Abbasi, AEGIS — Independent of NeoMundi.**

</div>

| Result | |
| --- | --- |
| Independent protocol controls | **8 / 8 reproduced** |
| Frozen corpus integrity | **172 / 172** |
| Contractual exit codes | **all reproduced** — 0, 1, 2 and 4, each agreeing with its printed output |
| Artefact manifest integrity | **7 / 7** |
| Reported discrepancies | **0** |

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

**[Read the full report →](references/AEGIS_Independent_Qualification_Replay_0.4.2.md)** · **[Reproduce the experiment →](references/INDEPENDENT_QUALIFICATION_PROTOCOL.md)** · **[Download the verifier →](https://pypi.org/project/neomundi-evidence-verify/)**

🔴 **What this is not.** It is **not** a certification, a declaration of
conformity or a legal opinion — not under the EU AI Act, not under ISO 42001,
not under any other scheme. It is a **solicited** replay of a **published**
protocol, so it is not spontaneous third-party adoption and not a scientific
validation of the method. **0 of the 30 requirement mappings have been legally
reviewed**, and that control remains `NOT TESTED`. "First" means **first known
to us**.

⚠ **One divergence was found in the report and is recorded, not corrected**: a
tag-object hash given with 41 hex characters instead of 40. It is detectably
malformed, the authoritative pointer — the commit — is exact, and the report is
published **as received**. Full detail, and its digest, in
[`references/REVIEWS.md`](references/REVIEWS.md#farzad-abbasi--aegis--external-replay-of-the-qualification-protocol).

---

## From an AI observation to independently checkable evidence

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/neomundi-io/neomundi-evidence-gateway/main/assets/evidence-journey-en-dark.svg">
    <img alt="Evidence journey: preserve a provenance-bearing evidence package, check hashes and supported attestations, report passed, failed or untested states, and hand over for independent verification." src="https://raw.githubusercontent.com/neomundi-io/neomundi-evidence-gateway/main/assets/evidence-journey-en-light.svg" width="100%">
  </picture>
</p>

**Preserve → Check → Report → Hand over.** The public verifier performs documented checks; the gateway forwards engine submissions and does **not** independently validate them. Verified integrity does not prove the AI answer was true.

---

## 1. The problem — can you prove what happened?

A customer challenges an AI-generated result. An auditor asks which records support a claim. Your team needs to reconstruct an incident months later. Operator-controlled logs alone do not make the supporting artifacts independently checkable.

## 2. The benefit — technical evidence others can check

**Preserve** a structured evidence package. **Verify** archive integrity, available signatures and timestamp evidence with explicit outcomes. **Demonstrate** what passed, failed or could not be tested — without asking the reviewer to trust your dashboard.

Evidence checks the technical record; it does **not** establish that the underlying AI response was true, that an external action took place or that a regulatory obligation was fulfilled.

## 3. How it works — preserve → verify → demonstrate

1. **Preserve:** the private Evidence engine assembles an evidence package and its declared provenance.
2. **Verify:** the public verifier checks supported archive and attestation properties; verification can run offline. The gateway forwards submissions to the engine and publishes its returned verdict unchanged — it does not verify by itself.
3. **Demonstrate:** hand over the package, verification instructions and explicit status so another party can independently repeat the supported checks.

## 4. Who it is for — a first market hypothesis

| Situation | Potential buyer | Value to validate |
| --- | --- | --- |
| An AI software vendor faces customer security or audit questionnaires | CTO / VP Engineering | Share inspectable technical evidence rather than screenshots |
| An AI operations team investigates contested outputs | AI Platform / Quality lead | Reconstruct which evidence was preserved and which checks ran |
| A regulated-sector supplier prepares technical documentation | Risk / Compliance lead with Engineering | Provide traceable artifacts to support, not replace, compliance work |

**Beachhead hypothesis, not validated customer demand:** B2B AI software vendors facing evidence requests from enterprise buyers.

## 5. See it in action — reproduce the checks

- [**Open the interactive demonstration (248 real observations) →**](https://neomundi-io.github.io/neomundi-evidence-gateway/demo/) — three downloadable artifacts, in-browser SHA-256 check. No account, no key.
- [Install the public verifier](#install-the-public-verifier) with `pip install neomundi-evidence-verify`.
- [Verify a valid and a tampered archive](#verify-a-proof-in-three-commands) using the public fixtures.
- [Inspect the Python and Rust verifiers and conformance corpus](verifier/README.md), including different coverage boundaries.
- [Review the verification limits](references/LIMITS.md) before relying on a result.

## 6. Technical architecture — go deeper

| Component | Role | Reference |
| --- | --- | --- |
| Evidence engine (private) | Produces evidence packages and engine verdicts | [Product architecture](https://github.com/neomundi-io/.github/blob/main/docs/PRODUCT_ARCHITECTURE.md) |
| Evidence Gateway (public) | Submits to the engine and returns its response without inventing verification | [Gateway boundary](#the-gateway-verifies-nothing--and-that-is-the-point) |
| Public verifier | Python implementations and two Rust implementations with distinct scopes | [Verifier inventory](verifier/README.md) |
| Specification and corpus | Normative rules, fixed cases and coverage comparisons | [Specification](verifier/spec/SPECIFICATION.md) · [Corpus](verifier/conformance/README.md) |

### Built on an architecture you can inspect

Our promise is backed by documented components, explicit verification contracts and clearly stated limits. Explore how Evidence produces, preserves and verifies technical records — and what those checks cannot establish. Every capability carries its state 🟢 🟡 🔴 and the perimeter it holds in.

**[Explore Evidence Architecture →](ARCHITECTURE.md)**

*We expose the architecture because the promise rests on mechanisms you can check — the verifier, the specification and the frozen corpus are public, and the limits are written down beside the capabilities.*

The sections below retain the installation commands, verdict and exit-code contracts, reproducible demonstrations, evidence records, maturity statements and limitations.

---

## Why this exists — technical background

**The problem.** Organisations run AI in production, then have to answer for
it — an audit, a client's due diligence, an incident review, months later.
Logs and screenshots held by the operator alone answer weakly: whoever keeps
them can change them.

**What you get.** Evidence packages an operation into an archive whose
integrity, attestations and timestamps stay checkable after the fact. This
repository is the **public half** of that: the **verifier** anyone installs in
one command, and the **gateway** that submits artifacts to the engine.
Verification runs **offline** — no account, no API key, no network call at
verification time, and no access to NeoMundi's systems.

**What it is not.** It does not establish that an AI answer was *true*. It
certifies nothing, and it is not a compliance guarantee. What a `0` does and
does not mean is spelled out in
[Reading the verdict](#reading-the-verdict) — read it before quoting any
result.

## Install the public verifier

```sh
pip install neomundi-evidence-verify
```

🟢 **What it reads.** Evidence **archives** declaring
`station.export.campagne/1` … `/4` or `neomundi.evidence.med-demo/1`, detached
Ed25519/JWS attestations, OpenTimestamps proofs, and third-party submission
packages — and, since `0.4.2` (served from PyPI from 2026-11-30), the
`neomundi.evidence.dossier/1` dossier of the
[EU AI Act demonstration](#eu-ai-act-evidence-pack--the-public-demonstration)
too. 🔴 An archive declaring any other, unknown schema still returns
`FAIL · schema unknown` and exit `1` — that refusal is the design: the
verifier never vouches for a format it cannot read. Anything **before
`0.3.0`** does not read the dossier schema; check what you installed with
`neomundi-evidence --version`.

No dependencies are pulled: the verifier runs on the Python standard library
alone. Two optional extras buy two specific controls — `[attestations]` for
Ed25519/JWS signatures, `[timestamps]` for reading an OpenTimestamps proof
tree — and the tool reports `NOT TESTED`, never `PASS`, when one is absent.

📦 [**`neomundi-evidence-verify` on PyPI**](https://pypi.org/project/neomundi-evidence-verify/) · Apache-2.0 · Python 3.11+ · [publication procedure](PUBLISHING.md)

## Verify a proof in three commands

```sh
# 1. what can this install actually do, and what does each absence cost?
neomundi-evidence doctor

# 2. verify an archive you were handed
neomundi-evidence verify <archive.zip>
echo $?

# 3. the same, demanding that every *required* guarantee be demonstrated
neomundi-evidence verify <archive.zip> --strict
```

### Verify the EU AI Act Evidence Pack — the four links, and the key that is not in the archive

```sh
# 1. the trust root, obtained INDEPENDENTLY of the archive. One HTTP call,
#    no key, no account. Pin it, or compare it with a colleague.
curl -s https://api.neomundi.io/v1/rgc/jwks -o jwks.json

# 2. the pack, from the public demonstration
curl -sL -o pack.zip https://neomundi-io.github.io/neomundi-evidence-gateway/demo/artifacts/evidence-pack-248-original.zip

# 3. verify. Everything below runs OFFLINE from here on.
pip install "neomundi-evidence-verify[attestations]"
neomundi-evidence verify pack.zip --jwks jwks.json
echo $?        # 0
```

🟢 **PyPI serves `0.4.2` since 2026-11-30, and it reads this format.** The
command above was executed with that package, installed from the index in an
empty virtualenv, on the archive downloaded from the public demonstration:
`248/248` signatures verified with a key obtained outside the archive.

🔴 **Anything before `0.3.0` does not read it.** A pinned `0.2.1` returns
`FAIL — schema inconnu` and exit `1` on its very first control — a verifier
refusing to vouch for a format it cannot read, which is the correct answer and
not a defect of the archive. Check what you installed:

```sh
neomundi-evidence --version     # neomundi-evidence 0.4.2 (protocole 1.0.0-rc.1, corpus 1.3.0)
```

Measured on 2026-11-29, from the built package in a clean environment:
**14 PASS, 0 FAIL, 3 NOT TESTED**, exit `0`. Among the PASS lines:

| line | what it establishes |
|---|---|
| `empreinte canonique recalculee depuis l archive` | **248/248** — the content delivered produces the digest it declares |
| `empreinte presente dans la charge signee` | **248/248** — that digest is the one inside the signed payload |
| `signatures Ed25519 des items` | **248/248** verified with a key **from outside the archive** |
| `referentiels livres conformes aux declares` | `referential.yaml` and `mapping.yaml` are the files the dossier declares |

🔴 **A key delivered inside the archive is never accepted.** Drop a `jwks.json`
into the archive and the verifier says so, in those words, and refuses it as a
trust root. Without `--jwks`, the four links above still run — but no **origin**
is established, and the line reads `NOT TESTED`, never `PASS`.

🔴 **What stays NOT TESTED, by construction.** `dossier_signe: false`: no
signature covers the **set** of items. Each item is anchored individually;
the **completeness** of the set is not. Remove an observation and the other
signatures stay valid — only the *declared* counts betray it. That guarantee
belongs to the producer, not the recipient.

**Try it on a falsified copy.** Alter one signal, recompute **every** internal
checksum, and the pack still fails:

```sh
neomundi-evidence verify falsifie.zip --jwks jwks.json
echo $?        # 1 - the canonical digest no longer matches the signed payload
```

`python tests/test_dossier_adversarial.py --jwks jwks.json` builds eight such
copies from the published pack and requires each to be refused: **11 PASS,
0 FAIL** on 2026-11-29.

**Try it on the public conformance corpus.** The corpus is **not** shipped in
the wheel — it lives in this repository, so clone it to run the two cases
below:

```sh
git clone https://github.com/neomundi-io/neomundi-evidence-gateway
cd neomundi-evidence-gateway

# a valid archive
neomundi-evidence verify verifier/conformance/fixtures/A-valid/A-05-archive-valid/archive.zip
echo $?        # 0 - no control failed

# the same command on a tampered archive
neomundi-evidence verify verifier/conformance/fixtures/D-tampered/D-10-archive-member-tampered/archive.zip
echo $?        # 1 - one control FAILED, and the line says which member

# an OpenTimestamps proof (needs the optional extra)
pip install "neomundi-evidence-verify[timestamps]"
cd verifier/examples/timestamp
neomundi-evidence timestamp NEOMUNDI_EVIDENCE_DEMO_V0.1.zip.jws.confirmed.ots \
                  --subject NEOMUNDI_EVIDENCE_DEMO_V0.1.zip.jws
```

### Reading the verdict

Read the **exit code**, not the absence of red text.

| Code | Meaning | Did a verification happen? |
|---|---|---|
| **0** | no control failed | yes |
| **1** | **at least one control FAILED** | yes |
| **2** | strict mode: a **required** guarantee is not demonstrated | yes |
| **3** | embedded verifier not found - broken install | **no** |
| **4** | bad usage - missing file or option | **no** |

> ⚠ **`0` is not a certificate.** It means *no control failed* — and that
> includes controls that **could not be performed**. `NOT TESTED` is not
> success. Add `--strict` to make an unmet *required* guarantee return `2`
> instead. Strict mode changes **no verdict line**: only the code.

`neomundi-evidence doctor` prints what is installed, what is missing, and what
each absence costs.

### OpenTimestamps — four states, never conflated

| Observed | Reported | `--strict` |
|---|---|---|
| a **Bitcoin** attestation is present | `PASS` — confirmed by the chain, with block number(s) | `0` |
| only **PENDING** attestations | `NOT TESTED` — a calendar undertook to include the digest in a future transaction; **it attests no date** | **`2`** |
| the proof commits to another digest | **`FAIL`** — the binding is refuted | `1` |
| `opentimestamps` not installed | `NOT TESTED` — state unknown; the **binding** is still checked | `2` |

Measured on the two proofs shipped in `verifier/examples/timestamp/`: the
confirmed one reports *2 Bitcoin attestations, blocks 974714 and 974715*; the
pending one reports *4 PENDING and NO Bitcoin*.

> 🔴 A `PENDING` proof is **never** presented as a confirmed timestamp, and
> **no eIDAS qualified timestamp is claimed** — OpenTimestamps is not a
> qualified trust service provider under the regulation.
>
> Even on a confirmed proof, *time verified by a third party* stays
> `NOT TESTED`: validating a Bitcoin attestation needs a block header, i.e. a
> trust source this tool does not have. That check is delegated to the
> official client (`ots verify`). A tool claiming to verify time without a
> block header would be lying.

### What the result lets you assert — and what it does not

A `0` says: this archive's structure, digests and declared absences are
internally consistent, as checked by the controls that ran.

It does **not** establish authenticity (`verify` checks no signature),
content truth (a valid signature over a fabricated archive is still
cryptographically valid), the signer's legal capacity, an independent
timestamp, or third-party anchoring. And an observation deleted
*consistently* — counts and sums recomputed — passes every internal check;
only a digest kept elsewhere detects it.

Full list: [`references/LIMITS.md`](references/LIMITS.md). Independence, in
one line: these are **our** verifiers on **our** corpus — running them
confirms our tools behave as described, not that the design is right.

## What is demonstrable today

| | |
|---|---|
| **Frozen conformance corpus** | 50 cases, 121 fixtures, **172 hashed entries** — re-runnable from an anonymous clone, no credential |
| **Specification** | **102 normative rules**, each with its coverage published: 81 `COVERED`, 12 `PARTIAL`, **3 `GAP`**, 6 `NOT TESTABLE` |
| **Independent reviews** | **three** external reviewers — each one's scope, limits, engine PR, merge commit and date in [`references/REVIEWS.md`](references/REVIEWS.md) |
| **Reference implementations** | the Python verifiers **and two independent Rust verifiers** |
| 🔴 **What this is not** | these are **our** verifiers, on **our** specification, against **our** corpus. A third party running them confirms our tools behave as announced — **not** that the design is right. |

## Three things, and they are not interchangeable

| | | |
|---|---|---|
| **Evidence engine** | 🔴 **private** | produces and **signs**. Not published, not installable, not vendored here. |
| **Evidence Gateway** | 🟢 public, *this repository* | the input/output boundary around the engine: one versioned request envelope in, one versioned response envelope out. **It verifies nothing itself.** |
| **Public verifier** | 🟢 public — [`verifier/`](verifier) and on [PyPI](https://pypi.org/project/neomundi-evidence-verify/) | **re-checks** what the engine produced: specification, frozen corpus, Python verifiers, two Rust verifiers. Apache-2.0. |

Only the **engine** produces proof. The **verifier** is what you hand to
someone who should not have to trust you. Read [`NOTICE`](NOTICE) before
reusing anything: this repository is deliberately mixed-licence.

## The gateway verifies nothing — and that is the point

> **It verifies nothing.**

It reads no archive, computes no digest, compares no manifest, derives no
verdict. Every control line, every count and the verdict itself come from the
engine and are republished unchanged. The response says so in each payload:

```json
"verdict": { "source": "evidence-engine", "computed_by_gateway": false }
```

This abstention is the product, not a shortcut. A gateway that reimplemented
verification would be a second verifier with its own divergences — exactly
what the [Evidence specification](verifier/spec/SPECIFICATION.md)
is written to avoid. [`tests/test_no_verification_logic.py`](tests/test_no_verification_logic.py)
fails if a verification primitive ever appears in the product sources, and
compares the republished verdict, field by field, against a **direct** engine
call on the same artifact.

## Five situations, five exit codes

The engine answers `0`, `1` and `2`. Two situations it cannot express, because
they are about reaching the engine at all, and a consumer must never read them
as success:

| Code | Meaning | Did a verification happen? |
|---|---|---|
| **0** | the engine ran, no control failed | yes |
| **1** | the engine ran, **at least one control failed** | yes |
| **2** | the engine ran, strict mode, a **required** guarantee is not demonstrated | yes |
| **3** | **engine unavailable** — not declared, absent, missing entry point, timed out, unreadable report | **no** |
| **4** | **request refused** — unknown contract, unknown operation, missing or ill-typed field, path outside the artifact root | **no** |

`0`, `1` and `2` are the engine's own codes, passed through untranslated. See
[`docs/INTERFACE.md`](docs/INTERFACE.md).

## Use the gateway

```sh
export EVIDENCE_ENGINE_HOME=/path/to/the/evidence/engine

# the stable interface: a request envelope in, a response envelope out
python gateway.py submit examples/02-verify-corpus-strict.json \
       --artifact-root "$EVIDENCE_ENGINE_HOME" --out response.json

# shortcuts, which build the same envelope
python gateway.py verify <archive.zip> --corpus <dir> --strict
python gateway.py attest <attestation.jws> --artifact <archive.zip> --trust-store <store.json>

# is the engine reachable at all, and what does it declare?
python gateway.py engine
python gateway.py contracts
```

[Configuring access to a private engine](docs/ENGINE_ACCESS.md) · [Interface and envelopes](docs/INTERFACE.md)

## Run the five scenarios yourself

```sh
EVIDENCE_ENGINE_HOME=/path/to/engine sh demo/demo.sh   # the five scenarios
sh demo/demo.sh --no-engine                            # scenarios 4 and 5, no engine needed
python tests/test_gateway.py
python tests/test_no_verification_logic.py
```

The demonstration compares each **observed** exit code with the **expected**
one and fails if a single code differs. It uses the engine's own synthetic
demonstration dossier; it touches no confidential data, and scenarios 4 and 5
touch no artifact at all.

## Contracts

| | |
|---|---|
| [`contracts/gateway-request-v1.json`](contracts/gateway-request-v1.json) | `neomundi.evidence.gateway.request/1` — what a caller submits |
| [`contracts/gateway-response-v1.json`](contracts/gateway-response-v1.json) | `neomundi.evidence.gateway.response/1` — what the gateway returns |

Both are JSON Schema draft 2020-12 and both are **closed**
(`additionalProperties: false`): a field the contract does not allow is
refused, never ignored. That is the discipline of the Evidence contracts, and
this gateway does not relax it.

The engine's report contracts — `neomundi.evidence.verification-report/1` and
`neomundi.evidence.attestation-report/1` — are **not redefined here**. Their
payload is carried verbatim under `engine_report`. They are documented in the
engine's `docs/INTEGRATION.md`, which is **not public**. What is public: each
report names its own contract in its `schema` field, and the fields are
readable in [`verifier/verify.py`](verifier/verify.py) and
[`verifier/spec/SPECIFICATION.md`](verifier/spec/SPECIFICATION.md).

## The public record

The engine is a private repository. What a third party needs in order to
**verify**, trace, cite or confront the work is published **here**, and does
not depend on access to it:

| | |
|---|---|
| [`trust/trust-store.json`](trust/trust-store.json) | the **public trust store**, byte for byte, `sha256 dac94e8a…` — the artifact, not only its digest. [Notice](trust/README.md) |
| [`references/REVIEWS.md`](references/REVIEWS.md) | the three **independent reviews**: what each reviewer did, each review's limits, and the exact engine PR, merge commit and date |
| [`references/VERIFICATION_RESULTS.md`](references/VERIFICATION_RESULTS.md) | what was **measured**, against which revision, with which digest — and which digests have no reachable artifact |
| [`verifier/`](verifier) | 🟢 the **public verification surface** — specification, frozen conformance corpus, Python verifiers and two independent Rust verifiers. Standard library only. [Notice](verifier/README.md) |
| [`references/LIMITS.md`](references/LIMITS.md) | the **known limits** — what a verification still does not establish, and what independence does and does not mean here |

## Maturity — read this before quoting anything

**Experimental, version 0.1.0.** This gateway has never been exercised by a
third party. Its envelopes are versioned so they can be changed by adding a
new version, not by moving an existing one — but nothing about them has been
qualified by anyone outside NeoMundi.

Two limits are republished in **every** response, and neither is a formality:

- **gateway scope** — the gateway performs no verification of its own;
- **independence** — the gateway and the engine it invokes run under the same
  operator unless the operator states otherwise. A report produced here is a
  verification performed by *that operator*. It is **not** an independent
  third-party verification, and must never be presented as one.

Everything the engine itself does not establish — content truth, legal
capacity of a signer, independent timestamping, third-party anchoring — is
copied into the response's `limits` array, prefixed `engine:`. See the
engine's own limitations document, which is not public — its
`does_not_establish` lines are copied into
[`references/LIMITS.md`](references/LIMITS.md).

## Requirements

Python 3.11, 3.12 or 3.13 — the versions the suites are run on, and the
engine's own — **standard library only**. Earlier versions are not claimed
because they are not exercised: the Ubuntu 26.04 runners no longer offer 3.9
or 3.10. `jsonschema` is optional and
used by the suites to validate the envelopes against the published contracts;
without it that control reports `NOT TESTED`, never `PASS`.

The engine that **produces and signs** is not vendored here: it is located at
run time, by configuration, and that is what lets it stay private. The engine
that **verifies** is published, in [`verifier/`](verifier) — so point the
gateway at it and nothing else is needed:

```sh
EVIDENCE_ENGINE_HOME="$PWD/verifier" python gateway.py \
  verify conformance/fixtures/A-valid/A-05-archive-valid/archive.zip \
  --artifact-root "$PWD/verifier"
```

⚠ `artifact.path` is resolved **relative to `--artifact-root`**, never to the
current directory. A path that leaves that root is refused with code `4` and
`artifact_not_found` — the gateway never silently widens the root.

## Rights

The **public verifier is licensed under Apache-2.0** — see
[`LICENSE`](LICENSE). The grant covers the verifier and this gateway, and
**nothing else**: the Evidence engine stays proprietary, and
[`NOTICE`](NOTICE) lists line by line what is covered and what is not. Read
`NOTICE` before reusing anything: this repository is deliberately
mixed-licence.

Apache-2.0 grants rights in the *software*. It grants nothing about what a
verification establishes, and §6 grants no trademark rights.

Report security issues privately to
[contact@neomundi.io](mailto:contact@neomundi.io) — never send private keys,
trust-store signing material or pilot secrets.

Independent review and qualification work on the Evidence engine is credited
in the engine repository, not here.

**[Explore NeoMundi](https://neomundi.io)** · **[Discuss a pilot](mailto:contact@neomundi.io)**
