# Independent qualification — a protocol for a third party

**Twenty minutes, no account, no key, no access to any private repository.**
Everything this protocol touches is public: PyPI, this repository, the
published artefacts, and one keyless HTTP route.

🔴 **Why this document exists.** Our own qualification of the verifier was
written, tested and reviewed by the same author. An adversarial self-review
found five real defects — and it is **not** independence. Nobody outside
NeoMundi has replayed this. This protocol is what we owe anyone who wants to,
and it is written so that **a disagreeing result is as publishable as an
agreeing one**.

What you need: `python3` ≥ 3.11, `pip`, `curl`, `sha256sum`. No NeoMundi
credential of any kind.

---

## 0 · Record what you are testing

Versions move. Write down what you actually got, because that is what your
result is about.

```sh
mkdir nm && cd nm

curl -s https://pypi.org/pypi/neomundi-evidence-verify/json \
  | python3 -c "import json,sys;d=json.load(sys.stdin);print('version',d['info']['version']);[print(f['filename'],f['size'],f['digests']['sha256']) for f in d['urls']]"
```

At the time of writing, 2026-11-30, that prints:

```
version 0.4.2
neomundi_evidence_verify-0.4.2-py3-none-any.whl 128683 ea727289a3a7472f619874962645279759927c4cbebbea8ad33a86ff6cb08a64
neomundi_evidence_verify-0.4.2.tar.gz          163946 f03f0b6d576f5e2c0200f53b4142cf4b2e82344741f0ea0e1ae9b2d12f3a641a
```

⚠ **The wheel is not byte-reproducible.** Rebuilding it from the sdist will
not give you `ea727289…`: the build does not pin ZIP timestamps, so two builds
of the same code differ. The anchor for the package is **the digest the index
publishes**, and we do not claim otherwise. (Measured: the same version on
PyPI and on TestPyPI has 16 members with identical content and 16 differing
timestamps.)

---

## 1 · Install the published verifier in an empty environment

```sh
python3 -m venv v
v/bin/pip install --no-cache-dir "neomundi-evidence-verify[attestations]==0.4.2"
v/bin/neomundi-evidence --version
v/bin/neomundi-evidence doctor
```

🔴 **Use a `venv`, not `pip install --target`.** A `--target` directory is
appended to `sys.path` and your machine's own packages stay visible. We made
that mistake and it hid three defects: the figures below were only reproducible
because the host already had `cryptography` installed.

Expected: `neomundi-evidence 0.4.2 (protocole 1.0.0-rc.1, corpus 1.3.0)`, and
`doctor` reporting `cryptography` present, `opentimestamps` absent.

**Check the claim that the package pulls nothing mandatory:**

```sh
python3 -m venv v2
v2/bin/pip install --no-cache-dir --no-deps "neomundi-evidence-verify==0.4.2"
v2/bin/neomundi-evidence doctor      # works, and names what each absence costs
```

---

## 2 · The five exit codes — the part that is contractual

```sh
git clone --depth 1 --branch v0.4.2 https://github.com/neomundi-io/neomundi-evidence-gateway g
cd g

V=verifier/conformance/fixtures/A-valid/A-05-archive-valid/archive.zip
A=verifier/conformance/fixtures/D-tampered/D-10-archive-member-tampered/archive.zip

../v/bin/neomundi-evidence verify $V            ; echo "expect 0 -> $?"
../v/bin/neomundi-evidence verify $A            ; echo "expect 1 -> $?"
../v/bin/neomundi-evidence verify $V --strict   ; echo "expect 2 -> $?"
../v/bin/neomundi-evidence verify absent.zip    ; echo "expect 4 -> $?"
```

⚠ **Two things you will see, and neither is a problem.**

`git clone --branch v0.4.2` prints `warning: refs/tags/v0.4.2 … is not a
commit!` — `v0.4.2` is an **annotated** tag, so the ref points at a tag object
(`4c21ce3d…`) which points at the commit (`5cec57a…`). The clone lands on the
right commit; `git rev-parse HEAD` confirms it.

🔴 **And line endings cannot forge a digest here, which matters because on
Windows they usually can.** A `core.autocrlf=true` checkout rewrites text
files and changes their `sha256`, so a digest check fails on intact evidence —
a verifier accusing the proof because of the reader's platform. This
repository closes that by design: `.gitattributes` carries `* text=auto
eol=lf` and `-text` on every digest-bearing file (`docs/demo/artifacts/**`,
`trust/trust-store.json`, `*.pdf`, `*.zip`). **Measured**: cloned with
`core.autocrlf=true`, the corpus check still returns **172/172 OK, 0 FAILED**,
and **0 of 152** text files carry a CRLF on disk. So if a digest fails for
you, it is **not** a line-ending artefact — it is a finding. Belt and braces
if you want them:

```sh
git -c core.autocrlf=false -c core.eol=lf clone --depth 1 --branch v0.4.2 \
    https://github.com/neomundi-io/neomundi-evidence-gateway g
```

⚠ The verifier's own output is **pure ASCII** in both languages and in
`doctor` — measured, 0 bytes above 127 — so it cannot crash a cp1252 console.
If your own wrapper prints non-ASCII, set `PYTHONIOENCODING=utf-8`; a report
that dies at control 93 of 150 has rendered **no verdict**, and an absent
verdict must never be read as a pass.

🔴 **Check the codes against what is printed, not just against this table.**
Code `0` must come with **zero** `[FAIL]` lines; `1` with **at least one**;
`2` with zero `[FAIL]` but a named missing guarantee; `4` with **no `BILAN`
line at all** — nothing was verified, and the output must not suggest
otherwise. A code that disagrees with its own output is a finding worth
publishing.

**And the frozen corpus, 50 cases whose expectation was written before any
verifier ran:**

```sh
cd verifier/conformance && sha256sum --check SHA256SUMS      # expect 172/172 OK
python3 runners/run.py --verifier python                     # expect 40 PASS, 10 AMBIGUOUS
cd ../..
```

---

## 3 · The published pack, and the three kinds of trust

Get the artefact from the public demonstration, and the trust material from
**somewhere else** — that separation is the control, not a formality.

```sh
D=https://neomundi-io.github.io/neomundi-evidence-gateway/demo
curl -sO $D/artifacts/evidence-pack-248-original.zip
curl -sO $D/artifacts/evidence-pack-248-original.zip.jws
curl -s  $D/data/manifest.json -o manifest.json

curl -s https://api.neomundi.io/v1/rgc/jwks -o jwks.json
curl -s https://raw.githubusercontent.com/neomundi-io/neomundi-evidence-gateway/v0.4.2/trust/trust-store.json -o trust-store.json

sha256sum evidence-pack-248-original.zip evidence-pack-248-original.zip.jws trust-store.json
```

Expected:

```
9912647a59df83b0ecf9969c216e4e4e244fc3b5005a9e51b94a3fe2477d0d1d  evidence-pack-248-original.zip
6afe2787dc11d30651e51a7a9d9e8b80db33e613d7cb0746072e690c26e9367c  evidence-pack-248-original.zip.jws
dac94e8ad4baf0a48fe94b8006a238d970d242cdc52b8d9dd51294777751598d  trust-store.json
```

**Every published file against the published manifest:**

```sh
python3 - <<'PY'
import hashlib, json, urllib.request
D = "https://neomundi-io.github.io/neomundi-evidence-gateway/demo/"
m = json.load(open("manifest.json"))
print("declared:", len(m["files"]))
for f in m["files"]:
    o = urllib.request.urlopen(D + f["file"]).read()
    ok = hashlib.sha256(o).hexdigest() == f["sha256"] and len(o) == f["bytes"]
    print(("OK   " if ok else "MISMATCH"), f["file"])
PY
```

Expected: **7 declared, 7 OK**.

### Now verify, strictly

```sh
v/bin/neomundi-evidence verify evidence-pack-248-original.zip \
  --jwks jwks.json \
  --attestation evidence-pack-248-original.zip.jws \
  --trust-store trust-store.json \
  --strict ; echo "exit $?"
```

Expected: **`15 PASS, 0 FAIL, 2 NOT TESTED`**, exit `0`, and the last line
`MODE STRICT : toutes les garanties requises sont demontrees.`

🔴 **The two `NOT TESTED` lines are the honest part.** One says no legal review
of the 30 regulatory mappings has happened; the other says there is no trusted
clock and no external anchor. Neither will ever become `PASS` by running this
tool again.

**And one observation verified with no key and no account at all** — pick any
`request_id` from `data/observations.json`:

```sh
curl -s https://api.neomundi.io/v1/rgc/verify/<REQUEST_ID>
# {"valid":true,"payload_hash_match":true,"signature_valid":true,"key_id":"neomundi-rgc-2026-01",...}
```

---

## 4 · Try to break it — this is the real test

Per-item signatures do not protect the **set**. Remove observations, repair
every declared count, recompute the archive's internal checksums: before this
release, that forgery was **indistinguishable**. Save this as `falsify.py` —
standard library only, no NeoMundi code:

```python
#!/usr/bin/env python3
"""Falsify an Evidence dossier the way a diligent forger would.
    python3 falsify.py pack.zip falsified.zip 10
"""
import hashlib, json, sys, zipfile

ENTREE, SORTIE = sys.argv[1], sys.argv[2]
N = int(sys.argv[3]) if len(sys.argv) > 3 else 10

with zipfile.ZipFile(ENTREE) as z:
    noms = z.namelist()
    contenu = {n: z.read(n) for n in noms}

d = json.loads(contenu["dossier.json"])
avant = len(d["items"])
ident = lambda it: it["contrat"]["identity"]["request_id"]
retires = {ident(it) for it in d["items"][:N]}
d["items"] = d["items"][N:]
apres = len(d["items"])
survivants = {ident(it) for it in d["items"]}

def reparer(o):
    """Every integer that equalled the old total becomes the new one; every
    list of identifiers loses the ones that are gone."""
    if isinstance(o, dict):
        return {k: (apres if (isinstance(v, int) and not isinstance(v, bool) and v == avant)
                    else reparer(v)) for k, v in o.items()}
    if isinstance(o, list):
        if o and all(isinstance(x, str) for x in o) and any(x in retires or x in survivants for x in o):
            return [x for x in o if x not in retires]
        return [reparer(x) for x in o]
    return o

items = d["items"]
d = reparer({k: v for k, v in d.items() if k != "items"})
d["items"] = items
contenu["dossier.json"] = json.dumps(d, ensure_ascii=False, indent=2).encode()

# the archive's manifest counts the items too, in more than one place
for nom in [n for n in noms if n.endswith(".json") and n != "dossier.json"]:
    contenu[nom] = json.dumps(reparer(json.loads(contenu[nom])),
                              ensure_ascii=False, indent=2).encode()

# the gesture anyone can make: redo the INTERNAL checksum manifest
lignes = []
for ligne in contenu["checksums.sha256"].decode().splitlines():
    if ligne.strip():
        nom = ligne.partition("  ")[2].strip()
        lignes.append("%s  %s" % (hashlib.sha256(contenu[nom]).hexdigest(), nom))
contenu["checksums.sha256"] = ("\n".join(lignes) + "\n").encode()

with zipfile.ZipFile(SORTIE, "w", zipfile.ZIP_DEFLATED) as z:
    for nom in noms:
        info = zipfile.ZipInfo(nom, date_time=(2026, 1, 1, 0, 0, 0))
        info.create_system = 0
        z.writestr(info, contenu[nom])

print("%d removed, %d left; every declared count repaired." % (N, apres))
```

### First: what the world saw **before** this release

```sh
python3 falsify.py evidence-pack-248-original.zip falsified.zip 10
v/bin/neomundi-evidence verify falsified.zip --jwks jwks.json ; echo "exit $?"
```

Expected — and this is the point: **`14 PASS, 0 FAIL, 3 NOT TESTED`, exit
`0`**. Ten real observations are gone, and nothing refuses. The 238 remaining
signatures are all still valid, because each one attests **one** observation
and none attests the collection.

### Then: the same forgery, against the anchor

```sh
v/bin/neomundi-evidence verify falsified.zip \
  --jwks jwks.json \
  --attestation evidence-pack-248-original.zip.jws \
  --trust-store trust-store.json \
  --strict ; echo "exit $?"
```

Expected: **`14 PASS, 1 FAIL, 2 NOT TESTED`**, exit `1`, with

```
[PASS] coherence des decomptes declares  - 238 items, et 5 decompte(s) concordent
[PASS] signatures Ed25519 des items      - 238/238 verifiees
[FAIL] ancrage au niveau du dossier      - concordance avec l archive
```

**Every item-level control stays green. Only the anchor refuses.** That
contrast is the whole product.

### Other things worth attacking

| try | expected |
|---|---|
| supply the attestation **without** `--trust-store` | `NOT TESTED`, never `PASS` — an unverifiable identity is not a trusted one |
| pass an **empty** or malformed trust store | `FAIL` |
| extract the `.jws`'s own public key and feed it back as the trust store | 🟢 **there is nothing to extract.** Measured: the JWS header carries `alg`, `kid`, `typ` and **no `jwk`** — the attestation does not ship its key, so this attack has no material. The rule it protects stands: a key delivered with the artefact would answer the question it poses |
| alter one archive member **and** recompute `checksums.sha256` only | internal checks pass, the anchor refuses |
| change one byte of the `.jws` | `FAIL` |
| drop `--strict` on a pack with nothing supplied | exit `0` with `NOT TESTED` lines — four different situations return `0`, and only `--strict` separates *demonstrated* from *not testable* |
| run with `--json report.json` | `does_not_establish` is **computed**, not frozen: 4 entries when everything is demonstrated, 6 when nothing is supplied |

---

## 5 · What a green result does **not** mean

Reproduced from the tool's own machine report, which computes this list rather
than hard-coding it:

- **exhaustiveness** — nothing establishes that the observed interactions are
  all of them, nor what share of real use they represent;
- **origin and date** — no trusted clock, no external anchor: declared
  timestamps stay declared, including ours;
- **that the execution took place**, or that any measured answer was true;
- **legal validity of the regulatory mappings** — a matching digest
  establishes none. The 30 EU AI Act and 65 ISO 42001 mappings are
  `not_reviewed`, and no signature will ever validate them.

🔴 **No compliance. No certification. No conformity verdict.** The anchoring
establishes the integrity and authenticity of a **composition**: this exact
set of observations, this manifest, this referential, these mappings, these
reports, this declared scope.

⚠ **And the signing identity declares `legal_capacity_to_attest:
experimental`.** The trust store says so in machine-readable form. Its powers
are not verified by anyone.

---

## 6 · If your result differs from ours

A disagreement is the useful outcome, and we would rather hear it than not.

**Please include**, so the finding is reproducible rather than reported:

1. `neomundi-evidence --version` and `doctor` output;
2. the digest of the wheel you installed, and of every artefact you fetched;
3. the **full** control output and the **exact** exit code;
4. your Python version and platform;
5. the command, verbatim.

Open an issue on
[`neomundi-io/neomundi-evidence-gateway`](https://github.com/neomundi-io/neomundi-evidence-gateway/issues).

🔴 **A control that we would turn green by deleting its test is a defect, not
a fix.** The repository holds a ratchet — `tests/planchers.py`, a measured
case floor per suite — precisely so that cannot happen quietly. If you find a
control that disappeared between versions, that is a finding too.

---

## Known residual defects, declared before you find them

| | |
|---|---|
| the wheel is **not byte-reproducible** | same version, different digest across indexes; 16 members identical in content, 16 timestamps differing. The index digest is the anchor |
| **248 internal retention references** inside the published archive | declared debt: they equal `governance_logs:` plus the already-public `request_id`, so they expose an internal table name. Removing all 248 leaves 248/248 signatures valid — measured. The fix belongs to the next generation of the pack, because touching the archive would invalidate the attestation over its bytes |
| the **official** demonstration at `neomundi.io` does not serve the `.jws` | so §4 cannot be run from there yet. Use the GitHub demonstration, as this protocol does |
| the detailed report has **no page cap** | 266 pages at 248 observations. Open by design |
| **no independent replay exists** | this document is the invitation. Until someone outside NeoMundi runs it, the qualification is adversarial **self**-review |
