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

It runs the **distributed** verifier — the `neomundi-evidence-verify` wheel from PyPI — on two
archives from the frozen public conformance corpus: one intact, one with a single byte added to a
member. It shows the verifier's output verbatim with its exit code, in English or French, offers a
`--strict` toggle, and accepts an archive the reader supplies.

It implements no verification logic. Every count it displays is read from the verifier's own
machine-readable report (`--json`), never parsed out of its prose.

## 🔴 It is a STATIC Space, and that is not a style choice

Measured on 2026-12-30: `create_repo(space_sdk="gradio")` on the `neomundi-research` organisation
returns **402 Payment Required** — *"Static Spaces are free for everyone, but hosting Gradio and
Docker Spaces on free cpu-basic requires a Team or Enterprise plan for organization
neomundi-research."* A Gradio Space under a **user** account would be free; under an **organisation**
it is not.

So the verifier runs **in the reader's browser**, through Pyodide. Do not "upgrade" the card to
`sdk: gradio` — the publication would fail, or it would commit the organisation to a paid plan.
`tests/test_space_evidence_lab.py` fails if the card stops saying `static`.

⚠ And the browser is better for what this page demonstrates, not merely cheaper: no server of ours
sits between the reader's question and the answer, and they can watch their own machine do the
work. The three prerequisites were measured before committing to it — the wheel is
`py3-none-any` with no mandatory dependency, `verify.py` imports nothing outside the standard
library and spawns no subprocess, and both `raw.githubusercontent.com` and `files.pythonhosted.org`
send `Access-Control-Allow-Origin: *`.

## The files, and what each is answerable for

| File | Answerable for |
|---|---|
| `PINNED.json` | the commit, the versions, the wheel URL, and the sha256 + byte size of everything fetched |
| `lab.py` | the three integrity controls, unpacking the wheel, and calling the verifier — **runs in the browser *and* in CI** |
| `lab.js` | fetching, rendering, and the clicks. It verifies nothing and judges nothing |
| `textes.json` | the English and French prose, including one template per control |
| `index.html`, `lab.css` | the page |
| `README.md` | the Hub card |

## Three rules this directory lives under

🔴 **No result is written in the source.** Not a count, not an exit code, not a digest — in Python,
in JavaScript or in HTML. Everything numeric on the page comes from a call made when the reader
pressed the button. The CI test fails if a verdict count appears in any of those files.

🔴 **The conformance corpus is never copied into the Space.** `NOTICE` reserves rights over
`verifier/conformance/`: read, run, rely on — no reuse licence. The page reads it at a pinned commit
over HTTPS and ships none of it. Adding a fixture to this directory would be a licence breach, not
a convenience — and the CI test fails on any file it does not expect.

🔴 **No degraded mode.** If a digest diverges, the page shows the reason and no verdict. A verdict
displayed on bytes it cannot identify would not be a measurement.

## Changing the pin

When the corpus or the verifier moves, `PINNED.json` is what changes — and the CI test is what
tells you it must:

```sh
python tests/test_space_evidence_lab.py
```

It compares the pin to this repository's own tree (digests, byte sizes,
`verifier/conformance/VERSION`, `neomundi_evidence.__version__`), **downloads the wheel from PyPI**
and checks it against the sha256 PyPI declares, then runs the verifier the page runs and asserts the
exit codes. A stale pin fails there, with both values named.

⚠ Record a digest only after reading it **twice** — from the working tree *and* from the bytes the
source serves. `core.autocrlf` converts text files at checkout, so a digest taken from the tree
alone can be the machine's rather than the blob's. For the current pin both readings were taken on
2026-12-30 and agreed.

⚠ `wheel.verify_py_sha256` is the digest of the `verify.py` **inside the wheel** — it is *not* the
one in `verifier/`. On 2026-12-30 those two differed by 95 lines, 32 of them code. The page runs
what PyPI distributes, and says so.

## Publishing

```sh
# the token needs `repo.write` on the `neomundi-research` organisation
python HUGGINGFACE_EVIDENCE_LAB_20261230/publier_space.py        # from NEOMUNDI_PRIVATE
# or, equivalently
hf upload neomundi-research/ai-evidence-lab huggingface/evidence-lab . --repo-type space
```

⚠ **Never `--delete="*"`.** It removes the Space's `.gitattributes` along with everything else not
in the upload. A plain upload touches only what it sends.

After publishing, read the runtime stage rather than assuming it:

```sh
curl -s https://huggingface.co/api/spaces/neomundi-research/ai-evidence-lab | \
  python -c "import json,sys; d=json.load(sys.stdin); print(d['runtime']['stage'], d['sha'])"
```

`RUNNING` is the only stage that means the page is served. For a static Space it says nothing about
whether Pyodide started in the reader's browser — **open the page and watch the status strip turn
green** before calling a deployment verified.

🔴 **A green CI here does not mean the Space works.** No browser runs in CI, on purpose. CI
establishes the pin, the declarations and the Python the page executes; the browser establishes the
rest, and only by being opened.

## Not yet done, and named rather than implied

Publication is **manual**, by token. The organisation card next door is published by GitHub Actions
over OIDC with no stored secret — the better pattern, and the one this Space should adopt. It needs
a *Trusted Publishers* entry created on the Space's own settings page, which **no API exposes**
(`/api/spaces/<id>/trusted-publishers` returns 404). Until that entry exists, the token path is the
only one, and the token is never committed, logged or passed as a command argument.
