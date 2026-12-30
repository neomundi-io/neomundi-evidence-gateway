# Hugging Face — the Space is built from this directory

`evidence-lab/` is the source of the public Space
[`neomundi-research/ai-evidence-lab`](https://huggingface.co/spaces/neomundi-research/ai-evidence-lab).
The Hub copy is a mirror. **Edit it here, never on the Hub** — an edit made on the Hub is lost at
the next publication and leaves no trace in this repository.

> 🔴 The NeoMundi **organisation card** on the Hub is a different artefact and lives in a different
> repository: `huggingface/org-card/README.md` in
> [`neomundi-io/.github`](https://github.com/neomundi-io/.github), published by its own workflow.
> Do not look for it here, and do not duplicate it here.

## What the Space does

It runs the **distributed** verifier — `neomundi-evidence-verify` from PyPI, pinned in
`requirements.txt` — on two archives from the frozen public conformance corpus: one intact, one
with a single byte added to a member. It shows the verifier's output verbatim with its exit code,
in English or French, and offers the same command on an archive the reader supplies.

It implements no verification logic. Every count it displays is read from the verifier's own
machine-readable report (`--json`), never parsed out of its prose.

## The four files, and what each is answerable for

| File | Answerable for |
|---|---|
| `PINNED.json` | the commit, the versions, and the sha256 + byte size of each piece read at startup |
| `corpus.py` | fetching those pieces and **refusing** when one digest diverges — three controls, no degraded mode |
| `runner.py` | calling `neomundi-evidence` as a subprocess and passing its output and exit code through unchanged |
| `textes.py` | the English and French prose, and the published commands **derived from `PINNED.json`** |
| `app.py` | the Gradio interface, and nothing that could be mistaken for a result |

## Two rules this directory lives under

🔴 **No result is written in the source.** Not a count, not an exit code, not a digest. Everything
numeric on the page comes from a call made when the reader pressed the button.
`tests/test_space_evidence_lab.py` fails if a verdict count appears in any module here.

🔴 **The conformance corpus is never copied into the Space.** `NOTICE` reserves rights over
`verifier/conformance/`: read, run, rely on — no reuse licence. The Space therefore reads it at a
pinned commit over HTTPS and ships none of it. Adding a fixture to this directory would be a
licence breach, not a convenience.

## Changing the pin

When the corpus or the verifier moves, `PINNED.json` is what changes — and the CI test is what
tells you it must:

```sh
python tests/test_space_evidence_lab.py
```

It compares the pin to this repository's own tree: the digests, the byte sizes,
`verifier/conformance/VERSION`, and `neomundi_evidence.__version__`. A pin that has gone stale
fails there, with both values named. Update `PINNED.json`, re-run until green, then publish.

⚠ Record a digest only after reading it **twice** — from the working tree *and* from the bytes
GitHub serves at that commit. `core.autocrlf` converts text files at checkout, so a digest taken
from the tree alone can be the machine's rather than the blob's. For the current pin the two
readings were taken on 2026-12-30 and agreed.

## Publishing

```sh
# the token needs `repo.write` on the `neomundi-research` organisation
hf upload neomundi-research/ai-evidence-lab huggingface/evidence-lab . --repo-type space
```

⚠ **Never `--delete="*"`.** It removes the Space's `.gitattributes` along with everything else not
in the upload. A plain `hf upload` touches only what it sends.

After publishing, read the runtime stage rather than assuming it:

```sh
curl -s https://huggingface.co/api/spaces/neomundi-research/ai-evidence-lab | \
  python -c "import json,sys; d=json.load(sys.stdin); print(d['runtime']['stage'], d['sha'])"
```

`RUNNING` is the only stage that means the page works. `BUILD_ERROR` and `RUNTIME_ERROR` are not
transient — read the build logs on the Hub.

🔴 **A green CI here does not mean the Space runs.** `gradio` is not installed in CI, on purpose.
The only authority on whether the Space works is the Hub's runtime stage and the served page.

## Not yet done, and named rather than implied

Publication is **manual**, by token. The organisation card next door is published by GitHub Actions
over OIDC with no stored secret — the better pattern, and the one this Space should adopt. It needs
a *Trusted Publishers* entry created on the Space's own settings page, which **no API exposes**
(`/api/spaces/<id>/trusted-publishers` returns 404). Until that entry exists, the token path is the
only one, and the token is never committed, logged or passed as a command argument.
