"""Duckie Days TEST browser regression, run with python tests/parent-progression-browser.py [source-root].
Uses production scripts/HTML, deterministic encounter rolls, temporary localhost and browser storage.
Network requests outside localhost are blocked; image/CSS substitution isolates state assertions.
Install Python Playwright and Chromium, or supply CHROMIUM_EXECUTABLE.
"""
import base64, http.server, json, os, pathlib, sys, threading
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else pathlib.Path(__file__).resolve().parents[1]).resolve()
SAVE='dd-test:duckHabitHubSave_v1'; LIVE='duckHabitHubSave_v1'
PNG=base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAACklEQVR4nGNgAAIAAAUAAQ0KLa4AAAAASUVORK5CYII=')
class Quiet(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*args): pass
 def __init__(self,*args,**kwargs): super().__init__(*args,directory=ROOT,**kwargs)
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),Quiet)
threading.Thread(target=server.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{server.server_port}'
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path=os.getenv('CHROMIUM_EXECUTABLE') or None,args=['--no-sandbox'])
 context=browser.new_context(service_workers='block')
 def route(r):
  if not r.request.url.startswith(url+'/'): r.abort()
  elif r.request.resource_type=='image': r.fulfill(status=200,content_type='image/png',body=PNG)
  elif r.request.resource_type=='stylesheet': r.fulfill(status=200,content_type='text/css',body='.hidden{display:none!important}')
  else:r.continue_()
 context.route('**/*',route)
 page=context.new_page(); page.set_default_timeout(5000)
 errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.goto(url+'/duck-quest/index.html',wait_until='domcontentloaded')
 page.evaluate("""([key,live])=>{localStorage.setItem(key,JSON.stringify({unlockedCharacters:['peep','momoko','shiyu'],selectedCharacter:'momoko',duckQuest:{activeCharacter:'momoko'},characterUnlockedItems:{momoko:['test-existing-item']},duckCollectionCounts:{'test-existing-duck':3},tradingCards:{owned:{'test-existing-card':7}},testSentinel:'preserve'}));localStorage.setItem(live,'TEST-LIVE-SENTINEL')}""",[SAVE,LIVE])
 def reload_quest():
  page.goto(url+'/duck-quest/index.html',wait_until='domcontentloaded')
  assert page.evaluate("()=>window.DuckieLoveInterests.activeCharacterId()")== 'momoko'
  page.evaluate('()=>{Math.random=()=>.99;beginRun()}') # deterministic ordinary (non-SR) reward fixture
 def storage():return page.evaluate('k=>JSON.parse(localStorage.getItem(k))',SAVE)
 def select(rolls,title):
  page.evaluate("""rolls=>{const orig=Math.random;let i=0;Math.random=()=>i<rolls.length?rolls[i++]:.99;try{nextEncounter()}finally{Math.random=orig}}""",rolls)
  assert title in page.locator('#encounterLabel').text_content(), page.locator('#encounterLabel').text_content()
 def lines(n,finish=True):
  return page.evaluate("""([n,finish])=>{const lines=[];for(let i=0;i<n;i++){let b=document.querySelector('#eventChoiceActions .love-interest-dialogue-actions button');if(!b)throw new Error('Missing button '+i);if(finish&&b.textContent!==(i===n-1?'Finish':'Next'))throw new Error('Unexpected '+i+' '+b.textContent);lines.push(document.querySelector('#battleMessage').textContent);if(finish||i<n-1)b.click()}return lines}""",[n,finish])
 def click(selector):
  page.evaluate('s=>{let el=document.querySelector(s);if(!el)throw new Error("Missing "+s);el.click()}',selector)
 def counts(parent,n):
  d=storage(); assert d['duckCollectionCounts'][parent+'-duck']==n;assert d['tradingCards']['owned']['r-love-'+parent]==n
  assert d['testSentinel']=='preserve' and d['duckCollectionCounts']['test-existing-duck']==3 and d['tradingCards']['owned']['test-existing-card']==7 and 'test-existing-item' in d['characterUnlockedItems']['momoko']
  assert page.evaluate('k=>localStorage.getItem(k)',LIVE)=='TEST-LIVE-SENTINEL'
 def next_reward():click('#eventChoiceActions .love-interest-reward-popup-v290 button')
 def welcome(name,comp):
  page.locator('.companion-welcome-overlay').wait_for()
  assert 'Welcome Home, '+name+'!' in page.locator('.companion-welcome-overlay').inner_text()
  card=page.locator('.companion-welcome-overlay [role="dialog"]')
  assert card.evaluate("""e=>{const [x,im,h,p,ok]=e.children;const c=getComputedStyle(e),i=getComputedStyle(im);return c.borderWidth==='3px'&&c.borderRadius==='18px'&&c.padding==='18px 16px 14px'&&i.width==='120px'&&i.height==='120px'&&i.borderRadius==='20px'&&getComputedStyle(h).fontSize==='19px'&&getComputedStyle(p).fontSize==='13px'&&getComputedStyle(x).width==='28px'&&getComputedStyle(ok).borderRadius==='999px'}""")
  rec=storage()['companions']['items'][comp];assert rec['unlocked'] and rec['placement']=='inventory' and rec['affection']==0
  click('.companion-welcome-overlay button:last-child')
 # First reunion only commits on final dialogue; both independent parents.
 reload_quest();select([0,.4],'One More Hug!')
 assert len(lines(8,False))==8; assert not storage().get('loveInterests',{}).get('minako',{}).get('encountered')
 click('#eventChoiceActions .love-interest-dialogue-actions button')
 counts('minako',1);d=storage();assert d['loveInterests']['minako']['firstReunionComplete'] and not d['loveInterests']['osamu'].get('encountered')
 assert page.evaluate("()=>[npcQuestEncounterCount('minako'),npcQuestEncounterCount('osamu'),npcQuestUnlocked('minako')]")==[1,0,False]
 assert set(['dress-minako-yukata','minako-hairpin','shoes-minako-sandals'])<=set(d['characterUnlockedItems']['momoko'])
 next_reward();assert page.evaluate('()=>currentRun.index')==1; print('PASS Minako first reunion / exact rewards / normal continuation')
 reload_quest();counts('minako',1);select([0,.9],"Daddy's Little Girl"); assert len(lines(8))==8
 counts('osamu',1);assert {'top-osamu-sweater','bottom-osamu-shorts'}<=set(storage()['characterUnlockedItems']['momoko'])
 assert page.evaluate("()=>[npcQuestEncounterCount('minako'),npcQuestEncounterCount('osamu')]")==[1,1]
 next_reward(); reload_quest();counts('minako',1);counts('osamu',1); print('PASS Osamu first reunion / separate rewards / reload both')
 # Intro after discovery, not auto-placed; no additional duck/card or outfit.
 select([0,.4,0],'FAMILY INTRODUCTION');assert len(lines(12))==12;welcome('Para-Para','parapara');counts('minako',1)
 reload_quest();assert storage()['companions']['items']['parapara']['unlocked']
 select([0,.9,0],'FAMILY INTRODUCTION');assert len(lines(12))==12;welcome('Renji','renji');counts('osamu',1)
 reload_quest();assert storage()['companions']['items']['renji']['unlocked']; print('PASS natural Para-Para and Renji introductions, original compact layout, manual placement, reload')
 assert page.evaluate("()=>[npcQuestEncounterCount('minako'),npcQuestEncounterCount('osamu')]")==[1,1]
 print('PASS both first reunions count once; introductions count zero')
 # Repeat alternation and stable first-repeat coin flip across unfinished refresh.
 select([0,.4,.1],'FAMILY ENCOUNTER');first=page.locator('#battleMessage').text_content();assert storage()['loveInterests']['minako']['repeatFirst']==0
 reload_quest();select([0,.4,.99],'FAMILY ENCOUNTER');assert page.locator('#battleMessage').text_content()==first
 lines(4);counts('minako',2);next_reward(); reload_quest();select([0,.4,.99],'FAMILY ENCOUNTER');assert page.locator('#battleMessage').text_content()!=first
 lines(4);counts('minako',3);next_reward();reload_quest();counts('minako',3)
 select([0,.9,.9],'FAMILY ENCOUNTER');lines(4);counts('osamu',2);next_reward();reload_quest();counts('osamu',2);print('PASS repeats, alternation, interrupted selection, rewards persist')
 # Force both bridge and fallback storage writes to fail. No phantom reward.
 select([0,.9,.9],'FAMILY ENCOUNTER');lines(4,False)
 result=page.evaluate("""k=>{
  const original=Storage.prototype.setItem;
  Storage.prototype.setItem=function(key,val){if(key===k)throw new DOMException('TEST injected write failure','QuotaExceededError');return original.call(this,key,val)};
  const button=document.querySelector('#eventChoiceActions .love-interest-dialogue-actions button');
  let failed;
  try{button.click();failed={disk:JSON.parse(localStorage.getItem(k)).duckCollectionCounts['osamu-duck'],memory:hubSave.duckCollectionCounts['osamu-duck'],card:hubSave.tradingCards.owned['r-love-osamu'],disabled:button.disabled,notice:!!document.querySelector('[data-parent-save-error]'),popup:!!document.querySelector('.love-interest-reward-popup-v290')};}
  finally{Storage.prototype.setItem=original}
  if(!button.disabled)button.click();
  return failed;
 }""",SAVE)
 assert result=={'disk':2,'memory':2,'card':2,'disabled':False,'notice':True,'popup':False},result
 counts('osamu',3);next_reward();reload_quest();counts('osamu',3)
 print('PASS injected failed commit / retry exactly once / reload')
 # Six real completed ordinary repeats per parent to reach nine. No fixture grants.
 for number in range(4,10):
  for parent,roll in [('minako',.4),('osamu',.9)]:
   select([0,roll,.99],'FAMILY ENCOUNTER');lines(4);counts(parent,number)
   assert storage()['loveInterests'][parent]['duckQuestEncountersV412']==number
   next_reward();reload_quest()
 assert page.evaluate("()=>[npcQuestEncounterCount('minako'),npcQuestEncounterCount('osamu'),npcQuestUnlocked('minako'),npcQuestUnlocked('osamu')]")==[9,9,False,False]
 def menu():
  page.goto(url+'/duck-quest/index.html',wait_until='domcontentloaded')
  click('#switchQuestOc')
 def option(parent):return page.locator('#questOcPicker [data-character-id="'+parent+'"]')
 menu()
 for parent in ['minako','osamu']:
  assert option(parent).is_disabled() and '9/10' in option(parent).inner_text()
  assert parent in option(parent).locator('img.quest-oc-choice-sprite').get_attribute('src').lower()
 print('PASS actual ordinary reunions reach independent 9/10 and locked menu with original portraits')
 # Failure at threshold leaves both durable and in-memory counts at nine, no notice,
 # then original Finish retry counts exactly once. Unfinished refresh also counts zero.
 reload_quest();select([0,.4,.99],'FAMILY ENCOUNTER');lines(4,False)
 reload_quest();assert page.evaluate("()=>npcQuestEncounterCount('minako')")==9
 for parent,roll,other in [('minako',.4,'osamu'),('osamu',.9,'minako')]:
  select([0,roll,.99],'FAMILY ENCOUNTER')
  lines(4,False)
  result=page.evaluate("""([k,p,o])=>{
   window.TESTParentUnlocks=[];
   window.addEventListener('duckie-npc-quest-unlocked',e=>window.TESTParentUnlocks.push(e.detail.id));
   const original=Storage.prototype.setItem, b=document.querySelector('#eventChoiceActions .love-interest-dialogue-actions button');
   Storage.prototype.setItem=function(key,val){if(key===k)throw new DOMException('TEST injected threshold failure','QuotaExceededError');return original.call(this,key,val)};
   let fail;
   try{b.click();fail={count:npcQuestEncounterCount(p),disk:JSON.parse(localStorage.getItem(k)).loveInterests[p].duckQuestEncountersV412,unlocked:npcQuestUnlocked(p),other:npcQuestEncounterCount(o),notice:window.TESTParentUnlocks.slice(),retry:!b.disabled};}
   finally{Storage.prototype.setItem=original}
   b.click();b.click();
   return {fail,after:npcQuestEncounterCount(p),unlocked:npcQuestUnlocked(p),other:npcQuestEncounterCount(o),notices:window.TESTParentUnlocks};
  }""",[SAVE,parent,other])
  other_count=9 if parent=='minako' else 10
  assert result=={'fail':{'count':9,'disk':9,'unlocked':False,'other':other_count,'notice':[],'retry':True},'after':10,'unlocked':True,'other':other_count,'notices':[parent]},result
  counts(parent,10);next_reward();reload_quest()
  assert page.evaluate('p=>npcQuestUnlocked(p)',parent)
 print('PASS both threshold failures/retries, exact rewards, independent unlock notifications and reload')
 # Subsequent repeat keeps 10/10 but continues to pay one ordinary reward.
 select([0,.4,.99],'FAMILY ENCOUNTER');lines(4);counts('minako',11)
 assert storage()['loveInterests']['minako']['duckQuestEncountersV412']==10
 next_reward();menu()
 for parent,other in [('minako','osamu'),('osamu','minako')]:
  assert not option(parent).is_disabled() and 'Playable unlocked' in option(parent).inner_text()
  option(parent).click()
  assert page.evaluate('p=>activeCharacterId===p && activeHeroProgress().level===1 && activeSkills()[0].id==="npc-quick-strike" && heroIdleFrames().every(x=>x.includes(p))',parent)
  assert storage()['duckQuest']['activeCharacter']==parent
  page.reload(wait_until='domcontentloaded')
  assert page.evaluate('p=>activeCharacterId===p',parent)
  page.evaluate('()=>{Math.random=()=>.99;beginRun()}') # deterministic ordinary (non-SR) reward fixture
  assert page.evaluate('p=>currentRun && activeCharacterId===p && currentRun.hp>0',parent)
  menu()
 print('PASS both newly playable heroes select, start actual runs, use generic skills/idle art, and persist independently')
 # Existing recorded ordinary history is sufficient, never infer from collectibles or intros.
 # Use a disposable clone with old explicit count absent and no reward replay.
 page.evaluate("""k=>{const d=JSON.parse(localStorage.getItem(k));delete d.loveInterests.minako.duckQuestEncountersV412;d.loveInterests.osamu.duckQuestEncountersV412=10;d.loveInterests.osamu.repeatsCompleted=1;d.duckQuest.activeCharacter='momoko';localStorage.setItem(k,JSON.stringify(d))}""",SAVE)
 reload_quest();assert page.evaluate("()=>npcQuestEncounterCount('minako')===10 && npcQuestEncounterCount('osamu')===10")
 counts('minako',11);counts('osamu',10)
 assert page.evaluate("()=>parentQuestEncounterCount({introCompleted:true})===0 && parentQuestEncounterCount({encountered:true,repeatsCompleted:8})===9 && parentQuestEncounterCount({firstReunionComplete:true,repeatsCompleted:0})===1")
 print('PASS recorded prior first/repeat history and explicit earned counter preserved without extra rewards')
 # Independent Task Buddy natural gate: no force flag, no direct intro helper.
 page.evaluate("""()=>localStorage.setItem('dd-test:duckieTaskBuddyRoom_v7',JSON.stringify({owner:'shiyu',roommates:{shiyu:'yukine'},buddyProgress:{shiyu:{happiness:100},yukine:{happiness:100}}}))""")
 page.goto(url+'/task-buddy-beta.html',wait_until='domcontentloaded');click('#launch')
 page.locator('.mushi-scene-box').wait_for(timeout=10000)
 page.evaluate("""()=>{for(let i=0;i<16;i++){const b=document.querySelector('.mushi-next');if(!b||b.textContent!==(i===15?'Finish':'Next ▸'))throw new Error('Mushi line '+i);b.click()}}""")
 page.locator('.mushi-welcome').wait_for();assert 'Welcome Home, Mushi!' in page.locator('.mushi-welcome').inner_text()
 assert page.locator('.mushi-welcome').evaluate("""e=>{const c=getComputedStyle(e),i=getComputedStyle(e.querySelector('canvas'));return c.borderWidth==='3px'&&c.borderRadius==='18px'&&c.padding==='18px 16px 14px'&&i.width==='120px'&&i.height==='120px'&&i.borderRadius==='20px'&&getComputedStyle(e.querySelector('h2')).fontSize==='19px'&&getComputedStyle(e.querySelector('p')).fontSize==='13px'&&getComputedStyle(e.querySelector('.mushi-ok')).borderRadius==='999px'}""")
 rec=storage()['companions']['items']['mushi'];assert rec['unlocked'] and rec['placement']=='inventory'
 click('.mushi-ok');reload_quest();assert storage()['companions']['items']['mushi']['unlocked']
 print('PASS Mushi natural 16-line introduction, original compact layout and reload (standalone Task Buddy)')
 assert not errors, errors
 browser.close()
 server.shutdown()
