<div align="center">

[![Français](https://img.shields.io/badge/FR-Fran%C3%A7ais-2563eb?style=flat-square)](README.fr.md) · [![English](https://img.shields.io/badge/EN-English-2563eb?style=flat-square)](README.md)

# NeoMundi Evidence

Prouvez qu’un enregistrement de mesure IA est authentique et inaltéré — hors ligne, en une commande, sans compte.

[![Vérifier une preuve](https://img.shields.io/static/v1?label=Evidence&message=V%C3%A9rifier%20une%20preuve&color=a16207&style=flat)](#vérifier-une-preuve-en-trois-commandes)

[Installer le vérificateur](#installer-le-vérificateur-public) · [Périmètre des vérifications](references/LIMITS.md)

[![Version du vérificateur / Verifier version on PyPI](https://img.shields.io/pypi/v/neomundi-evidence-verify?style=flat-square&label=PyPI)](https://pypi.org/project/neomundi-evidence-verify/) · [Essayer l’API · 500 observations offertes](https://controltower.neomundi.io/welcome)

</div>

---

**Vous utilisez déjà LangChain, LiteLLM, MLflow, OpenTelemetry, Langfuse, Google ADK, le SDK OpenAI Agents ou le Microsoft Agent Framework ?** Les observations dont parle cette page peuvent être produites depuis le point d'accroche que votre framework vous donne déjà — des paquets publiés, chacun avec un niveau de preuve calculé depuis une preuve versionnée : **[bibliothèque d'intégrations](https://github.com/neomundi-io/neomundi-integrations)**.

## Evidence Pack EU AI Act

**[Le dossier](https://neomundi-io.github.io/neomundi-evidence-gateway/index.fr.html)** · **[Télécharger les pièces](https://neomundi-io.github.io/neomundi-evidence-gateway/evidence-packs/index.fr.html#downloads)**

Un Evidence Pack réel, bâti sur **248 observations instrumentées** du dossier
`eu-ai-act-v1-2026-11`, mesurées en version de mesure `3.5.0` et mises en
correspondance avec 30 exigences pour soutenir les démarches d'audit et de
documentation technique. Ouvrez-le sans compte, sans clé d'API, sans appel
facturé : le dossier, son manifeste et de quoi le contrôler sont publics.

| Artefact | Octets | SHA-256 (16 premiers) |
| --- | --- | --- |
| [Rapport de direction (PDF)](https://neomundi-io.github.io/neomundi-evidence-gateway/demo/artifacts/executive-report.pdf) | 149 106 | `289866db44099fde` |
| [Rapport de preuve détaillé (PDF)](https://neomundi-io.github.io/neomundi-evidence-gateway/demo/artifacts/detailed-evidence-report.pdf) | 902 953 | `31e50a543e0abd19` |
| [Evidence Pack, 248 éléments (ZIP)](https://neomundi-io.github.io/neomundi-evidence-gateway/demo/artifacts/evidence-pack-248-original.zip) | 1 831 471 | `9912647a59df83b0` |
| [Manifeste SHA-256](https://neomundi-io.github.io/neomundi-evidence-gateway/demo/data/manifest.json) | 1 366 | — *un contenant ne contient pas sa propre empreinte* |

### Le contrôler vous-même

| # | Voie | Prouve | Résultat, mesuré le 2026-11-29 |
| --- | --- | --- | --- |
| 1 | `sha256sum -c checksums.sha256` dans l'archive | la cohérence interne des membres | 🟢 6/6 OK |
| 2 | [SHA-256 · manifeste publié](https://neomundi-io.github.io/neomundi-evidence-gateway/demo/data/manifest.json) | que les octets que vous détenez sont ceux publiés | 🟢 détecte une altération naïve comme une réécriture cohérente |
| 3 | `GET /v1/rgc/verify/{request_id}` — **sans clé, sans compte** | que l'enregistrement a été émis par cet instrument et n'a pas été altéré | 🟢 `valid`, `payload_hash_match`, `signature_valid`, `key_id neomundi-rgc-2026-01` |
| 4 | `neomundi-evidence verify <archive.zip>` | l'intégrité et la signature de chacun des 248 éléments | 🟢 248/248 signatures vérifiées avec `0.4.2` — [commandes ci-dessous](#vérifier-levidence-pack-eu-ai-act) |

---

<div align="center">

## Independent Qualification

**Externally reproduced. Publicly verifiable.**

[![Reproduit en externe](https://img.shields.io/badge/Reproduit_en_externe-8%2F8_contr%C3%B4les-0f766e?style=flat-square)](references/REVIEWS.fr.md#farzad-abbasi--aegis--réplication-externe-du-protocole-de-qualification) [![Rapport](https://img.shields.io/badge/Rapport-publi%C3%A9_sans_modification-475569?style=flat-square)](references/AEGIS_Independent_Qualification_Replay_0.4.2.md) [![Rejouer](https://img.shields.io/badge/Rejouer-20_minutes%2C_sans_compte-2563eb?style=flat-square)](references/INDEPENDENT_QUALIFICATION_PROTOCOL.md)

**November 30, 2026 — Farzad Abbasi, AEGIS — Independent of NeoMundi.**

</div>

| Résultat | |
| --- | --- |
| Contrôles du protocole indépendant | **8 / 8 reproduits** |
| Intégrité du corpus figé | **172 / 172** |
| Codes de sortie contractuels | **tous reproduits** — 0, 1, 2 et 4, chacun cohérent avec sa sortie imprimée |
| Intégrité du manifeste d'artefacts | **7 / 7** |
| Divergences signalées | **0** |

Libellé approuvé, cité en anglais tel qu'il a été convenu :

> **First known external replay of the published NeoMundi Evidence
> verification protocol — all eight controls.**
>
> Farzad Abbasi — AEGIS — 30 November 2026. Replayed at our invitation, on his
> own machine, from the public package and the public artefacts. Every verdict
> and every exit code reproduced, including the falsification contrast, which
> he rebuilt from scratch. No disagreement reported. Establishes integrity and
> authenticity within the scope tested — not exhaustiveness, not the truth of
> any answer, not compliance.

Les signatures remontent à la clé NeoMundi publiée dans le [magasin de confiance public](trust/README.fr.md) ; chacun peut rejouer le protocole en une vingtaine de minutes.

**[Lire le rapport complet →](references/AEGIS_Independent_Qualification_Replay_0.4.2.md)** · **[Rejouer l'expérience →](references/INDEPENDENT_QUALIFICATION_PROTOCOL.md)** · **[Télécharger le vérificateur →](https://pypi.org/project/neomundi-evidence-verify/)**

---

## Des observations IA aux preuves vérifiables indépendamment

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/neomundi-io/neomundi-evidence-gateway/main/assets/evidence-journey-fr-dark.svg">
    <img alt="Parcours Evidence : conserver un dossier avec provenance, contrôler les empreintes et les attestations disponibles, documenter les états validés, échoués ou non testés, puis transmettre pour vérification indépendante." src="https://raw.githubusercontent.com/neomundi-io/neomundi-evidence-gateway/main/assets/evidence-journey-fr-light.svg" width="100%">
  </picture>
</p>

Un client conteste un résultat produit par l'IA. Un auditeur demande quels enregistrements étayent une affirmation. Votre équipe reconstitue un incident des mois plus tard. Evidence fait de ces moments un contrôle que chacun peut exécuter :

1. **Conserver** — le moteur Evidence assemble un paquet de preuves avec sa provenance déclarée, et le signe.
2. **Vérifier** — le vérificateur public contrôle l'intégrité de l'archive, les signatures et les preuves d'horodatage, hors ligne, avec un résultat explicite pour chaque contrôle.
3. **Transmettre** — remettez le paquet et les instructions à un relecteur, qui rejoue les contrôles sans dépendre de votre tableau de bord.

| Conçu pour | Qui | Ce que vous obtenez |
| --- | --- | --- |
| Éditeurs de logiciels IA face aux questionnaires de sécurité ou d'audit | CTO / VP Engineering | Des preuves techniques examinables plutôt que des captures d'écran |
| Équipes d'opérations IA qui enquêtent sur des sorties contestées | Responsable plateforme IA / qualité | La trace de ce qui a été conservé et des contrôles exécutés |
| Fournisseurs de secteurs régulés qui préparent leur documentation technique | Risque / conformité avec l'ingénierie | Des artefacts traçables qui alimentent votre travail de documentation |

[Explorer l'architecture Evidence →](ARCHITECTURE.md) — chaque capacité avec son état et son périmètre.

## Installer le vérificateur public

```sh
pip install neomundi-evidence-verify
```

📦 [**`neomundi-evidence-verify` sur PyPI**](https://pypi.org/project/neomundi-evidence-verify/) · Apache-2.0 · Python 3.11+ · [procédure de publication](PUBLISHING.md)

Il lit les **archives** Evidence déclarant `station.export.campagne/1` … `/4`,
`neomundi.evidence.med-demo/1` et — depuis `0.4.2` — le dossier
`neomundi.evidence.dossier/1` de la démonstration EU AI Act, ainsi que les
attestations Ed25519/JWS détachées, les preuves OpenTimestamps et les paquets
de soumission tiers. Un schéma inconnu est refusé avec `FAIL · schema unknown`
et le code `1` : le vérificateur ne se porte garant que des formats qu'il lit.

Il s'exécute avec la seule bibliothèque standard Python. Deux extras
optionnels activent deux contrôles précis : `[attestations]` pour les
signatures Ed25519/JWS, `[timestamps]` pour l'arbre d'une preuve
OpenTimestamps. Contrôlez votre installation avec `neomundi-evidence --version`
et `neomundi-evidence doctor`.

## Vérifier une preuve en trois commandes

```sh
# 1. que sait faire cette installation, et que coûte chaque absence ?
neomundi-evidence doctor

# 2. vérifier une archive qu'on vous a remise
neomundi-evidence verify <archive.zip>
echo $?

# 3. la même, en exigeant que toute garantie *requise* soit démontrée
neomundi-evidence verify <archive.zip> --strict
```

### Vérifier l'Evidence Pack EU AI Act

```sh
# 1. la racine de confiance, obtenue INDÉPENDAMMENT de l'archive. Un appel
#    HTTP, sans clé, sans compte. Épinglez-la, ou comparez-la avec un collègue.
curl -s https://api.neomundi.io/v1/rgc/jwks -o jwks.json

# 2. le pack, depuis la démonstration publique
curl -sL -o pack.zip https://neomundi-io.github.io/neomundi-evidence-gateway/demo/artifacts/evidence-pack-248-original.zip

# 3. vérifier. Tout ce qui suit s'exécute HORS LIGNE.
pip install "neomundi-evidence-verify[attestations]"
neomundi-evidence verify pack.zip --jwks jwks.json
echo $?        # 0
```

Exécuté avec `0.4.2` installé depuis PyPI dans un environnement virtuel vide,
sur l'archive téléchargée depuis la démonstration publique :

| ligne | ce qu'elle prouve |
|---|---|
| `empreinte canonique recalculee depuis l archive` | **248/248** — le contenu livré produit l'empreinte qu'il déclare |
| `empreinte presente dans la charge signee` | **248/248** — cette empreinte est celle de la charge signée |
| `signatures Ed25519 des items` | **248/248** vérifiées avec une clé **extérieure à l'archive** |
| `referentiels livres conformes aux declares` | `referential.yaml` et `mapping.yaml` sont les fichiers que le dossier déclare |

La racine de confiance vient toujours de l'extérieur de l'archive : un
`jwks.json` glissé à l'intérieur est détecté et refusé.

**Essayez sur une copie falsifiée.** Modifiez un signal, recalculez **toutes**
les sommes de contrôle internes : le pack échoue quand même.

```sh
neomundi-evidence verify falsifie.zip --jwks jwks.json
echo $?        # 1 - l'empreinte canonique ne correspond plus à la charge signée
```

`python tests/test_dossier_adversarial.py --jwks jwks.json` construit huit
copies de ce type depuis le pack publié et exige que chacune soit refusée :
**11 PASS, 0 FAIL** le 2026-11-29.

**Essayez sur le corpus de conformité public.** Le corpus vit dans ce dépôt ;
clonez-le pour lancer :

```sh
git clone https://github.com/neomundi-io/neomundi-evidence-gateway
cd neomundi-evidence-gateway

# une archive valide
neomundi-evidence verify verifier/conformance/fixtures/A-valid/A-05-archive-valid/archive.zip
echo $?        # 0 - aucun contrôle n'a échoué

# la même commande sur une archive altérée
neomundi-evidence verify verifier/conformance/fixtures/D-tampered/D-10-archive-member-tampered/archive.zip
echo $?        # 1 - un contrôle a ÉCHOUÉ, et la ligne dit quel membre

# une preuve OpenTimestamps (exige l'extra optionnel)
pip install "neomundi-evidence-verify[timestamps]"
cd verifier/examples/timestamp
neomundi-evidence timestamp NEOMUNDI_EVIDENCE_DEMO_V0.1.zip.jws.confirmed.ots \
                  --subject NEOMUNDI_EVIDENCE_DEMO_V0.1.zip.jws
```

### Lire le verdict

Lisez le **code de sortie**.

| Code | Signification | Une vérification a-t-elle eu lieu ? |
|---|---|---|
| **0** | aucun contrôle n'a échoué | oui |
| **1** | **au moins un contrôle a ÉCHOUÉ** | oui |
| **2** | mode strict : une garantie **requise** n'est pas démontrée | oui |
| **3** | vérificateur embarqué introuvable - installation cassée | **non** |
| **4** | mauvais usage - fichier ou option manquant | **non** |

Chaque contrôle affiche `PASS`, `FAIL` ou `NOT TESTED` : vous voyez toujours
exactement ce qui a été exécuté. `--strict` transforme toute garantie
*requise* non démontrée en code `2`, sans modifier une seule ligne de verdict.

### OpenTimestamps — quatre états explicites

| Constaté | Rendu | `--strict` |
|---|---|---|
| une attestation **Bitcoin** est présente | `PASS` — confirmée par la chaîne, avec numéro(s) de bloc | `0` |
| seulement des attestations **PENDING** | `NOT TESTED` — un calendrier s'est engagé à inclure l'empreinte dans une transaction future | **`2`** |
| la preuve engage une autre empreinte | **`FAIL`** — la liaison est réfutée | `1` |
| `opentimestamps` non installé | `NOT TESTED` — la **liaison** reste contrôlée | `2` |

Sur les deux preuves livrées dans `verifier/examples/timestamp/` : la confirmée
rend *2 attestations Bitcoin, blocs 974714 et 974715* ; celle en attente rend
*4 PENDING et AUCUNE Bitcoin*. La validation par en-tête de bloc est confiée au
client officiel (`ots verify`).

Le périmètre exact de chaque contrôle est documenté dans [`references/LIMITS.md`](references/LIMITS.md).

## Ce que vous pouvez examiner aujourd'hui

| | |
|---|---|
| **Corpus de conformité gelé** | 50 cas, 121 fixtures, **172 entrées hachées** — rejouables depuis un clone anonyme, sans identifiant |
| **Spécification** | **102 règles normatives**, chacune avec son statut de couverture publié |
| **Revues indépendantes** | **trois** relecteurs externes — périmètre, PR du moteur, commit de fusion et date dans [`references/REVIEWS.fr.md`](references/REVIEWS.fr.md) |
| **Implémentations de référence** | les vérificateurs Python **et deux vérificateurs Rust indépendants** |

## Trois composants

| | | |
|---|---|---|
| **Moteur Evidence** | privé | produit et **signe** les paquets de preuves |
| **Evidence Gateway** | public, *ce dépôt* | la frontière d'entrée/sortie autour du moteur : une enveloppe de requête versionnée en entrée, une enveloppe de réponse versionnée en sortie |
| **Vérificateur public** | public — [`verifier/`](verifier) et sur [PyPI](https://pypi.org/project/neomundi-evidence-verify/) | **recontrôle** ce que le moteur a produit : spécification, corpus gelé, vérificateurs Python, deux vérificateurs Rust. Apache-2.0 |

Le moteur produit la preuve ; le vérificateur est ce que vous remettez à
quelqu'un qui ne devrait pas avoir à vous faire confiance.
[Spécification](verifier/spec/SPECIFICATION.md) ·
[Corpus](verifier/conformance/README.md) · [Inventaire des vérificateurs](verifier/README.fr.md) ·
[Architecture produit](https://github.com/neomundi-io/.github/blob/main/docs/PRODUCT_ARCHITECTURE.md)

## Le gateway republie le verdict du moteur, sans le modifier

Chaque ligne de contrôle, chaque décompte et le verdict lui-même viennent du
moteur et vous parviennent tels qu'ils ont été produits. Chaque charge le dit :

```json
"verdict": { "source": "evidence-engine", "computed_by_gateway": false }
```

Un vérificateur, une source de vérité — exactement ce que demande la
[spécification Evidence](verifier/spec/SPECIFICATION.md).
[`tests/test_no_verification_logic.py`](tests/test_no_verification_logic.py)
l'impose : il tient les primitives de vérification hors des sources du gateway
et compare, champ par champ, le verdict republié à un appel **direct** du
moteur sur le même artefact.

### Cinq situations, cinq codes de sortie

| Code | Signification | Une vérification a-t-elle eu lieu ? |
|---|---|---|
| **0** | le moteur a tourné, aucun contrôle n'a échoué | oui |
| **1** | le moteur a tourné, **au moins un contrôle a échoué** | oui |
| **2** | le moteur a tourné, mode strict, une garantie **requise** n'est pas démontrée | oui |
| **3** | **moteur indisponible** — non déclaré, absent, point d'entrée manquant, délai dépassé, rapport illisible | **non** |
| **4** | **requête refusée** — contrat inconnu, opération inconnue, champ manquant ou mal typé, chemin hors de la racine des artefacts | **non** |

`0`, `1` et `2` sont les codes du moteur, transmis sans traduction. Voir
[`docs/INTERFACE.md`](docs/INTERFACE.md).

## Employer le gateway

```sh
export EVIDENCE_ENGINE_HOME=/chemin/vers/le/moteur/evidence

# l'interface stable : une enveloppe de requête en entrée, une réponse en sortie
python gateway.py submit examples/02-verify-corpus-strict.json \
       --artifact-root "$EVIDENCE_ENGINE_HOME" --out reponse.json

# les raccourcis, qui construisent la même enveloppe
python gateway.py verify <archive.zip> --corpus <repertoire> --strict
python gateway.py attest <attestation.jws> --artifact <archive.zip> --trust-store <magasin.json>

# le moteur est-il atteignable, et que déclare-t-il ?
python gateway.py engine
python gateway.py contracts
```

[Configurer l'accès à un moteur privé](docs/ENGINE_ACCESS.md) · [Interface et enveloppes](docs/INTERFACE.md)

Le vérificateur publié fait aussi office de moteur : vous pouvez essayer le gateway sans rien installer d'autre.

```sh
EVIDENCE_ENGINE_HOME="$PWD/verifier" python gateway.py \
  verify conformance/fixtures/A-valid/A-05-archive-valid/archive.zip \
  --artifact-root "$PWD/verifier"
```

`artifact.path` se résout relativement à `--artifact-root` ; un chemin hors de
cette racine est refusé avec le code `4` et `artifact_not_found`.

### Rejouer les cinq scénarios

```sh
EVIDENCE_ENGINE_HOME=/chemin/vers/le/moteur sh demo/demo.sh   # les cinq scénarios
sh demo/demo.sh --no-engine                                   # scénarios 4 et 5, sans moteur
python tests/test_gateway.py
python tests/test_no_verification_logic.py
```

La démonstration compare chaque code de sortie **observé** au code **attendu**
et échoue si un seul diffère. Elle n'utilise que le dossier de démonstration
synthétique du moteur.

### Contrats

| | |
|---|---|
| [`contracts/gateway-request-v1.json`](contracts/gateway-request-v1.json) | `neomundi.evidence.gateway.request/1` — ce qu'un appelant soumet |
| [`contracts/gateway-response-v1.json`](contracts/gateway-response-v1.json) | `neomundi.evidence.gateway.response/1` — ce que le gateway renvoie |

Tous deux sont en JSON Schema draft 2020-12 et **fermés**
(`additionalProperties: false`) : chaque champ est soit permis par le contrat,
soit refusé. Les rapports du moteur sont transportés tels quels sous
`engine_report`, chacun nommant son contrat dans son champ `schema` ; leurs
champs se lisent dans [`verifier/verify.py`](verifier/verify.py) et
[`verifier/spec/SPECIFICATION.md`](verifier/spec/SPECIFICATION.md). Chaque
réponse porte aussi ses déclarations de périmètre et d'indépendance dans son
tableau `limits`.

Version **0.1.0**. Les enveloppes sont versionnées : elles évoluent par ajout
d'une nouvelle version, jamais par modification d'une version existante.

## Le dossier public

Tout ce dont un tiers a besoin pour **vérifier**, tracer, citer ou confronter le travail est publié ici :

| | |
|---|---|
| [`trust/trust-store.json`](trust/trust-store.json) | le **magasin de confiance public**, à l'octet, `sha256 dac94e8a…` — l'artefact, pas seulement son empreinte. [Notice](trust/README.fr.md) |
| [`references/REVIEWS.fr.md`](references/REVIEWS.fr.md) | les trois **revues indépendantes** : ce que chaque relecteur a fait, et la PR du moteur, le commit de fusion et la date exacts |
| [`references/VERIFICATION_RESULTS.fr.md`](references/VERIFICATION_RESULTS.fr.md) | ce qui a été **mesuré**, sur quelle révision, avec quelle empreinte |
| [`verifier/`](verifier) | la **surface de vérification publique** — spécification, corpus de conformité gelé, vérificateurs Python et deux vérificateurs Rust indépendants. Bibliothèque standard seule. [Notice](verifier/README.fr.md) |
| [`references/LIMITS.md`](references/LIMITS.md) | le **périmètre** précis de chaque vérification |

## Prérequis

Python 3.11, 3.12 ou 3.13 — les versions sur lesquelles tournent les suites —
**bibliothèque standard seule**. `jsonschema` est optionnel et permet aux
suites de valider les enveloppes contre les contrats publiés.

## Droits

Le **vérificateur public et ce gateway sont sous licence Apache-2.0** — voir
[`LICENSE`](LICENSE). Le moteur Evidence est propriétaire ; [`NOTICE`](NOTICE)
liste ligne par ligne ce qui est couvert. Lisez `NOTICE` avant toute
réutilisation : ce dépôt est délibérément sous licences mixtes. Apache-2.0
n'accorde aucun droit sur les marques (§6).

Signalez les problèmes de sécurité en privé à
[contact@neomundi.io](mailto:contact@neomundi.io) — n'envoyez jamais de clé
privée, de matériel de signature du magasin de confiance ni de secret de pilote.

**[Découvrir NeoMundi](https://neomundi.io)** · **[Discuter d'un pilote](mailto:contact@neomundi.io)**
