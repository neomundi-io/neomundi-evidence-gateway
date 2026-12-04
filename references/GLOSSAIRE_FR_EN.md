# Glossaire FR / EN — termes structurants

Ce glossaire fixe la terminologie avant toute traduction, pour qu'un même
terme technique ne dérive pas d'une page à l'autre, entre les pages, les
tableaux, la démonstration et les futurs rapports PDF. Toute traduction
bilingue de ce dépôt s'y conforme.

| terme EN | terme FR retenu | règle |
|---|---|---|
| Evidence Pack | **Evidence Pack** | non traduit — nom de produit. Jamais « dossier de preuve » seul dans un titre public |
| Evidence Coverage | **couverture documentaire** (titre de rubrique : « Evidence Coverage ») | le titre de rubrique reste le nom de produit ; le corps de texte emploie « couverture documentaire » pour éviter toute lecture comme « couverture = conformité » |
| Runtime Measurement | **mesure en exécution** (titre de rubrique : « Measure Runtime ») | idem — titre non traduit, corps de texte traduit |
| Capability Matrix | **Capability Matrix** | non traduit — nom de produit ; « matrice des capacités » autorisé dans le corps de texte |
| Topology | **topologie** | au sens technique de ce dépôt : une combinaison connecteur × hébergement × version, jamais « architecture » |
| Observation | **observation** | une mesure unitaire horodatée. Jamais « donnée » seul, qui serait trop large |
| Qualification | **qualification** | le palier de preuve d'une topologie ou d'une capacité (`demontre`, `non_supporte`, `non_teste`, `qualifie_par_test`, …) — ces codes restent des IDENTIFIANTS techniques, jamais traduits ; seul leur LIBELLÉ d'affichage l'est |
| Verification | **vérification** | le contrôle indépendant d'une preuve. Ne jamais traduire par « validation », qui impliquerait un jugement de conformité |
| Provenance | **provenance** | d'où vient une donnée et comment elle se retrace, jamais confondu avec « authenticité » |
| Attestation | **attestation** | la signature détachée (Ed25519/JWS) sur les octets d'un pack. Jamais « certificat », qui implique une autorité tierce |
| Regulatory requirement | **exigence réglementaire** | un article ou un point normatif d'un référentiel (ex. EU AI Act) |
| compliant / compliance | **conforme / conformité** | **interdit** sur ce produit, sauf pour dire explicitement que ce mot ne s'applique pas — règle héritée de `docs/demo/MAINTENANCE.md` §5, appliquée partout |
| coverage level | **niveau de couverture** | documente une contribution de preuve, jamais un taux de conformité |
| legal review | **relecture juridique** | état `not_reviewed` / `reviewed` / `reviewed_with_reservations` — ces codes restent en anglais dans les données, traduits seulement à l'affichage |
| demonstrated / `demontre` | **démontré** | preuve réelle, observation persistée et relue |
| refused / `non_supporte` | **non supporté** | tenté et refusé par l'hôte — une limite, pas un défaut |
| untested / `non_teste` | **non testé** | aucune épreuve n'existe — ni un échec démontré, ni une capacité acquise |
| manifest | **manifeste** | le fichier `{file, bytes, sha256}` qui atteste l'intégrité des octets publiés |
| declaration (publication) | **déclaration** | l'objet `neomundi.publication-1` qui dit ce qui est publiable |
| allow-list | **liste blanche** | jamais « liste d'autorisation », trop ambigu avec une autorisation d'accès |
| connector | **connecteur** | l'intégration technique vers un framework tiers |
| quickstart | **démarrage rapide** | titre de rubrique conservé en anglais (« Quickstart ») pour l'URL et la cohérence avec le reste de l'écosystème NeoMundi ; traduit dans le corps |
| dossier (Evidence) | **dossier** | l'unité assemblée de preuve (`dossier.json`) — jamais « fichier » |

## Ce qui ne se traduit jamais

- Noms de produits et de marque : NeoMundi, Evidence Pack, Capability Matrix, Control Tower.
- Identifiants techniques : `TOPO-…`, `CAP-…`, `AIA-ART…`, noms de champs JSON, codes d'état (`demontre`, `non_teste`, …).
- Commandes shell, noms de paquets (`pip install langchain-neomundi`), chemins de fichiers, URLs.
- Noms de frameworks et de technologies tierces (LangChain, LiteLLM, WeasyPrint, GitHub Pages).

## Comment ce glossaire est utilisé

- Les chaînes d'interface (navigation, boutons, titres, notes) sont traduites à la main, en appliquant ce glossaire — fichiers `docs/assets/i18n/strings.{en,fr}.json`.
- Les textes issus des données (`topologies.json`, `capabilities.json`, `coverage.json`) sont traduits dans `docs/assets/i18n/data-translations.json` : le FR y est une copie VÉRIFIÉE IDENTIQUE de la source canonique (jamais retapée à la main), l'EN y est une traduction fidèle, qui ne modifie ni le sens ni le palier de qualification.
