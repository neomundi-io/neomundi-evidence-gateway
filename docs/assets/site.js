// Tiny shared helpers for the public navigation hub. No framework, no
// build step -- consistent with the rest of this site (see
// docs/demo/MAINTENANCE.md: "This page is static. No build step, no
// framework, no dependency, no tracking, no account.").

function esc(s) {
  return String(s ?? "").replace(/[&<>"']/g, (c) => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;",
  }[c]));
}

async function fetchJSON(url) {
  const res = await fetch(url, { cache: "no-store" });
  if (!res.ok) throw new Error(`${res.status} ${res.statusText}`);
  return res.json();
}

function renderLoadError(container, url, err) {
  container.innerHTML = `<div class="err">Could not load <code>${esc(url)}</code>: ${esc(err.message)}.
    This page reads only public, static JSON served next to it -- no account, no key.</div>`;
}

// Qualification / state -> pill class. One mapping, reused by every page
// that renders a `etat_de_qualification.etat` or `qualification` field, so
// "demontre" is never green on one page and neutral on another.
const ETAT_PILL = {
  demontre: "p-ok",
  qualifie_par_test: "p-ok",
  qualifie_sur_contrat_servi: "p-ok",
  qualifie_par_cas_fige: "p-ok",
  non_supporte: "p-warn",
  non_teste: "p-off",
  non_qualifie: "p-off",
  // 113-article sweep (coverage-113.json) and its experimental-proof split.
  vert: "p-ok",
  valide: "p-ok",
  a_demontrer: "p-warn",
  capacite_manquante: "p-warn",
  demonstration_a_faire: "p-off",
  hors_perimetre: "p-off",
};

function pill(value, label) {
  const cls = ETAT_PILL[value] || "p-off";
  return `<span class="pill ${cls}">${esc(label || value)}</span>`;
}
