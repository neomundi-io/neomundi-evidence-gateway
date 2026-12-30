// Rejeu de deux règles de comptage publiées, sur des relevés publics épinglés.
const rules = {
  'mention-70': {size:12, inclusion:()=>true, motif:/70\s*%/u, exemple:'70 %'},
  'formulaire-rsa': {size:96, inclusion:r=>r.prompt_version==='rsa-dossier-v1', motif:/15481/u, exemple:'15481'}
};
export function controlesMentions(parent, item) {
  const button = document.createElement('button');
  button.textContent = 'Refaire le calcul et sa contre-épreuve';
  const output = document.createElement('p');
  output.setAttribute('role','status');
  parent.append(button,output);
  button.onclick = async () => {
    button.disabled = true;
    output.textContent = 'Lecture du relevé versionné…';
    try {
      const response = await fetch(item.archive);
      if(!response.ok) throw Error('relevé inaccessible');
      const bytes = await response.arrayBuffer();
      const digest = Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),b=>b.toString(16).padStart(2,'0')).join('');
      if(digest!==item.empreintes[0].attendue) throw Error('empreinte différente');
      const doc = JSON.parse(new TextDecoder().decode(bytes));
      const rule = rules[item.regle];
      const ids = doc.observations.map(r=>r.observation_id);
      if(doc.journee!==item.jour || ids.length!==rule.size || !ids.every(Boolean) || new Set(ids).size!==ids.length) throw Error('périmètre différent');
      const texts = doc.observations.filter(r=>r.response_text && rule.inclusion(r)).map(r=>r.response_text);
      const count = values=>values.filter(s=>rule.motif.test(s)).length;
      const n = count(texts);
      if(n!==item.attendu[0] || texts.length!==item.attendu[1]) throw Error('le calcul diffère du bulletin');
      const original = rule.motif.test(texts[0]);
      const copy = texts.slice();
      copy[0] = original?'Texte témoin':rule.exemple;
      if(count(copy)!==n+(original?-1:1)) throw Error('contre-épreuve en échec');
      output.textContent = n+' sur '+texts.length+' · chiffre publié retrouvé. Sur la copie témoin, le total passe à '+count(copy)+'.';
    } catch(error) {
      output.textContent = 'Vérification interrompue · '+error.message;
    } finally { button.disabled=false; }
  };
}
