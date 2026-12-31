"""Maintain the static dossier navigation. No build step or runtime dependency.

Run without arguments to check all pages. Use --write after changing the menu.
The article, footer, scripts, evidence and redirect stubs are outside the template.
"""
from __future__ import annotations

import argparse
from html import escape
from pathlib import Path

DOCS = Path(__file__).resolve().parents[1] / "docs"
FILES = {"fr": "index.fr.html", "en": "index.html", "es": "index.es.html"}
HOME = {"fr": "https://neomundi.io/fr/", "en": "https://neomundi.io/", "es": "https://neomundi.io/es/"}
CONTACT = {"fr": "contact/", "en": "contact-us/", "es": "contacto/"}
SECTIONS = (
    ("capabilities", "evaluate", "overview", "metrology", "capability-matrix", "topologies"),
    ("architecture-functional", "architecture-technical", "architecture-solution"),
    ("integrate", "quickstart", "connectors", "measure-runtime", "guarantees"),
    ("security", "evidence-coverage"),
)
EVIDENCE = ("evidence-packs", "verify")
PAGES = ("", *(slug for group in SECTIONS for slug in group), *EVIDENCE)
LABELS = {
    # French, English, Spanish. The empty slug is the dossier home.
    "": ("Présentation", "Introduction", "Presentación"),
    "title": ("Dossier entreprise", "Enterprise dossier", "Dossier de empresa"),
    "menu": ("Sommaire", "Contents", "Índice"),
    "skip": ("Accéder au contenu", "Skip to content", "Ir al contenido"),
    "crumb": ("Fil d’Ariane", "Breadcrumb", "Ruta de navegación"),
    "language": ("Langue", "Language", "Idioma"),
    "contact": ("Discuter d’un pilote", "Discuss a pilot", "Hablar de un piloto"),
    "group-capabilities": ("Évaluer NeoMundi", "Evaluate NeoMundi", "Evaluar NeoMundi"),
    "group-evaluate": ("Évaluer NeoMundi", "Evaluate NeoMundi", "Evaluar NeoMundi"),
    "capabilities": ("Capacités expliquées par l’exemple", "Capabilities explained through examples", "Capacidades explicadas con ejemplos"),
    "evaluate": ("Critères d’évaluation", "Evaluation criteria", "Criterios de evaluación"),
    "overview": ("Fonctionnement", "How it works", "Cómo funciona"),
    "metrology": ("Qualités métrologiques", "Metrological qualities", "Cualidades metrológicas"),
    "capability-matrix": ("Catalogue des capacités", "Capability catalogue", "Catálogo de capacidades"),
    "topologies": ("Architectures testées", "Tested architectures", "Arquitecturas probadas"),
    "group-architecture-functional": ("Architecture", "Architecture", "Arquitectura"),
    "architecture-functional": ("Architecture fonctionnelle", "Functional architecture", "Arquitectura funcional"),
    "architecture-technical": ("Architecture technique", "Technical architecture", "Arquitectura técnica"),
    "architecture-solution": ("Architecture de solution", "Solution architecture", "Arquitectura de solución"),
    "group-integrate": ("Intégrer NeoMundi", "Integrate NeoMundi", "Integrar NeoMundi"),
    "integrate": ("Étapes d’intégration", "Integration steps", "Etapas de integración"),
    "quickstart": ("Première mesure", "First measurement", "Primera medición"),
    "connectors": ("Connecteurs", "Connectors", "Conectores"),
    "measure-runtime": ("Mesure en production", "Production measurement", "Medición en producción"),
    "guarantees": ("Garanties et limites métrologiques", "Guarantees and metrological limits", "Garantías y límites metrológicos"),
    "group-security": ("Sécurité et données", "Security and data", "Seguridad y datos"),
    "security": ("Données et cadre juridique", "Data and legal matters", "Datos y aspectos legales"),
    "evidence-coverage": ("Couverture réglementaire", "Regulatory coverage", "Cobertura normativa"),
    "evidence": ("Pièces et vérification", "Evidence and verification", "Pruebas y verificación"),
    "evidence-packs": ("Exemple EU AI Act", "EU AI Act example", "Ejemplo del Reglamento de IA de la UE"),
    "verify": ("Vérifier une preuve", "Verify evidence", "Verificar una prueba"),
}
START, END = "<!-- dossier-nav -->", "<!-- /dossier-nav -->"


def navigation(lang: str, current: str) -> str:
    pos = ("fr", "en", "es").index(lang)
    text = {key: escape(labels[pos]) for key, labels in LABELS.items()}
    base = "../" if current else ""
    home = HOME[lang]
    dossier = base + FILES[lang]

    def link(slug: str) -> str:
        href = base + (slug + "/" if slug else "") + FILES[lang]
        active = ' aria-current="page"' if slug == current else ""
        return f'<a href="{href}"{active}>{text[slug]}</a>'

    languages = []
    for code, path in FILES.items():
        active = ' aria-current="true"' if code == lang else ""
        languages.append(
            f'<a id="lang-{code}-link" href="{path}" lang="{code}" hreflang="{code}"{active}>{code.upper()}</a>'
        )
    crumbs = [f'<a href="{home}">NeoMundi</a>']
    if current:
        crumbs.append(f'<a href="{dossier}">{text["title"]}</a>')
    crumbs.append(f'<span aria-current="page">{text[current or "title"]}</span>')
    menu = [link("")]
    for group in SECTIONS:
        opened = " open" if current in group else ""
        heading = text["group-" + group[0]]
        menu.append(f'<details{opened}><summary>{heading}</summary>')
        menu.extend("  " + link(key) for key in group)
        menu.append("</details>")
    menu.append(f'<p class="nav-label">{text["evidence"]}</p>')
    menu.extend(link(key) for key in EVIDENCE)
    links = "\n      ".join(menu)
    trail = ' <span aria-hidden="true">›</span> '.join(crumbs)
    return f'''{START}
<a class="skip" href="#content">{text["skip"]}</a>
<header>
  <div class="frame bar">
    <a class="brand" href="{home}"><img src="{base}assets/favicon.svg" width="40" height="40" alt="">NeoMundi</a>
    <a class="dossier-title" href="{dossier}">{text["title"]}</a>
    <a class="contact" href="{home}{CONTACT[lang]}?demande=preuve-audit">{text["contact"]} ↗</a>
    <nav class="bar-lang" aria-label="{text["language"]}">{" ".join(languages)}</nav>
  </div>
</header>
<nav class="frame crumb" aria-label="{text["crumb"]}">{trail}</nav>
<div class="frame layout">
  <aside>
    <button type="button" class="menu-toggle" hidden aria-controls="contents" aria-expanded="false">{text["menu"]}</button>
    <nav id="contents" aria-label="{text["menu"]}">
      <p class="nav-label">{text["menu"]}</p>
      {links}
    </nav>
  </aside>
{END}'''


def sync(write: bool = False) -> list[str]:
    stale = []
    for slug in PAGES:
        for lang, filename in FILES.items():
            path = DOCS / slug / filename
            source = path.read_text(encoding="utf-8")
            left = source.index(START)
            right = source.index(END, left) + len(END)
            wanted = navigation(lang, slug)
            if source[left:right] == wanted:
                continue
            stale.append(str(path.relative_to(DOCS)))
            if write:
                path.write_bytes((source[:left] + wanted + source[right:]).encode())
    return stale


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    changed = sync(args.write)
    for name in changed:
        print("Updated" if args.write else "Navigation differs", name)
    raise SystemExit(1 if changed and not args.write else 0)
