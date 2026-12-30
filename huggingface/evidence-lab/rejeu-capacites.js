const reports = fetch('rejeu-capacites.json').then(response => {
  if (!response.ok) throw Error();
  return response.json();
});
// Keep failures local to the result panel, including when another family is open.
reports.catch(() => {});

function add(root, tag, text) {
  const node=document.createElement(tag);
  node.textContent=text;
  root.append(node);
  return node;
}
function source(root, text, url) {
  const a=add(root,'a',text);
  a.href=url;
}
function jsonPointer(doc, path) {
  return path.slice(1).split('/').reduce((value,token) => {
    const key=token.replace(/~1/g,'/').replace(/~0/g,'~');
    if (!value || !Object.hasOwn(value,key)) throw Error('Champ introuvable');
    return value[key];
  },doc);
}
async function checkContract(witness,output) {
  output.textContent='Lecture du contrat figé…';
  try {
    const res=await fetch(witness.source);
    if (!res.ok) throw Error('Contrat inaccessible');
    const data=await res.arrayBuffer();
    const bytes=new Uint8Array(await crypto.subtle.digest('SHA-256',data));
    const hash=Array.from(bytes,b=>b.toString(16).padStart(2,'0')).join('');
    if(hash!==witness.empreinte) throw Error('Empreinte différente');
    jsonPointer(JSON.parse(new TextDecoder().decode(data)),witness.pointeur);
    output.textContent='Empreinte concordante. Champ retrouvé dans le contrat figé.';
  } catch(e) { output.textContent='Contrôle interrompu · '+e.message; }
}
export async function showReplay(parent,id) {
  const box=add(parent,'section','');
  add(box,'h3','Rejeu de la matrice des capacités');
  try {
    const report=await reports;
    const row=report.capacites.find(r=>r.id===id);
    if(!row) { add(box,'p','Capacité hors de cette édition du rejeu.'); return; }
    add(box,'p',report.controle_utc.slice(0,10)+' · '+row.etat+' · '+row.temoins.length+' témoin(s) référencé(s).');
    add(box,'p',report.portee);
    for(const t of row.temoins) {
      const item=add(box,'details','');
      add(item,'summary',t.etat+' · '+t.nom);
      add(item,'p',t.nature);
      add(item,'p','Ce que le témoin devait établir · '+t.portee);
      add(item,'p','Limite · '+t.limite);
      if(t.temoin_actuel) add(item,'p','Test actuel · '+t.temoin_actuel);
      if(t.conditions) add(item,'p',t.conditions);
      if(t.revision) add(item,'p','Révision testée ou référencée · '+t.revision);
      if(t.source) source(item,'Ouvrir la pièce versionnée',t.source);
      if(t.pointeur) {
        const button=add(item,'button','Rejouer le contrôle de ce champ');
        button.type='button';
        const output=add(item,'p','');
        output.setAttribute('role','status');
        button.onclick=()=>checkContract(t,output);
      }
    }
    source(box,'Télécharger les résultats des 41 capacités','rejeu-capacites.json');
  } catch { add(box,'p','Relevé de rejeu inaccessible.'); }
}
