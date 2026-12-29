"""Integration test for TEST only; Python Playwright, Chromium, repository source root.
Localhost disposable save; media/CSS substituted; no phone/artwork or live deployment.
CHROMIUM_EXECUTABLE=/path/to/chromium python tests/companion-integration-browser.py
"""
import base64,http.server,os,pathlib,subprocess,sys,threading
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else pathlib.Path(__file__).resolve().parents[1]).resolve()
SAVE='dd-test:duckHabitHubSave_v1';LIVE='duckHabitHubSave_v1'
PNG=base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAACklEQVR4nGNgAAIAAAUAAQ0KLa4AAAAASUVORK5CYII=')
# CI uses a sparse checkout without PNGs. Read the exact original sprite bytes
# from the checked-out Git revision, as the other real-art suites do.
ART_NAMES=['Nemu-Nemu.png','Nemu-nemu-bounce.png','Mimori.png','Mimori-laugh.png','Peeper.png','Peepers-squish.png']
def art_bytes(name):
 path='assets/companions/'+name
 file=ROOT/path
 return file.read_bytes() if file.is_file() else subprocess.check_output(['git','show','HEAD:'+path],cwd=ROOT)
ASSETS={name:art_bytes(name) for name in ART_NAMES}
CSS='.hidden{display:none!important} #stage{position:relative;width:390px;height:700px} #roomBookImage{width:60px;height:60px} #peepLayers{width:200px;height:300px} #furnitureDuckLayer{width:120px;height:180px}'
class Quiet(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
 def __init__(self,*args,**kwargs):super().__init__(*args,directory=ROOT,**kwargs)
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),Quiet)
threading.Thread(target=server.serve_forever,daemon=True).start()
URL=f'http://127.0.0.1:{server.server_port}'
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path=os.getenv('CHROMIUM_EXECUTABLE') or None,args=['--no-sandbox'])
 ctx=browser.new_context(service_workers='block',viewport={'width':390,'height':844})
 def route(r):
  if not r.request.url.startswith(URL+'/'):r.abort()
  elif r.request.resource_type=='image':r.fulfill(status=200,content_type='image/png',body=ASSETS.get(r.request.url.split('/')[-1].split('?')[0],PNG))
  elif r.request.resource_type=='stylesheet':r.fulfill(status=200,content_type='text/css',body=CSS)
  else:r.continue_()
 ctx.route('**/*',route)
 page=ctx.new_page();page.set_default_timeout(8000);errors=[]
 page.on('pageerror',lambda e:errors.append(str(e)))
 def read():return page.evaluate('k=>JSON.parse(localStorage.getItem(k))',SAVE)
 def rec(id):return read()['companions']['items'][id]
 def click(sel,frame=page):frame.locator(sel).wait_for(state='attached');frame.locator(sel).evaluate('(el)=>el.click()')
 def button(text,scope='#cmpOverlay',frame=page):frame.locator(scope).get_by_role('button',name=text,exact=True).evaluate('(el)=>el.click()')
 def wait(sel):page.locator(sel).wait_for(state='attached')
 def verify_welcome(name,palette,choices):
  card=page.locator('#cmpOverlay').get_by_role('dialog',name='Welcome Home, '+name+'!')
  card.wait_for(state='visible')
  assert card.get_attribute('aria-modal')=='true'
  assert card.locator('h2').inner_text()=='Welcome Home, '+name+'!'
  assert card.get_by_role('button',name='Close').is_visible()
  for label in choices:assert card.get_by_role('button',name=label,exact=True).is_visible()
  page.wait_for_function("""name=>{const c=document.querySelector('#cmpOverlay .cmp-earned-portrait');return c?.getAttribute('aria-label')===name&&c.width===240&&c.height===240&&c.getContext('2d').getImageData(0,0,240,240).data.some((v,i)=>i%4===3&&v>16)}""",arg=name)
  colors=card.evaluate("""e=>{const s=getComputedStyle(e);return [s.backgroundColor,s.borderTopColor,s.color]}""")
  assert colors==palette,colors
  for width,height in [(390,844),(320,640)]:
   page.set_viewport_size({'width':width,'height':height})
   layout=card.evaluate("""e=>{const [x,im,h,p]=e.children;const css=(el,keys)=>keys.map(k=>getComputedStyle(el)[k]);const r=e.getBoundingClientRect();return {card:css(e,['width','boxSizing','borderWidth','borderRadius','padding','textAlign']),portrait:css(im,['width','height','borderRadius','borderWidth']),heading:css(h,['fontSize','margin']),body:css(p,['fontSize','lineHeight','margin']),close:css(x,['width','height','borderRadius','top','right']),buttons:[...e.querySelectorAll('.cmp-earned-ok')].map(b=>css(b,['borderRadius','fontWeight'])),visible:r.left>=0&&r.right<=innerWidth&&r.top>=0&&r.bottom<=innerHeight&&e.scrollWidth<=e.clientWidth,overlay:getComputedStyle(e.parentNode).backgroundColor}}""")
   assert abs(float(layout['card'][0][:-2])-min(width*.86,320))<1,layout
   assert layout['card'][1:]==['border-box','3px','18px','18px 16px 14px','center'],layout
   assert layout['portrait']==['120px','120px','20px','2px'] and layout['heading']==['19px','6px 0px'] and layout['body']==['13px','17.55px','0px 0px 10px'],layout
   assert layout['close']==['28px','28px','50%','6px','6px'] and layout['buttons']==[['999px','700']]*len(choices) and layout['visible'] and layout['overlay']=='rgba(0, 0, 0, 0)',layout
  page.set_viewport_size({'width':390,'height':844})
 def fail_next_save():
  page.evaluate("""k=>{const orig=Storage.prototype.setItem;Storage.prototype.setItem=function(key,value){if(key===k){Storage.prototype.setItem=orig;throw Error('disposable failed save')}return orig.call(this,key,value)}}""",SAVE)
 def hub():page.goto(URL+'/index.html',wait_until='domcontentloaded');wait('#companionPaw')
 def quest(hero):
  page.evaluate('([k,id])=>{const d=JSON.parse(localStorage.getItem(k));d.duckQuest={...d.duckQuest,activeCharacter:id};localStorage.setItem(k,JSON.stringify(d))}',[SAVE,hero])
  page.goto(URL+'/duck-quest/index.html',wait_until='domcontentloaded')
  assert page.evaluate('()=>activeCharacterId')==hero
  page.evaluate('()=>{const rng=Math.random;Math.random=()=>.99;try{beginRun()}finally{Math.random=rng}}')
 def select(id):
  page.evaluate('id=>switchToProfileCharacter(id)',id);page.wait_for_timeout(600)
 def profile(name):
  click('#companionPaw')
  page.locator('#cmpOverlay .cmp-tile',has_text=name).evaluate('(el)=>el.click()')
 def place(name):
  profile(name);button('Come Home?');button('Yes!');assert 'Active' in page.locator('#cmpOverlay').inner_text();click('#cmpOverlay .cmp-x');click('#cmpOverlay .cmp-x')
 hub()
 page.evaluate("""([k,live])=>{const d=JSON.parse(localStorage.getItem(k)||'{}');d.unlockedCharacters=['peep','momoko','shiyu'];d.selectedCharacter='momoko';d.duckQuest={...d.duckQuest,activeCharacter:'momoko'};d.testSentinel='preserve';const C=window.DuckieCompanions;for(const id of ['parapara','renji']){C.unlock(d,id);Object.assign(C.get(d,id),{lifetimeTaps:49,affection:250,dailyKey:C.localDayKey(),dailyTaps:25})}localStorage.setItem(k,JSON.stringify(d));localStorage.setItem(live,'TEST-LIVE-SENTINEL')}""",[SAVE,LIVE])
 hub();place('Para-Para');place('Renji')
 assert rec('parapara')['placement']==rec('renji')['placement']=='placed'
 # Real 50th tap with day's affection exhausted; refresh pending reunion.
 click('[aria-label="Pet Para-Para"]');wait('#cmpOverlay.on .cmp-card');assert 'Para Para called' in page.locator('#cmpOverlay').inner_text()
 assert rec('parapara')['lifetimeTaps']==50 and rec('parapara')['affection']==250
 hub();wait('#cmpOverlay.on .cmp-card');button('Okay!');assert page.locator('#cmpBubble').inner_text()=='Can I come in?';click('#cmpBubble')
 page.get_by_text('Nemu has joined your home!',exact=False).wait_for()
 verify_welcome('Nemu-Nemu',['rgb(214, 233, 250)','rgb(120, 133, 201)','rgb(76, 87, 150)'],['Take a Nap','Stay Here'])
 fail_next_save();button('Stay Here');assert not rec('nemunemu')['unlocked'] and 'Could not save' in page.locator('#cmpOverlay').inner_text()
 hub();wait('#cmpOverlay.on .cmp-card');button('Okay!');click('#cmpBubble');page.get_by_text('Nemu has joined your home!',exact=False).wait_for()
 button('Stay Here');assert rec('nemunemu')['unlocked'] and rec('nemunemu')['placement']=='placed'
 click('[aria-label="Pet Renji"]');page.get_by_text('Someone has come looking for Renji!',exact=True).wait_for();button('Okay!');assert page.locator('#cmpBubble').inner_text()=='Can I visit?';click('#cmpBubble');page.get_by_text('Mimori has joined your home!',exact=False).wait_for()
 verify_welcome('Mimori',['rgb(237, 213, 242)','rgb(185, 121, 181)','rgb(134, 59, 128)'],['Take a Nap','Stay Here'])
 button('Take a Nap');assert rec('mimori')['unlocked'] and rec('mimori')['placement']=='inventory'
 place('Mimori');hub();page.wait_for_timeout(600)
 for name in ['Para-Para','Nemu-Nemu','Renji','Mimori']:assert page.locator(f'[aria-label="Pet {name}"]').count()==1
 assert not page.locator('#cmpOverlay.on').count()
 print('PASS Nemu-Nemu and Mimori actual welcome layout and original art at 390/320px; failed placement save and reload retain pending reunion')
 # Replay is a TEST-only forced visual route; closing must use inventory without extra grants.
 before=rec('mimori')
 page.evaluate("()=>{window.DuckieReunionForce='renji'}");page.get_by_text('Someone has come looking for Renji!',exact=True).wait_for();button('Okay!');click('#cmpBubble');page.locator('#cmpOverlay .cmp-earned-welcome').wait_for();button('Close')
 assert rec('mimori')['placement']=='inventory' and rec('mimori')['unlocked'] and rec('mimori')['unlockedAt']==before['unlockedAt'] and rec('mimori')['affection']==before['affection'];place('Mimori')
 print('PASS sibling X chooses inventory without additional unlock or affection')
 print('PASS sibling 50th-tap unlocks, pending across refresh, Stay Here/Nap, all four placements')
 # Test owner separation and cancel/removal.
 select('shiyu');assert page.locator('#companionLayer button').count()==0
 profile('Para-Para');button('Take a Nap');button('Stay Here');assert rec('parapara')['placement']=='placed';click('#cmpOverlay .cmp-x');click('#cmpOverlay .cmp-x')
 # Natural embedded Buddy Room introduction, actual parent/iframe message.
 page.evaluate("""()=>localStorage.setItem('dd-test:duckieTaskBuddyRoom_v7',JSON.stringify({owner:'shiyu',roommates:{shiyu:'yukine'},buddyProgress:{shiyu:{happiness:100},yukine:{happiness:100}}}))""")
 click('#duckieTaskBuddyBetaOpen');frame=page.frame_locator('#duckieTaskBuddyBetaOverlay iframe')
 click('#launch',frame);frame.locator('.mushi-scene-box').wait_for(timeout=15000)
 for i in range(16):
  b=frame.locator('.mushi-next');assert b.inner_text()==('Finish' if i==15 else 'Next ▸');b.evaluate('(el)=>el.click()')
 frame.locator('.mushi-welcome').wait_for();assert 'Welcome Home, Mushi!' in frame.locator('.mushi-welcome').inner_text()
 assert rec('mushi')['unlocked'] and rec('mushi')['placement']=='inventory'
 hub();place('Mushi');assert rec('mushi')['placement']=='placed'
 print('PASS embedded natural Mushi intro, parent save, reload and Shiyu placement')
 # Actual Peep run exit and production result wrapper triggers hunt.
 quest('peep');page.evaluate('()=>{const r=Math.random;Math.random=()=>0;try{endRun(false)}finally{Math.random=r}}')
 assert page.locator('#peepersHuntHint').count()==1 and rec('peepers')['flags']['huntStarted']
 page.evaluate('()=>renderResult(false)');assert rec('peepers')['flags']['huntRolls']==1
 hub();select('peep')
 for i in range(3):
  wait('[aria-label="Something is hiding here"]');click('[aria-label="Something is hiding here"]');assert rec('peepers')['flags']['huntDiscoveries']==i+1
  assert ('Peepers had fun' if i==2 else 'You spotted Peepers') in page.locator('#cmpOverlay').inner_text()
  if i<2:
   assert page.locator('#cmpOverlay .cmp-card').count()==1 and not page.locator('#cmpOverlay .cmp-earned-welcome').count()
   button('Okay!')
   if i==0:hub()
  else:
   assert rec('peepers')['flags']['earnedWelcomePending'] and rec('peepers')['placement']=='inventory'
   verify_welcome('Peepers',['rgb(255, 250, 236)','rgb(223, 197, 160)','rgb(156, 119, 70)'],['Okay!'])
   fail_next_save();button('Okay!');assert 'Could not save' in page.locator('#cmpOverlay').inner_text() and not rec('peepers')['flags'].get('earnedWelcomeAcknowledged')
   hub();verify_welcome('Peepers',['rgb(255, 250, 236)','rgb(223, 197, 160)','rgb(156, 119, 70)'],['Okay!'])
   button('Close');assert rec('peepers')['flags']['earnedWelcomeAcknowledged']
   hub();page.wait_for_timeout(550);assert not page.locator('#cmpOverlay.on').count()
   print('PASS Peepers final welcome original art and matching responsive layout; first two sightings unchanged, failed acknowledgment and reload recover, Close persists once')
 assert rec('peepers')['unlocked'] and rec('peepers')['placement']=='inventory';place('Peepers')
 print('PASS Peepers run result single roll, 3 discoveries with reload, manual placement')
 # Actual Quest stats and direct damaging enemy action.
 quest('momoko')
 result=page.evaluate("""()=>{const ids=['renji','nemunemu'];const before=peepStats();for(const id of ids)hubSave.companions.items[id].placement='inventory';const base=peepStats();for(const id of ids)hubSave.companions.items[id].placement='placed';return {before,base}}""")
 assert result['before']['attack']==__import__('math').ceil(result['base']['attack']*1.06)
 assert result['before']['defense']==__import__('math').ceil(result['base']['defense']*1.05)
 # Actual normal direct attack; disable other Momoko abilities to isolate Nemu.
 result=page.evaluate("""async()=>{for(const id of ['parapara','renji','mimori'])hubSave.companions.items[id].placement='inventory';
 startEnemy('strawbunny',{suppressIntro:true});currentRun.hp=currentRun.maxHp;currentEnemy.attackNow=10;
 const r=Math.random;Math.random=()=>0;try{const before=currentRun.hp;const dmg=await performEnemyAttack();return {before,after:currentRun.hp,dmg,sleep:currentEnemy.nemuSleepTurns||0}}finally{Math.random=r}}""")
 print('Nemu attack result',result)
 assert result['dmg']>0 and result['before']>result['after'] and result['sleep']>0,'Nemu did not sleep after incoming positive damage'
 print('PASS Renji ATK and Nemu DEF / incoming-damage Sleep activation')
 # Sleep consumes next enemy action, not triggering action.
 result=page.evaluate("""async()=>{const hp=currentRun.hp;await enemyTurn();return {hp,after:currentRun.hp,sleep:currentEnemy.nemuSleepTurns}}""")
 assert result['hp']==result['after'] and result['sleep']==0,result
 # Para dodge and Renji counterattack on actual engine attack boundary.
 result=page.evaluate("""async()=>{const c=hubSave.companions.items; c.parapara.placement='placed';c.nemunemu.placement='inventory';currentRun.hp=currentRun.maxHp;const old=Math.random;Math.random=()=>0;try{let hp=currentRun.hp;let dmg=await performEnemyAttack();return {hp,after:currentRun.hp,dmg,momentum:currentRun.companionFx.momentum}}finally{Math.random=old}}""")
 assert result['hp']==result['after'] and result['dmg']==0 and result['momentum'],result
 result=page.evaluate("""async()=>{const c=hubSave.companions.items;c.parapara.placement='inventory';c.renji.placement='placed';currentRun.hp=5;currentEnemy.hpNow=1000;currentEnemy.maxHp=1000;const old=Math.random;Math.random=()=>0;try{const dmg=await performEnemyAttack();return {hp:currentRun.hp,enemy:currentEnemy.hpNow,dmg}}finally{Math.random=old}}""")
 assert result['hp']==5 and result['enemy']<1000 and result['dmg']==0,result
 # Mimori regular regeneration after real round and emergency on lethal hit.
 result=page.evaluate("""async()=>{const c=hubSave.companions.items;c.renji.placement='inventory';c.mimori.placement='placed';currentRun.hp=20;currentEnemy.attackNow=1;const old=Math.random;Math.random=()=>.99;try{await enemyTurnSequence();let regular=currentRun.hp;currentRun.hp=1;currentEnemy.attackNow=1000;await performEnemyAttack();return {regular,emergency:currentRun.hp,used:currentRun.companionFx.emergencyUsed}}finally{Math.random=old}}""")
 assert result['regular']>19 and result['emergency']>0 and result['used'],result
 print('PASS Para dodge/Momentum readiness, Renji counter, Mimori end-round and emergency healing')
 # Actual defeated enemy + chest opening, deterministic unsuccessful sharing roll.
 quest('shiyu')
 result=page.evaluate("""async()=>{currentRun.plan[currentRun.index]={type:'enemy',enemyId:'strawbunny'};resetDoubleBattleUi();startEnemy('strawbunny',{suppressIntro:true});persistAll();const snap=()=>Object.fromEntries(availableQuestCharacters().filter(id=>id!=='shiyu').map(id=>[id,[questSave[id].level,questSave[id].exp]]));const before=snap();const r=Math.random;Math.random=()=>.99;try{await enemyDefeated();await openPendingChest();window.DuckieVictoryAcknowledge(pendingChest);return {before,after:snap(),exp:currentRun.expEarned}}finally{Math.random=r}}""")
 print('Mushi failed-roll result',result)
 assert result['before']==result['after'] and result['exp']>0,'Mushi shares despite failed 50% roll'
 print('PASS Mushi failed sharing roll (normal boosted EXP remains)')
 # Positive sharing branch, fixed 50%, with a single recipient and actual chest.
 quest('shiyu')
 result=page.evaluate("""async()=>{currentRun.plan[currentRun.index]={type:'enemy',enemyId:'strawbunny'};resetDoubleBattleUi();startEnemy('strawbunny',{suppressIntro:true});persistAll();const snap=()=>Object.fromEntries(availableQuestCharacters().filter(id=>id!=='shiyu').map(id=>[id,[questSave[id].level,questSave[id].exp]]));const before=snap();const r=Math.random;Math.random=()=>0;try{await enemyDefeated();await openPendingChest();window.DuckieVictoryAcknowledge(pendingChest);return {before,after:snap()}}finally{Math.random=r}}""")
 assert sum(result['before'][id]!=result['after'][id] for id in result['before'])==1,result
 print('PASS Mushi successful sharing roll chooses exactly one recipient')
 # Real Peep run selects Attack by deterministic first selection; measure active-only stat.
 quest('peep')
 result=page.evaluate("""()=>{const r=Math.random;Math.random=()=>0;try{beginRun();const c=hubSave.companions.items.peepers;const selected=c.flags.selection.boost;const active=peepStats().attack;c.placement='inventory';const inactive=peepStats().attack;c.placement='placed';return {selected,active,inactive,restored:peepStats().attack}}finally{Math.random=r}}""")
 assert result['selected']=='attack' and result['active']==__import__('math').ceil(result['inactive']*1.10) and result['restored']==result['active'],result
 print('PASS Peepers actual run Attack boost, suspended when removed and restored')
 assert read()['testSentinel']=='preserve' and page.evaluate('k=>localStorage.getItem(k)',LIVE)=='TEST-LIVE-SENTINEL'
 assert not errors,errors
 ctx.close();browser.close()
server.shutdown()
