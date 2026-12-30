const search = document.querySelector('#nom-outil');
const rows = [...document.querySelectorAll('#comparaison-outils tbody tr')];
document.querySelector('#recherche-outils').hidden = false;
search.addEventListener('input', () => {
  const term = search.value.toLocaleLowerCase('fr').trim();
  let visible = 0;
  for (const row of rows) {
    row.hidden = !row.cells[0].textContent.toLocaleLowerCase('fr').includes(term);
    if (!row.hidden) visible++;
  }
  document.querySelector('#nombre-outils').textContent = term ? ' · ' + visible + (visible > 1 ? ' résultats' : ' résultat') : '';
});
