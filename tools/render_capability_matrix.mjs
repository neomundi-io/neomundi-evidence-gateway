#!/usr/bin/env node
/** Render a no-JavaScript baseline from the canonical public JSON.
 *
 * The existing browser script still refreshes the same data and provides
 * filters. This snapshot only guarantees that counters and capability cards
 * remain visible when browser JavaScript or a shared asset is blocked.
 */
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const docs = path.join(root, 'docs');
const data = JSON.parse(fs.readFileSync(path.join(docs, 'data', 'capabilities.json'), 'utf8'));
const translations = JSON.parse(fs.readFileSync(path.join(docs, 'assets', 'i18n', 'data-translations.json'), 'utf8'));
const coverage = JSON.parse(fs.readFileSync(path.join(docs, 'demo', 'data', 'coverage-113.json'), 'utf8'));

const capToArticles = {};
for (const article of coverage.articles) {
  if (article.categorie !== 'vert') continue;
  for (const id of article.capacites || []) (capToArticles[id] ||= []).push(article.numero);
}

const configs = [
  { file: 'index.html', lang: 'en', allDomain: 'All', allQualification: 'All', count: 'capabilities', act: 'EU AI Act' },
  { file: 'index.fr.html', lang: 'fr', allDomain: 'Tous', allQualification: 'Toutes', count: 'capacités', act: 'EU AI Act' },
  { file: 'index.es.html', lang: 'es', allDomain: 'Todos', allQualification: 'Todas', count: 'capacidades', act: 'EU AI Act' },
];

const esc = (value) => String(value ?? '').replace(/[&<>"']/g, (char) => ({
  '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;',
})[char]);

function td(id, field, fallback, lang) {
  const row = translations[`${id}::${field}`];
  return row?.[lang] || row?.fr || fallback || '';
}

function options(first, counts) {
  return `<option value="">${esc(first)}</option>` + Object.keys(counts).sort()
    .map((key) => `<option value="${esc(key)}">${esc(key)} (${counts[key]})</option>`).join('');
}

function card(cap, cfg) {
  const qualClass = cap.qualification === 'non_qualifie' ? 'p-off' : 'p-ok';
  const limits = (cap.limites || []).map((limit, index) =>
    `<li>${esc(td(cap.id, `limites.${index}`, limit, cfg.lang))}</li>`).join('');
  const articles = capToArticles[cap.id]?.slice().sort((a, b) => a - b);
  const coverageLink = cfg.lang === 'en' ? '../evidence-coverage/' : `../evidence-coverage/index.${cfg.lang}.html`;
  return `<div class="card" data-domain="${esc(cap.domaine)}" data-qualification="${esc(cap.qualification)}">
        <div class="lbl">${esc(cap.domaine)} · <span class="mono">${esc(cap.id)}</span></div>
        <h3 class="hd" style="margin-top:6px">${esc(td(cap.id, 'libelle', cap.libelle, cfg.lang))}</h3>
        <p class="small" style="margin:0 0 var(--s3)">${esc(td(cap.id, 'sait_faire', cap.sait_faire, cfg.lang))}</p>
        <div style="margin-bottom:var(--s3)"><span class="pill ${qualClass}">${esc(cap.qualification)}</span> <span class="pill p-off">${esc(cap.automatisation || '')}</span></div>
        ${limits ? `<ul class="tight small">${limits}</ul>` : ''}
        ${articles ? `<p class="small" style="margin-top:var(--s3)"><b>${cfg.act} :</b> art. ${articles.join(', ')} <a href="${coverageLink}">→</a></p>` : ''}
      </div>`;
}

for (const cfg of configs) {
  const target = path.join(docs, 'capability-matrix', cfg.file);
  let html = fs.readFileSync(target, 'utf8');
  html = html.replace(/id="s-decl">[^<]*/, `id="s-decl">${data.decomptes.declarees}`)
    .replace(/id="s-cnt">[^<]*/, `id="s-cnt">${data.decomptes.comptabilisees}`)
    .replace(/id="s-dom">[^<]*/, `id="s-dom">${Object.keys(data.decomptes.par_domaine).length}`)
    .replace(/(<select id="f-domaine">).*?(<\/select>)/s, `$1${options(cfg.allDomain, data.decomptes.par_domaine)}$2`)
    .replace(/(<select id="f-qual">).*?(<\/select>)/s, `$1${options(cfg.allQualification, data.decomptes.par_qualification)}$2`)
    .replace(/(<div style="margin-left:auto" class="small" id="count">).*?(<\/div>)/s, `$1${data.capacites.length} / ${data.capacites.length} ${cfg.count}$2`);
  const snapshot = `<!-- CAPABILITY_STATIC_START -->\n  <div id="list"><div class="grid g2">${data.capacites.map((cap) => card(cap, cfg)).join('')}</div></div>\n  <!-- CAPABILITY_STATIC_END -->`;
  html = html.replace(/<!-- CAPABILITY_STATIC_START -->.*?<!-- CAPABILITY_STATIC_END -->/s, snapshot);
  html = html.replace(/[ \t]+$/gm, '');
  fs.writeFileSync(target, html, 'utf8');
  console.log(`[OK] ${cfg.file}: ${data.capacites.length} capabilities`);
}
