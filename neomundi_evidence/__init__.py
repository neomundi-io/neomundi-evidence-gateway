# -*- coding: utf-8 -*-
"""NeoMundi Evidence — public verifier, installable by pip.

This package DISTRIBUTES the public Evidence verifiers; it does not
reimplement them. Every verdict, control line and exit code you see comes
from the verifier the package ships, invoked as a subprocess and passed
through verbatim.

    neomundi-evidence verify <archive.zip>

See `cli.py` for what that means in practice, and the project README for what
a verification does and does not establish.
"""

from __future__ import annotations

__all__ = ["__version__", "VERSION_DU_CORPUS", "REVISION_DU_PROTOCOLE"]

#: Version du paquet. Elle versionne la DISTRIBUTION, pas le protocole.
#:
#: 0.2.0 -- EVPACK-001. La 0.1.0 refusait toute archive
#: `station.export.campagne/4`, donc toute archive produite par la
#: Station depuis le 2026-11-25 : `controle_schema` rendait FAIL des le
#: premier controle. Mesure du 2026-11-27 sur une archive reelle :
#: `2 PASS, 1 FAIL, 0 NOT TESTED`, code 1.
#:
#: Cette version embarque aussi EVPACK-014 : le contrat de completude
#: ne comptait pas les membres de `/3` et `/4` qu il declare pourtant,
#: et devenait insatisfiable pour une archive portant une couverture.
#:
#: 🟢 PUBLIEE sur PyPI le 2026-11-27 a 23:10:50Z, 111 588 octets. Eprouvee
#: depuis l index dans un venv vierge : `18 PASS, 0 FAIL, 3 NOT TESTED`,
#: code 0, sur deux archives `/4` reelles. Le travail `interop` de la
#: Station est passe au vert sur LE MEME COMMIT, sans qu une ligne de code
#: change -- la preuve que l arete mesure l index, et non l accord des
#: depots entre eux.
#:
#: ⚠ Mettre a jour ce numero NE PUBLIE RIEN. La publication passe par
#: `workflow_dispatch` sur `publish.yml`, avec confirmation tapee et
#: environnement GitHub a relecteur requis. Tant qu elle n a pas eu lieu,
#: l index sert la version precedente, et toute page qui annoncerait le
#: contraire serait fausse -- PyPI est immuable, une page perimee ne se
#: retire pas.
#:
#: 🔴 EVPACK-022 -- l etape `testpypi` que ce depot recommande N EST PAS
#: OUTILLEE : le projet n existe pas sur TestPyPI et aucun editeur de
#: confiance n y est configure. La 0.2.0 a donc ete publiee SANS repetition
#: generale. A configurer avant la prochaine.
#:
#: 0.2.1 -- EVPACK-023. La 0.2.0 refusait toute archive dont une reponse
#: porte une liste markdown : le controle anti-formule lisait des LIGNES
#: PHYSIQUES et coupait sur `;`, donc il voyait des cellules la ou il n y
#: en avait pas. Mesure du 2026-11-27 sur un export REEL du registre de
#: production : 121 enregistrements CSV pour 13 172 lignes physiques, dont
#: 4 339 commencant par une amorce de formule -- et ZERO cellule fautive.
#: Le verificateur rendait FAIL sur une archive saine.
#:
#: 🔴 Une liste a tirets est ubiquitaire dans une reponse de modele :
#: presque toute archive portant de la prose reelle echouait. Un tiers en
#: concluait que l archive etait fautive -- l inverse exact de ce que ce
#: paquet existe pour etablir.
#: 0.3.0 -- EVPACK-P0-01 et P0-02. Le schema `neomundi.evidence.dossier/1`
#: est AJOUTE : la 0.2.1 rendait `FAIL - schema inconnu`, code 1, sur le pack
#: EU AI Act que la demonstration publique distribue. Meme cause que
#: EVPACK-001, a six jours : aucune integration continue ne soumettait un
#: artefact FRAIS au verificateur DISTRIBUE. Le garde-fou croise arrive avec
#: cette version, et c est lui la vraie reparation.
#:
#: 🟢 Et l ancrage independant que ce depot cherchait existait deja dans
#: l artefact : chaque item porte un JWS Ed25519 emis par l API sur une
#: charge qui contient son empreinte canonique -- une empreinte
#: RECALCULABLE depuis l archive. Mesure le 2026-11-29 sur les 248 items du
#: dossier publie : 248/248 sur les quatre liaisons. Aucune cryptographie
#: nouvelle, aucune cle nouvelle, aucun service tiers.
#:
#: Sept controles s ajoutent, et deux refus les gouvernent :
#:   * une cle livree DANS l archive n est JAMAIS une racine de confiance ;
#:     `--jwks` designe un fichier obtenu ailleurs. Sans lui : NOT TESTED.
#:   * `dossier_signe: false` reste NOT TESTED, jamais PASS. Aucune
#:     signature ne couvre l ENSEMBLE des items, donc la COMPLETUDE n est
#:     pas etablie -- seuls les decomptes DECLARES la trahissent.
#:
#: MINEURE et non corrective : un schema de plus, des controles de plus,
#: aucun verdict change sur les formats deja pris en charge. Mesure :
#: `A-05-archive-valid` rend 17 PASS / 0 FAIL / 4 NOT TESTED et le code 0,
#: `D-10-archive-member-tampered` 16 PASS / 1 FAIL et le code 1 -- les deux
#: identiques a la 0.2.1.
#: 0.4.0 -- EVPACK : l ancrage de la COMPOSITION du dossier.
#:
#: 🔴 LA FAILLE FERMEE, ET ELLE A ETE MESUREE AVANT D ETRE FERMEE.
#:
#: La 0.3.0 etablissait que chaque observation est ancree individuellement.
#: Elle disait aussi, dans sa propre ligne NOT TESTED, que la COMPLETUDE de
#: l ensemble ne l etait pas. Le 2026-11-29, cette phrase a ete mise a
#: l epreuve : le pack public de 248 observations a ete ampute de DIX
#: observations reelles, tous les comptes qui les trahissent ont ete REPARES
#: un par un, et `checksums.sha256` recalcule.
#:
#:     14 PASS, 0 FAIL, code 0. Indiscernable de l authentique.
#:
#: Et les 238 signatures restantes demeuraient parfaitement valides : elles
#: attestent chacune UNE observation, jamais la COLLECTION.
#:
#: 🟢 AUCUNE CRYPTOGRAPHIE NOUVELLE. Tout existait -- le schema
#: `neomundi.evidence.attestation/1`, le signataire, `verify_attestation.py`,
#: le magasin de confiance et sa politique, le profil de canonicalisation. Il
#: manquait que `verify.py` les CONSOMME. C est fait par DELEGATION a
#: `verify_attestation.verifier()` : aucune logique de verification n est
#: reecrite, parce que deux moteurs divergent.
#:
#: Trois arguments s ajoutent : `--attestation`, `--trust-store` -- obtenu
#: INDEPENDAMMENT de l archive -- et `--allow-test-keys`. Et `--strict`
#: compte desormais TROIS garanties requises au lieu de deux.
#:
#: 🔴 MINEURE, MAIS AVEC UNE CORRECTION DE VERDICT, et il faut la nommer.
#:
#: Un seul verdict change sur un format deja pris en charge : la ligne
#: `signatures Ed25519 des items` rendait PASS avec le detail
#: « 0/N verifiees » quand AUCUN item ne portait de signature -- ni signature
#: invalide, ni kid inconnu, donc aucune branche de refus ne tirait. Un
#: dossier entierement NON SIGNE etait rendu au vert. Elle rend desormais
#: NOT TESTED, et la raison nomme la source.
#:
#: ⚠ Qui est concerne : un dossier dont la source ne porte aucun contrat RGC
#: signe -- une archive de campagne Station, par exemple. Le pack EU AI Act
#: publie porte 248/248 contrats signes : SES verdicts sont inchanges, et
#: c est mesure.
#:
#: 🔴 Ce que l ancrage N ETABLIT PAS, et la distinction est gardee par un
#: test : ni l exhaustivite des interactions du systeme observe, ni la verite
#: des reponses, ni la pertinence juridique des correspondances, ni une
#: conformite, ni une certification. Il etablit l integrite et l authenticite
#: d une COMPOSITION, et rien de plus.
#:
#: Mesures de non-regression : les six scripts du depot, le corpus fige de
#: 50 cas (PASS=40, AMBIGUOUS=10, 0 ecart de code) et les 11 vecteurs
#: adversariaux du dossier, tous code 0. `A-05-archive-valid` et
#: `D-10-archive-member-tampered` rendent les memes bilans qu en 0.3.0.
#:
#: ⚠ Le CORPUS FIGE n a PAS change : il reste en 1.3.0. Les 20 cas d ancrage
#: vivent dans la suite de tests, pas dans le corpus -- y verser des fixtures
#: demanderait de regenerer ses empreintes et sa version, et c est un geste
#: distinct. Consigne comme suite a donner.
#: 0.4.1 -- CORRECTIVE. Deux lignes disaient le contraire de ce qui s etait
#: passe, et la relecture adversariale des lots de la 0.4.0 les a trouvees.
#:
#: 🔴 (1) En mode strict, la DERNIERE ligne d un dossier REFUSE etait
#: « MODE STRICT : toutes les garanties requises sont demontrees ». Vraie --
#: les garanties ont bien ete eprouvees, et l une a echoue -- et lue a
#: l envers par qui s arrete a la fin. Le mode strict ne decide que du code de
#: sortie, et un FAIL rend deja 1 : son verdict est SANS OBJET, et le dire
#: vaut mieux que le taire. ⚠ Defaut ANTERIEUR a l ancrage ; l ancrage l a
#: rendu courant.
#:
#: 🔴 (2) Le rapport JSON portait EN DUR « authenticity: no signature is
#: verified by this tool ». Vrai en 0.2.1, qui n avait aucun Ed25519. FAUX
#: depuis la 0.3.0. ⚠ L erreur allait dans le sens de la SOUS-ESTIMATION et
#: restait une erreur : un consommateur automatique ecartait une garantie
#: reellement detenue. `does_not_establish` est desormais CALCULE sur ce que
#: la course a demontre -- 4 limites quand tout est etabli, 6 quand rien n est
#: fourni -- et il nomme l EXHAUSTIVITE, qui manquait.
#:
#: ⚠ AUCUN verdict ne change, aucun code de sortie ne change. Le champ
#: `does_not_establish` change de CONTENU : un consommateur qui comparait sa
#: liste a une constante doit la relire. Le schema du rapport,
#: `neomundi.evidence.verification-report/1`, est inchange.
#:
#: 🔴 Et 0.4.1 et non une republication de 0.4.0 : la 0.4.0 est deja sur
#: TestPyPI. Une version publiee ne se reecrit pas, meme sur un index
#: d epreuve.
#: 0.4.2 -- CORRECTIVE. La 0.4.1 a ete installee depuis l index dans un
#: environnement REELLEMENT vierge -- un `venv`, et non un `pip --target` qui
#: heritait de la `cryptography` du poste. Trois choses s y sont vues, et
#: aucune ne se voyait autrement.
#:
#: 🔴 (1) LA DERNIERE LIGNE DU MODE STRICT ANNONCAIT UN CODE QUE LE PROCESSUS
#: NE RENDAIT PAS. Quand un dossier porte A LA FOIS un FAIL et une garantie
#: requise non demontree -- le cas courant : un pack ampute, eprouve SANS
#: `--jwks` -- la sortie se terminait par « seul le code de sortie en tient
#: compte (2) » pendant que `code_de_sortie` rendait 1, parce qu un FAIL
#: l emporte toujours.
#:
#: ⚠ Ce defaut a survecu a la verification des trois branches faite en 0.4.1 :
#: elles avaient ete eprouvees AVEC `--jwks`, et le chemin favorable ne porte
#: jamais les deux etats a la fois. L epreuve qui l a trouve est celle qui n a
#: PAS fourni le trousseau. Les garanties manquantes restent NOMMEES ; c est
#: la derniere ligne qui suit desormais le code reellement rendu.
#:
#: 🔴 (2) SUR LA MEME CAUSE, DEUX LIGNES DISAIENT DEUX CHOSES. Sans
#: `cryptography`, la ligne des signatures d items nommait l extra
#: `[attestations]` -- donc QUOI INSTALLER -- et la ligne d ancrage enumerait
#: des piliers non demontres en laissant deviner. Une cause enoncee une fois
#: sur deux est une cause qu on cherche ailleurs. L ancrage nomme desormais
#: la cause premiere quand c est la bibliotheque qui manque.
#:
#: 🔴 (3) LES COMMANDES PUBLIEES PROMETTAIENT UN RESULTAT QU UN ENVIRONNEMENT
#: VIERGE NE PRODUIT PAS. Les trois surfaces -- les deux README du
#: verificateur et la page de demonstration -- annoncaient
#: `15 PASS, 0 FAIL, 2 NOT TESTED` et le code 0 apres un
#: `pip install neomundi-evidence-verify` nu. Mesure : `13 PASS, 0 FAIL,
#: 4 NOT TESTED`, code 2. Rien n etait casse et rien ne mentait dans l outil ;
#: c est la DOCUMENTATION qui omettait `[attestations]`. Les trois surfaces le
#: nomment, et publient le chiffre reel sans lui.
#:
#: ⚠ AUCUN verdict ne change, aucun code de sortie ne change, aucune option
#: n est ajoutee. Deux details de ligne changent de TEXTE : la derniere ligne
#: du mode strict quand un FAIL coexiste avec une garantie manquante, et le
#: detail de la ligne d ancrage quand `cryptography` est absente.
#:
#: 🟢 Et deux garde-fous permanents entrent avec cette version, parce que les
#: trois defauts ci-dessus etaient chacun invisible a une suite verte :
#: `tests/planchers.py` -- un controle ne peut plus passer au vert par
#: SUPPRESSION de son epreuve : chaque suite a un plancher de cas, mesure, et
#: la supprimer fait rougir le compte ; et `tests/test_options_documentees.py`
#: -- toute option citee par une surface publique doit exister dans l outil
#: reellement DISTRIBUE, et toute surface qui publie une commande de signature
#: doit nommer l extra dont elle depend.
__version__ = "0.4.2"

#: Version du corpus de conformite dont les verificateurs embarques sont
#: issus, et revision du protocole qu ils implementent. Ce sont les deux
#: chiffres a citer : la version du paquet ne dit rien du contrat.
VERSION_DU_CORPUS = "1.3.0"
REVISION_DU_PROTOCOLE = "1.0.0-rc.1"
