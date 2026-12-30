#!/usr/bin/env python3
"""La prose du Space, en anglais et en francais -- et rien d autre.

🔴 CE QUE CE FICHIER NE PORTE JAMAIS
------------------------------------

Aucun verdict, aucun decompte, aucun code de sortie, aucune empreinte. Tout
chiffre affiche par le Space vient d un appel REEL au verificateur, joue au
moment ou le lecteur clique. Un nombre ecrit ici serait une mesure recopiee,
donc une mesure perimee le jour ou le corpus bouge --
`tests/test_space_evidence_lab.py` refuse qu il en apparaisse un.

⚠ `commandes()`, en bas de ce fichier, est la seule fonction qui produise des
chiffres : les versions et le commit. Elle les LIT dans `PINNED.json` et n en
ecrit aucun. C est delibere -- les commandes que le Space publie doivent etre
celles qu il joue, et deux sources pour un meme numero finissent toujours par
diverger.

Les etats `PASS`, `FAIL` et `NOT TESTED` ne sont pas traduits : ce sont des
termes du contrat, pas de la prose. Meme regle que `verifier/i18n.py`.
"""

from __future__ import annotations

LANGUES = ("en", "fr")

TEXTES: dict[str, dict[str, str]] = {
    "en": {
        "langue": "Language",
        "titre": "NeoMundi AI Evidence Lab",
        "accroche": (
            "## AI benchmarks tell you how models perform. "
            "But can you verify the evidence behind the results?"
        ),
        "chapeau": (
            "This page runs the **public NeoMundi Evidence verifier** — the one "
            "published on PyPI as `neomundi-evidence-verify`, installed here "
            "unchanged — on two archives taken from the frozen public conformance "
            "corpus. One is intact. In the other, a single byte was added to one "
            "member. Nothing is simulated: every line below is the verifier's own "
            "output, captured when you press the button.\n\n"
            "No account. No API key. No model runs here. Nothing you upload is kept."
        ),
        "onglet_comparer": "1 · Compare",
        "onglet_verdicts": "2 · What a verdict means",
        "onglet_votre": "3 · Your own archive",
        "onglet_reproduire": "4 · Reproduce it locally",
        "onglet_provenance": "5 · Provenance, rights, limits",

        "comparer_titre": "### Two archives, one verifier, one command",
        "comparer_intro": (
            "Both archives come from the public conformance corpus at a **pinned "
            "commit**, and both were checked against the digests the corpus itself "
            "publishes before anything ran. The difference between them is one "
            "added byte in `rapport.md`.\n\n"
            "Watch two things: the line that changes state, and the four lines that "
            "say `NOT TESTED` in **both** columns. Those four do not move, because "
            "tampering is not what they are about."
        ),
        "bouton_comparer": "Run the verifier on both archives",
        "bouton_diagnostic": "Show what this installation can do (`doctor`)",
        "strict": "Require the guarantees marked required (`--strict`)",
        "strict_aide": (
            "Changes no verdict. It changes the exit code when a guarantee marked "
            "required was not demonstrated."
        ),
        "colonne_intacte": "#### Intact archive",
        "colonne_alteree": "#### Tampered archive",
        "sortie_verbatim": "Verifier output, verbatim",
        "en_attente": "Press the button. Nothing is displayed before the verifier has run.",

        "verdicts_titre": "### Three states, and only one of them is good news",
        "verdicts_corps": (
            "| State | What it means | What it does not mean |\n"
            "|---|---|---|\n"
            "| `PASS` | The control ran, and it held. | That the recorded events "
            "happened, or that any answer was true. |\n"
            "| `FAIL` | The control ran, and it broke. The line names what diverged. | "
            "That the whole package is worthless — read which control failed. |\n"
            "| `NOT TESTED` | The control **could not be performed** here, and the line "
            "says why. | Success. It is the honest report of an absence. |\n\n"
            "#### Exit codes\n\n"
            "| Code | Meaning |\n"
            "|---|---|\n"
            "| `0` | The verifier ran; no control failed — **including controls that "
            "could not be performed**. |\n"
            "| `1` | The verifier ran; at least one control failed. |\n"
            "| `2` | The verifier ran in strict mode; a **required** guarantee was not "
            "demonstrated. No verdict changed. |\n"
            "| `3` | **No verification took place** — the embedded verifier is missing. |\n"
            "| `4` | **No verification took place** — wrong usage, missing file. |\n\n"
            "🔴 **Read the exit code, not the absence of red text.** Codes `3` and `4` "
            "exist for one reason: without them, *nothing failed* and *nothing ran* "
            "would both return `0`.\n\n"
            "#### What a passing verification still does not establish\n\n"
            "The verifier publishes this list itself, in its machine-readable report, "
            "under `does_not_establish`. The lines below are read from that report "
            "after the run — they are not written on this page."
        ),
        "verdicts_vide": (
            "Run the comparison in tab 1 first: this list is read from the verifier's "
            "own report, not stored here."
        ),

        "votre_titre": "### Verify an archive you hold",
        "votre_intro": (
            "The same command, on your file. Up to 25 MB. The archive is written to "
            "the container's temporary directory, read by the verifier, and deleted "
            "when the call returns — it is not stored, not logged and not sent "
            "anywhere.\n\n"
            "If your archive does not follow the Evidence protocol, expect the "
            "verifier to say so plainly rather than guess."
        ),
        "votre_depot": "Archive (.zip)",
        "bouton_votre": "Run the verifier on this archive",
        "votre_attente": "No archive submitted.",

        "reproduire_titre": "### Reproduce every line of this page, offline",
        "reproduire_intro": (
            "Python 3.11+, standard library only. No account, no API key, no network "
            "call once the two downloads are done. The commands below are the ones "
            "this Space runs."
        ),
        "reproduire_apres": (
            "The verifier reports in **French by default**; `--lang en` switches the "
            "prose and changes no verdict, no exit code and no digest.\n\n"
            "Two optional extras buy two specific controls — `[attestations]` for "
            "Ed25519/JWS signatures, `[timestamps]` for reading an OpenTimestamps "
            "proof tree. **This Space installs neither**, deliberately: you see the "
            "same `NOT TESTED` lines a plain `pip install` produces.\n\n"
            "**If your exit codes differ from the ones this page just printed, that "
            "is a finding.** Open an issue with the versions you ran."
        ),
        "reproduire_liens": (
            "#### Where everything lives\n\n"
            "- **Verifier and corpus** — "
            "[neomundi-evidence-gateway](https://github.com/neomundi-io/neomundi-evidence-gateway) "
            "· [verifier guide](https://github.com/neomundi-io/neomundi-evidence-gateway/blob/main/verifier/README.md) "
            "· [verification limits](https://github.com/neomundi-io/neomundi-evidence-gateway/blob/main/references/LIMITS.md)\n"
            "- **Package** — [`neomundi-evidence-verify` on PyPI](https://pypi.org/project/neomundi-evidence-verify/)\n"
            "- **Datasets** — [neomundi-research on this Hub](https://huggingface.co/neomundi-research)\n"
            "- **Observatory** — [Station](https://station.neomundi.org) "
            "· [use-case catalogue](https://station.neomundi.org/cas-usage.html)\n"
            "- **Browser demo of an Evidence Pack** — "
            "[EU AI Act demonstration](https://neomundi-io.github.io/neomundi-evidence-gateway/demo/)\n"
            "- **Platform** — [neomundi.io](https://neomundi.io) "
            "· **Research** — [neomundi.org](https://neomundi.org)\n\n"
            "#### Tell us what you find\n\n"
            "**Disagreeing with us is a contribution.** Three routes, none of which "
            "needs our permission:\n\n"
            "1. **A reproduction that fails** — open an issue on "
            "[neomundi-evidence-gateway](https://github.com/neomundi-io/neomundi-evidence-gateway/issues) "
            "with your versions and your exit codes.\n"
            "2. **A question or a critique of this page** — open a thread in the "
            "**Community** tab of this Space. It is read.\n"
            "3. **A limit we understated** — say so. A guarantee we cannot defend "
            "should be withdrawn, and we would rather you found it than nobody did.\n\n"
            "Private or bounded collaboration: [contact@neomundi.io](mailto:contact@neomundi.io)."
        ),

        "provenance_titre": "### What this page is standing on",
        "provenance_integrite": "#### Integrity of the material, checked before anything ran",
        "provenance_outil": "#### The instrument, as this container reports it",
        "provenance_droits": (
            "#### Rights, and the line this Space does not cross\n\n"
            "The **verifier** is Apache-2.0 — the package, the CLI and the six "
            "verification files it distributes. This Space's own code is published "
            "with it, under the same terms.\n\n"
            "The **conformance corpus is not redistributed here.** The repository's "
            "`NOTICE` reserves rights over `verifier/conformance/`: it may be read, "
            "run and relied upon to check our figures, and no reuse licence is "
            "granted. So this Space ships none of it. It reads the two archives at a "
            "pinned commit of the public repository at startup, verifies them against "
            "the digests the corpus itself publishes, and refuses to display any "
            "verdict if a single digest diverges. When you download the examples, you "
            "download them from GitHub, not from us.\n\n"
            "The Evidence **engine** — everything that produces and signs — is "
            "private and is not involved in anything on this page.\n\n"
            "#### What this Space is not\n\n"
            "It is not a benchmark, not a leaderboard, not a certification, and not a "
            "compliance guarantee. It runs no model and scores none. It verifies the "
            "**integrity and self-consistency of an evidence package** — and reports, "
            "in the verifier's own words, everything that remains out of reach of a "
            "local check.\n\n"
            "A `0` exit code is not a certificate. A signature establishes commitment "
            "and custody, not fact. No eIDAS qualified timestamp is claimed anywhere."
        ),
        "provenance_echec": (
            "🔴 **The material could not be established, so no verification is "
            "offered.** This is the designed behaviour: this Space has no degraded "
            "mode, because a verdict shown on bytes it cannot identify would not be a "
            "measurement.\n\nReason given:"
        ),
        "bandeau_echec": (
            "🔴 **Verification unavailable.** The pinned material could not be "
            "established. See tab 5 for the reason. No result is shown, by design."
        ),
    },

    "fr": {
        "langue": "Langue",
        "titre": "NeoMundi AI Evidence Lab",
        "accroche": (
            "## Les classements d IA disent comment un modele se comporte. "
            "Mais pouvez-vous verifier la preuve derriere le resultat ?"
        ),
        "chapeau": (
            "Cette page joue le **verificateur public NeoMundi Evidence** — celui "
            "publie sur PyPI sous le nom `neomundi-evidence-verify`, installe ici "
            "sans retouche — sur deux archives tirees du corpus public de conformite "
            "gele. L une est intacte. Dans l autre, un octet a ete ajoute a un "
            "membre. Rien n est simule : chaque ligne ci-dessous est la sortie du "
            "verificateur lui-meme, capturee au moment ou vous cliquez.\n\n"
            "Aucun compte. Aucune cle d API. Aucun modele ne tourne ici. Rien de ce "
            "que vous deposez n est conserve."
        ),
        "onglet_comparer": "1 · Comparer",
        "onglet_verdicts": "2 · Ce que dit un verdict",
        "onglet_votre": "3 · Votre propre archive",
        "onglet_reproduire": "4 · Rejouer chez vous",
        "onglet_provenance": "5 · Provenance, droits, limites",

        "comparer_titre": "### Deux archives, un verificateur, une commande",
        "comparer_intro": (
            "Les deux archives viennent du corpus public de conformite, a un **commit "
            "fige**, et toutes deux ont ete confrontees aux empreintes que le corpus "
            "publie lui-meme avant que quoi que ce soit ne tourne. Ce qui les separe "
            "est un octet ajoute dans `rapport.md`.\n\n"
            "Regardez deux choses : la ligne qui change d etat, et les quatre lignes "
            "`NOT TESTED` presentes dans les **deux** colonnes. Ces quatre-la ne "
            "bougent pas, parce que l alteration n est pas leur sujet."
        ),
        "bouton_comparer": "Jouer le verificateur sur les deux archives",
        "bouton_diagnostic": "Montrer ce que cette installation sait faire (`doctor`)",
        "strict": "Exiger les garanties marquees requises (`--strict`)",
        "strict_aide": (
            "Ne change aucun verdict. Change le code de sortie quand une garantie "
            "marquee requise n a pas ete demontree."
        ),
        "colonne_intacte": "#### Archive intacte",
        "colonne_alteree": "#### Archive alteree",
        "sortie_verbatim": "Sortie du verificateur, verbatim",
        "en_attente": "Cliquez. Rien ne s affiche avant que le verificateur n ait tourne.",

        "verdicts_titre": "### Trois etats, et un seul est une bonne nouvelle",
        "verdicts_corps": (
            "| Etat | Ce qu il dit | Ce qu il ne dit pas |\n"
            "|---|---|---|\n"
            "| `PASS` | Le controle a tourne, et il tient. | Que les evenements "
            "enregistres ont eu lieu, ni qu une reponse etait vraie. |\n"
            "| `FAIL` | Le controle a tourne, et il casse. La ligne nomme ce qui "
            "diverge. | Que tout le dossier est sans valeur — lisez QUEL controle a "
            "echoue. |\n"
            "| `NOT TESTED` | Le controle **n a pas pu etre fait** ici, et la ligne dit "
            "pourquoi. | Une reussite. C est le compte rendu honnete d une absence. |\n\n"
            "#### Codes de sortie\n\n"
            "| Code | Ce qu il signifie |\n"
            "|---|---|\n"
            "| `0` | Le verificateur a tourne ; aucun controle n a echoue — **y compris "
            "ceux qui n ont pas pu etre faits**. |\n"
            "| `1` | Le verificateur a tourne ; au moins un controle a echoue. |\n"
            "| `2` | Mode strict ; une garantie **requise** n est pas demontree. Aucun "
            "verdict n a change. |\n"
            "| `3` | **Aucune verification n a eu lieu** — le verificateur embarque est "
            "introuvable. |\n"
            "| `4` | **Aucune verification n a eu lieu** — emploi incorrect, fichier "
            "absent. |\n\n"
            "🔴 **Lisez le code de sortie, pas l absence de rouge.** Les codes `3` et "
            "`4` existent pour une raison : sans eux, « rien n a echoue » et « rien n a "
            "tourne » rendraient le meme `0`.\n\n"
            "#### Ce qu une verification reussie n etablit toujours pas\n\n"
            "Le verificateur publie cette liste lui-meme, dans son rapport lisible par "
            "machine, sous `does_not_establish`. Les lignes ci-dessous en sont lues "
            "apres l appel — elles ne sont pas ecrites sur cette page."
        ),
        "verdicts_vide": (
            "Jouez d abord la comparaison de l onglet 1 : cette liste est lue dans le "
            "rapport du verificateur, elle n est pas stockee ici."
        ),

        "votre_titre": "### Verifier une archive que vous detenez",
        "votre_intro": (
            "La meme commande, sur votre fichier. Jusqu a 25 Mo. L archive est ecrite "
            "dans le repertoire temporaire du conteneur, lue par le verificateur, puis "
            "effacee au retour de l appel — elle n est ni conservee, ni journalisee, ni "
            "transmise.\n\n"
            "Si votre archive ne suit pas le protocole Evidence, attendez-vous a ce que "
            "le verificateur le dise franchement plutot que de deviner."
        ),
        "votre_depot": "Archive (.zip)",
        "bouton_votre": "Jouer le verificateur sur cette archive",
        "votre_attente": "Aucune archive deposee.",

        "reproduire_titre": "### Rejouer chaque ligne de cette page, hors ligne",
        "reproduire_intro": (
            "Python 3.11+, bibliotheque standard seule. Aucun compte, aucune cle d API, "
            "aucun appel reseau une fois les deux telechargements faits. Les commandes "
            "ci-dessous sont celles que ce Space joue."
        ),
        "reproduire_apres": (
            "Le verificateur rapporte **en francais par defaut** ; `--lang en` change la "
            "prose et ne change aucun verdict, aucun code de sortie, aucune empreinte.\n\n"
            "Deux extras optionnels achetent deux controles precis — `[attestations]` "
            "pour les signatures Ed25519/JWS, `[timestamps]` pour lire l arbre d une "
            "preuve OpenTimestamps. **Ce Space n installe ni l un ni l autre**, a "
            "dessein : vous voyez les memes lignes `NOT TESTED` qu un `pip install` "
            "nu.\n\n"
            "**Si vos codes de sortie different de ceux que cette page vient "
            "d imprimer, c est un constat.** Ouvrez une issue avec les versions que "
            "vous avez jouees."
        ),
        "reproduire_liens": (
            "#### Ou tout cela vit\n\n"
            "- **Verificateur et corpus** — "
            "[neomundi-evidence-gateway](https://github.com/neomundi-io/neomundi-evidence-gateway) "
            "· [guide du verificateur](https://github.com/neomundi-io/neomundi-evidence-gateway/blob/main/verifier/README.fr.md) "
            "· [limites de la verification](https://github.com/neomundi-io/neomundi-evidence-gateway/blob/main/references/LIMITS.md)\n"
            "- **Paquet** — [`neomundi-evidence-verify` sur PyPI](https://pypi.org/project/neomundi-evidence-verify/)\n"
            "- **Datasets** — [neomundi-research sur ce Hub](https://huggingface.co/neomundi-research)\n"
            "- **Observatoire** — [Station](https://station.neomundi.org) "
            "· [catalogue des cas d usage](https://station.neomundi.org/cas-usage.html)\n"
            "- **Demonstration navigateur d un Evidence Pack** — "
            "[demonstration EU AI Act](https://neomundi-io.github.io/neomundi-evidence-gateway/demo/)\n"
            "- **Plateforme** — [neomundi.io](https://neomundi.io) "
            "· **Recherche** — [neomundi.org](https://neomundi.org)\n\n"
            "#### Dites-nous ce que vous trouvez\n\n"
            "**Nous contredire est une contribution.** Trois voies, dont aucune ne "
            "demande notre permission :\n\n"
            "1. **Une reproduction qui echoue** — ouvrez une issue sur "
            "[neomundi-evidence-gateway](https://github.com/neomundi-io/neomundi-evidence-gateway/issues) "
            "avec vos versions et vos codes de sortie.\n"
            "2. **Une question ou une critique de cette page** — ouvrez un fil dans "
            "l onglet **Community** de ce Space. Il est lu.\n"
            "3. **Une limite que nous avons sous-declaree** — dites-le. Une garantie que "
            "nous ne pouvons pas defendre doit etre retiree, et nous preferons que vous "
            "la trouviez plutot que personne.\n\n"
            "Collaboration privee ou cadree : [contact@neomundi.io](mailto:contact@neomundi.io)."
        ),

        "provenance_titre": "### Ce sur quoi cette page repose",
        "provenance_integrite": "#### Integrite du materiau, controlee avant tout appel",
        "provenance_outil": "#### L instrument, tel que ce conteneur le rapporte",
        "provenance_droits": (
            "#### Droits, et la ligne que ce Space ne franchit pas\n\n"
            "Le **verificateur** est sous Apache-2.0 — le paquet, la CLI et les six "
            "fichiers de verification qu il distribue. Le code propre a ce Space est "
            "publie avec lui, aux memes conditions.\n\n"
            "Le **corpus de conformite n est pas redistribue ici.** Le `NOTICE` du depot "
            "reserve les droits sur `verifier/conformance/` : il peut etre lu, joue, et "
            "servir a controler nos chiffres, et aucune licence de reutilisation n est "
            "accordee. Ce Space n en embarque donc rien. Il lit les deux archives a un "
            "commit fige du depot public au demarrage, les confronte aux empreintes que "
            "le corpus publie lui-meme, et refuse d afficher le moindre verdict si une "
            "seule empreinte diverge. Quand vous telechargez les exemples, vous les "
            "telechargez depuis GitHub, pas depuis nous.\n\n"
            "Le **moteur** Evidence — tout ce qui produit et signe — est prive, et "
            "n intervient dans rien de ce que montre cette page.\n\n"
            "#### Ce que ce Space n est pas\n\n"
            "Ni un classement, ni un palmares, ni une certification, ni une garantie de "
            "conformite. Il ne fait tourner aucun modele et n en note aucun. Il verifie "
            "l **integrite et la coherence interne d un dossier de preuve** — et il "
            "rapporte, dans les mots du verificateur, tout ce qui reste hors de portee "
            "d un controle local.\n\n"
            "Un code `0` n est pas un certificat. Une signature etablit un engagement et "
            "une garde, pas un fait. Aucune qualification eIDAS n est revendiquee nulle "
            "part."
        ),
        "provenance_echec": (
            "🔴 **Le materiau n a pas pu etre etabli : aucune verification n est donc "
            "offerte.** C est le comportement voulu : ce Space n a pas de mode degrade, "
            "parce qu un verdict affiche sur des octets qu il ne sait pas identifier ne "
            "serait pas une mesure.\n\nRaison donnee :"
        ),
        "bandeau_echec": (
            "🔴 **Verification indisponible.** Le materiau epingle n a pas pu etre "
            "etabli. La raison est dans l onglet 5. Aucun resultat n est affiche, a "
            "dessein."
        ),
    },
}


def texte(langue: str, cle: str) -> str:
    """La prose, dans `langue`. Une cle absente est une erreur, pas un vide."""
    return TEXTES[langue][cle]


def commandes(langue: str, epingle: dict) -> str:
    """Les commandes du lecteur, DERIVEES de l epinglage -- jamais recopiees.

    Le lecteur doit pouvoir coller ce bloc et obtenir ce que la page affiche.
    Chaque version et chaque chemin vient donc de `PINNED.json`, qui est aussi
    ce que le Space joue reellement.
    """
    cas = {c["key"]: c for c in epingle["cases"]}
    intact = epingle["files"][cas["intact"]["archive"]]["path"]
    altere = epingle["files"][cas["tampered"]["archive"]]["path"]
    anglais = langue == "en"
    return "\n".join([
        "```sh",
        "# the verifier, pinned to the version this Space runs" if anglais else
        "# le verificateur, epingle a la version que ce Space joue",
        "pip install neomundi-evidence-verify==%s" % epingle["verifier_version"],
        "",
        "# the corpus, pinned to the exact commit this Space reads" if anglais else
        "# le corpus, epingle au commit exact que ce Space lit",
        "git clone --depth 1 https://github.com/%s corpus" % epingle["repository"],
        "cd corpus",
        "git fetch --depth 1 origin %s" % epingle["commit"],
        "git checkout %s" % epingle["commit"],
        "",
        "# what this install can actually do, and what each absence costs"
        if anglais else
        "# ce que cette installation sait faire, et ce que chaque absence coute",
        "neomundi-evidence doctor",
        "",
        "# the intact archive" if anglais else "# l archive intacte",
        "neomundi-evidence verify --lang %s \\" % langue,
        "  %s" % intact,
        "",
        "# the same command, on the tampered archive" if anglais else
        "# la meme commande, sur l archive alteree",
        "neomundi-evidence verify --lang %s \\" % langue,
        "  %s" % altere,
        "",
        "# and the exit code is the thing to read" if anglais else
        "# et c est le code de sortie qu il faut lire",
        "echo $?",
        "```",
    ])
