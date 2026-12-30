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
  const eventKey = 'dd-test:duckieTaskBuddyEvents_v424';
  let eventSnapshot;
  const near = new Map();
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
  const nearTitle = document.createElement('strong');
  nearTitle.textContent = 'One away from unlocking';
  const nearNote = document.createElement('p');
  nearNote.textContent = 'TEST only: fill missing progress to 49/50. Existing progress is kept; the next normal completion or discovery earns the companion. No request rewards are granted by the shortcut. Prepared duck discoveries may trigger normal Duckipedia achievement rewards.';
  section.append(nearTitle, nearNote);
  for (const [id, text] of [['fuwafuwa', 'Fuwa-Fuwa — prepare 49 completed requests'], ['pep', 'Pep — prepare 49 distinct ducks']]) {
    const label = document.createElement('label');
    const box = document.createElement('input');
    box.type = 'checkbox';
    box.name = 'near-' + id;
    const stats = document.createElement('span');
    label.append(box, document.createTextNode(text), stats);
    section.append(label);
    near.set(id, {box, stats});
    box.onchange = () => {
      const select = controls.get(id).select;
      if (box.checked) select.value = '';
      select.disabled = box.checked;
    };
  }
  function parseEvents(raw) {
    if (raw === null) return {};
    const state = JSON.parse(raw);
    if (!state || typeof state !== 'object' || Array.isArray(state)) throw Error('Invalid TEST request data');
    return state;
  }
  const knownDucks = state => new Set((Array.isArray(state.unlockedDucks) ? state.unlockedDucks : [])
    .map(normalizeDuckId).filter(id => id && Object.hasOwn(DUCKS, id)));
  function refreshNear() {
    eventSnapshot = localStorage.getItem(eventKey);
    let eventState;
    try { eventState = parseEvents(eventSnapshot); } catch (_) { eventState = null; }
    const counts = {fuwafuwa:eventState ? C.requestIds(eventState).length : null, pep:knownDucks(save).size};
    for (const [id, {box, stats}] of near) {
      const r = C.get(structuredClone(save), id);
      const target = id === 'fuwafuwa' ? C.REQUEST_THRESHOLD : C.DUCK_THRESHOLD;
      const n = counts[id];
      box.checked = false;
      controls.get(id).select.disabled = false;
      box.disabled = r.unlocked || n === null || n >= target;
      stats.textContent = n === null ? ' · Request data unavailable' : ' · ' + n + '/' + target + (r.unlocked ? ' · Already unlocked' : n >= target ? ' · Threshold reached' : '');
    }
  }
  // Build a TEST-only patch; do not manufacture request events or rewards,
  // and do not call the real duck award functions for fixture discoveries.
  function prepareNear(next, eventRaw) {
    let events = null;
    if (near.get('fuwafuwa').box.checked) {
      const r = C.get(next, 'fuwafuwa');
      const state = parseEvents(eventRaw);
      const ids = new Set(C.requestIds(state));
      if (r.unlocked || ids.size >= C.REQUEST_THRESHOLD) throw Error('Fuwa-Fuwa progress has changed.');
      let i = 1;
      while (ids.size < C.REQUEST_THRESHOLD - 1) ids.add('dd-test:near-fuwa:' + i++);
      // Preserve actual retained historical IDs, pending events, and every
      // other field. This intentionally grants no Task Bucks or happiness.
      if (C.requestIds(state).length !== ids.size) {
        state.fuwaCompletedRequestIds = [...ids];
        events = JSON.stringify(state);
      }
      delete r.flags.testAutoUnlockBlocked;
    }
    if (near.get('pep').box.checked) {
      const r = C.get(next, 'pep');
      const ids = knownDucks(next);
      if (r.unlocked || ids.size >= C.DUCK_THRESHOLD) throw Error('Pep progress has changed.');
      if (!Array.isArray(next.unlockedDucks)) next.unlockedDucks = [];
      if (!next.duckCollectionCounts || typeof next.duckCollectionCounts !== 'object' || Array.isArray(next.duckCollectionCounts)) next.duckCollectionCounts = {};
      // Fill non-common ducks first so a new player still has easy gacha
      // discoveries available. Never overwrite existing counts or discoveries.
      const candidates = Object.keys(DUCKS).filter(id => !ids.has(id))
        .sort((a,b) => Number(gachaRarityForDuck(a)==='common') - Number(gachaRarityForDuck(b)==='common'));
      for (const id of candidates) {
        if (ids.size >= C.DUCK_THRESHOLD - 1) break;
        next.unlockedDucks.push(id);
        next.duckCollectionCounts[id] = Math.max(1, Number(next.duckCollectionCounts[id]) || 0);
        ids.add(id);
      }
      if (ids.size !== C.DUCK_THRESHOLD - 1) throw Error('Not enough available ducks.');
      delete r.flags.testAutoUnlockBlocked;
    }
    return events;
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
    refreshNear();
    amount();
    status.textContent = '';
  }
  panel.querySelector('details').ontoggle = e => { if (e.target.open) refresh(); };
  const unlockThemes = panel.querySelector('#testUnlockAllThemes');
  unlockThemes.onclick = () => {
    if (snapshot !== localStorage.getItem(STORAGE_KEY)) {
      refresh();
      status.textContent = 'Progress changed. Check the refreshed values and try again.';
      return;
    }
    const ids = window.DuckieUiThemeIds;
    if (!Array.isArray(ids) || !ids.includes('classic-cream')) {
      status.textContent = 'Theme catalog unavailable. Reopen the TEST app and try again.';
      return;
    }
    let next;
    try { next = snapshot === null ? structuredClone(save) : JSON.parse(snapshot); }
    catch { status.textContent = "Could not read the TEST save."; return; }
    if (!next || typeof next !== "object" || Array.isArray(next)) return;
    if (!next.duckQuest || typeof next.duckQuest !== 'object' || Array.isArray(next.duckQuest)) next.duckQuest = {};
    const previous = Array.isArray(next.duckQuest.uiThemesUnlocked) ? next.duckQuest.uiThemesUnlocked : [];
    const unlocked = [...new Set([...previous, ...ids])];
    next.duckQuest.uiThemesUnlocked = unlocked;
    try {
      const serialized = JSON.stringify(next);
      localStorage.setItem(STORAGE_KEY, serialized);
      save = next;
      snapshot = serialized;
    } catch {
      status.textContent = 'Could not save changes. Check device storage.';
      return;
    }
    status.textContent = 'All ' + ids.length + ' themes unlocked! Open Duck Quest to try them.';
  };
  panel.onsubmit = event => {
    event.preventDefault();
    if (snapshot !== localStorage.getItem(STORAGE_KEY) ||
        (near.get('fuwafuwa').box.checked && eventSnapshot !== localStorage.getItem(eventKey))) {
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
    if ([...near].some(([id, c]) => c.box.checked && controls.get(id).select.value)) {
      status.textContent = 'Use either near-unlock preparation or a direct companion change.';
      return;
    }
    if (!applyCompanions(next)) return;
    let eventPatch;
    try { eventPatch = prepareNear(next, eventSnapshot); }
    catch (e) { status.textContent = e.message; return; }
    C.rescaleEggs(next);
    const removed = [];
    let eventWritten = false;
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
      if (eventPatch !== null) {
        localStorage.setItem(eventKey, eventPatch);
        eventWritten = true;
      }
      localStorage.setItem(STORAGE_KEY, JSON.stringify(next));
      save = next;
    } catch {
      if (eventWritten) {
        if (eventSnapshot === null) localStorage.removeItem(eventKey);
        else localStorage.setItem(eventKey, eventSnapshot);
      }
      for (const [key, old] of removed) localStorage.setItem(key, old);
      status.textContent = 'Could not save changes. Check device storage.';
      return;
    }
    location.reload();
  };
})();
