# Hugging Face — the Space is built from this directory

`evidence-lab/` is the source of the public Space
[`neomundi-research/ai-evidence-lab`](https://huggingface.co/spaces/neomundi-research/ai-evidence-lab).
The Hub copy is a mirror. **Edit it here, never on the Hub** — an edit made on the Hub is lost at
the next publication and leaves no trace in this repository.

> 🔴 The NeoMundi **organisation card** on the Hub is a different artefact and lives in a different
> repository: `huggingface/org-card/README.md` in
> [`neomundi-io/.github`](https://github.com/neomundi-io/.github), published by its own workflow.
> Do not look for it here, and do not duplicate it here.

---

## 1. What the Space does

It runs the **distributed** verifier — the `neomundi-evidence-verify` wheel from PyPI — on two
archives from the frozen public conformance corpus: one intact, one with a single byte added to a
member. It shows the verifier's output verbatim with its exit code, in English or French, offers a
`--strict` toggle, and accepts an archive the reader supplies (up to 25 MB).

It implements no verification logic. Every count it displays is read from the verifier's own
machine-readable report (`--json`), never parsed out of its prose.

## 2. 🔴 It is a STATIC Space, and that is not a style choice

Measured on 2026-12-30: `create_repo(space_sdk="gradio")` on the `neomundi-research` organisation
returns **402 Payment Required** — *"Static Spaces are free for everyone, but hosting Gradio and
Docker Spaces on free cpu-basic requires a Team or Enterprise plan for organization
neomundi-research."* A Gradio Space under a **user** account would be free; under an **organisation**
it is not.

So the verifier runs **in the reader's browser**, through Pyodide. Do not "upgrade" the card to
`sdk: gradio` — the publication would fail, or it would commit the organisation to a paid plan.
`tests/test_space_evidence_lab.py` fails if the card stops saying `static`.

⚠ And the browser is better for what this page demonstrates, not merely cheaper: no server of ours
sits between the reader's question and the answer. The three prerequisites were measured before
committing to it — the wheel is `py3-none-any` with no mandatory dependency, `verify.py` imports
nothing outside the standard library and spawns no subprocess, and both `raw.githubusercontent.com`
and `files.pythonhosted.org` send `Access-Control-Allow-Origin: *`.

## 3. Architecture — what happens, in order

```
index.html  ──loads──>  lab.css          (same origin)
            ──loads──>  lab.js  (module, same origin)
                            │
                            ├─1─ fetch PINNED.json, textes.json      same origin
                            ├─2─ import pyodide.mjs                  cdn.jsdelivr.net
                            │      └─ boots CPython in WebAssembly
                            ├─3─ fetch the wheel                     files.pythonhosted.org
                            │      └─ lab.installer_roue()  ── sha256 vs PyPI's own digest
                            │              └─ unzip, check verify.py digest, add to sys.path
                            ├─4─ fetch 6 corpus pieces at a pinned commit
                            │                                        raw.githubusercontent.com
                            │      └─ lab.acquerir()  ── 3 integrity controls, or REFUSE
                            └─5─ on click: lab.verifier()
                                   └─ runpy.run_path(verify.py, "__main__")
                                        argv set, stdout captured, exit code returned verbatim
```

| File | Answerable for |
|---|---|
| `PINNED.json` | commit, versions, wheel URL, every sha256, the upload cap, the declared source divergence |
| `lab.py` | the three integrity controls, unpacking the wheel, calling the verifier — **runs in the browser *and* in CI** |
| `lab.js` | fetching, rendering, clicks. It verifies nothing and judges nothing |
| `textes.json` | English and French prose, one template per control; figures are substituted from the pin |
| `index.html`, `lab.css` | the page and the Content-Security-Policy |
| `README.md` | the Hub card |

🔴 **No subprocess exists in a browser.** The command line's `neomundi-evidence` front-end *launches*
`verify.py`; here the same file is executed in the same interpreter with `sys.argv` set. `lab.verifier`
restores `sys.argv`, `sys.path` and the working directory in a `finally` — without that, a second
call inherits the first call's `--strict` and shows an exit code belonging to another run. A CI case
exercises exactly that.

⚠ Consequence to keep stated on the page: exit codes **3** and **4** belong to the front-end and
cannot occur here.

## 4. The trust boundary, and the Content-Security-Policy

Three things are downloaded, and they are **not trusted the same way**:

| what | pinned by | if it changes |
|---|---|---|
| the wheel | **sha256** — the digest PyPI itself declares | refused, no verdict shown |
| the corpus (6 pieces) | **sha256** ×2 — `PINNED.json` *and* the corpus's own `SHA256SUMS` | refused, no verdict shown |
| Pyodide | **version only**, from jsDelivr | 🔴 **not detectable by this page** |

The runtime is the component that executes everything else, and it is trusted **by origin, not by
digest**: its loader pulls several further files, and no single `integrity` attribute covers them.
This is stated on the page rather than left for the reader to infer from the digests above.

What narrows the exposure is the CSP in `index.html`:

```
default-src 'none'; script-src 'self' https://cdn.jsdelivr.net 'wasm-unsafe-eval';
connect-src 'self' https://cdn.jsdelivr.net https://raw.githubusercontent.com
            https://files.pythonhosted.org;
style-src 'self'; img-src 'self' data:; base-uri 'none'; form-action 'none'
```

⚠ **Measured on 2026-12-30**: with `'wasm-unsafe-eval'` and **without** `'unsafe-eval'`, Pyodide
314.0.8 boots, installs the wheel and runs the verifier. The wider permission is therefore not
granted. If a Pyodide upgrade ever needs it, that is a decision to take knowingly, not a line to add
quietly.

**The reader's archive never leaves the browser** — there is no server here to receive it. The
25 MB cap in `PINNED.json: limites.archive_max_octets` protects the reader's own tab: `lab.js`
refuses before reading the file, `lab.py` refuses again and remains the authority. One value, two
readers, and the page's prose quotes it from the pin rather than repeating it.

## 5. Licences of everything involved

| component | licence | shipped by this Space? |
|---|---|---|
| this page (`evidence-lab/`) | Apache-2.0, with the verifier | yes |
| `neomundi-evidence-verify` wheel | Apache-2.0 | **no** — fetched from PyPI at runtime |
| Pyodide 314.0.8 (and the CPython it carries) | MPL-2.0 (Pyodide), PSF-2.0 (CPython) | **no** — fetched from jsDelivr at runtime |
| the conformance corpus | 🔴 **rights reserved** — read, run, rely on; no reuse licence | **no**, and this is a constraint, not an omission |

🔴 **The corpus is never copied into the Space.** `NOTICE` reserves rights over
`verifier/conformance/`. The page reads it at a pinned commit over HTTPS and ships none of it.
Adding a fixture to this directory would be a licence breach, not a convenience — and the CI test
fails on any file it does not expect, directories included.

## 6. Maintenance

### Changing the pin

When the corpus or the verifier moves, `PINNED.json` is what changes — and the CI test is what tells
you it must:

```sh
python tests/test_space_evidence_lab.py
```

It compares the pin to this repository's tree (digests, byte sizes,
`verifier/conformance/VERSION`, `neomundi_evidence.__version__`), **downloads the published wheel**
and checks it against the sha256 PyPI declares, confronts the wheel's six verifier files with
`verifier/`, then runs the verifier the page runs and asserts the exit codes. A stale pin fails
there, with both values named.

⚠ Record a digest only after reading it **twice** — from the working tree *and* from the bytes the
source serves. `core.autocrlf` converts text files at checkout, so a digest taken from the tree
alone can be the machine's rather than the blob's.

### The declared source divergence (HFLAB-01)

`wheel.divergence_source` in `PINNED.json` records, file by file, where the **published** wheel
differs from `verifier/`. On 2026-12-30: five of six byte-identical, `verify.py` differing by 95
lines (32 of code).

🔴 The CI case refuses in **both** directions: a file that diverges without being declared, and a
declaration that has gone stale. So the drift cannot become silent again, and the declaration
cannot outlive its correction. **Reducing** the divergence requires a release — see below.

### Upgrading Pyodide

Change `runtime.pyodide` and `runtime.pyodide_url` together in `PINNED.json`, then **open the page
in a browser**. CI cannot tell you whether a runtime upgrade works; no browser runs there. Check in
particular that the CSP still suffices without `'unsafe-eval'`.

### Releasing the verifier

`publish.yml` is deliberately a human act: manual dispatch, a typed `PUBLIER` confirmation, and a
protected GitHub environment per index. **It is not part of maintaining this Space**, and nothing
here should trigger it. After a release, the pin must be updated: new version, new wheel URL, new
wheel sha256, new `verify_py_sha256`, and `wheel.divergence_source` re-measured.

## 7. Publication

```sh
# the token needs `repo.write` on the `neomundi-research` organisation
python HUGGINGFACE_EVIDENCE_LAB_20261230/publier_space.py        # from NEOMUNDI_PRIVATE
# or, equivalently
hf upload neomundi-research/ai-evidence-lab huggingface/evidence-lab . --repo-type space
```

⚠ **Never `--delete="*"`.** It removes the Space's `.gitattributes` along with everything else not
in the upload. A plain upload touches only what it sends.

⚠ **Exclude `__pycache__`.** Measured on 2026-12-30: a `.pyc` left by the CI test travelled to the
Hub on the first upload. `publier_space.py` now passes
`ignore_patterns=["__pycache__/*", "*.pyc", ".DS_Store"]`, and the CI case counts directories too.

⚠ `create_repo(space_sdk="static")` drops a template `style.css` the page does not load. Delete it
(`nettoyer_space.py` does).

After publishing, read the runtime stage rather than assuming it:

```sh
curl -s https://huggingface.co/api/spaces/neomundi-research/ai-evidence-lab | \
  python -c "import json,sys; d=json.load(sys.stdin); print(d['runtime']['stage'], d['sha'])"
```

🔴 **`RUNNING` means the files are served. It says nothing about whether Pyodide started.** For a
static Space the only authority on "it works" is **opening the page** and watching the status strip
turn green. A deployment is not verified until that has been done.

## 8. What CI establishes, and what it does not

🟢 CI establishes: the pin against the tree and against the corpus's own manifest; the published
wheel's digest against PyPI's declaration; the six-file divergence against its declaration; the
exit codes `0`, `1`, `2` on the real wheel; the refusal of each integrity control when falsified;
the bilingual completeness of every prose key and every control template; that no verdict count is
written anywhere in the source; that the machine report does not change language under one schema
version; and that the directory holds exactly its seven files.

🔴 CI does **not** establish: that the page renders, that Pyodide boots, that the CSP suffices in a
given browser, or that the Space is up. No browser runs in CI, on purpose. Those are read on the
Hub, by opening the page.

## 9. Not yet done, and named rather than implied

Publication is **manual, by token**. The organisation card next door is published by GitHub Actions
over OIDC with no stored secret — the better pattern, and the one this Space should adopt. It needs
a *Trusted Publishers* entry created on the Space's own settings page, which **no API exposes**
(`/api/spaces/<id>/trusted-publishers` returns 404). Until that entry exists, the token path is the
only one, and the token is never committed, logged or passed as a command argument.

## Registre des vérifications scientifiques

La page `catalogue.html?famille=campagnes&id=support-inc-042-v1%2F2026-12-29` ouvre un résultat daté. Toutes les familles utilisent le même parcours. Une sélection inconnue reste explicitement hors couverture.

Le fichier `catalogue-sources.json` épingle les révisions publiques du dossier et du journal. Le générateur lit les registres de capacités et de topologies, les publications de métrologie, de garanties et de connecteurs ainsi que chaque édition du journal épinglé. Il indexe leurs identifiants, périmètres et références. Les données expérimentales restent dans leurs dépôts. Les deux fichiers INC-042 du premier banc sont des copies datées de projections publiques. Pour les autres campagnes, une empreinte concordante porte sur le fichier cité, qui peut lui-même être une projection ou un compteur.

Pour étendre la couverture :

1. Publier la pièce, son périmètre et, lorsque disponibles, les données, le protocole et la contre-épreuve dans le registre compétent. Préserver les restrictions sur les originaux.
2. Avancer les révisions dans `huggingface/evidence-lab/catalogue-sources.json`. Déclarer les contrôles réellement exécutables sous la clé `famille/identifiant` dans `catalogue-controles.json`. Les chemins y désignent des fichiers du Space. Ajouter tout nouveau fichier servi à la liste contrôlée par le test du Space.
3. Depuis la racine du dépôt, exécuter `python tools/build_evidence_index.py` puis `python tools/build_evidence_index.py --check`. Le premier lit les sources publiques, compare les SHA-256 et écrit une projection horodatée. Le second contrôle la cohérence du catalogue hors ligne. Examiner les différences et tester le chemin nominal et le chemin altéré dans un navigateur avant publication.
4. Livrer la projection et ses révisions dans la même PR. Le Space est publié depuis le dépôt après la CI. Conserver le lien direct sur la page qui porte l’affirmation.

La couverture des campagnes est celle des éditions effectivement listées par la révision du journal. Un résultat absent de ce registre, un original privé et un calcul sans adaptateur ne reçoivent aucun verdict. Une empreinte différente appelle une comparaison avec la version archivée du fichier, en particulier si l’adresse désigne un export évolutif. Le constat seul ne permet pas de dater ou d’expliquer la modification.

### Nos capacités, nos preuves

Pour toute nouvelle affirmation présentée comme vérifiée, conserver la version exacte du jeu de données et de la règle utilisés, leur origine, leur accès autorisé et les limites du contrôle. Une référence à la dernière version d’un fichier n’établit pas son état à la date du résultat. Le catalogue conserve ses épingles de révision pour les capacités, les qualités, les garanties et les connecteurs. Pour un bulletin portant une pièce figée, le Lab contrôle la copie au commit du bulletin. Une copie réservée reste signalée comme non vérifiée publiquement.

Les fiches publiques Station sont indexées par famille et identifiant. Le paramètre `piece` sélectionne la référence exacte citée sur la fiche. Une référence documentaire ne reçoit aucun verdict automatique. Le générateur accepte `--station-dir <répertoire>` pour lire une copie des deux index et des seuls fichiers HTML servis dans `cas-usage/` et `connecteurs/`. Cette lecture évite de solliciter le serveur page par page. L’empreinte de chaque page lue est consignée dans le catalogue.

## Rejeu de la matrice · 30 décembre 2026 UTC

La rubrique « Rejeu de la matrice des capacités » présente un relevé daté de 41 capacités. Le registre de référence et les versions testées figurent dans `rejeu-capacites.json`. Les 90 témoins y sont comptés par rattachement, pas comme 90 expériences de production indépendantes. Les tests Python ont été sélectionnés par nom dans les fichiers du registre, les résultats obtenus par cas ont été lus dans les rapports JUnit. Les tests de reprise Station ont été exécutés sous Linux avec des fournisseurs simulés. Les tests Node et Vitest utilisent leurs jeux de données de test. Les deux tests Rust de signature emploient les fixtures dossier-v1 de la révision indiquée dans les résultats. Le contrôle de conformité Python utilise le corpus versionné du vérificateur en mode standard.

Pour rejouer un témoin de contrat, ouvrir sa fiche et cliquer sur « Rejouer le contrôle de ce champ ». Le navigateur télécharge le contrat public à sa révision, compare son SHA-256 puis résout le pointeur JSON. Pour un test de composant, retrouver son nom, sa révision et sa portée dans le relevé. L’accès aux sources de certains composants est réservé. Un résultat sur un schéma ou un jeu de données de test ne qualifie pas les performances en service.

Le rapport distingue une confirmation, un témoin historique remplacé, une règle ambiguë et une absence de rejeu. La rubrique signale également les capacités inscrites sans témoin. Une nouvelle exécution produit une nouvelle édition datée.
