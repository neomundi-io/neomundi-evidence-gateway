---
title: NeoMundi AI Evidence Lab
emoji: 📐
colorFrom: indigo
colorTo: yellow
sdk: gradio
sdk_version: 5.49.1
app_file: app.py
pinned: false
license: apache-2.0
short_description: Verify the evidence behind AI results
tags:
  - evidence
  - verification
  - reproducibility
  - ai-governance
  - integrity
---

# AI benchmarks tell you how models perform. But can you verify the evidence behind the results?

This Space runs the **public NeoMundi Evidence verifier** — the one published on PyPI as
[`neomundi-evidence-verify`](https://pypi.org/project/neomundi-evidence-verify/), installed here
unchanged — on two archives from the frozen public conformance corpus. One is intact. In the other,
a single byte was added to one member.

**Nothing on the page is pre-written.** Every line, every count and every exit code is captured
from a real call to the verifier at the moment you press the button. There is no canned output and
no degraded mode: if the pinned material cannot be established, the Space says so and shows no
verdict at all.

No account. No API key. No model runs here. Nothing you upload is kept.

## What you will see

- **Tab 1 — Compare.** The same command on both archives, side by side, verbatim. The intact
  archive returns exit code `0`; the tampered one returns `1` and names the member that diverged.
  Those two codes are asserted by the repository's CI on every push, so a change in them is a
  regression, not a surprise.
- **Tab 2 — What a verdict means.** `PASS`, `FAIL`, `NOT TESTED` and the five exit codes — and the
  list of what a *passing* verification still does not establish, read from the verifier's own
  machine-readable report rather than written on the page.
- **Tab 3 — Your own archive.** Same command, your file, up to 25 MB. Read and deleted, never
  stored.
- **Tab 4 — Reproduce it locally.** The exact commands, pinned to the exact versions this Space
  runs.
- **Tab 5 — Provenance, rights, limits.** The commit, the digests measured at startup, what the
  licence covers and what it does not.

🔴 **`NOT TESTED` is not success, and exit code `0` does not mean everything was checked.** It means
no control *failed* — including the controls that could not be performed. The verifier names each
one and says why. Read the exit code, not the absence of red text.

## Reproduce every line of it

```sh
pip install neomundi-evidence-verify==0.4.2
git clone --depth 1 https://github.com/neomundi-io/neomundi-evidence-gateway corpus
cd corpus
git fetch --depth 1 origin 53048bde7c6573682939b669d514a933118aa164
git checkout 53048bde7c6573682939b669d514a933118aa164

neomundi-evidence doctor
neomundi-evidence verify --lang en verifier/conformance/fixtures/A-valid/A-05-archive-valid/archive.zip
neomundi-evidence verify --lang en verifier/conformance/fixtures/D-tampered/D-10-archive-member-tampered/archive.zip
echo $?
```

Python 3.11+, standard library only. The verifier reports in French by default; `--lang en` changes
the prose and changes no verdict, no exit code and no digest.

Two optional extras buy two specific controls — `[attestations]` for Ed25519/JWS signatures,
`[timestamps]` for reading an OpenTimestamps proof tree. **This Space installs neither**, on
purpose: you see the same `NOT TESTED` lines a plain `pip install` produces.

**If your exit codes differ from the ones this page prints, that is a finding.**
[Open an issue](https://github.com/neomundi-io/neomundi-evidence-gateway/issues) with the versions
you ran.

## Rights, and the line this Space does not cross

The **verifier** is Apache-2.0 — the package, the CLI and the six verification files it
distributes. This Space's own code is published with it, under the same terms, from
[`huggingface/evidence-lab/`](https://github.com/neomundi-io/neomundi-evidence-gateway/tree/main/huggingface/evidence-lab)
in the verifier's repository.

The **conformance corpus is not redistributed here.** The repository's `NOTICE` reserves rights
over `verifier/conformance/`: it may be read, run and relied upon to check our figures, and no
reuse licence is granted. So this Space ships none of it — it reads the two archives at a pinned
commit of the public repository at startup, checks them against the digests the corpus itself
publishes, and refuses to display a verdict if one digest diverges. When you download the
examples, you download them from GitHub, not from us.

The Evidence **engine** — everything that produces and signs — is private, and is involved in
nothing on this page.

## What this Space is not

Not a benchmark. Not a leaderboard. Not a certification. Not a compliance guarantee. It runs no
model and scores none.

It verifies the **integrity and internal consistency of an evidence package**, and reports — in the
verifier's own words — everything that remains out of reach of a local check: the composition of
the dossier, the authenticity of individual observations, exhaustiveness, origin and date, whether
the execution took place, and whether any answer was true.

A `0` exit code is not a certificate. A signature establishes commitment and custody, not fact. No
eIDAS qualified timestamp is claimed anywhere.

## Disagreeing with us is a contribution

Three routes, none of which needs our permission:

1. **A reproduction that fails** — open an issue on
   [neomundi-evidence-gateway](https://github.com/neomundi-io/neomundi-evidence-gateway/issues)
   with your versions and your exit codes.
2. **A question or a critique of this Space** — open a thread in the **Community** tab here. It is
   read.
3. **A limit we understated** — say so. A guarantee we cannot defend should be withdrawn, and we
   would rather you found it than nobody did.

## Where everything else lives

[Verifier and corpus](https://github.com/neomundi-io/neomundi-evidence-gateway) ·
[verifier guide](https://github.com/neomundi-io/neomundi-evidence-gateway/blob/main/verifier/README.md) ·
[verification limits](https://github.com/neomundi-io/neomundi-evidence-gateway/blob/main/references/LIMITS.md) ·
[datasets on this profile](https://huggingface.co/neomundi-research) ·
[Station — live observatory](https://station.neomundi.org) ·
[use-case catalogue](https://station.neomundi.org/cas-usage.html) ·
[EU AI Act Evidence Pack demo](https://neomundi-io.github.io/neomundi-evidence-gateway/demo/) ·
[neomundi.io](https://neomundi.io) ·
[neomundi.org](https://neomundi.org) ·
[contact@neomundi.io](mailto:contact@neomundi.io)

---

<sub>Source of this Space: `huggingface/evidence-lab/` in
[`neomundi-io/neomundi-evidence-gateway`](https://github.com/neomundi-io/neomundi-evidence-gateway).
Edit it there, not here.</sub>
