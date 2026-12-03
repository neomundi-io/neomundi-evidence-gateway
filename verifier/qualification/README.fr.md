# Qualifier la vérification autonome d'une topologie

`qualifier_une_topologie.py` conduit l'épreuve qui décide si un **tiers** peut
vérifier le dossier d'une topologie **sans détenir aucun secret**, et écrit son
relevé.

```sh
python verifier/qualification/qualifier_une_topologie.py \
  --topologie TOPO-OTEL-INTERACTION-DECLAREE \
  --archive <dossier.zip> \
  --jwks <trousseau public, obtenu HORS de l archive> \
  --origine-de-la-racine "GET https://api.neomundi.io/v1/rgc/jwks -- route publique" \
  --releve-source "preuves/otel.e2_qualification_20261126T210719Z.json" \
  --phases "declared 1,declared 2,declared 3,declared 4" \
  --sortie verifier/qualification/releves/<integration>.verification_autonome_<date>.json
```

## Ce que ce programme ne fait pas

🔴 **Il ne modifie aucune matrice.** La matrice des topologies est l'autorité
sur l'état des topologies — *« un moteur la CONSOMME ; il ne la redéfinit pas,
ne la complète pas et ne la corrige pas »*. Ce programme produit un **relevé**,
exactement comme une campagne d'intégration produit le sien. C'est
`neomundi-capability-registry` qui décide ensuite de le citer, et son chargeur
qui résout chaque phase contre les `records` de la copie à l'octet.

## Les trois niveaux, qui ne se confondent jamais

| niveau | ce que l'épreuve établit |
|---|---|
| **intégrité cryptographique** | ces octets-ci sont ceux qui ont été empreints |
| **exactitude métrologique** | 🔴 **rien** — une signature valide sur un décompte faux reste une signature valide |
| **conformité juridique** | 🔴 **rien** — aucune vérification technique n'établit une validité juridique |

## Les six critères, et les deux qui n'en sont pas

`C1` rattachement à la topologie · `C2` vérificateur indépendant sans FAIL ·
`C3` racine de confiance hors de l'archive · `C4` signatures des **items**
vérifiées · `C5` falsifications refusées, **aucune non éprouvée** · `C6` aucun
secret exigé du vérificateur.

⚠ `C7` l'ancrage de la **composition** du dossier et `C8` l'ancrage **externe**
de son origine ne sont **pas** des critères de cette facette, et le relevé
déclare qu'ils restent non établis. Sans attestation détachée, **une
observation retirée laisse les autres signatures valides**.

## Les refus, et ils sont éprouvés

| situation | code | conduite |
|---|---|---|
| un critère échoue | `1` | NON QUALIFIÉ, les critères manquants sont nommés |
| une pièce manque | `3` | NON TESTÉ — aucune conclusion |
| le trousseau porte `"d"` ou un bloc `PRIVATE KEY` | `3` | NON TESTÉ, **et rien n'est écrit** : une racine qui porte un secret n'est pas une racine publique |

🔴 Les trois ont été éprouvés le 2026-12-03 : un trousseau pollué rend `3` sans
écrire de relevé, et une archive falsifiée rend `1` avec `C2` et `C5` en échec.
