import { showReplay } from "./rejeu-capacites.js";
import { controlesMentions } from "./mentions.js";
const labels = {usages:'Cas d’usage Station',campagnes:'Campagnes et observations Station',qualites:'Qualités métrologiques',capacites:'Capacités produit',garanties:'Garanties techniques',provenance:'Provenance des preuves',interoperabilite:'Interopérabilité',connecteurs:'Qualifications des connecteurs'};
const family = document.querySelector('#family');
const entry = document.querySelector('#entry');
const article = document.querySelector('#record');
const coverage = document.querySelector('#coverage');
function element(parent, tag, value) {
  const node = document.createElement(tag);
  node.textContent = value;
  parent.append(node);
  return node;
}
function link(parent, text, href) {
  const url = new URL(href, location.href);
  if (url.protocol !== 'https:' && url.origin !== location.origin) return;
  const anchor = element(parent,'a',text);
  anchor.href = url.href;
  return anchor;
}
function showReadback(parent, rule) {
  const button = element(parent, 'button', 'Comparer les appels et les relectures');
  button.type = 'button';
  const status = element(parent, 'p', '');
  status.setAttribute('aria-live', 'polite');
  button.onclick = async () => {
    button.disabled = true;
    status.textContent = 'Lecture de la pièce versionnée…';
    try {
      const response = await fetch(rule.url);
      if (!response.ok) throw Error();
      const record = await response.json();
      const sent = record.records.filter(row => row.submitted === true)
        .map(row => row[rule.champ_soumis]);
      const read = record.readback;
      const ids = new Set(sent);
      const match = Number.isInteger(rule.attendu) && rule.attendu > 0 &&
        sent.length === rule.attendu && ids.size === sent.length &&
        sent.every(id => typeof id === 'string' && id.length > 0) &&
        read.length === sent.length && new Set(read.map(row => row.request_id)).size === sent.length &&
        read.every(row => ids.has(row.request_id) && row.http_status === 200 && row.persisted === true);
      status.textContent = match
        ? rule.attendu + ' identifiant(s) soumis retrouvé(s) dans les relectures archivées, avec HTTP 200 et persisted=true.'
        : 'Écart dans la pièce : les identifiants, les états ou le nombre attendu ne concordent pas.';
    } catch {
      status.textContent = 'Contrôle indisponible : la pièce n’a pas pu être lue dans le format attendu.';
    } finally {
      button.disabled = false;
    }
  };
}
async function start() {
  const response = await fetch('catalogue.json');
  if (!response.ok) throw Error();
  const {entrees, controle} = await response.json();
  const params = new URLSearchParams(location.search);
  const initialFamily = params.get('famille') || 'campagnes';
  for (const [key,label] of Object.entries(labels)) family.add(new Option(label,key));
  family.value = initialFamily;
  function show() {
    article.replaceChildren();
    const item = entrees.find(i => i.famille===family.value && i.id===entry.value);
    const query = new URLSearchParams({famille:family.value,id:entry.value});
    if(params.get('id')===entry.value && params.get('famille')===family.value && params.has('piece')) query.set('piece',params.get('piece'));
    history.replaceState(null,'','?'+query);
    if (!item) {
      element(article,'p','Aucun dossier indexé pour cette sélection. Sa vérification reste à établir.');
      return;
    }
    element(article,'h2',item.titre);
    element(article,'p',item.perimetre);
    const journey = item.parcours;
    if (journey) {
      if (journey.statut) element(article, 'p', journey.statut);
      element(article, 'h3', 'Apport et portée');
      element(article, 'p', journey.apport);
      if (journey.lecture) element(article, 'p', journey.lecture);
      if (journey.relecture) {
        element(article, 'h3', 'Contrôle du relevé du connecteur');
        element(article, 'p', 'Comparer les identifiants soumis aux relectures archivées dans la pièce. Nombre attendu : ' + journey.relecture.attendu + '.');
        link(article, 'Lire le JSON versionné', journey.relecture.url);
        showReadback(article, journey.relecture);
      }
    }
    if(item.famille==='capacites') showReplay(article,item.id);
    link(article,item.famille==='usages'?'Lire la fiche Station':'Lire la source versionnée',item.source);
    if(item.references_station) {
      element(article,'h3','Pièces et documents cités sur Station');
      if(!item.references_station.length) element(article,'p','Aucune pièce publique citée dans le corps de cette fiche.');
      const selected=query.get('piece');
      const refs=item.references_station;
      const found=refs.find(r=>r.id===selected);
      if(selected && !found) element(article,'p','Cette référence ne figure pas dans le relevé actuel.');
      if(found) {
        const panel=element(article,'p','Pièce sélectionnée · ');
        link(panel,found.libelle,found.url);
      }
      const list=element(article,'ul','');
      for(const r of refs) link(element(list,'li',''),r.libelle,r.url);
    }
    function section(title, text, path, action) {
      element(article,'h3',title);
      if (text) element(article,'p',text);
      if (path) link(article,action,path);
    }
    section('Données originales',item.contenu || ((item.originaux || item.archive)?'Question et réponses conservées dans la projection publique.':'Les pièces référencées sont indiquées ci-dessous. La disponibilité des originaux complets reste à établir pour cette entrée.'),item.originaux || item.archive,'Lire les observations');
    for (const href of item.pieces || []) link(element(article,'p',''),'Consulter la pièce référencée',href);
    section('Empreintes et preuves',item.empreintes?'Comparaison entre les octets publics lus à la date du relevé et les empreintes inscrites dans le bulletin.':item.famille==='provenance'?'Le banc confronte les archives au manifeste versionné.':'Aucun contrôle indépendant d’empreinte rattaché à cette entrée.',item.famille==='provenance'?item.verifier:null,'Ouvrir le vérificateur');
    for (const c of item.empreintes || []) {
      const row = element(article,'details','');
      element(row,'summary','Empreinte '+c.etat+' · '+new URL(c.url).pathname.split('/').pop());
      element(row,'p','Attendue : '+c.attendue);
      element(row,'p','Lue : '+(c.lue || 'indisponible'));
      if(c.motif) element(row,'p',c.motif);
      link(row,c.origine?'Télécharger la copie figée':c.motif?'Ouvrir la projection publique actuelle':'Ouvrir la source contrôlée',c.url);
      if(c.origine) link(element(row,'p',''),'Consulter la source à son adresse actuelle',c.origine);
    }
    if (item.constat) element(article,'p',item.constat.note || '');
    if (!journey?.relecture) section('Calcul ou contrôle reproductible',item.famille==='capacites'?'Consulter le détail du rejeu de la matrice ci-dessus. Les témoins de contrat disposent d’un contrôle dans le navigateur.':(item.verifier || item.regle)?'Exécutable dans le navigateur.':'Aucun calcul exécutable et validé pour ce résultat dans le Lab.',item.verifier,'Exécuter le contrôle');
    section('Contre-épreuve',item.regle?'Changer une mention sur une copie doit déplacer le résultat d’une unité.':item.contre?'Une copie altérée doit être refusée.':'Aucun jeu de contre-épreuve validé et rattaché à cette entrée.',item.contre,'Rejouer la contre-épreuve');
    if(item.regle) controlesMentions(article,item);
    section('Protocole',item.protocole?'Règle ou versions utilisées pour le rejeu.':'La source versionnée ci-dessus documente le périmètre. Aucun protocole de rejeu autonome qualifié ici.',item.protocole,'Consulter la règle ou les versions');
  }
  function options(id) {
    entry.replaceChildren();
    const rows = entrees.filter(i=>i.famille===family.value);
    for(const i of rows) entry.add(new Option(i.famille==='campagnes'?i.perimetre+' · '+i.titre:i.titre,i.id));
    if(id && !rows.some(i=>i.id===id)) entry.add(new Option('Hors couverture · '+id,id));
    if(id) entry.value=id;
    coverage.textContent = rows.length+' entrées dans cette famille · relevé du '+controle.slice(0,10)+'.';
    show();
  }
  family.onchange=()=>options();
  entry.onchange=show;
  options(params.get('id'));
}
start().catch(()=>{coverage.textContent='Impossible de charger le relevé de couverture.';});
