<div align="center">

[![English](https://img.shields.io/badge/EN-English-2563eb?style=flat-square)](README.md) · [![Français](https://img.shields.io/badge/FR-Fran%C3%A7ais-2563eb?style=flat-square)](README.fr.md)

# NeoMundi Evidence

Hand an auditor a signed archive of AI measurements. They can check the records and the archive offline without a NeoMundi account.

[![Verify evidence](https://img.shields.io/static/v1?label=Evidence&message=Verify%20evidence&color=a16207&style=flat)](#verify-a-proof-in-three-commands) · [![Version du vérificateur / Verifier version on PyPI](https://img.shields.io/pypi/v/neomundi-evidence-verify?style=flat-square&label=PyPI)](https://pypi.org/project/neomundi-evidence-verify/)

[Enterprise dossier](https://dossier.neomundi.io/) · [Verification guide](VERIFICATION.md) · [Scope and limits](references/LIMITS.md)

</div>

<a id="eu-ai-act-evidence-pack"></a>
<a id="verify-the-eu-ai-act-evidence-pack"></a>
<a id="install-the-public-verifier"></a>
<a id="verify-a-proof-in-three-commands"></a>

## Check the public example

The [EU AI Act example](https://dossier.neomundi.io/evidence-packs/index.html#downloads) contains **248 observations** mapped to 30 requirements. [Read the executive report](https://dossier.neomundi.io/demo/artifacts/executive-report.pdf) or run the checks below.

Use an empty directory, Python 3.11+ in a virtual environment and curl. Installation and downloads need a connection. The last command runs offline. The public keys come from outside the archive.

```sh
python -m pip install "neomundi-evidence-verify[attestations]"
curl -fsSL https://dossier.neomundi.io/demo/artifacts/evidence-pack-248-original.zip -o pack.zip
curl -fsSL https://dossier.neomundi.io/demo/artifacts/evidence-pack-248-original.zip.jws -o pack.zip.jws
curl -fsSL https://api.neomundi.io/v1/rgc/jwks -o jwks.json
curl -fsSL https://raw.githubusercontent.com/neomundi-io/neomundi-evidence-gateway/main/trust/trust-store.json -o trust-store.json
neomundi-evidence verify pack.zip --jwks jwks.json --attestation pack.zip.jws --trust-store trust-store.json --strict --lang en
```

<a id="reading-the-verdict"></a>

## Read the result

With version `0.4.2`, the published files return **15 PASS, 0 FAIL, 2 NOT TESTED** and exit code `0`. Some output stays in French even with `--lang en`.

| Check | What the result means |
| --- | --- |
| 248 individual signatures | Each signed digest matches the corresponding observation. |
| Detached attestation | The signed archive matches the file you downloaded. A partial selection of interactions is still possible. |
| Two untested checks | Legal review of the mappings and independent confirmation of origin and time remain outside this check. |

A successful check establishes neither the truth of an AI response nor regulatory compliance. Before relying on the result, confirm the [trust store](trust/README.md) independently. Its published SHA-256 starts with `dac94e8a`.

## Independent Qualification

Farzad Abbasi (AEGIS) reproduced the eight controls of the public verification protocol on 30 November 2026. This is a separate exercise from the example above.

[![Externally reproduced](https://img.shields.io/badge/Externally_reproduced-8%2F8_controls-0f766e?style=flat-square)](references/REVIEWS.md#farzad-abbasi--aegis--external-replay-of-the-qualification-protocol) [![Report](https://img.shields.io/badge/Report-published_unmodified-475569?style=flat-square)](references/AEGIS_Independent_Qualification_Replay_0.4.2.md) [![Reproduce](https://img.shields.io/badge/Reproduce-20_minutes%2C_no_account-2563eb?style=flat-square)](references/INDEPENDENT_QUALIFICATION_PROTOCOL.md)

## Other external verification

[External verifier test — AI Assurance Directory](references/AI_ASSURANCE_DIRECTORY_2026-12-24.md) · [AI Assurance Directory](https://aiassurancedirectory.com)

Read the scope and limitations in the dedicated note.

<a id="three-components"></a>
<a id="use-the-gateway"></a>
<a id="contracts"></a>
<a id="the-public-record"></a>

## Next steps

| Your goal | Resource |
| --- | --- |
| Inspect the evidence | [Files, checks and results](VERIFICATION.md) · [Published manifest](https://dossier.neomundi.io/demo/data/manifest.json) |
| Repeat the tests | [Public verifier](verifier/README.md) · [Conformance cases](verifier/conformance/README.md) · [Specification](verifier/spec/SPECIFICATION.md) |
| Integrate the gateway | [Examples](VERIFICATION.md#use-the-gateway) · [Request and response contracts](docs/INTERFACE.md) · [Architecture](ARCHITECTURE.md) |
| Collect observations | [Measurement API](https://github.com/neomundi-io/neomundi-runtime-measurement) · [Integrations](https://github.com/neomundi-io/neomundi-integrations) · [Try 500 observations](https://controltower.neomundi.io/welcome) |

## Rights

The public verifier and gateway use [Apache-2.0](LICENSE). The engine that produces and signs packages is proprietary. The gateway passes through the engine’s verdict unchanged. Check [NOTICE](NOTICE) before reuse.

Report security issues privately to [contact@neomundi.io](mailto:contact@neomundi.io). Omit secrets and pilot data.
