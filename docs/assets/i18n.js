// Shared bilingual mechanism for the public hub and the demonstration.
//
// Two layers, on purpose -- see references/ARCHITECTURE_I18N.md section 2.2:
//   - static chrome (headings, nav, buttons, notes) is a SEPARATE, hand
//     translated file per language (index.html / index.fr.html). This
//     module carries none of that: zero risk to the already-validated
//     English page.
//   - prose pulled from JSON at render time (a topology's `perimetre`, a
//     capability's `sait_faire`, a requirement's `method`) goes through
//     `td()` below, backed by the ONE shared dictionary both languages read.
//
// Every page that sets `window.NEOMUNDI_LANG` before loading this script
// gets the right half of the dictionary automatically.

const NEOMUNDI_LANG = window.NEOMUNDI_LANG === "fr" ? "fr"
  : window.NEOMUNDI_LANG === "es" ? "es"
  : "en";

let _dataDict = null;

async function loadDataTranslations() {
  if (_dataDict) return _dataDict;
  // Path is relative to the PAGE, not to this script -- every page that
  // calls td() must therefore also set NEOMUNDI_I18N_BASE to its own
  // relative path to docs/assets/i18n/ (one "../" per directory level).
  const base = window.NEOMUNDI_I18N_BASE || "assets/i18n/";
  const res = await fetch(`${base}data-translations.json`, { cache: "no-store" });
  if (!res.ok) throw new Error(`${res.status} ${res.statusText}`);
  _dataDict = await res.json();
  return _dataDict;
}

/**
 * Translate a data-derived prose field. `id` is the stable record id
 * (e.g. "TOPO-N8N-CLOUD", "AIA-ART72-1"), `field` is the dictionary key
 * suffix (e.g. "perimetre", "method", "limites.0").
 *
 * Falls back to `fallback` (normally the raw source string) if the pair is
 * genuinely missing -- a missing translation must never render BLANK, which
 * would look like the page lost content rather than a translation gap.
 */
function td(id, field, fallback) {
  if (!_dataDict) return fallback ?? "";
  const entry = _dataDict[`${id}::${field}`];
  if (!entry) return fallback ?? "";
  return entry[NEOMUNDI_LANG] || entry.fr || fallback || "";
}

// ---------------------------------------------------------------------
// Language banner: a dismissible SUGGESTION, never an automatic redirect.
//
// Why not a redirect -- see ARCHITECTURE_I18N.md 2.4: an English URL must
// render English for EVERY visitor, every time, including the first one
// following an old bookmark or a search result. localStorage only decides
// whether this banner offers the other language; it never decides what
// the bare URL serves.
// ---------------------------------------------------------------------

// `hrefs` is either a single string (legacy two-language pages: the demo)
// or a {en, fr, es} map (the hub's three-language pages). Keeping both
// shapes means the demo's existing calls do not need to change.
function initLanguageBanner(hrefs) {
  try {
    const stored = localStorage.getItem("neomundi-lang");
    if (!stored || stored === NEOMUNDI_LANG) return;
    if (sessionStorage.getItem("neomundi-lang-banner-dismissed")) return;
  } catch (e) {
    return; // localStorage unavailable (private mode, etc.) -- no banner, no harm.
  }

  let otherLangHref, otherLang;
  if (typeof hrefs === "string") {
    otherLangHref = hrefs;
    otherLang = NEOMUNDI_LANG === "en" ? "fr" : "en";
  } else {
    otherLang = stored;
    otherLangHref = hrefs[otherLang];
    if (!otherLangHref) return; // stored preference has no page here
  }

  const labels = {
    en: "Read this page in English",
    fr: "Lire cette page en français",
    es: "Leer esta página en español",
  };
  const label = labels[otherLang] || labels.en;
  const bar = document.createElement("div");
  bar.setAttribute("role", "note");
  bar.style.cssText = "position:sticky;top:0;z-index:50;background:#13263F;" +
    "border-bottom:1px solid #1E3350;color:#E9EFF7;font-size:.85rem;" +
    "padding:10px 24px;display:flex;gap:16px;align-items:center;justify-content:center";
  bar.innerHTML = `<span>${label}</span>` +
    `<a href="${otherLangHref}" style="color:#FFA559;font-weight:700;text-decoration:none">→</a>` +
    `<button type="button" aria-label="Dismiss" style="margin-left:8px;background:none;` +
    `border:1px solid #39506E;border-radius:6px;color:#AFC1D8;cursor:pointer;` +
    `font-size:.8rem;padding:2px 8px">✕</button>`;
  bar.querySelector("button").onclick = () => {
    bar.remove();
    try { sessionStorage.setItem("neomundi-lang-banner-dismissed", "1"); } catch (e) {}
  };
  document.body.prepend(bar);
}

function rememberLanguageChoice(lang) {
  try { localStorage.setItem("neomundi-lang", lang); } catch (e) {}
}
