#!/usr/bin/env node
/** Build the Evidence Gateway as one readable dossier with one guided example.
 * Static HTML is edited deliberately: comprehension must not depend on JS.
 */
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const docs = path.join(root, 'docs');

const copy = {
  en: {
    labels: ['What you will discover', 'Why it matters', 'At the end, you will know', 'Who this is for'],
    nav: ['Dossier', 'Guided example', 'Capabilities', 'Coverage', 'Evidence Pack', 'Verify'],
    routes: ['index.html', 'demo/index.html', 'capability-matrix/', 'evidence-coverage/', 'evidence-packs/', 'verify/'],
  },
  fr: {
    labels: ['Ce que vous allez découvrir', 'Pourquoi c’est utile', 'À la fin, vous saurez', 'Pour qui'],
    nav: ['Le dossier', 'Exemple guidé', 'Capacités', 'Couverture', 'Evidence Pack', 'Vérifier'],
    routes: ['index.fr.html', 'demo/index.fr.html', 'capability-matrix/index.fr.html', 'evidence-coverage/index.fr.html', 'evidence-packs/index.fr.html', 'verify/index.fr.html'],
  },
  es: {
    labels: ['Lo que va a descubrir', 'Por qué es útil', 'Al final, sabrá', 'Para quién'],
    nav: ['El dossier', 'Ejemplo guiado (EN)', 'Capacidades', 'Cobertura', 'Evidence Pack', 'Verificar'],
    routes: ['index.es.html', 'demo/index.html', 'capability-matrix/index.es.html', 'evidence-coverage/index.es.html', 'evidence-packs/index.es.html', 'verify/index.es.html'],
  },
};

const guides = {
  root: {
    fr: ['Comment NeoMundi transforme des mesures observées en preuves techniques examinables pour le EU AI Act.', 'Vous disposez d’une seule adresse à transmettre, puis d’un parcours qui va de l’exemple simple aux détails techniques.', 'Expliquer le rôle de NeoMundi, ouvrir un exemple complet et trouver le niveau de détail adapté à votre interlocuteur.', 'Toute personne qui découvre le sujet, décideur, audit, DSI et CTO.'],
    en: ['How NeoMundi turns observed measurements into reviewable technical evidence for the EU AI Act.', 'You get one address to share and a path from a simple example to technical depth.', 'Explain NeoMundi’s role, open a complete example and find the right level of detail for your audience.', 'First-time readers, decision-makers, audit teams, CIOs and CTOs.'],
    es: ['Cómo NeoMundi transforma mediciones observadas en pruebas técnicas examinables para el EU AI Act.', 'Dispone de una sola dirección para compartir y de un recorrido desde un ejemplo sencillo hasta el detalle técnico.', 'Explicar el papel de NeoMundi, abrir un ejemplo completo y encontrar el nivel de detalle adecuado.', 'Personas que descubren el tema, responsables de decisión, auditoría, DSI y CTO.'],
  },
  overview: {
    fr: ['La chaîne complète : observation, mesure, dossier de preuves et vérification.', 'Elle permet de situer chaque composant avant d’entrer dans les détails.', 'Raconter simplement comment une interaction d’IA devient une preuve technique examinable.', 'Profane, décideur, DSI et CTO.'],
    en: ['The complete chain: observation, measurement, Evidence Pack and verification.', 'It locates every component before technical detail begins.', 'Explain how an AI interaction becomes reviewable technical evidence.', 'First-time reader, decision-maker, CIO and CTO.'],
    es: ['La cadena completa: observación, medición, dossier de pruebas y verificación.', 'Permite situar cada componente antes de entrar en los detalles.', 'Explicar cómo una interacción de IA se convierte en una prueba técnica examinable.', 'Principiante, responsable de decisión, DSI y CTO.'],
  },
  'capability-matrix': {
    fr: ['Ce que NeoMundi sait réellement produire, comment chaque capacité est qualifiée et quelles limites restent visibles.', 'Elle sépare une capacité démontrée d’une simple affirmation.', 'Identifier les capacités utilisables, leur niveau de preuve et leurs limites.', 'Décideur, audit, DSI et CTO.'],
    en: ['What NeoMundi can actually produce, how each capability is qualified and which limits remain visible.', 'It separates a demonstrated capability from a claim.', 'Identify usable capabilities, their evidence level and their limits.', 'Decision-maker, audit, CIO and CTO.'],
    es: ['Lo que NeoMundi puede producir realmente, cómo se califica cada capacidad y qué límites siguen visibles.', 'Separa una capacidad demostrada de una simple afirmación.', 'Identificar capacidades utilizables, su nivel de prueba y sus límites.', 'Responsable de decisión, auditoría, DSI y CTO.'],
  },
  topologies: {
    fr: ['Les configurations techniques dans lesquelles NeoMundi a été éprouvé.', 'Vous voyez immédiatement si votre architecture ressemble à une configuration déjà qualifiée.', 'Repérer la topologie la plus proche de votre environnement et son niveau de preuve.', 'DSI, CTO et équipes d’intégration.'],
    en: ['The technical configurations in which NeoMundi has been exercised.', 'You can see whether your architecture resembles an already-qualified setup.', 'Find the topology closest to your environment and its evidence level.', 'CIO, CTO and integration teams.'],
    es: ['Las configuraciones técnicas en las que NeoMundi ha sido probado.', 'Permite ver si su arquitectura se parece a una configuración ya calificada.', 'Encontrar la topología más cercana a su entorno y su nivel de prueba.', 'DSI, CTO y equipos de integración.'],
  },
  'evidence-coverage': {
    fr: ['La lecture des 113 articles et la contribution technique exacte de NeoMundi.', 'Elle évite de confondre preuve technique, couverture partielle et conformité juridique.', 'Expliquer les 10 contributions sur 113, les preuves disponibles et les limites structurelles.', 'Profane, décideur, audit et juridique — avec revue juridique distincte.'],
    en: ['The review of all 113 articles and NeoMundi’s exact technical contribution.', 'It prevents technical evidence, partial coverage and legal compliance from being confused.', 'Explain the 10 contributions out of 113, available evidence and structural limits.', 'First-time reader, decision-maker, audit and legal teams — with separate legal review.'],
    es: ['La lectura de los 113 artículos y la contribución técnica exacta de NeoMundi.', 'Evita confundir prueba técnica, cobertura parcial y conformidad jurídica.', 'Explicar las 10 contribuciones de 113, las pruebas disponibles y los límites estructurales.', 'Principiante, responsable de decisión, auditoría y jurídico — con revisión jurídica separada.'],
  },
  'evidence-packs': {
    fr: ['Le contenu concret d’un Evidence Pack : fichiers, rapports, manifeste et éléments vérifiables.', 'Vous voyez l’objet livré, pas une promesse commerciale.', 'Savoir ce qui peut être téléchargé, examiné et transmis à un tiers.', 'Profane, décideur, audit, DSI et CTO.'],
    en: ['The concrete contents of an Evidence Pack: files, reports, manifest and verifiable elements.', 'You see the delivered object, not a marketing promise.', 'Know what can be downloaded, reviewed and shared with a third party.', 'First-time reader, decision-maker, audit, CIO and CTO.'],
    es: ['El contenido concreto de un Evidence Pack: archivos, informes, manifiesto y elementos verificables.', 'Muestra el objeto entregado, no una promesa comercial.', 'Saber qué puede descargarse, examinarse y transmitirse a un tercero.', 'Principiante, responsable de decisión, auditoría, DSI y CTO.'],
  },
  verify: {
    fr: ['Comment contrôler l’intégrité, l’authenticité et la cohérence interne d’une preuve.', 'Une preuve utile doit pouvoir être examinée sans faire confiance à NeoMundi sur parole.', 'Rejouer les contrôles et comprendre exactement ce qu’un résultat “vérifié” signifie.', 'Audit, sécurité, DSI et CTO.'],
    en: ['How to check the integrity, authenticity and internal consistency of evidence.', 'Useful evidence must be reviewable without taking NeoMundi at its word.', 'Replay the checks and understand exactly what “verified” means.', 'Audit, security, CIO and CTO.'],
    es: ['Cómo controlar la integridad, autenticidad y coherencia interna de una prueba.', 'Una prueba útil debe poder examinarse sin confiar ciegamente en NeoMundi.', 'Repetir los controles y entender exactamente qué significa “verificado”.', 'Auditoría, seguridad, DSI y CTO.'],
  },
  'measure-runtime': {
    fr: ['Ce qui est observé pendant le fonctionnement réel d’un système d’IA.', 'La preuve dépend de données mesurées dans un périmètre et une période explicites.', 'Distinguer une mesure de production d’une démonstration ou d’une affirmation.', 'DSI, CTO, exploitation et équipes IA.'],
    en: ['What is observed while an AI system is actually running.', 'Evidence depends on measurements taken within an explicit scope and period.', 'Distinguish production measurement from a demo or a claim.', 'CIO, CTO, operations and AI teams.'],
    es: ['Lo que se observa durante el funcionamiento real de un sistema de IA.', 'La prueba depende de mediciones realizadas en un perímetro y un periodo explícitos.', 'Distinguir una medición de producción de una demo o una afirmación.', 'DSI, CTO, operaciones y equipos de IA.'],
  },
  connectors: {
    fr: ['Les points d’intégration disponibles avec votre pile IA existante.', 'Vous pouvez commencer sans remplacer vos modèles, outils ou fournisseurs.', 'Choisir le point d’accroche adapté et connaître son niveau de maturité.', 'DSI, CTO et équipes d’intégration.'],
    en: ['The available integration points for your existing AI stack.', 'You can start without replacing your models, tools or providers.', 'Choose the right hook and understand its maturity level.', 'CIO, CTO and integration teams.'],
    es: ['Los puntos de integración disponibles para su pila de IA actual.', 'Puede empezar sin reemplazar modelos, herramientas o proveedores.', 'Elegir el punto de conexión adecuado y conocer su nivel de madurez.', 'DSI, CTO y equipos de integración.'],
  },
  quickstart: {
    fr: ['Le chemin le plus court pour connecter une source, produire une mesure et vérifier le résultat.', 'Il transforme la documentation en une première exécution ordonnée.', 'Réaliser un premier parcours sans devoir comprendre toute l’architecture.', 'Équipe technique, développeur, DSI et CTO.'],
    en: ['The shortest path to connect a source, produce a measurement and verify the result.', 'It turns the documentation into an ordered first run.', 'Complete a first journey without understanding the whole architecture.', 'Technical team, developer, CIO and CTO.'],
    es: ['El camino más corto para conectar una fuente, producir una medición y verificar el resultado.', 'Convierte la documentación en una primera ejecución ordenada.', 'Completar un primer recorrido sin comprender toda la arquitectura.', 'Equipo técnico, desarrollador, DSI y CTO.'],
  },
};

function guide(lang, values) {
  return `<!-- READER_GUIDE_START --><div class="reader-guide" aria-label="${copy[lang].labels[0]}">${values.map((value, i) => `<div><span>${copy[lang].labels[i]}</span><p>${value}</p></div>`).join('')}</div><!-- READER_GUIDE_END -->`;
}

function language(file) {
  return file.endsWith('.fr.html') ? 'fr' : file.endsWith('.es.html') ? 'es' : 'en';
}

function hubNav(lang, depth) {
  const prefix = depth ? '../' : '';
  const links = copy[lang].nav.map((label, i) => `<a href="${prefix}${copy[lang].routes[i]}">${label}</a>`).join('\n      ');
  const current = lang === 'en'
    ? `<a href="index.html" class="on" aria-current="true">EN</a> · <a href="index.fr.html" id="lang-fr-link">FR</a> · <a href="index.es.html" id="lang-es-link">ES</a>`
    : lang === 'fr'
      ? `<a href="index.html" id="lang-en-link">EN</a> · <a href="index.fr.html" class="on" aria-current="true">FR</a> · <a href="index.es.html" id="lang-es-link">ES</a>`
      : `<a href="index.html" id="lang-en-link">EN</a> · <a href="index.fr.html" id="lang-fr-link">FR</a> · <a href="index.es.html" class="on" aria-current="true">ES</a>`;
  return `<nav>\n      ${links}\n      <span class="bar-lang">${current}</span>\n    </nav>`;
}

const journey = {
  fr: `<section class="tight dossier-journey" style="border-top:none;padding-top:0">
    <div class="sec-head"><div class="kicker">Un dossier, un parcours</div><h2>Commencez simplement. Approfondissez seulement si nécessaire.</h2><p>Le même dossier sert à comprendre, décider, vérifier et intégrer. Chaque chapitre annonce ce qu’il apporte avant d’entrer dans le détail.</p></div>
    <ol class="journey-list">
      <li><a href="demo/index.fr.html"><b>Voir un exemple complet</b><span>Suivez une sortie d’IA, de la mesure jusqu’au dossier vérifiable. C’est le meilleur point de départ si vous découvrez NeoMundi.</span><em>Pour tous</em></a></li>
      <li><a href="overview/index.fr.html"><b>Comprendre la chaîne de preuve</b><span>Voyez comment observation, mesure, Evidence Pack et vérification s’enchaînent.</span><em>Profane · Décideur · DSI · CTO</em></a></li>
      <li><a href="capability-matrix/index.fr.html"><b>Examiner ce que NeoMundi sait réellement faire</b><span>Chaque capacité est reliée à son niveau de qualification et à ses limites.</span><em>Décideur · Audit · DSI · CTO</em></a></li>
      <li><a href="evidence-coverage/index.fr.html"><b>Comprendre la contribution au EU AI Act</b><span>Les 113 articles, les 10 contributions techniques et les limites, sans confusion avec la conformité juridique.</span><em>Décideur · Audit · Juridique</em></a></li>
      <li><a href="evidence-packs/index.fr.html"><b>Ouvrir le dossier de preuves</b><span>Consultez les rapports, fichiers, manifestes et téléchargements réellement disponibles.</span><em>Pour tous</em></a></li>
      <li><a href="verify/index.fr.html"><b>Vérifier indépendamment</b><span>Contrôlez l’intégrité et l’authenticité sans compte et sans clé.</span><em>Audit · Sécurité · DSI · CTO</em></a></li>
    </ol>
    <div class="sec-head technical-depth"><div class="kicker">Pour aller plus loin</div><h2>La profondeur technique, quand vous en avez besoin.</h2><p>Ces annexes ne sont pas nécessaires pour comprendre le dossier. Elles documentent l’intégration, l’exploitation et les architectures qualifiées.</p></div>
    <div class="depth-links"><a href="topologies/index.fr.html">Topologies qualifiées</a><a href="measure-runtime/index.fr.html">Mesure en production</a><a href="connectors/index.fr.html">Connecteurs</a><a href="quickstart/index.fr.html">Première intégration</a></div>
  </section>`,
  en: `<section class="tight dossier-journey" style="border-top:none;padding-top:0"><div class="sec-head"><div class="kicker">One dossier, one path</div><h2>Start simply. Go deeper only when needed.</h2><p>The same dossier supports understanding, decision, verification and integration. Every chapter states its purpose before the detail.</p></div><ol class="journey-list"><li><a href="demo/index.html"><b>See a complete example</b><span>Follow one AI output from measurement to a verifiable dossier. Start here if NeoMundi is new to you.</span><em>For everyone</em></a></li><li><a href="overview/"><b>Understand the evidence chain</b><span>See how observation, measurement, Evidence Pack and verification connect.</span><em>First-time reader · Decision-maker · CIO · CTO</em></a></li><li><a href="capability-matrix/"><b>Review what NeoMundi can actually do</b><span>Each capability is tied to its qualification level and limits.</span><em>Decision-maker · Audit · CIO · CTO</em></a></li><li><a href="evidence-coverage/"><b>Understand the EU AI Act contribution</b><span>All 113 articles, 10 technical contributions and the limits, without confusing them with legal compliance.</span><em>Decision-maker · Audit · Legal</em></a></li><li><a href="evidence-packs/"><b>Open the evidence dossier</b><span>Review the reports, files, manifests and downloads that actually exist.</span><em>For everyone</em></a></li><li><a href="verify/"><b>Verify independently</b><span>Check integrity and authenticity without an account or key.</span><em>Audit · Security · CIO · CTO</em></a></li></ol><div class="sec-head technical-depth"><div class="kicker">Go deeper</div><h2>Technical depth, when you need it.</h2><p>These appendices are not required to understand the dossier. They document integration, operations and qualified architectures.</p></div><div class="depth-links"><a href="topologies/">Qualified topologies</a><a href="measure-runtime/">Runtime measurement</a><a href="connectors/">Connectors</a><a href="quickstart/">First integration</a></div></section>`,
  es: `<section class="tight dossier-journey" style="border-top:none;padding-top:0"><div class="sec-head"><div class="kicker">Un dossier, un recorrido</div><h2>Empiece de forma sencilla. Profundice solo cuando sea necesario.</h2><p>El mismo dossier sirve para comprender, decidir, verificar e integrar. Cada capítulo anuncia su objetivo antes del detalle.</p></div><ol class="journey-list"><li><a href="demo/index.html"><b>Ver un ejemplo completo (EN)</b><span>Siga una salida de IA desde la medición hasta un dossier verificable.</span><em>Para todos</em></a></li><li><a href="overview/index.es.html"><b>Comprender la cadena de prueba</b><span>Vea cómo se conectan observación, medición, Evidence Pack y verificación.</span><em>Principiante · Decisión · DSI · CTO</em></a></li><li><a href="capability-matrix/index.es.html"><b>Examinar lo que NeoMundi puede hacer realmente</b><span>Cada capacidad está vinculada a su nivel de calificación y a sus límites.</span><em>Decisión · Auditoría · DSI · CTO</em></a></li><li><a href="evidence-coverage/index.es.html"><b>Comprender la contribución al EU AI Act</b><span>Los 113 artículos, las 10 contribuciones técnicas y los límites, sin confundirlos con la conformidad jurídica.</span><em>Decisión · Auditoría · Jurídico</em></a></li><li><a href="evidence-packs/index.es.html"><b>Abrir el dossier de pruebas</b><span>Consulte los informes, archivos, manifiestos y descargas existentes.</span><em>Para todos</em></a></li><li><a href="verify/index.es.html"><b>Verificar de forma independiente</b><span>Controle integridad y autenticidad sin cuenta ni clave.</span><em>Auditoría · Seguridad · DSI · CTO</em></a></li></ol><div class="sec-head technical-depth"><div class="kicker">Para profundizar</div><h2>La profundidad técnica, cuando la necesite.</h2><p>Estos anexos no son necesarios para comprender el dossier. Documentan integración, explotación y arquitecturas calificadas.</p></div><div class="depth-links"><a href="topologies/index.es.html">Topologías calificadas</a><a href="measure-runtime/index.es.html">Medición en producción</a><a href="connectors/index.es.html">Conectores</a><a href="quickstart/index.es.html">Primera integración</a></div></section>`,
};
const heroDemo = {
  fr: '<!-- HERO_DEMO_START --><div class="hero-demo"><p><b>Découvrir avec un exemple concret</b>Suivez une sortie d’IA, de sa mesure jusqu’à son dossier de preuves vérifiable.</p><a href="demo/index.fr.html">Ouvrir la démonstration guidée</a></div><!-- HERO_DEMO_END -->',
  en: '<!-- HERO_DEMO_START --><div class="hero-demo"><p><b>Start with a concrete example</b>Follow one AI output from measurement to its verifiable Evidence Pack.</p><a href="demo/index.html">Open the guided demonstration</a></div><!-- HERO_DEMO_END -->',
  es: '<!-- HERO_DEMO_START --><div class="hero-demo"><p><b>Empiece con un ejemplo concreto</b>Siga una salida de IA desde la medición hasta su dossier de pruebas verificable.</p><a href="demo/index.html">Abrir la demostración guiada (EN)</a></div><!-- HERO_DEMO_END -->',
};

const cssPath = path.join(docs, 'assets', 'site.css');
let css = fs.readFileSync(cssPath, 'utf8');
const cssBlock = `/* READABLE_DOSSIER_START */
.reader-guide{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px;margin:20px 0 24px;max-width:920px}
.reader-guide>div{background:var(--surface);border:1px solid var(--line);border-radius:10px;padding:14px 16px}
.reader-guide span{display:block;color:var(--accent-soft);font-size:.68rem;font-weight:800;letter-spacing:.09em;text-transform:uppercase;margin-bottom:4px}
.reader-guide p{margin:0;color:var(--ink-2);font-size:.92rem;line-height:1.5}
.hero-demo{display:flex;align-items:center;justify-content:space-between;gap:22px;background:var(--accent-dim);border:1px solid rgba(255,122,26,.36);border-radius:12px;padding:18px 20px;margin:18px 0 20px;max-width:920px}
.hero-demo p{margin:0;color:var(--ink-2)}
.hero-demo b{display:block;color:var(--ink);font-size:1.05rem;margin-bottom:3px}
.hero-demo a{flex:0 0 auto;background:var(--accent);border-radius:8px;color:#1A0C02;font-weight:800;text-decoration:none;padding:11px 16px}
.hero-demo a:hover{background:var(--accent-soft);color:#1A0C02}
.journey-list{list-style:none;padding:0;margin:0;display:grid;gap:12px;counter-reset:chapter}
.journey-list li{counter-increment:chapter}
.journey-list a{display:grid;grid-template-columns:minmax(210px,.8fr) minmax(280px,1.5fr) auto;gap:20px;align-items:center;background:var(--surface);border:1px solid var(--line);border-radius:12px;padding:20px;text-decoration:none;color:var(--ink)}
.journey-list a:hover{border-color:var(--accent)}
.journey-list b:before{content:counter(chapter) ". ";color:var(--accent)}
.journey-list span{color:var(--ink-2)}
.journey-list em{color:var(--muted);font-size:.75rem;font-style:normal;text-align:right}
.technical-depth{margin-top:48px}
.depth-links{display:flex;gap:10px;flex-wrap:wrap}
.depth-links a{background:var(--surface);border:1px solid var(--line);border-radius:999px;padding:9px 14px;text-decoration:none;color:var(--ink-2)}
.depth-links a:hover{border-color:var(--accent);color:var(--accent-soft)}
.section-explainer{background:rgba(255,122,26,.07);border-left:3px solid var(--accent);padding:14px 18px;margin:0 0 28px;color:var(--ink-2)}
.section-explainer p{margin:0 0 6px}.section-explainer p:last-child{margin:0}.section-explainer b{color:var(--ink)}
.section-explainer .audience{color:var(--accent-soft);font-size:.76rem;font-weight:700;text-transform:uppercase;letter-spacing:.06em}
@media(max-width:760px){.reader-guide{grid-template-columns:1fr}.hero-demo{align-items:flex-start;flex-direction:column}.hero-demo a{width:100%;text-align:center}.journey-list a{grid-template-columns:1fr;gap:8px}.journey-list em{text-align:left}}
/* READABLE_DOSSIER_END */`;
css = css.replace(/\/\* READABLE_DOSSIER_START \*\/[\s\S]*?\/\* READABLE_DOSSIER_END \*\//, '').trimEnd() + `\n\n${cssBlock}\n`;
fs.writeFileSync(cssPath, css, 'utf8');

for (const dir of Object.keys(guides).filter((key) => key !== 'root')) {
  for (const file of fs.readdirSync(path.join(docs, dir)).filter((name) => /^index(?:\.(?:fr|es))?\.html$/.test(name))) {
    const lang = language(file);
    const target = path.join(docs, dir, file);
    let html = fs.readFileSync(target, 'utf8');
    html = html.replace(/<nav>[\s\S]*?<\/nav>/, hubNav(lang, 1));
    html = html.replace(/\s*(?:<!-- READER_GUIDE_START -->)?<div class="reader-guide"[\s\S]*?(?:<!-- READER_GUIDE_END -->)?(?=\s*<p class="lede)/, '');
    html = html.replace(/(<h1[^>]*>[\s\S]*?<\/h1>)/, `$1\n    ${guide(lang, guides[dir][lang])}`);
    html = html.replace(/[ \t]+$/gm, '');
    fs.writeFileSync(target, html, 'utf8');
  }
}

for (const file of ['index.html', 'index.fr.html', 'index.es.html']) {
  const lang = language(file);
  const target = path.join(docs, file);
  let html = fs.readFileSync(target, 'utf8');
  html = html.replace(/<title>.*?<\/title>/, `<title>${lang === 'fr' ? 'Dossier EU AI Act — NeoMundi' : lang === 'es' ? 'Dossier EU AI Act — NeoMundi' : 'EU AI Act Evidence Dossier — NeoMundi'}</title>`);
  html = html.replace(/<nav>[\s\S]*?<\/nav>/, hubNav(lang, 0));
  html = html.replace(/\s*(?:<!-- READER_GUIDE_START -->)?<div class="reader-guide"[\s\S]*?(?:<!-- READER_GUIDE_END -->)?(?=\s*<p class="lede)/, '');
  html = html.replace(/(<h1[^>]*>)[\s\S]*?(<\/h1>)/, `$1${lang === 'fr' ? 'Le dossier de preuves techniques EU AI Act' : lang === 'es' ? 'El dossier de pruebas técnicas EU AI Act' : 'The EU AI Act technical evidence dossier'}$2`);
  html = html.replace(/<!-- HERO_DEMO_START -->[\s\S]*?<!-- HERO_DEMO_END -->/, '');
  html = html.replace(/(<h1[^>]*>[\s\S]*?<\/h1>)/, `$1\n    ${heroDemo[lang]}\n    ${guide(lang, guides.root[lang])}`);
  html = html.replace(/<section class="tight"[\s\S]*?<\/section>/, journey[lang]);
  html = html.replace(/[ \t]+$/gm, '');
  fs.writeFileSync(target, html, 'utf8');
}

const demoGuides = {
  fr: ['Un exemple réel, suivi de la connexion jusqu’à la vérification du dossier de preuves.', 'Il rend concret le rôle de NeoMundi avant de présenter l’architecture et les tableaux détaillés.', 'Expliquer ce qui est mesuré, ce qui est produit et ce qu’un tiers peut vérifier.', 'Toute personne qui découvre NeoMundi ; les détails restent disponibles pour l’audit, la DSI et le CTO.'],
  en: ['A real example, followed from connection to verification of the Evidence Pack.', 'It makes NeoMundi’s role concrete before architecture and detailed tables.', 'Explain what is measured, what is produced and what a third party can verify.', 'Anyone discovering NeoMundi; detail remains available for audit, CIO and CTO teams.'],
};
const demoSections = {
  fr: {
    connect: ['Vous allez comprendre comment NeoMundi se branche sur une pile IA existante sans la remplacer.', 'Vous pourrez repérer le point d’intégration adapté et son niveau de preuve.', 'Pour tous · DSI · CTO · Intégration'],
    measure: ['Vous allez voir ce qui est réellement observé pendant une campagne de mesure, signal par signal.', 'Vous pourrez distinguer une valeur mesurée, une absence de mesure et une couverture insuffisante.', 'Pour tous · Audit · Équipes IA'],
    evidence: ['Vous allez découvrir comment les observations deviennent un dossier de preuves structuré.', 'Vous saurez quels fichiers sont produits, ce qu’ils documentent et ce qui reste à fournir.', 'Décideur · Audit · Juridique · DSI'],
    verify: ['Vous allez comprendre les différents contrôles réunis derrière le mot “vérifié”.', 'Vous pourrez expliquer ce qui est contrôlé automatiquement et ce qui exige encore une revue humaine.', 'Audit · Sécurité · DSI · CTO'],
    limits: ['Vous allez voir clairement ce que cette démonstration ne prouve pas.', 'Vous pourrez transmettre le dossier sans le présenter comme une certification ou un avis juridique.', 'Pour tous · Décideur · Audit · Juridique'],
  },
  en: {
    connect: ['You will understand how NeoMundi attaches to an existing AI stack without replacing it.', 'You will be able to identify the right integration point and its evidence level.', 'Everyone · CIO · CTO · Integration'],
    measure: ['You will see what is actually observed during a measurement campaign, signal by signal.', 'You will distinguish a measured value, a missing measurement and insufficient coverage.', 'Everyone · Audit · AI teams'],
    evidence: ['You will discover how observations become a structured Evidence Pack.', 'You will know which files are produced, what they document and what remains to be supplied.', 'Decision-maker · Audit · Legal · CIO'],
    verify: ['You will understand the separate checks hidden behind the word “verified”.', 'You will explain what is checked automatically and what still requires human review.', 'Audit · Security · CIO · CTO'],
    limits: ['You will see clearly what this demonstration does not prove.', 'You will share the dossier without presenting it as certification or legal advice.', 'Everyone · Decision-maker · Audit · Legal'],
  },
};
for (const file of ['index.html', 'index.fr.html']) {
  const lang = language(file);
  const target = path.join(docs, 'demo', file);
  let html = fs.readFileSync(target, 'utf8');
  const dossierHref = lang === 'fr' ? '../index.fr.html' : '../index.html';
  const langs = lang === 'fr' ? '<a href="index.html" id="lang-en-link">EN</a> · <a href="index.fr.html" class="on" aria-current="true">FR</a>' : '<a href="index.html" class="on" aria-current="true">EN</a> · <a href="index.fr.html" id="lang-fr-link">FR</a>';
  html = html.replace(/<nav>[\s\S]*?<\/nav>/, `<nav><a href="${dossierHref}">${lang === 'fr' ? 'Le dossier' : 'The dossier'}</a><a href="#connect">${lang === 'fr' ? 'Connecter' : 'Connect'}</a><a href="#measure">${lang === 'fr' ? 'Mesurer' : 'Measure'}</a><a href="#evidence">${lang === 'fr' ? 'Dossier de preuves' : 'Evidence Pack'}</a><a href="#verify">${lang === 'fr' ? 'Vérifier' : 'Verify'}</a><a href="#limits">${lang === 'fr' ? 'Limites' : 'Limits'}</a><span class="bar-lang">${langs}</span></nav>`);
  html = html.replace(/\s*(?:<!-- READER_GUIDE_START -->)?<div class="reader-guide"[\s\S]*?(?:<!-- READER_GUIDE_END -->)?(?=\s*<p class="lede)/, '');
  html = html.replace(/(<h1[^>]*>[\s\S]*?<\/h1>)/, `$1\n    ${guide(lang, demoGuides[lang])}`);
  html = html.replace(/<!-- SECTION_EXPLAINER_START -->[\s\S]*?<!-- SECTION_EXPLAINER_END -->/g, '');
  for (const [id, values] of Object.entries(demoSections[lang])) {
    const block = `<!-- SECTION_EXPLAINER_START --><div class="section-explainer"><p><b>${lang === 'fr' ? 'Dans cette partie :' : 'In this section:'}</b> ${values[0]}</p><p><b>${lang === 'fr' ? 'À la fin :' : 'At the end:'}</b> ${values[1]}</p><p class="audience">${values[2]}</p></div><!-- SECTION_EXPLAINER_END -->`;
    html = html.replace(`<section id="${id}">`, `<section id="${id}">\n    ${block}`);
  }
  html = html.replace(/\/\* READABLE_DOSSIER_START \*\/[\s\S]*?\/\* READABLE_DOSSIER_END \*\//, '');
  html = html.replace('</style>', `${cssBlock}\n</style>`);
  html = html.replace(/[ \t]+$/gm, '');
  fs.writeFileSync(target, html, 'utf8');
}

console.log('[OK] readable dossier structure applied');
