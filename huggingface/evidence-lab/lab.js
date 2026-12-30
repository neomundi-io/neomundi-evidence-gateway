/* NeoMundi AI Evidence Lab -- la colle, et rien de plus.
 *
 * CE QUE CE FICHIER FAIT
 * ----------------------
 * Il telecharge, il affiche, il ecoute les clics. Il ne verifie rien et ne
 * juge rien : les trois controles d integrite, le deballage de la roue et
 * l appel au verificateur vivent dans `lab.py`, parce que c est ainsi que
 * `tests/test_space_evidence_lab.py` peut eprouver exactement le chemin que
 * le lecteur parcourt.
 *
 * 🔴 AUCUN RESULTAT N EST ECRIT ICI. Pas un decompte, pas un code de sortie,
 * pas une empreinte. Tout vient d un appel joue au moment du clic.
 *
 * ⚠ La sortie du verificateur est posee par `textContent`, jamais par
 * `innerHTML`. Elle contient des noms de fichiers venus d une archive que le
 * lecteur peut fournir lui-meme : la traiter comme du balisage serait une
 * injection dans sa propre page.
 */

const $ = (sel) => document.querySelector(sel);
const $$ = (sel) => Array.from(document.querySelectorAll(sel));

let TEXTES = null;
let EPINGLE = null;
let LANGUE = "en";
let pyodide = null;
let pret = false;

/* ---------------------------------------------------------------- prose -- */

/* Les valeurs que la prose peut citer. Elles sont LUES dans l epinglage, pas
 * ecrites dans `textes.json`.
 *
 * 🔴 Defaut vu a l ecran le 2026-12-30 : la prose annoncait « up to 25 MB » en
 * dur pendant que le plafond vivait dans `PINNED.json`. Deux sources pour un
 * seul nombre finissent toujours par diverger, et c est le lecteur qui lit la
 * mauvaise. */
function valeurs() {
  const plafond = (EPINGLE && EPINGLE.limites
                   && EPINGLE.limites.archive_max_octets) || 0;
  return { max: String(Math.floor(plafond / 1048576)) };
}

function t(cle) {
  let valeur = (TEXTES && TEXTES[LANGUE] && TEXTES[LANGUE][cle]) || "";
  const v = valeurs();
  for (const [nom, val] of Object.entries(v)) {
    valeur = valeur.split("{" + nom + "}").join(val);
  }
  return valeur;
}

function poserProse() {
  document.documentElement.lang = LANGUE;
  $$("[data-t]").forEach((noeud) => {
    const valeur = t(noeud.dataset.t);
    if (!valeur) return;
    if (noeud.hasAttribute("data-html")) noeud.innerHTML = valeur;
    else noeud.textContent = valeur.replace(/&hellip;/g, "…")
                                   .replace(/&mdash;/g, "—");
  });
  $$("#langues button").forEach((b) =>
    b.classList.toggle("actif", b.dataset.langue === LANGUE));
  if (EPINGLE) {
    $("#commandes").textContent = commandes();
    rendreEpinglage();
    if (DERNIERS_CONTROLES.length) rendreControles(null);
  }
}

/* ------------------------------------------------- commandes publiees -- */
/* Derivees de l epinglage, jamais recopiees : les commandes que la page
 * publie doivent etre celles qu elle joue. */

function commandes() {
  const cas = Object.fromEntries(EPINGLE.cases.map((c) => [c.key, c]));
  const intact = EPINGLE.files[cas.intact.archive].path;
  const altere = EPINGLE.files[cas.tampered.archive].path;
  const en = LANGUE === "en";
  return [
    en ? "# the verifier, pinned to the version this page just ran"
       : "# le verificateur, epingle a la version que cette page vient de jouer",
    `pip install ${EPINGLE.wheel.package}==${EPINGLE.wheel.version}`,
    "",
    en ? "# the corpus, pinned to the exact commit this page reads"
       : "# le corpus, epingle au commit exact que cette page lit",
    `git clone --depth 1 https://github.com/${EPINGLE.repository} corpus`,
    "cd corpus",
    `git fetch --depth 1 origin ${EPINGLE.commit}`,
    `git checkout ${EPINGLE.commit}`,
    "",
    en ? "# what this install can actually do, and what each absence costs"
       : "# ce que cette installation sait faire, et ce que chaque absence coute",
    "neomundi-evidence doctor",
    "",
    en ? "# the intact archive" : "# l archive intacte",
    `neomundi-evidence verify --lang ${LANGUE} \\`,
    `  ${intact}`,
    "",
    en ? "# the same command, on the tampered archive"
       : "# la meme commande, sur l archive alteree",
    `neomundi-evidence verify --lang ${LANGUE} \\`,
    `  ${altere}`,
    "",
    en ? "# and the exit code is the thing to read"
       : "# et c est le code de sortie qu il faut lire",
    "echo $?",
  ].join("\n");
}

function rendreEpinglage() {
  const lignes = [
    ["Repository", EPINGLE.repository],
    ["Commit", EPINGLE.commit],
    ["Corpus", EPINGLE.corpus_version],
    ["Protocol", EPINGLE.protocol],
    ["Wheel", `${EPINGLE.wheel.filename}`],
    ["Wheel sha256 (PyPI)", EPINGLE.wheel.sha256],
    ["verify.py sha256", EPINGLE.wheel.verify_py_sha256],
    ["Runtime", `Pyodide ${EPINGLE.runtime.pyodide}`],
    [LANGUE === "en" ? "Optional extras" : "Extras optionnels",
     EPINGLE.wheel.extras_absents.join(", ") +
       (LANGUE === "en" ? " — not installed" : " — non installes")],
  ];
  const dl = document.createElement("dl");
  for (const [cle, valeur] of lignes) {
    const dt = document.createElement("dt");
    dt.textContent = cle;
    const dd = document.createElement("dd");
    dd.textContent = valeur;
    dl.append(dt, dd);
  }
  const hote = $("#epinglage");
  hote.replaceChildren(dl);
}

/* ------------------------------------------------------------- statut -- */

function statut(cle, classe) {
  const zone = $("#etat");
  zone.className = "etat" + (classe ? " " + classe : "");
  $("#etat-texte").textContent = t(cle).replace(/&hellip;/g, "…")
                                       .replace(/&mdash;/g, "—");
  $("#etat-texte").dataset.t = cle;
}

function statutBrut(message, classe) {
  const zone = $("#etat");
  zone.className = "etat" + (classe ? " " + classe : "");
  const texte = $("#etat-texte");
  texte.textContent = message;
  delete texte.dataset.t;
}

/* Les controles arrivent de `lab.py` sous la forme (etat, cle, valeurs
 * MESUREES). La prose vit dans `textes.json`, une fois par langue, et les
 * valeurs y sont substituees a l affichage -- jamais ecrites. Un controle
 * dont le gabarit manque est AFFICHE avec sa cle et ses valeurs brutes :
 * mieux vaut une ligne laide qu une ligne absente. */

let DERNIERS_CONTROLES = [];

function gabarit(cle, valeurs) {
  const table = (TEXTES[LANGUE] && TEXTES[LANGUE].controles) || {};
  const modele = table[cle];
  if (!modele) return `${cle} ${JSON.stringify(valeurs)}`;
  return modele.replace(/\{(\w+)\}/g, (entier, nom) =>
    Object.prototype.hasOwnProperty.call(valeurs, nom)
      ? String(valeurs[nom]) : entier);
}

function rendreControles(controles) {
  if (controles) DERNIERS_CONTROLES = controles;
  const hote = $("#controles");
  hote.replaceChildren();
  for (const [etat, cle, valeurs] of DERNIERS_CONTROLES) {
    const li = document.createElement("li");
    const marque = document.createElement("span");
    marque.className = etat === "PASS" ? "marque-pass" : "marque-fail";
    marque.textContent = `[${etat}] `;
    const titre = document.createElement("span");
    titre.textContent = gabarit(cle, valeurs || {});
    li.append(marque, titre);
    hote.append(li);
  }
}

/* --------------------------------------------------------- telechargement */

async function octets(url) {
  const reponse = await fetch(url, { cache: "no-store" });
  if (!reponse.ok) throw new Error(`${reponse.status} ${url}`);
  return new Uint8Array(await reponse.arrayBuffer());
}

/* -------------------------------------------------------------- demarrage */

async function demarrer() {
  [EPINGLE, TEXTES] = await Promise.all([
    fetch("PINNED.json", { cache: "no-store" }).then((r) => r.json()),
    fetch("textes.json", { cache: "no-store" }).then((r) => r.json()),
  ]);
  poserProse();

  statut("status_boot");
  let loadPyodide;
  try {
    ({ loadPyodide } = await import(EPINGLE.runtime.pyodide_url));
    pyodide = await loadPyodide();
  } catch (erreur) {
    statutBrut(t("err_boot") + " [" + erreur.message + "]", "echec");
    return;
  }

  pyodide.FS.mkdirTree("/lab");
  pyodide.FS.writeFile("/lab/lab.py", await (await fetch("lab.py")).text());
  pyodide.runPython("import sys; sys.path.insert(0, '/lab')");
  pyodide.runPython("import lab, json");
  pyodide.globals.set("EPINGLE_JSON", JSON.stringify(EPINGLE));

  statut("status_wheel");
  let roue;
  try {
    roue = await octets(EPINGLE.wheel.url);
  } catch (erreur) {
    statutBrut(t("err_net") + " [" + erreur.message + "]", "echec");
    return;
  }
  pyodide.FS.writeFile("/lab/roue.whl", roue);
  const installation = pyodide.runPython(`
epingle = json.loads(EPINGLE_JSON)
inst = lab.installer_roue(open('/lab/roue.whl','rb').read(), epingle, '/lab/outil')
json.dumps({'ok': inst.ok, 'raison': inst.raison, 'controles': inst.controles,
            'verificateur': str(inst.verificateur or '')})
`);
  const resInstall = JSON.parse(installation);

  statut("status_corpus");
  const pieces = {};
  try {
    await Promise.all(Object.entries(EPINGLE.files).map(async ([cle, piece]) => {
      pieces[cle] = await octets(
        `${EPINGLE.base_url}/${EPINGLE.commit}/${piece.path}`);
    }));
  } catch (erreur) {
    rendreControles(resInstall.controles);
    statutBrut(t("err_net") + " [" + erreur.message + "]", "echec");
    return;
  }

  pyodide.FS.mkdirTree("/lab/brut");
  for (const [cle, valeur] of Object.entries(pieces)) {
    pyodide.FS.writeFile("/lab/brut/" + cle.replace(/\//g, "__"), valeur);
  }
  const acquisition = pyodide.runPython(`
import pathlib
octets_par_cle = {
    cle: pathlib.Path('/lab/brut/' + cle.replace('/', '__')).read_bytes()
    for cle in epingle['files']
}
acq = lab.acquerir(octets_par_cle, epingle, '/lab/corpus')
json.dumps({'ok': acq.ok, 'raison': acq.raison, 'controles': acq.controles})
`);
  const resAcq = JSON.parse(acquisition);

  rendreControles([...resInstall.controles, ...resAcq.controles]);

  if (!resInstall.ok || !resAcq.ok) {
    statutBrut(t("status_failed") + " " + (resInstall.raison || resAcq.raison),
               "echec");
    return;
  }

  pret = true;
  $("#jouer").disabled = false;
  statut("status_ready", "prete");
}

/* ------------------------------------------------------------ les appels */

function jouerPython(cheminArchive, strict) {
  pyodide.globals.set("ARCHIVE", cheminArchive);
  pyodide.globals.set("STRICT", !!strict);
  pyodide.globals.set("LANGUE", LANGUE);
  const brut = pyodide.runPython(`
res = lab.verifier(inst.verificateur, ARCHIVE, LANGUE, STRICT)
json.dumps({'ok': res.ok, 'sortie': res.sortie, 'code': res.code,
            'raison': res.raison, 'commande': res.commande,
            'rapport': res.rapport})
`);
  return JSON.parse(brut);
}

function rendreResume(hote, cas, resultat) {
  const zone = $(hote);
  zone.replaceChildren();
  const titre = document.createElement("p");
  const nom = document.createElement("code");
  nom.textContent = cas.id;
  titre.append(nom);
  zone.append(titre);

  if (!resultat.ok) {
    const alerte = document.createElement("p");
    alerte.className = "etat-fail";
    alerte.textContent = resultat.raison;
    zone.append(alerte);
    return;
  }

  const comptes = resultat.rapport.counts || {};
  const lignes = [
    [LANGUE === "en" ? "Case family" : "Famille", cas.family],
    ["PASS / FAIL / NOT TESTED",
     `${comptes.pass ?? "?"} / ${comptes.fail ?? "?"} / ${comptes.not_tested ?? "?"}`],
    [LANGUE === "en" ? "Archive digest" : "Empreinte de l'archive",
     resultat.rapport.archive_sha256 || ""],
    ["verdict", resultat.rapport.verdict || ""],
    [LANGUE === "en" ? "Exit code" : "Code de sortie", String(resultat.code)],
  ];
  const dl = document.createElement("dl");
  for (const [cle, valeur] of lignes) {
    if (!valeur && valeur !== 0) continue;
    const dt = document.createElement("dt");
    dt.textContent = cle;
    const dd = document.createElement("dd");
    dd.textContent = valeur;
    if (cle === (LANGUE === "en" ? "Exit code" : "Code de sortie")) {
      dd.className = String(resultat.code) === "0" ? "etat-pass" : "etat-fail";
    }
    dl.append(dt, dd);
  }
  zone.append(dl);

  const requises = resultat.rapport.required_not_demonstrated || [];
  if (requises.length) {
    const p = document.createElement("p");
    p.textContent = LANGUE === "en"
      ? "Guarantees marked required that were not demonstrated — these are what --strict turns into exit code 2, and no verdict line changes:"
      : "Garanties marquées requises et non démontrées — ce sont elles que --strict transforme en code de sortie 2, sans qu'aucune ligne de verdict ne change :";
    const ul = document.createElement("ul");
    for (const ligne of requises) {
      const li = document.createElement("li");
      const c = document.createElement("code");
      c.textContent = ligne;
      li.append(c);
      ul.append(li);
    }
    zone.append(p, ul);
    if (LANGUE === "en") {
      const note = document.createElement("p");
      note.className = "detail";
      note.textContent = "⚠ The verifier reports this field in French whatever --lang says. It is the verifier's own text, passed through unchanged rather than retranslated here.";
      zone.append(note);
    }
  }
}

function rendreSortie(hote, resultat) {
  $(hote).textContent = resultat.ok
    ? `$ ${resultat.commande}\n\n${resultat.sortie}\n\nexit code: ${resultat.code}`
    : resultat.raison;
}

function rendreNonEtabli(resultat) {
  const lignes = (resultat.rapport && resultat.rapport.does_not_establish) || [];
  const hote = $("#non-etabli");
  hote.replaceChildren();
  if (!lignes.length) {
    const li = document.createElement("li");
    li.dataset.t = "nonestab_empty";
    li.textContent = t("nonestab_empty");
    hote.append(li);
    return;
  }
  for (const ligne of lignes) {
    const li = document.createElement("li");
    li.textContent = ligne;
    hote.append(li);
  }
}

async function comparer() {
  if (!pret) return;
  const strict = $("#strict").checked;
  const cas = Object.fromEntries(EPINGLE.cases.map((c) => [c.key, c]));
  for (const hote of ["#sortie-intact", "#sortie-tampered"]) {
    $(hote).textContent = t("running").replace(/&hellip;/g, "…");
  }
  $("#jouer").disabled = true;
  await new Promise((r) => setTimeout(r, 0));
  try {
    for (const cle of ["intact", "tampered"]) {
      const resultat = jouerPython(`/lab/corpus/${cas[cle].archive}`, strict);
      rendreResume(`#resume-${cle}`, cas[cle], resultat);
      rendreSortie(`#sortie-${cle}`, resultat);
      if (cle === "intact") rendreNonEtabli(resultat);
    }
  } finally {
    $("#jouer").disabled = false;
  }
}

async function verifierDepot() {
  if (!pret) return;
  const fichier = $("#depot").files[0];
  if (!fichier) return;

  /* 🔴 Refuser AVANT de lire. `lab.py` porte le meme plafond et reste
   * l autorite, mais le franchir ici eviterait d avoir deja charge le
   * fichier entier en memoire pour apprendre qu il est trop gros. */
  const plafond = (EPINGLE.limites && EPINGLE.limites.archive_max_octets) || 0;
  if (plafond && fichier.size > plafond) {
    // `{max}` est deja substitue par `t()`, qui le lit dans l epinglage ;
    // seule la taille MESUREE du fichier reste a poser.
    $("#sortie-propre").textContent = t("own_too_big")
      .replace("{mo}", (fichier.size / 1048576).toFixed(1));
    return;
  }

  $("#sortie-propre").textContent = t("running").replace(/&hellip;/g, "…");
  await new Promise((r) => setTimeout(r, 0));
  pyodide.FS.mkdirTree("/lab/depot");
  const nom = "/lab/depot/" + (fichier.name.replace(/[^\w.\-]/g, "_") || "archive.zip");
  pyodide.FS.writeFile(nom, new Uint8Array(await fichier.arrayBuffer()));
  const resultat = jouerPython(nom, $("#strict").checked);
  rendreSortie("#sortie-propre", resultat);
}

/* ------------------------------------------------------------- les clics */

$$("#langues button").forEach((bouton) => {
  bouton.addEventListener("click", () => {
    LANGUE = bouton.dataset.langue;
    poserProse();
  });
});

$$(".onglets button").forEach((bouton) => {
  bouton.addEventListener("click", () => {
    $$(".onglets button").forEach((b) => b.classList.remove("actif"));
    $$(".panneau").forEach((p) => p.classList.remove("actif"));
    bouton.classList.add("actif");
    $("#" + bouton.dataset.cible).classList.add("actif");
  });
});

$("#jouer").addEventListener("click", comparer);
$("#jouer-propre").addEventListener("click", verifierDepot);
$("#depot").addEventListener("change", () => {
  $("#jouer-propre").disabled = !pret || !$("#depot").files.length;
});

demarrer();
