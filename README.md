<div align="center">

[![English](https://img.shields.io/badge/EN-English-2563eb?style=flat-square)](README.md) · [![Français](https://img.shields.io/badge/FR-Fran%C3%A7ais-2563eb?style=flat-square)](README.fr.md)

# NeoMundi Evidence

Prove that an AI measurement record is authentic and unaltered — offline, in one command, with no account.

[![Verify evidence](https://img.shields.io/static/v1?label=Evidence&message=Verify%20evidence&color=a16207&style=flat)](#verify-a-proof-in-three-commands)

[Install the verifier](#install-the-public-verifier) · [Verification scope](references/LIMITS.md)

[![Version du vérificateur / Verifier version on PyPI](https://img.shields.io/pypi/v/neomundi-evidence-verify?style=flat-square&label=PyPI)](https://pypi.org/project/neomundi-evidence-verify/) · [Try the API · 500 free observations](https://controltower.neomundi.io/welcome)

</div>

---

**Already running LangChain, LiteLLM, MLflow, OpenTelemetry, Langfuse, Google ADK, the OpenAI Agents SDK or the Microsoft Agent Framework?** The observations this page is about can be produced from the hook your framework already gives you — published packages, each with an evidence level computed from a committed proof: **[integration library](https://github.com/neomundi-io/neomundi-integrations)**.

## EU AI Act Evidence Pack

**[Enterprise evaluation](https://neomundi-io.github.io/neomundi-evidence-gateway/index.html)** · **[Download the files](https://neomundi-io.github.io/neomundi-evidence-gateway/evidence-packs/index.html#downloads)**

A real Evidence Pack, built from **248 instrumented observations** of dossier
`eu-ai-act-v1-2026-11`, measured under measurement version `3.5.0` and mapped
to 30 requirements to support audit and technical documentation work. Open it
with no account, no API key and no billed call: the dossier, its manifest and
the instructions to check it are all public.

| Artifact | Bytes | SHA-256 (first 16) |
| --- | --- | --- |
| [Executive report (PDF)](https://neomundi-io.github.io/neomundi-evidence-gateway/demo/artifacts/executive-report.pdf) | 149 106 | `289866db44099fde` |
| [Detailed evidence report (PDF)](https://neomundi-io.github.io/neomundi-evidence-gateway/demo/artifacts/detailed-evidence-report.pdf) | 902 953 | `31e50a543e0abd19` |
| [Evidence Pack, 248 items (ZIP)](https://neomundi-io.github.io/neomundi-evidence-gateway/demo/artifacts/evidence-pack-248-original.zip) | 1 831 471 | `9912647a59df83b0` |
| [SHA-256 manifest](https://neomundi-io.github.io/neomundi-evidence-gateway/demo/data/manifest.json) | 1 366 | — *a container does not contain its own digest* |

### Check it yourself

| # | Route | Proves | Result, measured 2026-11-29 |
| --- | --- | --- | --- |
| 1 | `sha256sum -c checksums.sha256` inside the archive | the members are internally consistent | 🟢 6/6 OK |
| 2 | [SHA-256 · published manifest](https://neomundi-io.github.io/neomundi-evidence-gateway/demo/data/manifest.json) | the bytes you hold are the bytes published | 🟢 catches both a naive alteration and a coherent rewrite |
| 3 | `GET /v1/rgc/verify/{request_id}` — **no key, no account** | the record was emitted by this instrument and is unaltered | 🟢 `valid`, `payload_hash_match`, `signature_valid`, `key_id neomundi-rgc-2026-01` |
| 4 | `neomundi-evidence verify <archive.zip>` | the integrity and signature of each of the 248 items | 🟢 248/248 signatures verified with `0.4.2` — [commands below](#verify-the-eu-ai-act-evidence-pack) |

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

Signatures chain to the NeoMundi key published in the [public trust store](trust/README.md); anyone can replay the protocol in about 20 minutes.

**[Read the full report →](references/AEGIS_Independent_Qualification_Replay_0.4.2.md)** · **[Reproduce the experiment →](references/INDEPENDENT_QUALIFICATION_PROTOCOL.md)** · **[Download the verifier →](https://pypi.org/project/neomundi-evidence-verify/)**

---

## From an AI observation to independently checkable evidence

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/neomundi-io/neomundi-evidence-gateway/main/assets/evidence-journey-en-dark.svg">
    <img alt="Evidence journey: preserve a provenance-bearing evidence package, check hashes and supported attestations, report passed, failed or untested states, and hand over for independent verification." src="https://raw.githubusercontent.com/neomundi-io/neomundi-evidence-gateway/main/assets/evidence-journey-en-light.svg" width="100%">
  </picture>
</p>

A customer challenges an AI-generated result. An auditor asks which records support a claim. Your team reconstructs an incident months later. Evidence turns those moments into a check anyone can run:

1. **Preserve** — the Evidence engine assembles an evidence package with its declared provenance, and signs it.
2. **Verify** — the public verifier checks archive integrity, signatures and timestamp proofs, offline, with an explicit outcome for every control.
3. **Hand over** — give the package and the instructions to a reviewer, who repeats the checks without trusting your dashboard.

| Built for | Who | What you get |
| --- | --- | --- |
| AI software vendors answering security and audit questionnaires | CTO / VP Engineering | Inspectable technical evidence instead of screenshots |
| AI operations teams investigating contested outputs | AI Platform / Quality lead | A record of what was preserved and which checks ran |
| Regulated-sector suppliers preparing technical documentation | Risk / Compliance lead with Engineering | Traceable artifacts that feed your documentation work |

[Explore the Evidence architecture →](ARCHITECTURE.md) — every capability with its state and perimeter.

## Install the public verifier

```sh
pip install neomundi-evidence-verify
```

📦 [**`neomundi-evidence-verify` on PyPI**](https://pypi.org/project/neomundi-evidence-verify/) · Apache-2.0 · Python 3.11+ · [publication procedure](PUBLISHING.md)

It reads Evidence **archives** declaring `station.export.campagne/1` … `/4`,
`neomundi.evidence.med-demo/1` and — since `0.4.2` — the
`neomundi.evidence.dossier/1` dossier of the EU AI Act demonstration, plus
detached Ed25519/JWS attestations, OpenTimestamps proofs and third-party
submission packages. An unknown schema is refused with `FAIL · schema unknown`
and exit `1`: the verifier only vouches for formats it reads.

It runs on the Python standard library alone. Two optional extras enable two
specific controls: `[attestations]` for Ed25519/JWS signatures, `[timestamps]`
for OpenTimestamps proof trees. Check your install with
`neomundi-evidence --version` and `neomundi-evidence doctor`.

## Verify a proof in three commands

```sh
# 1. what can this install do, and what does each absence cost?
neomundi-evidence doctor

# 2. verify an archive you were handed
neomundi-evidence verify <archive.zip>
echo $?

# 3. the same, demanding that every *required* guarantee be demonstrated
neomundi-evidence verify <archive.zip> --strict
```

### Verify the EU AI Act Evidence Pack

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

Executed with `0.4.2` from PyPI in an empty virtualenv, on the archive
downloaded from the public demonstration:

| line | what it proves |
|---|---|
| `empreinte canonique recalculee depuis l archive` | **248/248** — the content delivered produces the digest it declares |
| `empreinte presente dans la charge signee` | **248/248** — that digest is the one inside the signed payload |
| `signatures Ed25519 des items` | **248/248** verified with a key **from outside the archive** |
| `referentiels livres conformes aux declares` | `referential.yaml` and `mapping.yaml` are the files the dossier declares |

The trust root always comes from outside the archive: a `jwks.json` slipped
inside is detected and refused.

**Try it on a falsified copy.** Alter one signal, recompute **every** internal
checksum, and the pack still fails:

```sh
neomundi-evidence verify falsifie.zip --jwks jwks.json
echo $?        # 1 - the canonical digest no longer matches the signed payload
```

`python tests/test_dossier_adversarial.py --jwks jwks.json` builds eight such
copies from the published pack and requires each to be refused: **11 PASS,
0 FAIL** on 2026-11-29.

**Try it on the public conformance corpus.** The corpus lives in this
repository; clone it to run:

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

Read the **exit code**.

| Code | Meaning | Did a verification happen? |
|---|---|---|
| **0** | no control failed | yes |
| **1** | **at least one control FAILED** | yes |
| **2** | strict mode: a **required** guarantee is not demonstrated | yes |
| **3** | embedded verifier not found - broken install | **no** |
| **4** | bad usage - missing file or option | **no** |

Every control prints `PASS`, `FAIL` or `NOT TESTED`, so you always see exactly
what ran. `--strict` turns any unmet *required* guarantee into exit `2`,
without changing a single verdict line.

### OpenTimestamps — four explicit states

| Observed | Reported | `--strict` |
|---|---|---|
| a **Bitcoin** attestation is present | `PASS` — confirmed by the chain, with block number(s) | `0` |
| only **PENDING** attestations | `NOT TESTED` — a calendar undertook to include the digest in a future transaction | **`2`** |
| the proof commits to another digest | **`FAIL`** — the binding is refuted | `1` |
| `opentimestamps` not installed | `NOT TESTED` — the **binding** is still checked | `2` |

On the two proofs shipped in `verifier/examples/timestamp/`: the confirmed one
reports *2 Bitcoin attestations, blocks 974714 and 974715*; the pending one
reports *4 PENDING and NO Bitcoin*. Block-header validation is delegated to the
official client (`ots verify`).

The full scope of each check is documented in [`references/LIMITS.md`](references/LIMITS.md).

## What you can inspect today

| | |
|---|---|
| **Frozen conformance corpus** | 50 cases, 121 fixtures, **172 hashed entries** — re-runnable from an anonymous clone, no credential |
| **Specification** | **102 normative rules**, each with its published coverage status |
| **Independent reviews** | **three** external reviewers — scope, engine PR, merge commit and date in [`references/REVIEWS.md`](references/REVIEWS.md) |
| **Reference implementations** | the Python verifiers **and two independent Rust verifiers** |

## Three components

| | | |
|---|---|---|
| **Evidence engine** | private | produces and **signs** evidence packages |
| **Evidence Gateway** | public, *this repository* | the input/output boundary around the engine: one versioned request envelope in, one versioned response envelope out |
| **Public verifier** | public — [`verifier/`](verifier) and on [PyPI](https://pypi.org/project/neomundi-evidence-verify/) | **re-checks** what the engine produced: specification, frozen corpus, Python verifiers, two Rust verifiers. Apache-2.0 |

The engine produces proof; the verifier is what you hand to someone who should
not have to trust you. [Specification](verifier/spec/SPECIFICATION.md) ·
[Corpus](verifier/conformance/README.md) · [Verifier inventory](verifier/README.md) ·
[Product architecture](https://github.com/neomundi-io/.github/blob/main/docs/PRODUCT_ARCHITECTURE.md)

## The gateway republishes the engine's verdict, unchanged

Every control line, every count and the verdict itself come from the engine and
reach you exactly as produced. Each payload states it:

```json
"verdict": { "source": "evidence-engine", "computed_by_gateway": false }
```

One verifier, one source of truth — exactly what the
[Evidence specification](verifier/spec/SPECIFICATION.md) calls for.
[`tests/test_no_verification_logic.py`](tests/test_no_verification_logic.py)
enforces it: it keeps verification primitives out of the gateway sources and
compares the republished verdict, field by field, against a **direct** engine
call on the same artifact.

### Five situations, five exit codes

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

# is the engine reachable, and what does it declare?
python gateway.py engine
python gateway.py contracts
```

[Configuring access to a private engine](docs/ENGINE_ACCESS.md) · [Interface and envelopes](docs/INTERFACE.md)

The published verifier works as an engine too, so you can try the gateway with nothing else installed:

```sh
EVIDENCE_ENGINE_HOME="$PWD/verifier" python gateway.py \
  verify conformance/fixtures/A-valid/A-05-archive-valid/archive.zip \
  --artifact-root "$PWD/verifier"
```

`artifact.path` resolves relative to `--artifact-root`; a path outside that
root is refused with code `4` and `artifact_not_found`.

### Run the five scenarios yourself

```sh
EVIDENCE_ENGINE_HOME=/path/to/engine sh demo/demo.sh   # the five scenarios
sh demo/demo.sh --no-engine                            # scenarios 4 and 5, no engine needed
python tests/test_gateway.py
python tests/test_no_verification_logic.py
```

The demonstration compares each **observed** exit code with the **expected**
one and fails if a single code differs. It uses the engine's synthetic
demonstration dossier only.

### Contracts

| | |
|---|---|
| [`contracts/gateway-request-v1.json`](contracts/gateway-request-v1.json) | `neomundi.evidence.gateway.request/1` — what a caller submits |
| [`contracts/gateway-response-v1.json`](contracts/gateway-response-v1.json) | `neomundi.evidence.gateway.response/1` — what the gateway returns |

Both are JSON Schema draft 2020-12 and **closed** (`additionalProperties: false`):
every field is either allowed by the contract or refused. Engine reports are
carried verbatim under `engine_report`, each naming its own contract in its
`schema` field; their fields are readable in [`verifier/verify.py`](verifier/verify.py)
and [`verifier/spec/SPECIFICATION.md`](verifier/spec/SPECIFICATION.md).
Every response also carries its scope and independence statements in its
`limits` array.

Version **0.1.0**. Envelopes are versioned: they evolve by adding a new
version, never by changing an existing one.

## The public record

Everything a third party needs to **verify**, trace, cite or confront the work is published here:

| | |
|---|---|
| [`trust/trust-store.json`](trust/trust-store.json) | the **public trust store**, byte for byte, `sha256 dac94e8a…` — the artifact, not only its digest. [Notice](trust/README.md) |
| [`references/REVIEWS.md`](references/REVIEWS.md) | the three **independent reviews**: what each reviewer did, and the exact engine PR, merge commit and date |
| [`references/VERIFICATION_RESULTS.md`](references/VERIFICATION_RESULTS.md) | what was **measured**, against which revision, with which digest |
| [`verifier/`](verifier) | the **public verification surface** — specification, frozen conformance corpus, Python verifiers and two independent Rust verifiers. Standard library only. [Notice](verifier/README.md) |
| [`references/LIMITS.md`](references/LIMITS.md) | the precise **scope** of each verification |

## Requirements

Python 3.11, 3.12 or 3.13 — the versions the suites run on — **standard
library only**. `jsonschema` is optional and lets the suites validate the
envelopes against the published contracts.

## Rights

The **public verifier and this gateway are licensed under Apache-2.0** — see
[`LICENSE`](LICENSE). The Evidence engine is proprietary; [`NOTICE`](NOTICE)
lists line by line what is covered. Read `NOTICE` before reusing anything: this
repository is deliberately mixed-licence. Apache-2.0 grants no trademark rights
(§6).

Report security issues privately to
[contact@neomundi.io](mailto:contact@neomundi.io) — never send private keys,
trust-store signing material or pilot secrets.

**[Explore NeoMundi](https://neomundi.io)** · **[Discuss a pilot](mailto:contact@neomundi.io)**
