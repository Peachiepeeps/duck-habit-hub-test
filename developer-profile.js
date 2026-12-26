// Loaded only by Duckie Days TEST. Use the ordinary game save, never production storage.
(() => {
  const panel = document.getElementById('developerProfile');
  if (!panel || !location.pathname.startsWith('/duck-habit-hub-test/') ||
      STORAGE_KEY !== 'dd-test:duckHabitHubSave_v1') return;
  panel.hidden = false;
  const field = name => panel.elements.namedItem(name);
  const item = field('item');
  const status = panel.querySelector('output');
  const roster = panel.querySelector('fieldset');
  const entries = Object.entries(ITEMS).sort(([a,x],[b,y]) =>
    (x.name || a).localeCompare(y.name || b));
  for (const [key, data] of entries) item.add(new Option(data.name || key, key));
  const checks = new Map();
  for (const [id, data] of Object.entries(CHARACTERS)) {
    const label = document.createElement('label');
    const box = document.createElement('input');
    box.type = 'checkbox';
    box.disabled = id === 'peep';
    checks.set(id, box);
    label.append(box, data.name || id);
    roster.append(label);
  }
  const amount = () => { field('quantity').value = save.inventory?.[item.value] || 0; };
  item.onchange = amount;
  let snapshot;
  function refresh() {
    snapshot = localStorage.getItem(STORAGE_KEY);
    field('coins').value = save.coins || 0;
    field('bucks').value = save.taskProgression?.duckBucks || 0;
    for (const [id, box] of checks) box.checked = isCharacterUnlocked(id);
    amount();
    status.textContent = '';
  }
  panel.querySelector('details').ontoggle = e => { if (e.target.open) refresh(); };
  panel.onsubmit = event => {
    event.preventDefault();
    if (snapshot !== localStorage.getItem(STORAGE_KEY)) {
      refresh();
      status.textContent = 'Progress changed. Check the refreshed values and try again.';
      return;
    }
    const next = structuredClone(save);
    const values = ['coins','bucks','quantity'].map(key => field(key).valueAsNumber);
    if (!values.every(n => Number.isSafeInteger(n) && n >= 0 && n <= 999999999)) return;
    next.coins = values[0];
    next.taskProgression ??= {};
    next.taskProgression.duckBucks = values[1];
    next.unlockedCharacters = [...checks].filter(([id, box]) => id === 'peep' || box.checked).map(([id]) => id);
    next.testRosterEdited = true;
    if (!next.unlockedCharacters.includes(next.selectedCharacter)) next.selectedCharacter = 'peep';
    if (item.value && Object.hasOwn(ITEMS, item.value)) {
      next.inventory ??= {};
      if (values[2]) next.inventory[item.value] = values[2];
      else delete next.inventory[item.value];
    }
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(next));
      save = next;
    } catch {
      status.textContent = 'Could not save changes. Check device storage.';
      return;
    }
    location.reload();
  };
})();
