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
  const C = window.DuckieCompanions;
  const controls = new Map();
  const section = document.createElement('div');
  section.style.cssText = 'margin:14px 0;padding:12px;border-radius:14px;background:#f1f7fc';
  const title = document.createElement('strong');
  title.textContent = 'Companions';
  const note = document.createElement('p');
  note.textContent = 'Lock keeps progress. Reset clears progress and lets you earn the introduction again. Changes apply when you save.';
  section.append(title, note);
  roster.after(section);
  for (const [id, {name, owner}] of Object.entries(C.ROSTER)) {
    const label = document.createElement('label');
    const select = document.createElement('select');
    select.name = 'companion-' + id;
    const stats = document.createElement('span');
    label.append(name + ' · ' + (CHARACTERS[owner]?.name || owner), stats, select);
    section.append(label);
    controls.set(id, {select, stats});
  }
  function refreshCompanions() {
    const copy = structuredClone(save);
    for (const [id, {select, stats}] of controls) {
      const r = C.get(copy, id);
      const current = !r.unlocked ? 'Locked' : r.placement === 'placed' ? 'Placed' : 'In inventory';
      stats.textContent = ' · ' + r.affection + ' ♥';
      select.replaceChildren(new Option(current + ' (keep)', ''));
      if (r.unlocked) select.add(new Option('Lock', 'lock'));
      if (!r.unlocked) select.add(new Option('Unlock to inventory', 'inventory'));
      else if (r.placement === 'placed') select.add(new Option('Return to inventory', 'inventory'));
      if (!r.unlocked || r.placement !== 'placed') select.add(new Option('Place in owner’s Hub', 'placed'));
      select.add(new Option('Reset and lock…', 'reset'));
    }
  }
  const mushiKeys = ['dd-test:duckieMushiScene_v425', 'dd-test:duckieMushiScene_force'];
  function applyCompanions(next) {
    const resets = [...controls].filter(([, c]) => c.select.value === 'reset').map(([id]) => C.ROSTER[id].name);
    if (resets.length && !confirm('Reset ' + resets.join(', ') + '?\n\nThis locks the selected companions and clears their affection, taps, gift history and introduction progress. Used gifts are not refunded.')) return false;
    for (const [id, {select}] of controls) {
      const action = select.value;
      if (!action) continue;
      const r = C.get(next, id);
      if (action === 'reset') {
        delete next.companions.items[id];
        C.ensure(next);
        if(id==="fuwafuwa"||id==="pep")C.get(next,id).flags.testAutoUnlockBlocked=true;
        const parent = {parapara:'minako', renji:'osamu'}[id];
        if (parent && next.loveInterests?.[parent]) next.loveInterests[parent].introCompleted = false;
        // Reunion completion belongs to the initiating sibling, not the one earned.
        const source = {nemunemu:'parapara', mimori:'renji'}[id];
        if (source) {
          const flags = C.get(next, source).flags;
          delete flags.siblingReunionDone;
          delete flags.siblingReunionPending;
        }
      } else if (action === 'lock') {
        C.setPlacement(next, id, 'inventory');
        r.unlocked = false;
        r.unlockedAt = 0;
        if(id==="fuwafuwa"||id==="pep")r.flags.testAutoUnlockBlocked=true;
      } else {
        delete r.flags.testAutoUnlockBlocked;
        C.unlock(next, id);
        C.setPlacement(next, id, action);
      }
    }
    return true;
  }
  const amount = () => { field('quantity').value = save.inventory?.[item.value] || 0; };
  item.onchange = amount;
  let snapshot;
  function refresh() {
    snapshot = localStorage.getItem(STORAGE_KEY);
    field('coins').value = save.coins || 0;
    field('bucks').value = save.taskProgression?.duckBucks || 0;
    for (const [id, box] of checks) box.checked = isCharacterUnlocked(id);
    refreshCompanions();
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
    if (!applyCompanions(next)) return;
    C.rescaleEggs(next);
    const removed = [];
    try {
      if (controls.get('mushi').select.value === 'reset') {
        for (const key of mushiKeys) {
          const old = localStorage.getItem(key);
          if (old !== null) {
            localStorage.removeItem(key);
            removed.push([key, old]);
          }
        }
      }
      localStorage.setItem(STORAGE_KEY, JSON.stringify(next));
      save = next;
    } catch {
      for (const [key, old] of removed) localStorage.setItem(key, old);
      status.textContent = 'Could not save changes. Check device storage.';
      return;
    }
    location.reload();
  };
})();
