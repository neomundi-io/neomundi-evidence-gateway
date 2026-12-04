# Rapports PDF bilingues — dépendance identifiée, non résolue ici

| | |
|---|---|
| **identifiant** | `GITHUB-I18N-PDF-20261204` |
| **mission** | GITHUB-I18N, internationalisation intégrale FR/EN |
| **nature** | dépendance inter-dépôts, identifiée précisément, **non construite** |
| **dépôt concerné** | `neomundi-io/neomundi-evidence-dossiers` (privé) |

> 🎯 Ce document répond à la section 6 de la mission : « Si la génération
> bilingue nécessite une modification dans un dépôt relevant d'un autre
> chantier, identifier précisément la dépendance et coordonner le travail
> sans duplication. » C'est exactement cette situation.

---

## 1. Ce qui est demandé, et pourquoi ça n'appartient pas à ce dépôt

Les deux PDF publiés (`executive-report.pdf`, `detailed-evidence-report.pdf`)
ne sont pas générés dans `neomundi-evidence-gateway`. Ce dépôt les **reçoit**
déjà construits — `docs/demo/MAINTENANCE.md` le dit sans détour : *« The
generator lives in the private engine repository, not here »*.

Le générateur réel :

| | |
|---|---|
| dépôt | `neomundi-evidence-dossiers` (privé) |
| module de rendu HTML | `src/neomundi_dossiers/render/html.py` — **794 lignes** |
| module de rendu PDF | `src/neomundi_dossiers/render/pdf.py` |
| moteur de rendu | **WeasyPrint**, obligatoire — *« Il n'y a pas de repli vers un autre moteur, et c'est une décision »* (`APIREM-070`) |

## 2. Ce qui a été mesuré, pas supposé

### 2.1 Le module de rendu est entièrement en français, chrome ET données

`render/html.py` construit le document HTML entier par des fonctions
privées (`_entete`, `_synthese`, `_perimetre`, `_exigences`,
`_correspondances`, `_lacunes`, `_relecture`, `_provenance`, `_integrite`,
`_instructions`, `_limites`) qui concatènent du **texte français codé en
dur** avec les valeurs du dossier :

```python
if ligne.get("methode"):
    details.append(("Méthode", _e(ligne["methode"])))
```

🔴 **Deux couches à traduire, pas une** — exactement la même distinction
que celle de `ARCHITECTURE_I18N.md` pour le portail :
- le **chrome** : labels français codés en dur (`"Méthode"`, `"Raison"`,
  `"Comment lire ces niveaux"`, …) — aucune abstraction de traduction
  n'existe aujourd'hui, aucun paramètre de langue n'est accepté par
  `rendre()`.
- les **données** : `dossier.json` lui-même utilise des clés françaises
  (`methode`, `raison`, `exigence`) dont les VALEURS sont la même prose
  française que celle déjà identifiée dans `docs/demo/data/coverage.json`
  — même famille de contenu (les correspondances EU AI Act), probablement
  la même source en amont.

### 2.2 WeasyPrint ne peut pas être exécuté dans cet environnement

```
OSError: cannot load library 'libgobject-2.0-0': error 0x7e.
```

Mesuré en tentant une installation réelle. Aucun runtime GTK3 n'existe sur
ce poste. Ce n'est pas un défaut de code : WeasyPrint sur Windows exige un
runtime GTK3 complet, absent ici, et l'installer serait une modification
d'infrastructure système hors du périmètre de cette mission.

🔴 **Conséquence directe et honnête** : même une modification de
`render/html.py` écrite ici ne pourrait pas être validée de bout en bout —
produire un PDF réel et vérifier qu'il s'ouvre, que son texte ne déborde
pas, que le FR reste identique à l'octet. Écrire ce code sans pouvoir
l'exécuter violerait la règle de la maison : ne jamais prétendre vérifié ce
qui ne l'a pas été.

### 2.3 Ce qui, en revanche, EST vérifiable sans WeasyPrint

`render/html.py` lui-même ne dépend pas de WeasyPrint — c'est
`render/pdf.py` qui convertit son HTML en PDF. Le rendu HTML (texte,
structure, échappement) est donc **testable en pur Python**, sans
environnement graphique. C'est la partie qu'un futur travail devrait
attaquer en premier, avec des tests qui tournent réellement.

## 3. L'architecture cible, pour quand ce travail sera engagé

Reprend exactement le motif déjà qualifié dans ce dépôt pour le portail —
aucune invention :

1. **Scinder le chrome en dictionnaire**, comme `docs/assets/i18n/` : les
   labels aujourd'hui codés en dur (`"Méthode"`, `"Raison"`, …) deviennent
   des clés dans un petit module `render/libelles_fr.py` /
   `render/libelles_en.py`, et `rendre()` reçoit un paramètre `langue`.
2. **Ne jamais dupliquer les données.** `methode`/`raison` restent dans
   `dossier.json`, en français, inchangés. La traduction est une couche
   d'affichage appliquée à la volée par le renderer — exactement le rôle
   de `td()` dans `docs/assets/i18n.js` ici. Le dictionnaire de traduction
   des 30 exigences EU AI Act (`method`) **existe déjà** dans ce dépôt —
   `docs/assets/i18n/data-translations.json` — et devrait être **réutilisé
   tel quel** par le moteur de rendu plutôt que retraduit une seconde fois.
3. **Garder le FR strictement identique à l'octet.** Toute modification
   doit être prouvée par une comparaison d'empreinte entre le PDF FR
   produit avant et après le changement — la mission l'exige explicitement
   (« ne pas altérer les preuves originales »), et `APIREM-071` a déjà
   mesuré que le déterminisme de ces PDF est fragile (dépend de
   `SOURCE_DATE_EPOCH`).
4. **L'archive signée et son `.jws` ne changent jamais.** Un PDF traduit
   n'est, par construction, pas le document qui a été signé — il doit être
   présenté comme une **restitution documentaire localisée**, jamais comme
   l'original. La déclaration de publication (`DECLARATION_DE_PUBLICATION_DEMO.json`)
   devrait alors gagner une entrée distincte pour la version EN du rapport,
   avec son propre degré de provenance.

## 4. Ce que ce document établit, et ce qu'il n'établit pas

- **Établit** : la dépendance exacte (dépôt, fichiers, lignes), le blocage
  environnemental réel (WeasyPrint), et une architecture cible cohérente
  avec celle déjà qualifiée ici.
- **N'établit pas** : qu'un PDF anglais existe. Aucun n'a été généré,
  aucune ligne de `render/html.py` n'a été modifiée.
- **N'établit pas** que la traduction FR du chrome serait triviale au-delà
  du chrome déjà traduit ailleurs dans ce dépôt — `render/html.py` porte
  des phrases plus longues et plus denses que la navigation du portail,
  et mériteraient la même relecture humaine.
