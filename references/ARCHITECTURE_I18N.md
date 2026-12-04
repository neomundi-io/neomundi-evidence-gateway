# Architecture d'internationalisation — hub public et démonstration

| | |
|---|---|
| **identifiant** | `GITHUB-I18N-ARCH-20261204` |
| **dépôt** | `neomundi-evidence-gateway` |
| **nature** | décision d'architecture + repérage |
| **cycle** | DOCUMENTÉ |

## 1. Repérage — ce qui est réellement mélangé, mesuré avant de construire

🔴 **Les pages du hub (construites il y a quelques heures) mélangent déjà
anglais et français, sans que cela ait été voulu.** `topologies/index.html`
et `capability-matrix/index.html` affichent, bruts, des champs de prose
rédigés en français par le registre privé — mesuré :

```
TOPO-N8N-HTTP-REQUEST-USAGE-FOURNISSEUR . etat_de_qualification.perimetre
"la forme d item que n8n ecrit quand le fournisseur publie son propre
 bloc usage, sur n8n 2.50.5, Node 24.22.1, Windows..."
```

🔴 **Et `docs/demo/index.html` — en production depuis fin novembre — porte le
même défaut**, antérieur à toute mission de ce chantier : les libellés
« Method » et « Limits of this contribution » sont anglais, les VALEURS
qu'ils introduisent (`coverage.json`, champs `method`/`limits`) sont du
français brut issu des correspondances EU AI Act.

🟢 **Ce que ceci change dans la mission** : « rendre bilingue » n'est pas
seulement ajouter du français — c'est d'abord donner à la page ANGLAISE une
vraie traduction anglaise du contenu qu'elle affiche déjà, à tort, en
français. Les deux langues se construisent donc ENSEMBLE, à partir d'une
traduction unique par chaîne, jamais l'une après l'autre.

| source de contenu | langue native | consommée par |
|---|---|---|
| `docs/data/topologies.json`, `capabilities.json` | français (registre privé) | `topologies/`, `capability-matrix/` |
| `docs/demo/data/coverage.json` | français (correspondances EU AI Act) | `evidence-coverage/`, `demo/` |
| `docs/demo/data/integrations.json` | **anglais** déjà | `connectors/`, `demo/` |
| `docs/demo/data/observations.json` | données numériques, pas de prose | `demo/` |
| chrome des 10 pages du hub + `demo/` | anglais (auteur : ce chantier) | toutes |

🔴 **Documents signés et dépendances cryptographiques** : `evidence-pack-248-original.zip`,
son `.jws`, `executive-report.pdf`, `detailed-evidence-report.pdf`. Le `.jws`
est une attestation Ed25519 sur les octets exacts de l'archive — **traduire
l'archive changerait ses octets et romprait la signature**. Les deux PDF sont
engendrés par le moteur privé `neomundi-evidence-dossiers` (WeasyPrint), qui
n'a aujourd'hui aucun paramètre de langue — détaillé en §6.

🔴 **Mécanisme de déploiement GitHub Pages** : `main` / `/docs`, sans
redirection serveur, sans en-tête `Content-Language` configurable. Toute
logique de langue doit donc être soit un FICHIER DISTINCT à une URL propre,
soit du JavaScript côté client — jamais une règle serveur, qui n'existe pas
sur ce mécanisme.

## 2. Décision d'architecture

### 2.1 URL — convention déjà en service dans ce dépôt, étendue

`README.md` / `README.fr.md`, `docs/ENGINE_ACCESS.md` / `.fr.md`,
`docs/INTERFACE.md` / `.fr.md` existent déjà. 🟢 **La décision reprend cette
convention plutôt que d'en inventer une seconde** :

| EN (inchangé) | FR (nouveau) |
|---|---|
| `docs/index.html` | `docs/index.fr.html` |
| `docs/<rubrique>/index.html` | `docs/<rubrique>/index.fr.html` |
| `docs/demo/index.html` | `docs/demo/index.fr.html` |

**Pourquoi c'est le choix le plus simple compatible avec GitHub Pages** :
aucune configuration serveur, aucune redirection, aucun routeur côté client
nécessaire pour qu'une URL soit directement partageable dans la langue
voulue — c'est un fichier statique de plus, servi tel quel. L'alternative
(préfixe `/fr/` sur tout le site) aurait déplacé TOUTES les URLs anglaises
existantes, ce que la mission interdit explicitement.

### 2.2 Deux couches de traduction, pas une

🔴 **Le contenu rédigé à la main (chrome) et le contenu issu des données ne
se traduisent pas de la même façon, et les confondre serait l'erreur** :

| couche | mécanisme | où |
|---|---|---|
| **chrome** (titres, nav, boutons, notes, paragraphes) | fichier HTML **séparé et traduit à la main**, structure et classes identiques à l'EN | `docs/<x>/index.fr.html`, auteur direct |
| **prose issue des données** (`sait_faire`, `perimetre`, `method`, `limits`, …) | **dictionnaire de traduction partagé**, clé = identifiant stable (`TOPO-…`, `CAP-…`, `AIA-ART…`) + nom de champ | `docs/assets/i18n/data-translations.json`, lu par les DEUX langues au moment du rendu |

⚠ **Pourquoi pas un dictionnaire de chrome aussi, avec un attribut
`data-i18n` et un script qui réécrit le texte ?** Parce que la page ANGLAISE
est déjà *« validée graphiquement et fonctionnellement »* — la mission
l'interdit de reconstruire. Un mécanisme de réécriture au chargement
introduit un risque de régression visuelle (FOUC, nœuds mal remplacés) sur
une page qu'il ne faut justement pas toucher. Un fichier séparé est **zéro
risque** pour l'EN : il n'est jamais chargé par l'EN, jamais exécuté par
elle.

🟢 **Et c'est là que « source unique » est tenu** : les DONNÉES
(`topologies.json`, `coverage.json`, …) restent un fichier unique, lu par les
deux langues ; seules leurs chaînes de PROSE sont doublées — dans un
dictionnaire, jamais dans une seconde copie du fichier de données.

### 2.3 Identifiants stables, indépendants de la langue

Déjà présents, réutilisés sans modification : `id` (topologie), `id`
(capacité), `requirement` (exigence EU AI Act), `slug` (intégration). Le
dictionnaire de traduction des données est clé par
`<identifiant>.<nom_du_champ>` — `TOPO-N8N-CLOUD.limites[0]`,
`AIA-ART72-1.method`, etc.

### 2.4 Sélecteur, persistance, rubrique conservée

- **Sélecteur visible** : deux liens « EN » / « FR » dans la barre de
  navigation partagée, sur les onze pages.
- **Rubrique conservée** : le lien FR d'une page EN pointe vers le fichier
  `.fr.html` **du même répertoire** — déterministe, sans JavaScript, marche
  même avec JS désactivé.
- **Préférence persistante, sans jamais changer l'anglais par défaut** :
  `localStorage` enregistre le dernier choix. 🔴 **Il ne redirige jamais une
  URL anglaise existante** — la mission l'exige explicitement
  (*« conserver l'anglais... pour préserver les usages existants »*). Il ne
  sert qu'à faire apparaître un bandeau non bloquant, dismissible,
  suggérant la version française quand elle existe et que la préférence
  enregistrée est `fr` — jamais une redirection automatique.
- **Navigation intra-site cohérente avec la langue courante** : une page FR
  a tous ses liens de navigation vers les AUTRES rubriques déjà en `.fr.html`
  — pas de bascule JS nécessaire pour ce cas, la page FR est statique et
  correcte par construction.

### 2.5 Mécanisme de traduction partagé — un seul fichier JS, deux usages

`docs/assets/i18n.js`, ajouté à `docs/assets/`, consommé par :
1. Les pages qui rendent de la prose issue des données : `td(id, champ)` lit
   `data-translations.json` et rend la bonne langue selon la page.
2. Les onze pages, pour le bandeau de préférence et la mémorisation du
   dernier choix.

🔴 **Ce n'est PAS un second moteur de rendu** : il ne recalcule, ne recompte
et ne requalifie rien. Il choisit une CHAÎNE DE TEXTE parmi deux, pour un
champ déjà calculé ailleurs.

## 3. Ce que cette architecture ne couvre pas, nommé

- **Les deux PDF** (`executive-report.pdf`, `detailed-evidence-report.pdf`) —
  moteur privé, détaillé en §6 de la mission, traité séparément.
- **L'archive signée elle-même** — jamais traduite, à dessein.
