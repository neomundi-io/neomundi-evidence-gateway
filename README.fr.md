<div align="center">

[![Français](https://img.shields.io/badge/FR-Fran%C3%A7ais-2563eb?style=flat-square)](README.fr.md) · [![English](https://img.shields.io/badge/EN-English-2563eb?style=flat-square)](README.md)

# NeoMundi Evidence

Transmettez à un auditeur une archive signée de vos mesures d’IA. Il peut vérifier les enregistrements et l’archive hors ligne, sans compte NeoMundi.

[![Vérifier une preuve](https://img.shields.io/static/v1?label=Evidence&message=V%C3%A9rifier%20une%20preuve&color=a16207&style=flat)](#vérifier-une-preuve-en-trois-commandes) · [![Version du vérificateur / Verifier version on PyPI](https://img.shields.io/pypi/v/neomundi-evidence-verify?style=flat-square&label=PyPI)](https://pypi.org/project/neomundi-evidence-verify/)

[Dossier entreprise](https://dossier.neomundi.io/index.fr.html) · [Guide de vérification](VERIFICATION.fr.md) · [Périmètre et limites](references/LIMITS.fr.md)

</div>

<a id="evidence-pack-eu-ai-act"></a>
<a id="vérifier-levidence-pack-eu-ai-act"></a>
<a id="installer-le-vérificateur-public"></a>
<a id="vérifier-une-preuve-en-trois-commandes"></a>

## Vérifier le dossier public

L’[exemple EU AI Act](https://dossier.neomundi.io/evidence-packs/index.fr.html#downloads) relie **248 observations** à 30 exigences. [Lisez le rapport de direction en anglais](https://dossier.neomundi.io/demo/artifacts/executive-report.pdf) ou lancez les contrôles ci-dessous.

Utilisez un dossier vide, Python 3.11 ou plus récent dans un environnement virtuel et curl. L’installation et les téléchargements nécessitent une connexion. La dernière commande fonctionne hors ligne. Les clés publiques proviennent de sources extérieures à l’archive.

```sh
python -m pip install "neomundi-evidence-verify[attestations]"
curl -fsSL https://dossier.neomundi.io/demo/artifacts/evidence-pack-248-original.zip -o pack.zip
curl -fsSL https://dossier.neomundi.io/demo/artifacts/evidence-pack-248-original.zip.jws -o pack.zip.jws
curl -fsSL https://api.neomundi.io/v1/rgc/jwks -o jwks.json
curl -fsSL https://raw.githubusercontent.com/neomundi-io/neomundi-evidence-gateway/main/trust/trust-store.json -o trust-store.json
neomundi-evidence verify pack.zip --jwks jwks.json --attestation pack.zip.jws --trust-store trust-store.json --strict --lang fr
```

<a id="lire-le-verdict"></a>

## Lire le résultat

Avec la version `0.4.2`, les fichiers publiés donnent **15 PASS, 0 FAIL, 2 NOT TESTED** et le code de sortie `0`.

| Contrôle | Interprétation |
| --- | --- |
| 248 signatures individuelles | Chaque empreinte signée correspond à l’observation associée. |
| Attestation séparée | La signature couvre le fichier téléchargé dans son ensemble. Le dossier peut toutefois contenir une sélection des interactions. |
| Deux contrôles hors périmètre | La relecture juridique des correspondances et la confirmation indépendante de l’origine et de la date restent à faire. |

La vérification ne garantit ni la véracité des réponses de l’IA ni la conformité réglementaire. Avant de vous fier au résultat, confirmez le [magasin de confiance](trust/README.fr.md) par un canal indépendant. Son empreinte SHA-256 publiée commence par `dac94e8a`.

<a id="independent-qualification"></a>

## Vérification indépendante

Le 30 novembre 2026, Farzad Abbasi (AEGIS) a reproduit les huit contrôles du protocole public de vérification. Cette expérience est distincte de l’exemple ci-dessus.

[![Reproduit en externe](https://img.shields.io/badge/Reproduit_en_externe-8%2F8_contr%C3%B4les-0f766e?style=flat-square)](references/REVIEWS.fr.md#farzad-abbasi--aegis--réplication-externe-du-protocole-de-qualification) [![Rapport](https://img.shields.io/badge/Rapport-publi%C3%A9_sans_modification-475569?style=flat-square)](references/AEGIS_Independent_Qualification_Replay_0.4.2.md) [![Rejouer](https://img.shields.io/badge/Rejouer-20_minutes%2C_sans_compte-2563eb?style=flat-square)](references/INDEPENDENT_QUALIFICATION_PROTOCOL.md)

## Autre vérification externe

[Test externe du vérificateur — AI Assurance Directory](references/AI_ASSURANCE_DIRECTORY_2026-12-24.md#français) · [AI Assurance Directory](https://aiassurancedirectory.com)

Le périmètre et les limites figurent dans la fiche dédiée.

<a id="trois-composants"></a>
<a id="employer-le-gateway"></a>
<a id="contrats"></a>
<a id="le-dossier-public"></a>

## Pour aller plus loin

| Votre objectif | Ressource |
| --- | --- |
| Examiner les pièces | [Fichiers, contrôles et résultats](VERIFICATION.fr.md) · [Manifeste publié](https://dossier.neomundi.io/demo/data/manifest.json) |
| Reproduire les essais | [Vérificateur public](verifier/README.fr.md) · [Cas de test](verifier/conformance/README.fr.md) · [Spécification en anglais](verifier/spec/SPECIFICATION.md) |
| Intégrer la passerelle | [Exemples](VERIFICATION.fr.md#employer-le-gateway) · [Contrats de requête et de réponse](docs/INTERFACE.fr.md) · [Architecture en anglais](ARCHITECTURE.md) |
| Collecter des observations | [API de mesure](https://github.com/neomundi-io/neomundi-runtime-measurement/blob/main/README_FR.md) · [Intégrations](https://github.com/neomundi-io/neomundi-integrations/blob/main/README_FR.md) · [Essayer 500 observations](https://controltower.neomundi.io/welcome) |

## Droits

La licence [Apache-2.0](LICENSE) couvre le vérificateur public et la passerelle. Le moteur qui génère et signe les preuves reste propriétaire. La passerelle transmet son verdict sans le modifier. Consultez [NOTICE](NOTICE) avant toute réutilisation.

Signalez les problèmes de sécurité en privé à [contact@neomundi.io](mailto:contact@neomundi.io). Ne joignez aucun secret ni donnée de pilote.
