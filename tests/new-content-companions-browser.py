"""Real disposable Hub/room/Quest/Hatchery routes; no deployed origin."""
import base64,hashlib,http.server,json,os,pathlib,subprocess,threading
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(__file__).resolve().parents[1]
SAVE='dd-test:duckHabitHubSave_v1';EVENTS='dd-test:duckieTaskBuddyEvents_v424';ROOM='dd-test:duckieTaskBuddyRoom_v7';LIVE='duckHabitHubSave_v1'
PNG=base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAACklEQVR4nGNgAAIAAAUAAQ0KLa4AAAAASUVORK5CYII=')
ASSETS={n:subprocess.check_output(['git','show','HEAD:assets/companions/'+n],cwd=ROOT) for n in ['Fuwa-Fuwa.png','Fuwa-Fuwa-wink.png','Pep-idle-1.png','Pep-squish.png']}
EXPECTED={"Fuwa-Fuwa.png":"3f318f44fcb6547c3a79d1fb9adb012d2924d95496d170f83789d348fc084e93","Fuwa-Fuwa-wink.png":"2770501dea29b7fe85c19e70c7f13dfc0ba18ef4b74538d5f723d30977ff6411","Pep-idle-1.png":"81ee13111f85a98b500e4307790a7a2b45200afe0f0f7ff0a1189810003f2a77","Pep-squish.png":"637012baa1d03506bd33324af970cf85792fbb29c7cafa0ee9c2b1e5a7a67ace"}
assert {n:hashlib.sha256(raw).hexdigest() for n,raw in ASSETS.items()}==EXPECTED
class Handler(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
 def __init__(self,*a,**kw):super().__init__(*a,directory=ROOT,**kw)
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),Handler);threading.Thread(target=server.serve_forever,daemon=True).start()
URL=f'http://127.0.0.1:{server.server_port}'
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path=os.getenv('CHROMIUM_EXECUTABLE') or None,args=['--no-sandbox'])
 ctx=browser.new_context(service_workers='block',viewport={'width':390,'height':844})
 def route(r):
  if not r.request.url.startswith(URL+'/'):r.abort()
  elif r.request.resource_type=='image':r.fulfill(status=200,content_type='image/png',body=ASSETS.get(r.request.url.split('/')[-1].split('?')[0],PNG))
  else:r.continue_()
 ctx.route('**/*',route)
 page=ctx.new_page();page.set_default_timeout(10000)
 page.add_init_script("""(()=>{const key='dd-test:warm-clock';const now=Date.now.bind(Date);Date.now=()=>Number(sessionStorage.getItem(key))||now();window.setTestClock=t=>sessionStorage.setItem(key,String(t))})()""")
 def disk():return page.evaluate('k=>JSON.parse(localStorage.getItem(k))',SAVE)
 def click(sel):page.locator(sel).evaluate('e=>e.click()')
 def button(name):page.locator('#cmpOverlay').get_by_role('button',name=name,exact=True).evaluate('e=>e.click()')
 def profile(name):
  click('#companionPaw');page.locator('#cmpOverlay .cmp-tile').filter(has_text=name).evaluate('e=>e.click()')
 def close_profile():click('#cmpOverlay .cmp-x');click('#cmpOverlay .cmp-x')
 def select(id):page.evaluate('id=>switchToProfileCharacter(id)',id)
 def place(name):
  profile(name);button('Come Home?');button('Yes!');close_profile()
 def setclock(t):page.evaluate('t=>setTestClock(t)',t)
 page.goto(URL+'/index.html',wait_until='domcontentloaded')
 page.wait_for_function("()=>!!DuckieCompanionHome")
 # Real art is decoded in browser instead of substituted with the generic test pixel.
 for n,raw in ASSETS.items():
  result=page.evaluate("""async n=>{const im=new Image();im.src='assets/companions/'+n;await im.decode();return [im.naturalWidth,im.naturalHeight]}""",n)
  assert result==[1080,1920],(n,result)
 print('PASS four original Fuwa/Pep source sprites decode at 1080x1920',flush=True)
 page.evaluate("""([k,ev,room,live])=>{save.unlockedCharacters=['peep','angel'];save.unlockedDucks=Object.keys(DUCKS).slice(0,49);save.selectedCharacter='peep';save.inventory['lollipop']=1;save.inventory['flower']=1;save.testFuwaSentinel='keep';persist();const ids=Array.from({length:49},(_,i)=>'v424-1-'+i);localStorage.setItem(ev,JSON.stringify({events:[{id:'v424-2-1',type:'gift',buddy:'annika',item:'pudding',status:'pending',created:1},{id:'v424-2-2',type:'thankyou',sender:'annika',recipient:'peep',status:'finished'}],history:[],fuwaCompletedRequestIds:ids}));localStorage.setItem(room,JSON.stringify({owner:'annika',inventory:{pudding:1},buddyProgress:{annika:{happiness:0,bond:0}}}));localStorage.setItem(live,'LIVE-SENTINEL')}""",[SAVE,EVENTS,ROOM,LIVE])
 page.reload(wait_until='domcontentloaded');page.wait_for_function("()=>!!DuckieCompanionHome")
 assert not disk()['companions']['items']['pep']['unlocked'] and not disk()['companions']['items']['fuwafuwa']['unlocked']
 page.evaluate("()=>unlockDuck(Object.keys(DUCKS)[49])")
 page.wait_for_function("()=>DuckieCompanions.get(save,'pep').unlocked")
 assert disk()['companions']['items']['pep']['placement']=='inventory'
 print('PASS Pep unlocks at actual 50th distinct Duckipedia entry, manual placement',flush=True)
 click('#duckieTaskBuddyBetaOpen')
 page.wait_for_function("()=>document.querySelector('iframe.duckie-task-buddy-beta-frame')?.contentDocument?.getElementById('launch')")
 frame=next(f for f in page.frames if 'task-buddy-beta.html' in f.url)
 frame.wait_for_function("()=>!!window.DuckieTaskBuddyEventsV424")
 frame.locator('#launch').evaluate('e=>e.click()')
 frame.evaluate("()=>DuckieTaskBuddyEventsV424.showRequests('all')")
 row=frame.locator('.v424-request-card').filter(has_text='wants Pudding')
 row.get_by_role('button',name='Open',exact=True).evaluate('e=>e.click()')
 frame.get_by_role('button',name='Give One',exact=True).evaluate('e=>e.click()')
 page.wait_for_function("()=>DuckieCompanions.get(save,'fuwafuwa').unlocked")
 assert disk()['companions']['items']['fuwafuwa']['placement']=='inventory'
 assert len(page.evaluate('k=>JSON.parse(localStorage.getItem(k)).fuwaCompletedRequestIds',EVENTS))==50
 click('.duckie-task-buddy-beta-backdrop')
 print('PASS actual 50th completed Task Buddy request earns Fuwa, thank-you excluded, manual placement',flush=True)
 prefs=page.evaluate('()=>DuckieCompanionHome.PREFS')
 assert prefs['fuwafuwa']=={'fav':['flower','bouquet','parfait'],'dis':['champagne','gummy-bear','lime']}
 assert prefs['pep']=={'fav':['lollipop','lemon','pudding'],'dis':['water','mushroom']}
 profile('Pep');button('Give Gift');page.locator('#cmpOverlay .cmp-gift').filter(has_text='Lollipop').evaluate('e=>e.click()');button('Give Gift');button('Yes!')
 assert disk()['companions']['items']['pep']['affection']==5
 close_profile()
 select('angel');place('Fuwa-Fuwa')
 select('peep');place('Pep')
 page.wait_for_function("()=>!!document.querySelector('button[aria-label=\"Pet Pep\"]')")
 print('PASS approved gift preferences, actual Pep favorite consumption and manual Home Hub placement',flush=True)
 # Six nests previously incubating, including all three egg types: rebase at a controlled transition.
 setclock(10000000)
 page.evaluate("""()=>{const d=JSON.parse(localStorage.getItem(STORAGE_KEY));d.companions.items.pep.placement='inventory';d.companions.items.pep.placementUpdatedAt=Date.now();d.duckQuest={...d.duckQuest,eggs:{incubators:['common','rare','shiny','common','rare','shiny'].map(type=>({type,startAt:Date.now()-100000,endAt:Date.now()+1000000}))}};localStorage.setItem(STORAGE_KEY,JSON.stringify(d));}""")
 page.reload(wait_until='domcontentloaded')
 setclock(10100000);place('Pep')
 first=disk()['duckQuest']['eggs']['incubators'];assert all(e['endAt']==10910000 and e['warmFactor']==.9 for e in first),first
 # Move to Quest after offline elapsed time; active hatchery reads remaining time, all six retained.
 setclock(10300000)
 page.goto(URL+'/duck-quest/index.html',wait_until='domcontentloaded')
 click('#openHatchery')
 assert page.locator('#warmComfortPep').is_visible() and '−10%' in page.locator('#warmComfortPep').inner_text()
 assert page.locator('#hatchNestSlots .hatch-nest-slot').count()==6
 page.goto(URL+'/index.html',wait_until='domcontentloaded')
 setclock(10400000);page.evaluate("()=>{DuckieCompanions.get(save,'pep').affection=1000;persist()}")
 second=disk()['duckQuest']['eggs']['incubators'];assert all(abs(e['endAt']-(10400000+510000*.7/.9))<1 for e in second),second
 setclock(10500000);profile('Pep');button('Take a Nap');button('Take a Nap');close_profile()
 third=disk()['duckQuest']['eggs']['incubators'];assert all(abs(e['endAt']-(10500000+(second[0]['endAt']-10500000)/.7))<1 for e in third),third
 place('Pep');profile('Pep');button('Take a Nap');button('Take a Nap');close_profile()
 assert all(abs(a['endAt']-b['endAt'])<1 for a,b in zip(third,disk()['duckQuest']['eggs']['incubators']))
 print('PASS actual six nests preserve offline elapsed time, tier transition, removal, and repeated placement without extra progress',flush=True)
 # Exercise actual inventory-to-nest start and the real bulk hatch button.
 setclock(20000000)
 place('Pep')
 page.evaluate("()=>{const d=JSON.parse(localStorage.getItem(STORAGE_KEY));d.duckQuest.eggs.incubators=Array(6).fill(null);for(const t of ['common','rare','shiny'])d.inventory[t+'-egg']=2;localStorage.setItem(STORAGE_KEY,JSON.stringify(d))}")
 page.goto(URL+'/duck-quest/index.html',wait_until='domcontentloaded')
 click('#openHatchery')
 types=['common','rare','shiny','common','rare','shiny']
 for i,t in enumerate(types):
  page.locator('#hatchNestSlots .hatch-nest-slot').nth(i).evaluate('e=>e.click()')
  page.locator('.egg-inventory-card').filter(has_text=t.title()+' Egg').get_by_role('button',name='Incubate',exact=True).evaluate('e=>e.click()')
 started=disk()['duckQuest']['eggs']['incubators']
 assert all(e['type']==t and e['startAt']==20000000 and e['warmFactor']==.7 and e['endAt']==20000000+(.7*(3600000 if t=='common' else 86400000)) for e,t in zip(started,types)),started
 assert all(disk()['inventory'].get(t+'-egg',0)==0 for t in types)
 assert page.locator('#hatchAllButtonV343').is_disabled()
 print('PASS actual six new common, rare and shiny incubations consume inventory and use Warm Comfort deadlines',flush=True)
 def quantity(shiny=None):
  return sum(v.get('quantity',1) for v in disk().get('buddies',{}).get('collection',{}).values() if shiny is None or bool(v.get('shiny'))==shiny)
 before=quantity(); before_shiny=quantity(True)
 setclock(20000000+2520000-1)
 page.evaluate('()=>DuckieHatchApiV178.renderHatchery()')
 assert page.locator('#hatchAllButtonV343').is_disabled()
 setclock(20000000+2520000)
 page.evaluate('()=>{Math.random=()=>.99;DuckieHatchApiV178.renderHatchery()}')
 page.wait_for_function("()=>document.querySelector('#hatchAllButtonV343').textContent.includes('(2)')")
 click('#hatchAllButtonV343')
 assert page.locator('#hatchAllResultsV343 .bulk-entries>div').count()==2
 assert quantity()==before+2 and quantity(True)==before_shiny
 after=disk()['duckQuest']['eggs']['incubators']
 assert after==[None,started[1],started[2],None,started[4],started[5]],after
 click('#hatchAllResultsV343 .bulk-close')
 # Close and reopen after elapsed time, exercising stored deadlines.
 setclock(20000000+60480000)
 page.reload(wait_until='domcontentloaded')
 click('#openHatchery')
 page.evaluate('()=>{Math.random=()=>.99;DuckieHatchApiV178.renderHatchery()}')
 page.wait_for_function("()=>document.querySelector('#hatchAllButtonV343').textContent.includes('(4)')")
 click('#hatchAllButtonV343')
 assert page.locator('#hatchAllResultsV343 .bulk-entries>div').count()==4
 assert quantity()==before+6 and quantity(True)==before_shiny+2
 assert disk()['duckQuest']['eggs']['incubators']==[None]*6
 click('#hatchAllResultsV343 .bulk-close')
 page.reload(wait_until='domcontentloaded');click('#openHatchery')
 assert page.locator('#hatchAllButtonV343').is_disabled() and quantity()==before+6
 print('PASS actual Hatch All gates exact deadlines, preserves nonready eggs, grants guaranteed shiny eggs, survives reload without duplication',flush=True)
 page.goto(URL+'/index.html',wait_until='domcontentloaded')
 page.evaluate("()=>{save.duckQuest.activeCharacter='angel';save.selectedCharacter='angel';persist()}")
 page.goto(URL+'/duck-quest/index.html',wait_until='domcontentloaded')
 assert page.evaluate('()=>activeCharacterId')=='angel'
 rows=page.evaluate("""async()=>{let out=[],r=Math.random;Math.random=()=>.99;try{for(let i=0;i<5;i++){hubSave.companions.items.fuwafuwa.affection=i*250;beginRun();startEnemy('strawbunny',{suppressIntro:true});currentEnemy.attackNow=10000;currentRun.hp=1;await performEnemyAttack(1,'TEST direct strike');out.push({hp:currentRun.hp,max:currentRun.maxHp,used:currentRun.companionFx.petalUsed});}return out}finally{Math.random=r}}""")
 import math
 assert all(row['used'] and row['hp']==(row['max']*(i+1)*5+99)//100 for i,row in enumerate(rows)),rows
 page.wait_for_function("()=>!!document.querySelector('[data-companion=fuwafuwa]')")
 click('[data-companion=fuwafuwa]')
 assert 'Petal Protect' in page.locator('#companionEffectDialog').inner_text() and 'Used this run' in page.locator('#companionEffectDialog').inner_text()
 click('.cb-effect-close')
 assert page.evaluate("""async()=>{let r=Math.random;Math.random=()=>.99;try{currentRun.hp=1;currentEnemy.attackNow=10000;await performEnemyAttack(1,'TEST direct second');return !currentRun||currentRun.hp===0}finally{Math.random=r}}""")
 print('PASS all five real fatal-direct Petal Protect tiers, popup used state and no second protection',flush=True)
 # Real miss, shield, nonfatal, status-only, grouped hits and owner/placement edges.
 edges=page.evaluate("""async()=>{const old=Math.random;Math.random=()=>.99;const out={};const fresh=()=>{beginRun();startEnemy('strawbunny',{suppressIntro:true});currentRun.hp=currentRun.maxHp;currentEnemy.attackNow=1};const unused=()=>!currentRun.companionFx?.petalUsed;try{
 fresh();let hp=currentRun.hp;await performEnemyAttack(1,'TEST nonfatal');out.nonfatal=currentRun.hp<hp&&currentRun.hp>0&&unused();
 currentRun.hp=1;currentEnemy.attackNow=10000;skillState.enemyAccuracyDownTurns=1;skillState.enemyMissChance=1;await performEnemyAttack(1,'TEST miss');out.miss=currentRun.hp===1&&unused();skillState.enemyAccuracyDownTurns=0;
 skillState.angelShieldTurns=1;skillState.angelShieldHp=100000;await performEnemyAttack(1,'TEST shield');out.shield=currentRun.hp===1&&unused()&&skillState.angelShieldHp<100000;skillState.angelShieldTurns=0;skillState.angelShieldHp=0;
 currentEnemy.variantSpecial={type:'hero-sleep-chance',chance:1,statusChance:1,sleepTurns:2,name:'TEST status'};currentEnemy.variantSpecialUses=0;await tryEnemySpecialVariantMove();out.status=currentRun.hp===1&&unused()&&skillState.heroSleepTurns===2;
 fresh();currentRun.hp=1;currentEnemy.attackNow=10000;currentEnemy.variantSpecial={type:'double-hit',chance:1,hits:2,multiplier:1,name:'TEST grouped attack'};currentEnemy.variantSpecialUses=0;await tryEnemySpecialVariantMove();out.group=currentRun.hp===Math.ceil(currentRun.maxHp*.25)&&currentRun.companionFx.petalUsed;
 startEnemy('strawbunny',{suppressIntro:true});out.nextEncounter=!!currentRun.companionFx.petalUsed;
 fresh();out.newRun=unused();
 hubSave.companions.items.fuwafuwa.placement='inventory';currentRun.hp=1;currentEnemy.attackNow=10000;await performEnemyAttack(1,'TEST inactive');out.inactive=!currentRun||currentRun.hp===0;
 return out;
 }finally{Math.random=old}}""")
 assert all(edges.values()),edges
 print('PASS Petal Protect excludes nonfatal, miss, shield and status-only attacks, stops grouped fatal hits, persists to next encounter, resets next run, and excludes inventory',flush=True)
 assert disk()['testFuwaSentinel']=='keep' and page.evaluate('k=>localStorage.getItem(k)',LIVE)=='LIVE-SENTINEL'
 print('PASS existing TEST sentinel and dummy live save unchanged',flush=True)
 browser.close()
server.shutdown()
