# Handover — for the session working on neomundi.io

You are redesigning **neomundi.io**. This file tells you what the Evidence
Pack demonstration actually does, so you can link to it without promising
anything it does not deliver.

🔴 **Nothing on neomundi.io was touched by the session that built this.** No
page, no asset, no copy.

---

## 1. The URL

```
https://neomundi-io.github.io/neomundi-evidence-gateway/demo/
```

Served by GitHub Pages from `docs/demo/` on `main` of the **public**
`neomundi-evidence-gateway` repository. Static, no account, no API key, no
cookie, no analytics.

`https://neomundi-io.github.io/neomundi-evidence-gateway/` redirects to it.

---

## 2. What is actually on the page

It follows the three-step promise, in order.

| step | what a visitor really gets |
|---|---|
| **Connect** | the **9 integrations** of the official registry, each with its real maturity, its evidence level (`e0`–`e3`), its package version and what it complements rather than replaces |
| **Measure** | **248 real observations**, filterable by signal, status and model; per observation: the five signals with *measured / not measured* and the **cause** of each absence, provenance, versions, payload hash, and a link to the **public keyless verification route** |
| **Evidence** | the **30 EU AI Act requirements** with what the measurement documents, its limits, what remains with the organisation, the legal-review status; the downloads; and an **in-browser SHA-256 verifier** |

**The verifier is real.** A visitor downloads an artifact, drops it back on
the page, and their browser recomputes its SHA-256 with the Web Crypto API
and compares it to the published manifest. Nothing is uploaded. Verified
working on 2026-11-29.

---

## 3. CTAs you can use — and what each one honestly promises

| CTA | links to | promises |
|---|---|---|
| **See the evidence, not the claim** | `…/demo/` | the whole demonstration |
| **Explore 248 measured observations** | `…/demo/#measure` | the explorer |
| **What the EU AI Act asks, and what we document** | `…/demo/#evidence` | the coverage matrix |
| **Verify it yourself — no account** | `…/demo/#verify` | the four notions, the downloads, the in-browser check |
| **Download an Evidence Pack** | `…/demo/artifacts/evidence-pack-248-original.zip` | 1.8 MB ZIP, direct |
| **Read the executive report** | `…/demo/artifacts/executive-report.pdf` | 149 kB PDF, 9 pages |

The page already carries the brand signature — *Sophisticated technology.
Simple experience. Verifiable evidence.* — so you need not repeat it in the
CTA.

---

## 4. 🔴 What you must NOT claim around this link

These are not stylistic preferences. Each one is a statement the evidence
does not support.

| do not write | because |
|---|---|
| “compliance”, “compliant”, “certified”, “conformity achieved” | an Evidence Pack is **not a certification** and prescribes no legal status |
| “real-time monitoring” next to this link | the 248 observations are **historical**, measured 24–26 Nov 2026 |
| “audited” or “legally validated” | **30 / 30 mappings are not reviewed by a lawyer** |
| “full coverage of the EU AI Act” | **0 requirements are fully documented by measurement**; 10 are *partially* |
| “we prove your AI is safe/correct” | the signals **do not measure truth** — on a real campaign, wrong answers scored 0.814 coherence and right ones 0.806 |
| “verified evidence” as a blanket phrase | verification attests **issuance and integrity**, never veracity |

✅ **Safe formulations:** “evidence you can check yourself”, “measured
behaviour with its provenance”, “what the measurement documents — and what it
does not”, “independently verifiable records”.

---

## 5. Numbers you can quote, and they are measured

| number | meaning |
|---|---|
| **248** | real observations published, each with a signed contract |
| **248 / 248** | observations carrying an issued RGC contract |
| **245 / 248** | observations where all five signals were measured |
| **9** | integrations in the official registry |
| **7 / 9** | at evidence level `e2` or better — **0 claim `e3`** |
| **30** | EU AI Act requirements examined |
| **10 / 30** | partially documented by the measurement |
| **0 / 30** | *fully* documented — quote this one too |

---

## 6. If you need something the page does not have

| you want | state today |
|---|---|
| a **live** measurement demo | 🔴 not possible without a key; the demo is deliberately account-free |
| a **French** version | the page is English only; the repository is bilingual elsewhere |
| a **customer** Evidence Pack | 🔴 none exists publicly, and none should: the published system is NeoMundi's own demonstration system |
| a **lawyer-reviewed** coverage matrix | 🔴 blocked — 30/30 mappings await legal review |
| a **custom-branded** pack for a prospect | the engine is private; ask the Evidence Pack owner |

---

## 7. Coordination

- The demo lives in **`neomundi-evidence-gateway`**. Changing neomundi.io
  never requires changing it, and the reverse holds too.
- If you need a different entry anchor, they are stable:
  `#connect`, `#measure`, `#evidence`, `#verify`, `#limits`.
- Artifact URLs are stable paths under `…/demo/artifacts/`. Their **content**
  may be regenerated; if you quote a SHA-256 on neomundi.io, read it from
  `…/demo/data/manifest.json` rather than copying it.
- Maintenance, regeneration and the audit procedure:
  [`MAINTENANCE.md`](MAINTENANCE.md).
