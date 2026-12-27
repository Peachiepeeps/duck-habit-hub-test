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
  page.evaluate('()=>{const rng=Math.random;Math.random=()=>.99;try{beginRun()}finally{Math.random=rng}}')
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
  rec=storage()['companions']['items'][comp];assert rec['unlocked'] and rec['placement']=='inventory' and rec['affection']==0
  click('.companion-welcome-overlay button:last-child')
 # First reunion only commits on final dialogue; both independent parents.
 reload_quest();select([0,.4],'One More Hug!')
 assert len(lines(8,False))==8; assert not storage().get('loveInterests',{}).get('minako',{}).get('encountered')
 click('#eventChoiceActions .love-interest-dialogue-actions button')
 counts('minako',1);d=storage();assert d['loveInterests']['minako']['firstReunionComplete'] and not d['loveInterests']['osamu'].get('encountered')
 assert set(['dress-minako-yukata','minako-hairpin','shoes-minako-sandals'])<=set(d['characterUnlockedItems']['momoko'])
 next_reward();assert page.evaluate('()=>currentRun.index')==1; print('PASS Minako first reunion / exact rewards / normal continuation')
 reload_quest();counts('minako',1);select([0,.9],"Daddy's Little Girl"); assert len(lines(8))==8
 counts('osamu',1);assert {'top-osamu-sweater','bottom-osamu-shorts'}<=set(storage()['characterUnlockedItems']['momoko'])
 next_reward(); reload_quest();counts('minako',1);counts('osamu',1); print('PASS Osamu first reunion / separate rewards / reload both')
 # Intro after discovery, not auto-placed; no additional duck/card or outfit.
 select([0,.4,0],'FAMILY INTRODUCTION');assert len(lines(12))==12;welcome('Para-Para','parapara');counts('minako',1)
 reload_quest();assert storage()['companions']['items']['parapara']['unlocked']
 select([0,.9,0],'FAMILY INTRODUCTION');assert len(lines(12))==12;welcome('Renji','renji');counts('osamu',1)
 reload_quest();assert storage()['companions']['items']['renji']['unlocked']; print('PASS natural Para-Para and Renji introductions, manual placement, reload')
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
 # Independent Task Buddy natural gate: no force flag, no direct intro helper.
 page.evaluate("""()=>localStorage.setItem('dd-test:duckieTaskBuddyRoom_v7',JSON.stringify({owner:'shiyu',roommates:{shiyu:'yukine'},buddyProgress:{shiyu:{happiness:100},yukine:{happiness:100}}}))""")
 page.goto(url+'/task-buddy-beta.html',wait_until='domcontentloaded');click('#launch')
 page.locator('.mushi-scene-box').wait_for(timeout=10000)
 page.evaluate("""()=>{for(let i=0;i<16;i++){const b=document.querySelector('.mushi-next');if(!b||b.textContent!==(i===15?'Finish':'Next ▸'))throw new Error('Mushi line '+i);b.click()}}""")
 page.locator('.mushi-welcome').wait_for();assert 'Welcome Home, Mushi!' in page.locator('.mushi-welcome').inner_text()
 rec=storage()['companions']['items']['mushi'];assert rec['unlocked'] and rec['placement']=='inventory'
 click('.mushi-ok');reload_quest();assert storage()['companions']['items']['mushi']['unlocked']
 print('PASS Mushi natural 16-line introduction and reload (standalone Task Buddy)')
 assert not errors, errors
 browser.close()
 server.shutdown()
