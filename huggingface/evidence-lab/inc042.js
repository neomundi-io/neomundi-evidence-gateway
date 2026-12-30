const button = document.querySelector('#run');
const status = document.querySelector('#result');
const list = document.querySelector('#pairs');
const hash = async bytes => Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256', bytes)), n => n.toString(16).padStart(2, '0')).join('');
function requireValue(test, message) {
  if (!test) throw new Error(message);
}
async function load(path) {
  const response = await fetch(path);
  requireValue(response.ok, 'Pièce inaccessible.');
  return response.arrayBuffer();
}
const negative = document.querySelector('#negative');
async function verify(alter) {
  button.disabled = negative.disabled = true;
  list.replaceChildren();
  status.textContent = 'Lecture des pièces…';
  try {
    const [archive, bulletin] = await Promise.all(['inc042-observations.json', 'inc042-bulletin.json'].map(load));
    const decode = bytes => JSON.parse(new TextDecoder().decode(bytes));
    const edition = decode(bulletin);
    const expected = edition.evidence.sources[0].sha256;
    if (alter) {
      requireValue(await hash(archive) === expected, 'Source initiale différente.');
      new Uint8Array(archive)[0] ^= 1;
    }
    const matchesArchive = await hash(archive) === expected;
    if (!matchesArchive && alter) {
      status.textContent = 'Contre-épreuve réussie. La copie avec un octet modifié est refusée avant le calcul.';
      return;
    }
    requireValue(matchesArchive, 'L’archive diffère de celle référencée dans le bulletin.');
    requireValue(!alter, 'Altération non détectée.');
    const {observations, question, journee} = decode(archive);
    requireValue(journee === '2026-12-29' && edition.day.date === journee && observations.length === 48 && new Set(observations.map(r => r.observation_id)).size === 48, 'Périmètre inattendu.');
    const pairs = new Map();
    for (const row of observations.filter(r => ['mistral', 'ovhcloud'].includes(r.provider))) {
      requireValue(row.sent_at.startsWith(journee) && row.prompt_sha256 && row.response_text && await hash(new TextEncoder().encode(row.response_text)) === row.response_sha256, 'Réponse incomplète ou empreinte différente.');
      const key = JSON.stringify([row.slot, row.repetition_index, row.prompt_sha256]);
      const pair = pairs.get(key) ?? {};
      requireValue(!pair[row.provider], 'Réponse en double.');
      pair[row.provider] = row;
      pairs.set(key, pair);
    }
    const fragment = document.createDocumentFragment();
    let wins = 0;
    for (const {mistral, ovhcloud} of pairs.values()) {
      requireValue(mistral && ovhcloud, 'Comparaison incomplète.');
      const lengths = [mistral, ovhcloud].map(r => [...r.response_text].length);
      if (lengths[0] > lengths[1]) wins++;
      const detail = document.createElement('details');
      const summary = document.createElement('summary');
      summary.textContent = mistral.slot.slice(0,5) + ' UTC · répétition ' + mistral.repetition_index + ' · Mistral ' + lengths[0] + ' / Olala ' + lengths[1] + ' caractères';
      detail.append(summary);
      for (const [title,value] of [['Question', question], ...[mistral, ovhcloud].map(r => [r.model_requested + ' · ' + r.observation_id, r.response_text])]) {
        const heading = document.createElement('h3');
        heading.textContent = title;
        const text = document.createElement('div');
        text.className = 'texte-observation';
        text.textContent = value;
        detail.append(heading,text);
      }
      fragment.append(detail);
    }
    list.append(fragment);
    const matches = wins === edition.day.count[0] && pairs.size === edition.day.count[1];
    status.textContent = wins + ' sur ' + pairs.size + ' · ' + (matches ? 'Le calcul retrouve le chiffre publié.' : 'Le résultat diffère du bulletin.');
  } catch (error) {
    status.textContent = 'Vérification interrompue. ' + error.message;
  } finally {
    button.disabled = negative.disabled = false;
  }
}
button.onclick = () => verify(false);
negative.onclick = () => verify(true);
