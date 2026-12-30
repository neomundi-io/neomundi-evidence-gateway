#!/usr/bin/env python3
"""NeoMundi AI Evidence Lab -- un banc public pour le verificateur public.

Ce Space ne verifie rien lui-meme et ne mesure rien lui-meme. Il procure
l archive, lance `neomundi-evidence` publie sur PyPI, et affiche sa sortie
VERBATIM avec son code de sortie. Tout ce que le lecteur voit a ete produit par
un appel reel, joue au moment ou il a clique.

🔴 LES TROIS REGLES QUI TIENNENT CE FICHIER
-------------------------------------------

  1. **Aucun resultat n est ecrit ici.** Pas un decompte, pas un code de
     sortie, pas une empreinte. `tests/test_space_evidence_lab.py` refuse
     qu il en apparaisse un.
  2. **Pas de mode degrade.** Si le materiau epingle n a pas pu etre etabli,
     les boutons rendent la RAISON et aucun verdict. Un verdict affiche sur
     des octets non identifies ne serait pas une mesure.
  3. **Rien n est reimplementé.** Les decomptes viennent du rapport lisible
     par machine du verificateur, jamais d une relecture de sa prose.
"""

from __future__ import annotations

import atexit
import shutil
import tempfile
from pathlib import Path

import gradio as gr

import corpus
import runner
from textes import LANGUES, commandes, texte

EPINGLE = corpus.charger_epingle()
CAS = {c["key"]: c for c in EPINGLE["cases"]}

# --------------------------------------------------------------------------- #
# Demarrage : le materiau d abord, et le droit de rien afficher sans lui        #
# --------------------------------------------------------------------------- #

_TEMPORAIRE = Path(tempfile.mkdtemp(prefix="evidence-lab-"))
atexit.register(lambda: shutil.rmtree(_TEMPORAIRE, ignore_errors=True))

ACQUISITION = corpus.acquerir(_TEMPORAIRE, EPINGLE)
DIAGNOSTIC = runner.diagnostic()


def _bloc_integrite(langue: str) -> str:
    """Le releve d integrite du demarrage, tel qu il s est passe."""
    lignes = [
        "| | |",
        "|---|---|",
        "| Repository | `%s` |" % EPINGLE["repository"],
        "| Commit | `%s` |" % EPINGLE["commit"],
        "| Corpus | `%s` |" % EPINGLE["corpus_version"],
        "| Protocol | `%s` |" % EPINGLE["protocol"],
        "| Source | `%s` |" % ACQUISITION.source,
        "",
    ]
    for etat, intitule, detail in ACQUISITION.controles:
        lignes.append("- `%s` %s — %s" % (etat, intitule, detail))
    if not ACQUISITION.ok:
        lignes.append("- `FAIL` %s" % ACQUISITION.raison)
        lignes.append("")
        lignes.append(texte(langue, "provenance_echec"))
        lignes.append("")
        lignes.append("> %s" % ACQUISITION.raison)
    if ACQUISITION.empreintes:
        lignes.append("")
        lignes.append("Digests measured at startup:" if langue == "en"
                      else "Empreintes relevees au demarrage :")
        lignes.append("")
        for nom, somme in ACQUISITION.empreintes.items():
            lignes.append("- `%s` — `%s`" % (nom, somme))
    return "\n".join(lignes)


def _bloc_outil() -> str:
    if not DIAGNOSTIC.ok:
        return "```\n%s\n```" % DIAGNOSTIC.raison
    return "```\n$ %s\n\n%s\n\nexit code: %s\n```" % (
        DIAGNOSTIC.commande, DIAGNOSTIC.sortie, DIAGNOSTIC.code)


# --------------------------------------------------------------------------- #
# Les appels                                                                    #
# --------------------------------------------------------------------------- #

def _entete(cas: dict, resultat: runner.Resultat, langue: str) -> str:
    """Le resume d un appel. Chaque valeur vient du rapport, aucune d ici."""
    fiche = EPINGLE["files"][cas["archive"]]
    lignes = [
        "**`%s`**" % cas["id"],
        "",
        "| | |",
        "|---|---|",
        "| %s | `%s` |" % ("Case family" if langue == "en" else "Famille",
                           cas["family"]),
        "| %s | `%d` |" % ("Bytes" if langue == "en" else "Octets",
                           fiche["bytes"]),
    ]
    if not resultat.ok:
        lignes += ["", "🔴 %s" % resultat.raison]
        return "\n".join(lignes)

    comptes = resultat.comptes
    if comptes:
        lignes.append("| `PASS` / `FAIL` / `NOT TESTED` | `%s` / `%s` / `%s` |" % (
            comptes.get("pass", "?"), comptes.get("fail", "?"),
            comptes.get("not_tested", "?")))
    if resultat.rapport.get("archive_sha256"):
        lignes.append("| %s | `%s` |" % (
            "Archive digest" if langue == "en" else "Empreinte de l archive",
            resultat.rapport["archive_sha256"]))
    if resultat.verdict:
        lignes.append("| `verdict` | `%s` |" % resultat.verdict)
    lignes.append("| %s | `%s` |" % (
        "Exit code" if langue == "en" else "Code de sortie", resultat.code))
    requises = resultat.rapport.get("required_not_demonstrated") or []
    if requises:
        lignes += ["", (
            "Guarantees marked **required** that were not demonstrated — these "
            "are what `--strict` turns into exit code `2`, and no verdict line "
            "changes:" if langue == "en" else
            "Garanties marquees **requises** et non demontrees — ce sont elles "
            "que `--strict` transforme en code de sortie `2`, sans qu aucune "
            "ligne de verdict ne change :"), ""]
        lignes += ["- `%s`" % r for r in requises]
        if langue == "en":
            lignes += ["", (
                "⚠ The verifier reports this field in French whatever `--lang` "
                "says. It is the verifier's own text, passed through unchanged "
                "rather than retranslated here.")]
    return "\n".join(lignes)


def _sortie(resultat: runner.Resultat) -> str:
    if not resultat.ok:
        return resultat.raison
    return "$ %s\n\n%s\n\nexit code: %s" % (
        resultat.commande, resultat.sortie, resultat.code)


def _non_etabli(resultat: runner.Resultat, langue: str) -> str:
    """Lu dans le rapport du verificateur. Jamais redige ici."""
    lignes = resultat.rapport.get("does_not_establish") or []
    if not lignes:
        return texte(langue, "verdicts_vide")
    return "\n".join("- %s" % ligne for ligne in lignes)


def comparer(langue: str, strict: bool):
    """Joue les deux cas et rend tout ce que l interface affiche."""
    if not ACQUISITION.ok:
        refus = runner.Resultat(False, "", None, {}, "", ACQUISITION.raison)
        return (
            _entete(CAS["intact"], refus, langue), _sortie(refus),
            _entete(CAS["tampered"], refus, langue), _sortie(refus),
            texte(langue, "provenance_echec") + "\n\n> " + ACQUISITION.raison,
        )

    intact = runner.verifier(
        ACQUISITION.chemin(CAS["intact"]["archive"]), langue, strict)
    altere = runner.verifier(
        ACQUISITION.chemin(CAS["tampered"]["archive"]), langue, strict)
    return (
        _entete(CAS["intact"], intact, langue), _sortie(intact),
        _entete(CAS["tampered"], altere, langue), _sortie(altere),
        _non_etabli(intact, langue),
    )


def verifier_depot(fichier, langue: str, strict: bool) -> str:
    """Le meme appel, sur l archive du lecteur. Elle n est pas conservee."""
    if not fichier:
        return texte(langue, "votre_attente")
    chemin = Path(fichier if isinstance(fichier, str) else fichier.name)
    resultat = runner.verifier(chemin, langue, strict)
    return _sortie(resultat)


# --------------------------------------------------------------------------- #
# L interface                                                                   #
# --------------------------------------------------------------------------- #

CSS = """
.contain {max-width: 1120px; margin: 0 auto;}
footer {visibility: hidden;}
"""


def construire() -> gr.Blocks:
    depart = "en"

    with gr.Blocks(title="NeoMundi AI Evidence Lab", css=CSS,
                   theme=gr.themes.Soft()) as page:
        with gr.Row():
            with gr.Column(scale=5):
                accroche = gr.Markdown(texte(depart, "accroche"))
            with gr.Column(scale=1, min_width=160):
                langue = gr.Radio(
                    choices=list(LANGUES), value=depart,
                    label=texte(depart, "langue"), interactive=True)

        chapeau = gr.Markdown(texte(depart, "chapeau"))
        bandeau = gr.Markdown(
            texte(depart, "bandeau_echec") if not ACQUISITION.ok else "",
            visible=not ACQUISITION.ok)

        strict = gr.Checkbox(
            value=False, label=texte(depart, "strict"),
            info=texte(depart, "strict_aide"))

        with gr.Tabs():
            with gr.Tab(texte(depart, "onglet_comparer")) as onglet1:
                comparer_titre = gr.Markdown(texte(depart, "comparer_titre"))
                comparer_intro = gr.Markdown(texte(depart, "comparer_intro"))
                bouton = gr.Button(texte(depart, "bouton_comparer"),
                                   variant="primary")
                with gr.Row():
                    with gr.Column():
                        col_intacte = gr.Markdown(texte(depart, "colonne_intacte"))
                        entete_intacte = gr.Markdown("")
                        sortie_intacte = gr.Code(
                            value=texte(depart, "en_attente"),
                            label=texte(depart, "sortie_verbatim"),
                            lines=28, interactive=False, wrap_lines=True)
                    with gr.Column():
                        col_alteree = gr.Markdown(texte(depart, "colonne_alteree"))
                        entete_alteree = gr.Markdown("")
                        sortie_alteree = gr.Code(
                            value=texte(depart, "en_attente"),
                            label=texte(depart, "sortie_verbatim"),
                            lines=28, interactive=False, wrap_lines=True)

            with gr.Tab(texte(depart, "onglet_verdicts")) as onglet2:
                verdicts_titre = gr.Markdown(texte(depart, "verdicts_titre"))
                verdicts_corps = gr.Markdown(texte(depart, "verdicts_corps"))
                non_etabli = gr.Markdown(texte(depart, "verdicts_vide"))

            with gr.Tab(texte(depart, "onglet_votre")) as onglet3:
                votre_titre = gr.Markdown(texte(depart, "votre_titre"))
                votre_intro = gr.Markdown(texte(depart, "votre_intro"))
                depot = gr.File(label=texte(depart, "votre_depot"),
                                file_types=[".zip"], type="filepath")
                bouton_votre = gr.Button(texte(depart, "bouton_votre"))
                sortie_votre = gr.Code(
                    value=texte(depart, "votre_attente"),
                    label=texte(depart, "sortie_verbatim"),
                    lines=28, interactive=False, wrap_lines=True)

            with gr.Tab(texte(depart, "onglet_reproduire")) as onglet4:
                reproduire_titre = gr.Markdown(texte(depart, "reproduire_titre"))
                reproduire_intro = gr.Markdown(texte(depart, "reproduire_intro"))
                bloc_commandes = gr.Markdown(commandes(depart, EPINGLE))
                reproduire_apres = gr.Markdown(texte(depart, "reproduire_apres"))
                reproduire_liens = gr.Markdown(texte(depart, "reproduire_liens"))

            with gr.Tab(texte(depart, "onglet_provenance")) as onglet5:
                provenance_titre = gr.Markdown(texte(depart, "provenance_titre"))
                provenance_integrite = gr.Markdown(
                    texte(depart, "provenance_integrite"))
                integrite = gr.Markdown(_bloc_integrite(depart))
                provenance_outil = gr.Markdown(texte(depart, "provenance_outil"))
                outil = gr.Markdown(_bloc_outil())
                provenance_droits = gr.Markdown(texte(depart, "provenance_droits"))

        bouton.click(
            comparer, inputs=[langue, strict],
            outputs=[entete_intacte, sortie_intacte,
                     entete_alteree, sortie_alteree, non_etabli])
        bouton_votre.click(
            verifier_depot, inputs=[depot, langue, strict],
            outputs=[sortie_votre])

        def basculer(nouvelle: str):
            t = lambda cle: texte(nouvelle, cle)
            return (
                gr.update(value=t("accroche")),
                gr.update(label=t("langue")),
                gr.update(value=t("chapeau")),
                gr.update(value=t("bandeau_echec") if not ACQUISITION.ok else "",
                          visible=not ACQUISITION.ok),
                gr.update(label=t("strict"), info=t("strict_aide")),
                gr.update(label=t("onglet_comparer")),
                gr.update(value=t("comparer_titre")),
                gr.update(value=t("comparer_intro")),
                gr.update(value=t("bouton_comparer")),
                gr.update(value=t("colonne_intacte")),
                gr.update(label=t("sortie_verbatim")),
                gr.update(value=t("colonne_alteree")),
                gr.update(label=t("sortie_verbatim")),
                gr.update(label=t("onglet_verdicts")),
                gr.update(value=t("verdicts_titre")),
                gr.update(value=t("verdicts_corps")),
                gr.update(label=t("onglet_votre")),
                gr.update(value=t("votre_titre")),
                gr.update(value=t("votre_intro")),
                gr.update(label=t("votre_depot")),
                gr.update(value=t("bouton_votre")),
                gr.update(label=t("sortie_verbatim")),
                gr.update(label=t("onglet_reproduire")),
                gr.update(value=t("reproduire_titre")),
                gr.update(value=t("reproduire_intro")),
                gr.update(value=commandes(nouvelle, EPINGLE)),
                gr.update(value=t("reproduire_apres")),
                gr.update(value=t("reproduire_liens")),
                gr.update(label=t("onglet_provenance")),
                gr.update(value=t("provenance_titre")),
                gr.update(value=t("provenance_integrite")),
                gr.update(value=_bloc_integrite(nouvelle)),
                gr.update(value=t("provenance_outil")),
                gr.update(value=t("provenance_droits")),
            )

        langue.change(
            basculer, inputs=[langue],
            outputs=[accroche, langue, chapeau, bandeau, strict,
                     onglet1, comparer_titre, comparer_intro, bouton,
                     col_intacte, sortie_intacte, col_alteree, sortie_alteree,
                     onglet2, verdicts_titre, verdicts_corps,
                     onglet3, votre_titre, votre_intro, depot, bouton_votre,
                     sortie_votre,
                     onglet4, reproduire_titre, reproduire_intro, bloc_commandes,
                     reproduire_apres, reproduire_liens,
                     onglet5, provenance_titre, provenance_integrite,
                     integrite, provenance_outil, provenance_droits])

    return page


if __name__ == "__main__":
    construire().launch()
