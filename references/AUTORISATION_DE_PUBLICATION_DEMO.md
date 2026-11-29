# Autorisation de publication — dossier de démonstration

Ce document est le **verrou** que `tests/test_demo_publique.py` exige dans la
CI obligatoire. Sans lui, la publication d'un dossier Evidence qui ne se
déclare pas `publique` **échoue**.

Il ne reclasse rien et n'autorise rien de lui-même : il **écrit la décision**,
nomme le dossier publié, et déclare les dettes connues avec leur décompte
exact. Un identifiant de plus, ou une déclaration retirée, et la CI redevient
rouge le jour même.

---

## 1. Le dossier publié

| | |
|---|---|
| archive | `evidence-pack-248-original.zip` |
| `dossier_id` | **`eu-ai-act-v1-2026-11`** |
| schéma | `neomundi.evidence.dossier/1` |
| généré le | `2026-11-28T10:00:00+00:00` (déclaré) |
| publié par | [PR #26](https://github.com/neomundi-io/neomundi-evidence-gateway/pull/26), fusionnée le 2026-11-29 |
| SHA-256 des octets publiés | `9912647a59df83b0ecf9969c216e4e4e244fc3b5005a9e51b94a3fe2477d0d1d` |

## 2. 🔴 Pourquoi son manifeste dit `privee`, et ce que cela ne veut pas dire

Le manifeste interne porte :

```json
"confidentialite": "privee",
"diffusion": "aucune publication automatique ; toute diffusion relève d'une décision explicite"
```

**Ce n'est pas le signe d'une publication non autorisée.** Le moteur Evidence
Dossiers estampille ces deux valeurs **en dur, sur tout dossier, sans
condition** — c'est une valeur par défaut, pas un jugement porté sur ce
contenu-là. La seconde phrase dit exactement ce qui s'est passé : la diffusion
a relevé d'une décision explicite, et ce document est cette décision écrite.

⚠ **Mais la métadonnée contredit le lieu où un auditeur trouve l'artefact.**
C'est un défaut réel, et il reste **ouvert** : voir §5.

## 3. Nature des données — audit de contenu

**Un audit de contenu a eu lieu**, deux fois et par deux mains :

- par la procédure de `docs/demo/MAINTENANCE.md` §3, le 2026-11-29, avant publication ;
- re-mesuré indépendamment le 2026-11-29 sur l'archive **telle qu'elle est servie**.

Balayage de `dossier.json` (1 733 264 octets) :

| motif cherché | occurrences |
|---|---|
| adresse e-mail | **0** |
| clé d'API (`ct_live_`, `ct_test_`, `sk-`, `pk-`, `Bearer`) | **0** |
| champ `llm_prompt`, `llm_response`, `prompt`, `response` | **0** |
| URL externe (hors `api.neomundi.io`, `neomundi.io`, EUR-Lex) | **0** |
| chemin de machine (lecteur Windows, `home`, `Users`) | **0** |
| adresse IP | **0** |
| 🔴 identifiant interne `governance_logs:<uuid>` | **248** |

**Le système observé est une démonstration.** `perimetre.systeme.nom` :
*« Assistant RH — démonstration NeoMundi »*, `role: provider`,
`categorie: annex_iii_high_risk` avec `declare_non_verifie: true` — une
hypothèse illustrative, pas une détermination juridique.

🟢 **Les 248 observations sont des mesures réelles** d'un scénario de
démonstration, en version de mesure `3.5.0`. Aucun contenu client, aucun
pilote nommé, aucune donnée personnelle.

## 4. Ce que la publication expose, et c'est tout

- les cinq signaux mesurés par observation, leur état *mesuré / non mesuré* et la cause de chaque absence ;
- la provenance : adaptateur, versions, contrats résolus avec leurs empreintes ;
- l'empreinte canonique et la **signature Ed25519** de chaque observation — qui sont faites pour être publiques, et sans lesquelles aucune vérification indépendante ne serait possible ;
- les 30 exigences, leur couverture, et les trois zéros : **0 exigence entièrement documentée par la mesure**, **0 / 30 correspondances relues par un juriste**.

## 5. 🔴 Dettes ouvertes, déclarées avec leur décompte

### D-1 · `retention_reference` dans l'archive — **248 x governance_logs:**

`integrity.retention_reference` nomme une **table et une ligne de production**
(`governance_logs:<uuid>`). La **projection** publiée sur la page les retire à
dessein, et `controle_projection` le mesure depuis l'origine — mais
l'**archive** les garde, et rien ne le regardait : `controle_aucun_secret`
écarte `.zip` et `.pdf`.

⚠ **Ce n'est pas un secret** : ni identifiant client, ni donnée personnelle, ni
jeton. C'est un nom d'infrastructure interne, et
`EU_AI_ACT_DEMO_SPEC.md` §4 interdit d'exposer un identifiant interne.

🔴 **Ne pas corriger à la main.** Retirer le champ demande de **régénérer
l'artefact** par le moteur, ce qui change toutes les empreintes publiées.
À faire à la prochaine génération, avec une qualification de bout en bout.

Tant que ces 248 occurrences sont là, `controle_archive_publiee` rend
**NOT TESTED** — jamais PASS. Le décompte est déclaré ici : s'il change, la CI
redevient **FAIL** le jour même.

### D-2 · La classification elle-même

Le moteur ne sait pas distinguer un dossier destiné à la publication d'un
dossier interne : `confidentialite` est une constante.

🔴 **Correction demandée côté moteur, et elle n'a pas été faite ici** : faire
de la classification un **paramètre explicite** de la génération, dont la
valeur `publique` exige un audit de contenu réussi. Changer la sémantique d'un
champ d'un schéma déjà publié se versionne ; ce n'est pas un geste de
correction silencieuse.

## 6. Ce que ce document n'établit pas

Il n'établit **aucune conformité réglementaire**, **aucune exhaustivité** du
système observé, et **aucune validité juridique** des correspondances. Il dit
seulement qu'une publication a été décidée, par qui, sur quoi, après quel
audit, et avec quelles dettes.
