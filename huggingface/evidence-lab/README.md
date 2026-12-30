---
title: NeoMundi AI Evidence Lab
emoji: 📐
colorFrom: indigo
colorTo: yellow
sdk: static
app_file: index.html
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

This Space runs the **public NeoMundi Evidence verifier** — the wheel published on PyPI as
[`neomundi-evidence-verify`](https://pypi.org/project/neomundi-evidence-verify/) — on two archives
from the frozen public conformance corpus. One is intact. In the other, a single byte was added to
one member.

It runs **in your browser**, on your machine, through Pyodide. No account, no API key, no model, and
no server of ours between your question and the answer. Nothing you load here ever leaves your
browser — there is no server here to send it to.

**Nothing on the page is pre-written.** Every line, every count and every exit code is captured from
a real call to the verifier at the moment you press the button. There is no canned output and no
degraded mode: if the pinned material cannot be established, the Space says so and shows no verdict
at all.

## What you will see

- **Compare.** The same verifier on both archives, side by side, verbatim. The intact archive
  returns exit code `0`; the tampered one returns `1` and names the member that diverged. Those two
  codes are asserted by the repository's CI on every push, so a change in them is a regression, not
  a surprise.
- **What a verdict means.** `PASS`, `FAIL`, `NOT TESTED` and the five exit codes — plus the list of
  what a *passing* verification still does not establish, read from the verifier's own
  machine-readable report rather than written on the page.
- **Your own archive.** The same verifier, your file, up to 25 MB, read inside your browser's
  sandbox — there is no server here to upload it to.
- **Reproduce it locally.** The exact commands, pinned to the exact wheel and commit this page ran.
- **Provenance, rights, limits.** The commit, the digests checked before anything ran, what the
  licence covers and what it does not.

🔴 **`NOT TESTED` is not success, and exit code `0` does not mean everything was checked.** It means
no control *failed* — including the controls that could not be performed. The verifier names each
one and says why. Read the exit code, not the absence of red text.

## What is checked before a single verdict is shown

Three digests, all compared before use, and a refusal if any one diverges:

1. **the wheel**, against the sha256 **PyPI itself declares** for that file — so the instrument is
   the published artefact and not something that resembles it;
2. **each archive and manifest**, against the digests recorded in `PINNED.json`;
3. **the pin itself**, against the `SHA256SUMS` the conformance corpus publishes — because a pin
   checked only against itself establishes nothing.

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

## What running in a browser changes, and what it does not

On the command line, `neomundi-evidence verify` is a front-end that launches `verify.py` as a
*subprocess*. A browser has no subprocesses, so this page executes the same file in the same
interpreter, with the arguments set and the output captured. **The file executed is the same, byte
for byte** — the page measures its sha256 and shows it — and the exit code is the one it returns
itself. Measured on 2026-12-30, both paths on both archives: same lines, same counts, same codes
`0`, `1` and `2`.

⚠ What is therefore **not** exercised here: exit codes `3` and `4`, which belong to the front-end
rather than to the verifier. You will see those on your own machine.

⚠ And one difference named rather than hidden: the `verify.py` this page runs is the one the
**published wheel** distributes. The repository's `main` has since changed that file — measured on
2026-12-30: 95 differing lines, 32 of them code, adding a control branch on the `payload_hash`
binding that `0.4.2` does not carry. This page deliberately runs what PyPI distributes, because that
is what you get when you reproduce it.

## The trust boundary, drawn rather than implied

Three things are downloaded before anything runs, and they are **not trusted the same way**.

- **The verifier wheel** and **the corpus** are pinned *by sha256* — the wheel against the digest
  PyPI itself declares, the corpus against the digests it publishes in its own `SHA256SUMS`. If one
  byte differs, no verdict is shown.
- **The Python runtime** (Pyodide, pinned by version) is loaded from jsDelivr. Its loader fetches
  several further files, and no single `integrity` attribute can cover them. 🔴 **The runtime is
  therefore trusted by origin, not by digest** — and it is the component that executes everything
  else. Saying so is the point: the pinned digests above would otherwise imply more than they
  establish.

What narrows that exposure: a **Content-Security-Policy** on the page allows scripts and
connections from exactly three hosts — jsDelivr, `raw.githubusercontent.com` and
`files.pythonhosted.org` — and nothing else. Measured on 2026-12-30, the policy grants
`'wasm-unsafe-eval'` and **not** `'unsafe-eval'`: Pyodide starts, installs the wheel and runs the
verifier without the wider permission, so the wider permission is not granted.

## Rights, and the line this Space does not cross

The **verifier** is Apache-2.0 — the package, the CLI and the verification files it distributes.
This Space's own code is published with it, under the same terms, from
[`huggingface/evidence-lab/`](https://github.com/neomundi-io/neomundi-evidence-gateway/tree/main/huggingface/evidence-lab)
in the verifier's repository.

The **conformance corpus is not redistributed here.** The repository's `NOTICE` reserves rights over
`verifier/conformance/`: it may be read, run and relied upon to check our figures, and no reuse
licence is granted. So this Space ships none of it — your browser reads the two archives at a pinned
commit of the public repository, checks them against the digests the corpus itself publishes, and
refuses to display a verdict if one digest diverges. When you download the examples, you download
them from GitHub, not from us.

The Evidence **engine** — everything that produces and signs — is private, and is involved in
nothing on this page.

## What this Space is not

Not a benchmark. Not a leaderboard. Not a certification. Not a compliance guarantee. It runs no
model and scores none.

It verifies the **integrity and internal consistency of an evidence package**, and reports — in the
verifier's own words — everything that remains out of reach of a local check: the composition of the
dossier, the authenticity of individual observations, exhaustiveness, origin and date, whether the
execution took place, and whether any answer was true.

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
