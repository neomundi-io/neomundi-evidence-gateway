# Décision de publication — hub de navigation publique

Ce document est la **décision écrite** que `neomundi.publication-1` exige
avant toute publication — même titre que `AUTORISATION_DE_PUBLICATION_DEMO.md`
pour le dossier de démonstration, pour la refonte du 2026-12-04.

---

## 1. Ce qui est publié, et sous quelle déclaration

| surface | déclaration | manifeste | verdict |
|---|---|---|---|
| `demo/artifacts/`, `demo/data/` | [`DECLARATION_DE_PUBLICATION_DEMO.json`](DECLARATION_DE_PUBLICATION_DEMO.json) | `demo/data/manifest.json` (inchangé) | 🟢 **CONFORME** — 7/7 objets dans le périmètre, âge 4 jours / borne 30 |
| `data/topologies.json`, `data/capabilities.json` | [`DECLARATION_DE_PUBLICATION_DONNEES.json`](DECLARATION_DE_PUBLICATION_DONNEES.json) | `data/manifest.json` (nouveau) | 🟢 **CONFORME** — 2/2 objets dans le périmètre, âge 0 jour / borne 30 |

🟢 **Les deux verdicts ci-dessus viennent d'une exécution réelle** de
`scripts/verifier_contrat_publication.py` (le vérificateur de
`neomundi-evidence-coverage`), pas d'une lecture de ce document — reproduire :

```sh
python verifier_contrat_publication.py \
  --declaration references/DECLARATION_DE_PUBLICATION_DEMO.json \
  --manifeste   docs/demo/data/manifest.json \
  --contrat     <chemin vers neomundi.publication-1.contrat.json> \
  --a-la-date   2026-12-04
```

### 🔴 Pourquoi deux déclarations, et pas une

Le vérificateur confronte UN manifeste à UNE déclaration, et les chemins de
`publiable` sont relatifs au manifeste qu'on lui donne — `artifacts/` n'a de
sens que pour `demo/data/manifest.json`, `topologies.json` que pour
`data/manifest.json`. Une déclaration unique aux chemins préfixés
(`demo/artifacts/`, `data/`) **échouerait** contre les deux manifestes
existants, qui ne portent pas ce préfixe. Deux déclarations scopées
correctement valent mieux qu'une déclaration globale qui ne vérifie rien.

### ⚠ Un défaut trouvé en vérifiant, pas en lisant — et il n'est pas d'ici

Une première version de ce document portait des champs d'annotation
(`_ceci_est`, `_surface`, `limites`) directement dans le JSON de la
déclaration. Le vérificateur les refuse tous : il exige **exactement**
`publiable`, `format`, `provenance`, `actualisation`, rien de plus — *« un
champ inconnu est un champ que personne ne vérifie »*.

🔴 **Et l'exemple de référence du contrat lui-même échoue à ce contrôle** —
mesuré directement : `contrat-publication/exemples/surface-publique-de-verification.declaration.json`
porte `_ceci_est_un_EXEMPLE`, `_surface`, `_mesure_le`, et le vérificateur les
refuse en `DECLARATION ALTEREE`. Ce n'est pas un défaut de ce dépôt — le
fichier appartient à `neomundi-evidence-coverage`, piloté par
`GITHUB-ARCHITECTURE` — et il reste un exemple de référence, pas une
déclaration qui a besoin d'être validée. Les toutes les annotations de ce
document-ci vivent donc en Markdown, jamais dans le JSON.

## 2. Ce qui est publié SANS manifeste, et pourquoi c'est honnête de le dire

`index.html`, `assets/` et les neuf pages de rubrique
(`overview/`, `topologies/`, `capability-matrix/`, `evidence-coverage/`,
`evidence-packs/`, `verify/`, `measure-runtime/`, `connectors/`,
`quickstart/`) sont rédigées à la main. Elles ne portent aucune donnée privée
intégrée directement — vérifié par `tools/fuite.py --dir docs` — mais elles
ne sont couvertes par **aucun** manifeste `{file, bytes, sha256}`, exactement
comme `docs/demo/index.html` ne l'est déjà pas aujourd'hui.

🔴 **Ce n'est pas un oubli : c'est la même limite que le contrat lui-même
nomme** — *« Ce contrat ne garantit pas que ce qui est publié soit VRAI »* —
étendue à un objet que ce mécanisme n'a jamais prétendu couvrir. Un manifeste
protège des octets générés depuis une source privée ; une page rédigée à la
main n'a pas de "source privée" à protéger de cette façon-là.

**Leur autorisation de publication est donc celle-ci, par écrit** : ces
treize chemins sont publiables, par décision de la mission de repackaging du
2026-12-04, et le garde-fou qui protège leur contenu est
`tools/fuite.py` (zéro fuite trouvée) et le contrôle de liens internes de
`tests/test_hub_publique.py` — pas un manifeste d'empreintes.

## 3. 🔴 Ce que cette décision n'établit pas

- **Qu'un contrôle CI applique ces déclarations contre les octets réellement
  servis.** `verifier_contrat_publication.py` vit dans un dépôt privé ; le
  brancher depuis la CI de ce dépôt public exige soit sa publication, soit un
  déclenchement depuis le côté privé qui lit les octets publics
  anonymement — ni l'un ni l'autre n'est fait ici. C'est un geste côté
  `GITHUB-ARCHITECTURE`, nommé, pas réalisé.
- **Qu'une cadence d'actualisation existe.** `fraicheur_max_jours: 30` est un
  arbitrage, vérifié aujourd'hui contre l'horloge déclarée dans chaque
  manifeste — pas une promesse que quelque chose se régénère tout seul dans
  30 jours.
- **Que la génération de `data/*.json` soit automatisée.** Elle est
  reproductible et tracée (`tools/generate_public_data.py`), pas encore
  planifiée.
