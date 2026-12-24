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
  // 2026-12-06 correction (art.13/55): a green match whose further
  // demonstration is capped by the authoritative mapping itself, vs one
  // that is merely partial against a declared quantitative threshold --
  // neither is "to demonstrate" (open-ended), so neither reuses that class.
  plafonnee_structurellement: "p-off",
  partielle_seuil_non_atteint: "p-warn",
  capacite_manquante: "p-warn",
  demonstration_a_faire: "p-off",
  hors_perimetre: "p-off",
};

// Table and card labels for `preuve_experimentale`, one place, three
// languages -- so a new value (like the 2026-12-06 ones above) is never
// left to silently fall back to whatever ternary a given page happened to
// hardcode.
const EXP_LABEL_TABLE = {
  valide: { en: "Validated", es: "Validada", fr: "Validée" },
  a_demontrer: { en: "To demonstrate", es: "Por demostrar", fr: "À démontrer" },
  plafonnee_structurellement: { en: "Structural limit", es: "Límite estructural", fr: "Limite structurelle" },
  partielle_seuil_non_atteint: { en: "Partial (threshold not met)", es: "Parcial (umbral no alcanzado)", fr: "Partiel (seuil non atteint)" },
};
const EXP_LABEL_CARD = {
  valide: { en: "✓ Experimental proof", es: "✓ Prueba experimental", fr: "✓ Preuve expérimentale" },
  a_demontrer: { en: "△ To demonstrate", es: "△ Por demostrar", fr: "△ À démontrer" },
  plafonnee_structurellement: { en: "⊘ Structural limit", es: "⊘ Límite estructural", fr: "⊘ Limite structurelle" },
  partielle_seuil_non_atteint: { en: "△ Partial (threshold not met)", es: "△ Parcial (umbral no alcanzado)", fr: "△ Partiel (seuil non atteint)" },
};
function expLabel(table, value, lang) {
  const row = table[value] || table.a_demontrer;
  return row[lang] || row.fr;
}

function pill(value, label) {
  const cls = ETAT_PILL[value] || "p-off";
  return `<span class="pill ${cls}">${esc(label || value)}</span>`;
}

// Without JS the complete navigation stays visible, even on small screens.
function initDossierMenu() {
  const button = document.querySelector(".menu-toggle");
  if (!button) return;
  button.hidden = false;
  button.addEventListener("click", () => {
    const expanded = button.getAttribute("aria-expanded") === "true";
    button.setAttribute("aria-expanded", String(!expanded));
  });
  button.parentElement.addEventListener("keydown", (event) => {
    if (event.key === "Escape" && button.getAttribute("aria-expanded") === "true") {
      button.setAttribute("aria-expanded", "false");
      button.focus();
    }
  });
}
initDossierMenu();
