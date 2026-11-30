# Handover à la session NeoMundi.io — 2026-11-30

**Destinataire : la session qui tient `neomundi.io`.**
**Émetteur : la session de clôture du vérificateur (Gateway #32).**

> 🔴 **Rien n'a été modifié sur `neomundi.io`.** Aucun sous-domaine, aucune
> nouvelle démonstration. Ce document est une remise de faits, pas une
> demande d'action urgente.

---

## 0. 🟢 MISE À JOUR DU 30/11/2026 — c'est publié, et l'interdiction est levée

| | |
|---|---|
| PyPI sert | **`0.4.2`** — roue 128 683 o, `sha256 ea727289a3a7472f619874962645279759927c4cbebbea8ad33a86ff6cb08a64` |
| étiquette | **`v0.4.2`** sur `5cec57a690c291a5e7fc055c9264a0ebffe30b46` — la révision **dont la roue est construite** |
| gel fonctionnel | [`references/FUNCTIONAL_FREEZE_VERIFIER_0.4.2.md`](FUNCTIONAL_FREEZE_VERIFIER_0.4.2.md) — surface gelée, dix-sept lignes de contrôle, cinq codes de sortie |

🟢 **Tu peux désormais publier une commande `pip install`** pour ce pack. Elle
a été exécutée, mot pour mot, avec le paquet installé **depuis l'index** dans
un environnement virtuel vide, sur l'archive téléchargée de **ta** surface :

```sh
pip install "neomundi-evidence-verify[attestations]"
neomundi-evidence verify evidence-pack-248-original.zip --jwks jwks.json
# 14 PASS, 0 FAIL, 3 NOT TESTED -- code 0
```

🔴 **L'extra n'est pas optionnel.** Sans `cryptography` : `13 PASS, 0 FAIL,
4 NOT TESTED` et le code `2`. N'annonce jamais un chiffre à côté d'un
`pip install` nu.

🔴 **Et trois choses de TA surface ne sont plus justes** — mesurées le
30/11/2026 sur `https://neomundi.io/demo-euai-act/` :

| ce que ta page porte | ce qui est vrai |
|---|---|
| « *The published package does not yet verify the pack above* » et `0.2.1` cité **trois fois** | PyPI sert `0.4.2`, **et elle lit ce format**. La phrase était vraie ; elle ne l'est plus. ⚠ Ne l'efface pas sans la **dater** : une `0.2.1` épinglée refuse toujours ce format, et ce refus est **juste** |
| révision épinglée `154a88d3…` | épingler **`5cec57a6…`** (ou l'étiquette `v0.4.2`) |
| ton manifeste déclare **6** fichiers, et `artifacts/evidence-pack-248-original.zip.jws` rend **404** | l'attestation **existe et est publique** (1939 o, `sha256 6afe2787…`). Sans elle, **l'étape 4 ne peut pas être jouée depuis neomundi.io** : la synchronisation doit la récupérer, et ton manifeste la déclarer. La démonstration GitHub en déclare **7**, et **7/7** concordent |

🟢 **Ce qui est déjà bon chez toi** : le pack que tu sers est **identique à
l'octet** à celui de la démonstration GitHub (`9912647a…`), et les **6/6**
empreintes de ton manifeste concordent avec les octets servis — taille **et**
empreinte. Rien à corriger de ce côté.

⚠ **Je n'ai rien modifié sur NeoMundi.io**, conformément à la consigne. Ce
tableau est la liste de ce qui reste à faire **chez toi**.

---

## 1. Ce qui change pour toi, en une ligne

**Un huitième artefact à servir** : l'attestation détachée du pack, qui ancre
sa **composition**. Les sept autres gardent leurs octets et leurs empreintes
à l'identique — **ta synchronisation reste valable sans rien refaire**.

---

## 2. La révision source

| | |
|---|---|
| dépôt canonique | `neomundi-io/neomundi-evidence-gateway` |
| révision **épinglée par ta page actuelle** | `154a88d3100580ee176bfb4f322b7684733a0695` |
| révision à épingler désormais | 🟢 **`5cec57a690c291a5e7fc055c9264a0ebffe30b46`** — fusion de [PR #32](https://github.com/neomundi-io/neomundi-evidence-gateway/pull/32) sur `main`, CI verte en 3.11 / 3.12 / 3.13 |

🟢 **Mise à jour du 30/11/2026.** La PR #32 est **fusionnée** ; le SHA ci-dessus
est celui à épingler. ⚠ **Les quatre artefacts téléchargeables n'ont pas
changé d'un octet** — le pack, ses deux PDF et le `.jws` ont les mêmes
empreintes qu'au §3. Ce qui a changé est la **page de démonstration GitHub**
(une cinquième commande y est documentée) et le **vérificateur**.

⚠ **N'épingle pas une branche.** Épingle le SHA de fusion : une branche bouge,
et `sync-evidence.py` ne pourrait plus démontrer ce qu'il a synchronisé.

---

## 3. Les artefacts, leurs tailles exactes et leurs empreintes

Chemin dans le dépôt : `docs/demo/artifacts/` et `docs/demo/data/`.

| fichier | octets | SHA-256 |
|---|---:|---|
| `artifacts/evidence-pack-248-original.zip` | 1 831 471 | `9912647a59df83b0ecf9969c216e4e4e244fc3b5005a9e51b94a3fe2477d0d1d` |
| 🆕 `artifacts/evidence-pack-248-original.zip.jws` | **1 939** | `6afe2787dc11d30651e51a7a9d9e8b80db33e613d7cb0746072e690c26e9367c` |
| `artifacts/executive-report.pdf` | 149 106 | `289866db44099fde7c81209430f59d0d5ab60d68b552f86f8174dc6f525628a3` |
| `artifacts/detailed-evidence-report.pdf` | 902 953 | `31e50a543e0abd191d6bfb0e2cc3d40a85692f515dba5f473f5cb4ec65d3e46d` |
| `data/coverage.json` | 21 659 | `7c4b2da21562d600fe67a036255ade67107193ffd953123cd1e3524e55c0fcf6` |
| `data/integrations.json` | 47 138 | `a3c5dff2a1864bf6997791392068524cf1cbd9f9da3c5985c3e6942b3ede4f34` |
| `data/observations.json` | 439 081 | `78ac748246f7fa659cb693fc9be3bfd9db168d93b9eb9c5013b26bf86ccab1a1` |
| `data/manifest.json` | — | **absent de sa propre liste** : un contenant ne contient pas sa propre empreinte |

🔴 **Seule l'attestation est nouvelle.** Les six autres empreintes sont
**inchangées** depuis la révision que tu épingles déjà — vérifié octet par
octet le 2026-11-30.

**La pièce de confiance, servie ailleurs** :
`trust/trust-store.json`, 3 038 octets, SHA-256
`dac94e8ad4baf0a48fe94b8006a238d970d242cdc52b8d9dd51294777751598d` — la
valeur que `trust/README.md` annonce, et qu'un second canal confirme à
`mcp.neomundi.org/trust/trust-store-digest.json`.

⚠ **Le magasin de confiance ne doit PAS être servi depuis la même page que
l'archive**, ou il répondrait à la question qu'il pose. Garde-le là où il est,
et renvoie-y par un lien.

---

## 4. Contrat, schémas et versions

| | |
|---|---|
| schéma du dossier | `neomundi.evidence.dossier/1` |
| schéma de l'attestation | `neomundi.evidence.attestation/1` |
| schéma du magasin | `neomundi.evidence.trust-store/1` |
| profil de canonicalisation | `neomundi-jcs-strings/1` |
| corpus de conformité | **1.3.0** — inchangé |
| révision du protocole | **1.0.0-rc.1** |

### 🔴 La version du vérificateur — et c'est le point à ne pas rater

| | |
|---|---|
| **sur PyPI** | 🟢 **`0.4.2`** depuis le 2026-11-30 — elle **lit** ce format |
| sur **TestPyPI** | `0.4.0`, `0.4.1`, `0.4.2` |
| sur `main` | **`0.4.2`**, étiquetée `v0.4.2` |
| 🔴 avant la `0.3.0` | **refuse** `neomundi.evidence.dossier/1` — `FAIL — schema inconnu`, code `1` |

🔴 **`0.2.1` NE SAIT PAS lire ce format.** Elle rend
`FAIL — schema 'neomundi.evidence.dossier/1' inconnu`, **code 1**, dès son
premier contrôle. Une commande `pip install neomundi-evidence-verify` suivie
d'une vérification du pack **échoue aujourd'hui**, et ce n'est pas un défaut
de l'archive.

🟢 **L'interdiction est LEVÉE** — voir le §0. Elle a tenu jusqu'à ce que
l'index serve réellement une version capable de lire ce format, et elle a été
levée sur **mesures**, pas sur principe : la commande publiée a été exécutée
avec le paquet de l'index.

🔴 **Ce qui reste interdit** : annoncer un chiffre sans nommer l'extra dont il
dépend, et laisser croire qu'une version antérieure à `0.3.0` lit ce format.

### 🔴 Et une seconde condition, que j'ai moi-même ratée d'abord

Quand `0.4.2` sera sur l'index, la commande d'ancrage exige **l'extra** :

```sh
pip install "neomundi-evidence-verify[attestations]"
```

**Sans `cryptography`, la même commande rend `13 PASS, 0 FAIL, 4 NOT TESTED`
et le code `2`** — mesuré le 30/11/2026 avec `0.4.1` installée depuis l'index
dans un environnement virtuel réellement vide. Rien ne mente : aucune
signature ne peut être éprouvée, donc les deux lignes de signature rendent
`NOT TESTED` **et nomment l'extra**. ⚠ Les chiffres annoncés au §5 et au §6
sont les chiffres **de `[attestations]`**. N'annonce pas `15 PASS, code 0`
à côté d'un `pip install` nu.

⚠ Et la leçon de méthode, parce qu'elle vaut pour toi aussi : mon premier
« environnement vierge » était un `pip install --target`, et il **héritait de
la `cryptography` du poste**. Un environnement qui voit les paquets de la
machine n'est pas vierge.

---

## 5. Les commandes — toutes exécutées, et avec quoi

⚠ **Chaque commande ci-dessous a été lancée.** La colonne « avec quoi » dit
s'il s'agit du paquet distribué ou du dépôt — et c'est la distinction qui
décide de ce que tu peux publier.

### 5.1 Ce que tu peux publier dès maintenant

Ces trois-là n'exigent **aucun paquet** :

```sh
# 1 — les octets que tu détiens sont ceux qui sont publiés
sha256sum evidence-pack-248-original.zip
# 9912647a59df83b0ecf9969c216e4e4e244fc3b5005a9e51b94a3fe2477d0d1d

# 2 — cohérence interne de l'archive
unzip -o evidence-pack-248-original.zip -d pack
cd pack && sha256sum -c checksums.sha256

# 3 — chaque observation, vérifiée par l'instrument, SANS AUCUNE CLÉ
curl https://api.neomundi.io/v1/rgc/verify/17a0007a-067e-4b48-ab12-037a96548156
```

⚠ **Ce que la n° 2 n'attrape pas, et la page le dit déjà :**
`checksums.sha256` voyage **dans** l'archive. Altérer un membre *et*
recalculer ce fichier passe avec le **code 0**.

### 5.2 Ce que tu ne publieras qu'après la publication sur l'index

```sh
pip install neomundi-evidence-verify          # servira 0.4.0
curl -o jwks.json https://api.neomundi.io/v1/rgc/jwks
curl -o trust-store.json https://raw.githubusercontent.com/neomundi-io/neomundi-evidence-gateway/<SHA>/trust/trust-store.json

neomundi-evidence verify evidence-pack-248-original.zip \
  --jwks jwks.json \
  --attestation evidence-pack-248-original.zip.jws \
  --trust-store trust-store.json \
  --strict
```

**Sortie réelle**, obtenue le 2026-11-30 avec la roue `0.4.0` installée dans
un environnement **vierge**, sur le pack **téléchargé** à la révision
épinglée :

```
BILAN : 15 PASS, 0 FAIL, 2 NOT TESTED
MODE STRICT : toutes les garanties requises sont demontrees
                                                        code de sortie 0
```

Et sur une **copie falsifiée** — dix observations retirées, **tous** les
décomptes déclarés réparés, `checksums.sha256` recalculé :

```
BILAN : 14 PASS, 1 FAIL, 2 NOT TESTED
Ce dossier ne doit pas etre presente comme verifie.     code de sortie 1
```

🔴 **Le contraste EST la démonstration** : sur la copie falsifiée, les
**238/238 signatures Ed25519** et les décomptes déclarés restent **au vert**.
**Seul l'ancrage refuse.**

---

## 6. Les garanties démontrées

| garantie | établie par |
|---|---|
| les octets détenus sont ceux publiés | empreinte publiée **hors** de l'archive |
| cohérence interne de l'archive | `checksums.sha256` — et ⚠ pas un ancrage |
| **248/248** empreintes canoniques recalculées depuis l'archive | le contenu livré produit l'empreinte déclarée |
| **248/248** empreintes présentes dans la charge signée | — |
| **248/248** signatures Ed25519 | avec une clé **hors** de l'archive |
| 🆕 **la COMPOSITION du dossier** | attestation détachée Ed25519/JWS, clé du magasin public |
| aucun secret, aucun chemin de machine dans l'archive | contrôle dédié |
| référentiel et correspondances **embarqués** conformes aux déclarés | 2 empreintes recalculées |

---

## 7. 🔴 Les `NOT TESTED`, et ils doivent rester visibles

Deux subsistent sur le pack authentique, et **aucun n'est une réussite** :

1. **`relecture juridique des correspondances — 0 relue(s) sur 30.`** Hors de
   portée de toute vérification technique. **Aucune signature ne validera
   jamais une correspondance juridique.**
2. **`origine et horodatage de l'archive`** — aucun ancrage tiers, aucune
   horloge de confiance. `attested_at_declared` et `genere_le` sont des dates
   **déclarées par nous**.

### Et ce que l'ancrage n'établit pas — à garder mot pour mot

Ni l'**exhaustivité** des interactions du système observé · ni la **vérité**
des réponses · ni la **pertinence juridique** des correspondances · ni une
**conformité** · ni une **certification**.

Il établit l'**intégrité** et l'**authenticité** d'une **composition**.

⚠ **Dette ouverte, déclarée** : les **248** `governance_logs:<uuid>` de
`integrity.retention_reference` sont encore dans l'archive publiée, et
`AUTORISATION_DE_PUBLICATION_DEMO.md` les déclare.
🟢 **Mesuré le 2026-11-30** : leur UUID **est** le `request_id`, déjà public —
elles n'exposent donc que le **nom de la table interne**. Et `integrity` est
**hors** de la charge signée : les retirer toutes laisse **248/248 signatures
valides**, vérifié. La correction appartient à la prochaine génération du
pack, pas à une retouche.

---

## 8. Ce qui bloque, et qui doit le débloquer

| | |
|---|---|
| ~~publieur de confiance TestPyPI~~ | 🟢 **CRÉÉ**. TestPyPI sert `0.4.0`, `0.4.1`, `0.4.2` |
| ~~publication sur l'index RÉEL~~ | 🟢 **FAITE le 2026-11-30.** Le propriétaire a approuvé le déploiement `pypi` ; les **cinq** jobs sont verts, dont `eprouver ce que l index pypi sert REELLEMENT` |
| **ce qui reste bloqué, et c'est chez toi** | 🔴 l'attestation `.jws` **n'est pas servie** par neomundi.io (404). Tant qu'elle ne l'est pas, **l'étape 4 ne peut pas être jouée depuis ta surface**, et il ne faut donc pas l'y publier |

🟢 **L'approbation est venue du propriétaire**, et elle n'a pas été
auto-accordée : une version PyPI est **définitive**, et la règle du dépôt veut
là un geste humain.

🟢 **Ce qui a été démontré avec la version réellement publiée** :
`0.4.2` installée **depuis PyPI** dans un environnement virtuel vide, les
quatre codes de sortie `0 / 1 / 2 / 4` **concordants avec les verdicts
affichés**, la commande publiée sur l'artefact authentique téléchargé de **ta
surface** (`15 PASS, 0 FAIL, 2 NOT TESTED`, code 0, mode strict intégralement
satisfait) **et** sur une copie falsifiée dont **tous** les décomptes sont
réparés (`14 PASS, 1 FAIL`, code 1, 238/238 signatures au vert, seul l'ancrage
refuse). Le job `index` de `publish.yml` rejoue exactement cela à chaque
publication.

---

## 9. Procédure de synchronisation

1. Attendre la **fusion de #32**, relever le **SHA de fusion**.
2. Épingler ce SHA dans `sync-evidence.py`.
3. Synchroniser les **huit** fichiers, dont `*.zip.jws`.
4. Confronter chaque empreinte à `docs/demo/data/manifest.json` **de la même
   révision** — il déclare désormais **7 fichiers**.
5. 🔴 **Ne pas servir `trust-store.json` depuis la page de l'archive.**
6. Ne publier la commande `pip install` **qu'après** `0.4.0` sur l'index.

🟢 Deux garde-fous du dépôt t'aident, et ils jugent **les deux sens** :
« aucun fichier publié n'échappe au manifeste » et « chaque fichier du
manifeste est suivi par git ». Les deux ont attrapé un oubli réel en posant
l'attestation.

---

## 10. Formulations autorisées

### 🇬🇧 EN
> Each of the 248 observations is individually signed and publicly verifiable
> without a key. **The composition of the pack** — this exact set of
> observations, its manifest, its referential and its mappings — is anchored
> by a detached Ed25519 attestation, verified against a public trust store
> obtained independently.
>
> This establishes integrity and authenticity. It does **not** establish the
> exhaustiveness of the observed system's interactions, the truth of the AI
> responses, the legal relevance of the mappings, compliance, or
> certification. **0 of 30 requirements are fully documented by measurement,
> and 0 of 30 mappings have been reviewed by a lawyer.**

### 🇫🇷 FR
> Chacune des 248 observations est signée individuellement et vérifiable
> publiquement sans clé. **La composition du pack** — cet ensemble exact
> d'observations, son manifeste, son référentiel et ses correspondances — est
> ancrée par une attestation détachée Ed25519, vérifiée contre un magasin de
> confiance public obtenu indépendamment.
>
> Cela établit l'intégrité et l'authenticité. Cela **n'établit pas**
> l'exhaustivité des interactions du système observé, la vérité des réponses,
> la pertinence juridique des correspondances, une conformité, ni une
> certification. **0 exigence sur 30 est entièrement documentée par la
> mesure, et 0 correspondance sur 30 n'a été relue par un juriste.**

### 🇪🇸 ES
> Cada una de las 248 observaciones está firmada individualmente y es
> verificable públicamente sin clave. **La composición del paquete** — este
> conjunto exacto de observaciones, su manifiesto, su referencial y sus
> correspondencias — está anclada mediante una atestación Ed25519 separada,
> verificada contra un almacén de confianza público obtenido de forma
> independiente.
>
> Esto establece integridad y autenticidad. **No** establece la exhaustividad
> de las interacciones del sistema observado, la veracidad de las respuestas,
> la pertinencia jurídica de las correspondencias, conformidad alguna, ni
> certificación. **0 de 30 requisitos están completamente documentados por la
> medición, y 0 de 30 correspondencias han sido revisadas por un jurista.**

### 🔴 Interdit dans les trois langues

« conforme » · « certifié » · « validé juridiquement » · « taux de
conformité » · « audit » · « garantit que l'IA est fiable » · et toute
formulation où l'attestation deviendrait une preuve d'**exhaustivité**.

⚠ **Et ne jamais écrire que le pack est « vérifié par le vérificateur
indépendant » sans dire laquelle de ses versions** : `0.2.1`, celle de
l'index aujourd'hui, le **refuse**.

---

## 11. Démonstration GitHub ou NeoMundi.io

Le parcours commercial reste sur **`neomundi.io`**. La page GitHub Pages
demeure une **surface technique** — elle sert la source canonique et le
magasin de confiance, et c'est une raison suffisante de la garder. Aucune
démonstration concurrente n'a été créée.
