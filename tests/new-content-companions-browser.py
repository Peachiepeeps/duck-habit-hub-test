"""Real disposable Hub/room/Quest/Hatchery routes; no deployed origin."""
import base64,hashlib,http.server,json,os,pathlib,subprocess,threading,re,traceback
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(__file__).resolve().parents[1]
SAVE='dd-test:duckHabitHubSave_v1';EVENTS='dd-test:duckieTaskBuddyEvents_v424';ROOM='dd-test:duckieTaskBuddyRoom_v7';LIVE='duckHabitHubSave_v1'
PNG=base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAACklEQVR4nGNgAAIAAAUAAQ0KLa4AAAAASUVORK5CYII=')
ASSETS={n:subprocess.check_output(['git','show','HEAD:assets/companions/'+n],cwd=ROOT) for n in ['Fuwa-Fuwa.png','Fuwa-Fuwa-wink.png','Pep-idle-1.png','Pep-squish.png']}
EXPECTED={"Fuwa-Fuwa.png":"3f318f44fcb6547c3a79d1fb9adb012d2924d95496d170f83789d348fc084e93","Fuwa-Fuwa-wink.png":"2770501dea29b7fe85c19e70c7f13dfc0ba18ef4b74538d5f723d30977ff6411","Pep-idle-1.png":"81ee13111f85a98b500e4307790a7a2b45200afe0f0f7ff0a1189810003f2a77","Pep-squish.png":"637012baa1d03506bd33324af970cf85792fbb29c7cafa0ee9c2b1e5a7a67ace"}
assert {n:hashlib.sha256(raw).hexdigest() for n,raw in ASSETS.items()}==EXPECTED
# The compact menu and placement audit uses each original companion portrait.
MENU_ASSETS={n:subprocess.check_output(['git','show','HEAD:assets/companions/'+n],cwd=ROOT) for n in ['Para-Para.png','Nemu-Nemu.png','Renji.png','Mimori.png','Mushi.png','Peeper.png']}

class Handler(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
 def __init__(self,*a,**kw):super().__init__(*a,directory=ROOT,**kw)
 def translate_path(self,path):
  prefix='/duck-habit-hub-test'
  if path.startswith(prefix+'/'):path=path[len(prefix):]
  return super().translate_path(path)
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),Handler);threading.Thread(target=server.serve_forever,daemon=True).start()
URL=f'http://127.0.0.1:{server.server_port}/duck-habit-hub-test'
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path=os.getenv('CHROMIUM_EXECUTABLE') or None,args=['--no-sandbox'])
 ctx=browser.new_context(service_workers='block',viewport={'width':390,'height':844})
 def route(r):
  if not r.request.url.startswith(URL+'/'):r.abort()
  elif r.request.resource_type=='image':r.fulfill(status=200,content_type='image/png',body=ASSETS.get(r.request.url.split('/')[-1].split('?')[0],MENU_ASSETS.get(r.request.url.split('/')[-1].split('?')[0],PNG)))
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
 # Match original Mushi and Para-Para/Renji computed layout contract.
 def verify_welcome(welcome,name,body,palette):
  card=welcome.get_by_role('dialog',name='Welcome Home, '+name+'!')
  card.wait_for(state='visible')
  assert card.get_attribute('aria-modal')=='true'
  assert card.locator('h2').inner_text()=='Welcome Home, '+name+'!'
  assert card.locator('p').inner_text()==body
  assert card.get_by_role('button',name='Close').is_visible()
  assert card.get_by_role('button',name='Okay!').is_visible()
  page.wait_for_function("""name=>{const c=document.querySelector('#cmpMilestoneNotice canvas');return c?.getAttribute('aria-label')===name&&c.width===240&&c.height===240&&c.getContext('2d').getImageData(0,0,240,240).data.some((v,i)=>i%4===3&&v>16)}""",arg=name)
  actual=card.evaluate("""e=>{const [x,im,h,p,ok]=e.children;const css=(el,keys)=>Object.fromEntries(keys.map(k=>[k,getComputedStyle(el)[k]]));return {tags:[...e.children].map(n=>n.tagName),card:css(e,['width','boxSizing','borderWidth','borderRadius','padding','backgroundColor','borderTopColor','color','textAlign']),sprite:css(im,['width','height','borderRadius','borderWidth','borderTopColor']),heading:css(h,['fontSize','margin','color']),body:css(p,['fontSize','lineHeight','margin','color']),close:css(x,['width','height','borderRadius','top','right','borderWidth','borderTopColor']),okay:css(ok,['borderRadius','padding','fontWeight','backgroundColor']),fits:[e.getBoundingClientRect().top,e.getBoundingClientRect().bottom,innerHeight],overlay:getComputedStyle(e.parentNode).backgroundColor}}""")
  bg,border,ink,frame,button=palette
  assert actual['tags']==['BUTTON','CANVAS','H2','P','BUTTON'],actual
  assert actual['card']=={'width':'320px','boxSizing':'border-box','borderWidth':'3px','borderRadius':'18px','padding':'18px 16px 14px','backgroundColor':bg,'borderTopColor':border,'color':ink,'textAlign':'center'},actual
  assert actual['sprite']=={'width':'120px','height':'120px','borderRadius':'20px','borderWidth':'2px','borderTopColor':frame},actual
  assert actual['heading']=={'fontSize':'19px','margin':'6px 0px','color':ink},actual
  assert actual['body']=={'fontSize':'13px','lineHeight':'17.55px','margin':'0px 0px 10px','color':ink},actual
  assert actual['close']=={'width':'28px','height':'28px','borderRadius':'50%','top':'6px','right':'6px','borderWidth':'2px','borderTopColor':border},actual
  assert actual['okay']=={'borderRadius':'999px','padding':'7px 24px','fontWeight':'700','backgroundColor':button},actual
  assert actual['overlay']=='rgba(0, 0, 0, 0)' and actual['fits'][0]>=0 and actual['fits'][1]<=actual['fits'][2],actual
  page.set_viewport_size({'width':320,'height':640})
  assert card.evaluate("e=>{const r=e.getBoundingClientRect();return Math.abs(r.width-320*.86)<1&&r.left>=0&&r.right<=innerWidth&&r.top>=0&&r.bottom<=innerHeight&&e.scrollWidth<=e.clientWidth}")
  page.set_viewport_size({'width':390,'height':844})
 page.goto(URL+'/index.html',wait_until='domcontentloaded')
 page.wait_for_function("()=>!!DuckieCompanionHome")
 # Real art is decoded in browser instead of substituted with the generic test pixel.
 for n,raw in ASSETS.items():
  result=page.evaluate("""async n=>{const im=new Image();im.src='assets/companions/'+n;await im.decode();return [im.naturalWidth,im.naturalHeight]}""",n)
  assert result==[1080,1920],(n,result)
 print('PASS four original Fuwa/Pep source sprites decode at 1080x1920',flush=True)
 page.evaluate("""([k,ev,room,live])=>{save.unlockedCharacters=['peep','angel'];save.unlockedDucks=Object.keys(DUCKS).slice(0,3);save.duckCollectionCounts={[save.unlockedDucks[0]]:7};save.selectedCharacter='peep';save.inventory['lollipop']=1;save.inventory['flower']=1;save.testFuwaSentinel='keep';DuckieCompanions.get(save,'pep').flags.testAutoUnlockBlocked=true;DuckieCompanions.get(save,'fuwafuwa').flags.testAutoUnlockBlocked=true;persist();const ids=['v424-1-0'];localStorage.setItem(ev,JSON.stringify({events:[{id:'v424-2-1',type:'gift',buddy:'annika',item:'pudding',status:'pending',created:1},{id:'v424-2-2',type:'thankyou',sender:'annika',recipient:'peep',status:'finished'}],history:[{id:'v424-history-1',type:'activity',status:'finished'},{id:'v424-1-0',type:'gift',status:'finished'}],fuwaCompletedRequestIds:ids,fixtureKeep:'keep'}));localStorage.setItem(room,JSON.stringify({owner:'annika',inventory:{pudding:1},buddyProgress:{annika:{happiness:0,bond:0}}}));localStorage.setItem(live,'LIVE-SENTINEL')}""",[SAVE,EVENTS,ROOM,LIVE])
 page.reload(wait_until='domcontentloaded');page.wait_for_function("()=>!!DuckieCompanionHome")
 assert not disk()['companions']['items']['pep']['unlocked'] and not disk()['companions']['items']['fuwafuwa']['unlocked']
 # Use the real TEST Developer Profile; leave the actual 50th request
 # and discovery to their unmodified gameplay paths.
 def open_dev():
  page.evaluate('()=>openSaveData()')
  click('#developerProfile summary')
  page.wait_for_function("()=>document.querySelector('#developerProfile details').open && document.querySelector('[name=near-pep]') && !document.querySelector('[name=near-pep]').disabled && document.querySelector('[name=near-pep]').parentNode.textContent.includes('/50')")
 def prep_both():
  for name in ['fuwafuwa','pep']:
   page.locator('[name=near-'+name+']').check()
   assert page.locator('[name=companion-'+name+']').is_disabled()
 def event_disk():return page.evaluate('k=>JSON.parse(localStorage.getItem(k))',EVENTS)
 old=disk();old_event=event_disk();old_room=page.evaluate('k=>localStorage.getItem(k)',ROOM)
 open_dev()
 assert '2/50' in page.locator('[name=near-fuwafuwa]').locator('..').inner_text()
 assert '3/50' in page.locator('[name=near-pep]').locator('..').inner_text()
 prep_both()
 page.evaluate("k=>{const d=JSON.parse(localStorage.getItem(k));d.newerFixture='preserve';localStorage.setItem(k,JSON.stringify(d))}",EVENTS)
 click('#developerProfile button[type=submit]')
 assert 'Progress changed' in page.locator('#developerProfile output').inner_text()
 assert disk()==old and event_disk()['newerFixture']=='preserve' and len(event_disk()['fuwaCompletedRequestIds'])==1
 print('PASS Developer Profile refuses a stale request snapshot without altering either save',flush=True)
 # Confirm that a failed main save cannot leave half-applied request progress.
 prep_both()
 saved_events=event_disk()
 page.evaluate("k=>{const orig=Storage.prototype.setItem;Storage.prototype.setItem=function(key,value){if(key===k)throw Error('TEST quota');return orig.call(this,key,value)};try{document.querySelector('#developerProfile button[type=submit]').click()}finally{Storage.prototype.setItem=orig}}",SAVE)
 assert 'Could not save' in page.locator('#developerProfile output').inner_text()
 assert event_disk()==saved_events and disk()==old
 print('PASS failed near-unlock save rolls back the request side of the transaction',flush=True)
 # Capture exactly what the actual form commits before normal on-load achievement evaluation.
 page.evaluate("k=>{const orig=Storage.prototype.setItem;Storage.prototype.setItem=function(key,value){if(key===k)sessionStorage.setItem('dd-test:near-commit',value);return orig.call(this,key,value)}}",SAVE)
 with page.expect_navigation(wait_until='domcontentloaded'):
  click('#developerProfile button[type=submit]')
 page.wait_for_function("()=>!!DuckieCompanionHome")
 committed=page.evaluate("()=>JSON.parse(sessionStorage.getItem('dd-test:near-commit'))")
 d=disk();e=event_disk()
 assert len(set(d['unlockedDucks']))==49 and all(x in d['unlockedDucks'] for x in old['unlockedDucks'])
 assert d['duckCollectionCounts'][old['unlockedDucks'][0]]==7
 assert committed['coins']==old['coins'] and committed['inventory']==old['inventory'] and committed['testFuwaSentinel']=='keep'
 # Existing actual achievements at 10 and 25 discoveries award 20 + 40
 # pink coins on load. Do not suppress them or make them repeatable.
 assert d['coins']==committed['coins']+60 and d['inventory']==old['inventory'] and d['testFuwaSentinel']=='keep',(d['coins'],committed['coins'],d['inventory'],old['inventory'])
 assert set(d['achievements']['rewarded'])-set(old['achievements']['rewarded'])=={'ducks-10','ducks-25'}
 print('PASS preparation does not edit currency or inventory; original 10/25 discovery achievements pay exactly once',flush=True)
 assert e['newerFixture']=='preserve' and e['fixtureKeep']=='keep' and e['events']==old_event['events'] and e['history']==old_event['history']
 assert len(set(e['fuwaCompletedRequestIds']))==49 and {'v424-1-0','v424-history-1'}<=set(e['fuwaCompletedRequestIds'])
 assert page.evaluate('k=>localStorage.getItem(k)',ROOM)==old_room
 assert all(not d['companions']['items'][id]['unlocked'] and not d['companions']['items'][id]['flags'].get('testAutoUnlockBlocked') for id in ['fuwafuwa','pep'])
 assert page.evaluate("()=>Object.keys(DUCKS).some(id=>!isDuckUnlocked(id)&&gachaRarityForDuck(id)==='common')")
 print('PASS real TEST Developer Profile prepares exact 49/50 without granting companions, request rewards or replacing prior progress',flush=True)
 # Reapply at 49/50; it must not manufacture a 50th completion or discovery.
 open_dev();prep_both()
 with page.expect_navigation(wait_until='domcontentloaded'):
  click('#developerProfile button[type=submit]')
 page.wait_for_function("()=>!!DuckieCompanionHome")
 assert disk()['unlockedDucks']==d['unlockedDucks'] and event_disk()==e and disk()['coins']==d['coins']
 assert all(not disk()['companions']['items'][id]['unlocked'] for id in ['fuwafuwa','pep'])
 assert page.evaluate("()=>unlockDuck(save.unlockedDucks[0])")==False
 print('PASS repeat preparation and duplicate duck discovery do not prematurely unlock either companion',flush=True)
 page.evaluate("()=>unlockDuck(Object.keys(DUCKS).find(id=>!isDuckUnlocked(id)&&gachaRarityForDuck(id)==='common'))")
 page.wait_for_function("()=>DuckieCompanions.get(save,'pep').unlocked")
 assert disk()['companions']['items']['pep']['placement']=='inventory'
 pep_welcome=page.locator('#cmpMilestoneNotice[data-kind=welcome][data-companion=pep]')
 pep_welcome.wait_for(state='visible')
 verify_welcome(pep_welcome,'Pep','Pep can now join Peep in her Home Hub! Choose Pep from your inventory to welcome Pep home!',('rgb(245, 229, 214)','rgb(178, 133, 102)','rgb(134, 91, 64)','rgb(211, 173, 142)','rgb(178, 133, 102)'))
 print('PASS Pep actual welcome matches original compact Mushi/parent card contract with brown colors and responsive artwork',flush=True)
 pep_welcome.get_by_role('button',name='Okay!').click()
 assert disk()['companions']['items']['pep']['flags']['earnedWelcomeAcknowledged']
 page.reload(wait_until='domcontentloaded');page.wait_for_function("()=>!!DuckieCompanionHome")
 assert not page.locator('#cmpMilestoneNotice').is_visible()
 print('PASS Pep welcome uses real discovery, manual placement and durable acknowledgment',flush=True)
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
 request=page.locator('#cmpMilestoneNotice[data-kind=request]')
 request.wait_for(state='visible')
 assert 'Request Complete!' in request.inner_text()
 assert page.evaluate("()=>{const n=document.querySelector('#cmpMilestoneNotice');const r=n.getBoundingClientRect();return getComputedStyle(n).zIndex==='2147483647'&&r.width>0&&r.top>=0&&r.bottom<=innerHeight}")
 page.wait_for_function("()=>DuckieCompanions.get(save,'fuwafuwa').unlocked")
 welcome=page.locator('#cmpMilestoneNotice[data-kind=welcome][data-companion=fuwafuwa]')
 welcome.wait_for(state='visible')
 verify_welcome(welcome,'Fuwa-Fuwa','Fuwa-Fuwa can now join Angel in her Home Hub! Choose Fuwa-Fuwa from your inventory to welcome her home!',('rgb(252, 231, 239)','rgb(217, 133, 160)','rgb(169, 80, 112)','rgb(232, 184, 203)','rgb(217, 133, 160)'))
 print('PASS Fuwa actual welcome matches original compact Mushi/parent card contract with sakura colors and responsive artwork',flush=True)
 assert page.evaluate("()=>{const n=document.querySelector('#cmpMilestoneNotice');const r=n.getBoundingClientRect();return n.contains(document.elementFromPoint(r.x+r.width/2,r.y+r.height/2))}")
 assert disk()['companions']['items']['fuwafuwa']['placement']=='inventory'
 assert len(page.evaluate('k=>JSON.parse(localStorage.getItem(k)).fuwaCompletedRequestIds',EVENTS))==50
 click('.duckie-task-buddy-beta-backdrop')
 page.reload(wait_until='domcontentloaded');page.wait_for_function("()=>!!DuckieCompanionHome")
 welcome.wait_for(state='visible')
 # Failed acknowledgment keeps the actual welcome available for retry.
 before_ack=disk()['companions']['items']['fuwafuwa']
 page.evaluate("""k=>{const old=Storage.prototype.setItem;Storage.prototype.setItem=function(key,value){if(key===k)throw Error('TEST quota');return old.call(this,key,value)};try{document.querySelector('#cmpMilestoneNotice .cmp-earned-close').click()}finally{Storage.prototype.setItem=old}}""",SAVE)
 assert welcome.is_visible() and 'Could not save. Please try again.' in welcome.inner_text()
 assert disk()['companions']['items']['fuwafuwa']==before_ack
 welcome.get_by_role('button',name='Close').click()
 ack=disk()['companions']['items']['fuwafuwa']
 assert ack['flags']['earnedWelcomeAcknowledged'] and ack['placement']=='inventory' and ack['affection']==before_ack['affection']
 print('PASS failed X acknowledgment remains visible and retries durably without changing placement or affection',flush=True)
 page.reload(wait_until='domcontentloaded');page.wait_for_function("()=>!!DuckieCompanionHome")
 assert not page.locator('#cmpMilestoneNotice').is_visible()
 print('PASS request notice and Fuwa welcome overlay actual iframe; pending welcome survives reload and acknowledged welcome does not repeat',flush=True)
 print('PASS actual 50th completed Task Buddy request earns Fuwa, thank-you excluded, manual placement',flush=True)
 page.evaluate('()=>openSaveData()');click('#developerProfile summary')
 page.wait_for_function("()=>document.querySelector('[name=near-pep]').disabled&&document.querySelector('[name=near-fuwafuwa]').disabled")
 page.evaluate('()=>closeSaveDataAll()')
 print('PASS unlocked companions cannot be overwritten by near-unlock shortcuts',flush=True)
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
 page.wait_for_function("""()=>{const im=document.querySelector('[data-companion=fuwafuwa] img');return im?.complete&&im.naturalWidth>0}""")
 # Compare exact rendered data URL pixels to the upper-body band of the original source.
 crop=page.evaluate("""async()=>{const im=document.querySelector('[data-companion=fuwafuwa] img'),src=new Image();src.src='../assets/companions/Fuwa-Fuwa.png';await src.decode();const c=document.createElement('canvas');c.width=src.naturalWidth;c.height=src.naturalHeight;const x=c.getContext('2d');x.drawImage(src,0,0);const d=x.getImageData(0,0,c.width,c.height).data;let x0=c.width,x1=-1,y0=c.height,y1=-1;for(let y=0;y<c.height;y++)for(let i=0;i<c.width;i++)if(d[(y*c.width+i)*4+3]>16){x0=Math.min(x0,i);x1=Math.max(x1,i);y0=Math.min(y0,y);y1=Math.max(y1,y)}const ch=Math.round((y1-y0+1)*.78);let l=c.width,r=-1;for(let y=y0;y<y0+ch;y++)for(let i=x0;i<=x1;i++)if(d[(y*c.width+i)*4+3]>16){l=Math.min(l,i);r=Math.max(r,i)}r=Math.min(r,x0+Math.round((x1-x0+1)*.76)-1);const cw=r-l+1,z=Math.max(cw,ch),expected=document.createElement('canvas');expected.width=expected.height=z;expected.getContext('2d').drawImage(src,l,y0,cw,ch,Math.round((z-cw)/2),0,cw,ch);return {match:im.src===expected.toDataURL(),size:im.naturalWidth,full:y1-y0+1}}""")
 assert crop['match'] and crop['size']<crop['full'],crop
 print('PASS Fuwa battle icon uses exact original top-aligned head-to-mid-torso crop, not full sprite',flush=True)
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
 # Independent fresh profile with no Task Buddy storage: prepare Fuwa
 # only, ensuring Pep/duck progress is untouched.
 fresh=browser.new_context(service_workers='block',viewport={'width':390,'height':844})
 fresh.route('**/*',route)
 q=fresh.new_page();q.set_default_timeout(10000)
 q.goto(URL+'/index.html',wait_until='domcontentloaded')
 q.wait_for_function("()=>!!DuckieCompanionHome")
 q.evaluate('k=>{persist();localStorage.removeItem(k)}',EVENTS)
 initial=q.evaluate('k=>JSON.parse(localStorage.getItem(k))',SAVE)
 q.evaluate('()=>openSaveData()')
 q.locator('#developerProfile summary').evaluate('e=>e.click()')
 q.wait_for_function("()=>document.querySelector('[name=near-fuwafuwa]').parentNode.textContent.includes('0/50')")
 q.locator('[name=near-fuwafuwa]').check()
 with q.expect_navigation(wait_until='domcontentloaded'):
  q.locator('#developerProfile button[type=submit]').evaluate('e=>e.click()')
 q.wait_for_function("()=>!!DuckieCompanionHome")
 after=q.evaluate('k=>JSON.parse(localStorage.getItem(k))',SAVE)
 ev=q.evaluate('k=>JSON.parse(localStorage.getItem(k))',EVENTS)
 assert len(set(ev['fuwaCompletedRequestIds']))==49 and after['unlockedDucks']==initial['unlockedDucks']
 assert not after['companions']['items']['fuwafuwa']['unlocked'] and not after['companions']['items']['pep']['unlocked']
 print('PASS independent fresh TEST profile prepares Fuwa from absent event storage without changing Pep',flush=True)
 # Fresh independent layout fixture. Leave the last companion locked until
 # the first menu inspection, then inspect the fully unlocked eight-card UI.
 q.evaluate("""()=>{save.unlockedCharacters=['peep','angel'];save.selectedCharacter='peep';for(const id of ['parapara','nemunemu','renji','mimori','mushi','peepers','fuwafuwa']){DuckieCompanions.unlock(save,id);const r=DuckieCompanions.get(save,id);r.flags.earnedWelcomeAcknowledged=true;r.placement=id==='peepers'||id==='fuwafuwa'?'placed':'inventory'}persist()}""")
 q.reload(wait_until='domcontentloaded')
 q.wait_for_function("()=>!!DuckieCompanionHome")
 q.locator('#companionPaw').click()
 menu=q.locator('#cmpOverlay .cmp-menu')
 menu.wait_for(state='visible')
 assert menu.locator('.cmp-tile').count()==7 and not menu.get_by_role('button',name='Pep',exact=True).count()
 menu.get_by_role('button',name='Close',exact=True).click()
 q.evaluate("()=>{DuckieCompanions.unlock(save,'pep');DuckieCompanions.get(save,'pep').flags.earnedWelcomeAcknowledged=true;persist()}")
 q.locator('#companionPaw').click()
 names=['Para-Para','Nemu-Nemu','Renji','Mimori','Mushi','Peepers','Fuwa-Fuwa','Pep']
 assert menu.locator('.cmp-name').all_text_contents()==names
 q.wait_for_function("""()=>[...document.querySelectorAll('#cmpOverlay .cmp-menu canvas')].length===8&&[...document.querySelectorAll('#cmpOverlay .cmp-menu canvas')].every(c=>c.width===240&&c.height===240&&c.getContext('2d').getImageData(0,0,240,240).data.some((v,i)=>i%4===3&&v>16))""")
 for width,height in [(390,844),(320,568),(360,640),(412,732),(360,400)]:
  q.set_viewport_size({'width':width,'height':height})
  layout=menu.evaluate("""e=>{const r=e.getBoundingClientRect(),g=e.querySelector('.cmp-grid'),tiles=[...g.querySelectorAll('.cmp-tile')];return {card:[e.clientWidth,e.scrollWidth,e.clientHeight,e.scrollHeight],inside:r.left>=0&&r.right<=innerWidth&&r.top>=0&&r.bottom<=innerHeight,rows:new Set(tiles.map(t=>Math.round(t.getBoundingClientRect().top))).size,tiles:tiles.map(t=>{const b=t.getBoundingClientRect(),n=t.querySelector('.cmp-name');return b.width>=44&&b.height>=44&&b.left>=r.left&&b.right<=r.right&&b.top>=r.top&&b.bottom<=r.bottom&&n.scrollWidth<=n.clientWidth})}}""")
  assert layout['card'][0]>=layout['card'][1] and layout['card'][2]>=layout['card'][3] and layout['inside'] and all(layout['tiles']) and layout['rows']<=(2 if height<=440 else 3),(width,height,layout)
  # Actual pointer click on the last tile; profile remains separate.
  menu.get_by_role('button',name='Pep',exact=True).click()
  assert q.locator('#cmpOverlay .cmp-name-h').inner_text()=='Pep'
  q.locator('#cmpOverlay .cmp-x').click()
 q.set_viewport_size({'width':390,'height':844})
 q.locator('#cmpOverlay .cmp-x').click()
 print('PASS all eight original portraits fit with readable tappable labels, no menu scroll at five phone sizes; locked companion remains hidden and last tile opens its profile',flush=True)
 def anchor(name):
  b=q.get_by_role('button',name='Pet '+name,exact=True)
  b.wait_for(state='visible')
  # Sprite transforms are refreshed by the production 400ms pulse. After
  # resizing, wait for the current floor line rather than sample stale
  # pre-resize pixels. The fresh fixture has a visible locked shelf.
  q.wait_for_function("""name=>{const b=[...document.querySelectorAll('#companionLayer button')].find(x=>x.getAttribute('aria-label')==='Pet '+name),lock=document.querySelector('#taskShelfLock'),stage=document.querySelector('#stage');if(!b||!lock||!lock.offsetParent)return false;const e=b.parentElement,r=e.getBoundingClientRect(),s=stage.getBoundingClientRect(),a=e._box,l=lock.getBoundingClientRect(),drop=parseFloat(getComputedStyle(stage).getPropertyValue('--hub-main-arrow-drop'))||0;return !!a&&Math.abs(r.top+r.height*a.y1-(l.top+l.height/2-drop+s.height*.012))<1}""",arg=name)
  return b.evaluate("""b=>{const e=b.parentElement,r=e.getBoundingClientRect(),s=document.querySelector('#stage').getBoundingClientRect(),a=e._box;return [(r.left+r.width*(a.x0+a.x1)/2-s.left)/s.width,(r.top+r.height*a.y1-s.top)/s.height]}""")
 for width,height in [(390,844),(320,568)]:
  q.set_viewport_size({'width':width,'height':height})
  q.evaluate("()=>switchToProfileCharacter('peep')")
  peepers=anchor('Peepers')
  q.evaluate("()=>switchToProfileCharacter('angel')")
  fuwa=anchor('Fuwa-Fuwa')
  assert abs(peepers[0]-.35)<.005 and abs(fuwa[0]-peepers[0])<.005 and abs(fuwa[1]-peepers[1])<.005,(width,height,peepers,fuwa)
  assert q.get_by_role('button',name='Pet Peepers',exact=True).count()==0
 q.reload(wait_until='domcontentloaded')
 assert abs(anchor('Fuwa-Fuwa')[0]-.35)<.005
 assert q.evaluate("()=>DuckieCompanions.get(save,'fuwafuwa').placement")== 'placed'
 print('PASS Fuwa original sprite shares Peepers horizontal center and floor at 390/320px, owner visibility and reload preserved',flush=True) 
 # Width-based canvas scale preserves authentic proportions for every placed
 # companion on tall, standard and short screens, including all four Momoko pets.
 q.evaluate("""()=>{save.unlockedCharacters=['peep','angel','momoko','shiyu'];for(const id of Object.keys(save.companions.items)){const r=DuckieCompanions.get(save,id);r.placement='placed';r.placementUpdatedAt=Date.now()+1000}persist()}""")
 for width,height in [(390,844),(320,568),(360,400)]:
  q.set_viewport_size({'width':width,'height':height})
  for oc,count in [('momoko',4),('shiyu',1),('angel',1),('peep',2)]:
   q.evaluate("oc=>switchToProfileCharacter(oc)",oc)
   q.wait_for_function("""n=>{const a=[...document.querySelectorAll('#companionLayer .cmp-sprite')];return a.length===n&&a.every(e=>{const r=e.getBoundingClientRect(),i=e.querySelector('img');return i.complete&&i.naturalWidth>0&&Math.abs(r.width/r.height-i.naturalWidth/i.naturalHeight)<.002})}""",arg=count)
 print('PASS all eight Home Hub companion canvases retain original proportions across three viewport aspect ratios',flush=True)
 # Small main-room shelf: use real pointer events, not forced clicks.
 q.set_viewport_size({'width':390,'height':844})
 q.evaluate("""()=>{save.selectedCharacter='peep';save.roomExpansion.unlocked=true;save.unlockedDucks=Object.keys(DUCKS).slice(0,3);ensureRoomFurniture().left='bookshelf';persist();renderRoom()}""")
 ducks=q.evaluate("()=>save.unlockedDucks.slice(0,2).map(id=>[id,DUCKS[id].name])")
 original=q.evaluate("()=>JSON.stringify(currentRoomExpansionState().duckSlots)")
 for slot in [1,6]:
  q.get_by_role('button',name=re.compile(f'Home bookshelf spot {slot}:')).click()
  q.locator('#wingDuckPickerGrid button').filter(has_text=ducks[0][1]).first.click()
  assert q.evaluate("slot=>getFurnitureDuckDisplays().shelf[String(slot)]",slot)==ducks[0][0]
 q.reload(wait_until='domcontentloaded')
 q.wait_for_function("()=>!!DuckieCompanionHome")
 assert q.evaluate("()=>getFurnitureDuckDisplays().shelf['1']===getFurnitureDuckDisplays().shelf['6']")
 assert q.locator('#furnitureDuckLayer .shelf-perched-duck').count()>=2
 q.get_by_role('button',name=re.compile('Home bookshelf spot 6:')).click()
 q.locator('#wingDuckPickerGrid button').filter(has_text=ducks[1][1]).first.click()
 assert q.evaluate("()=>getFurnitureDuckDisplays().shelf['6']")==ducks[1][0]
 q.get_by_role('button',name=re.compile('Home bookshelf spot 6:')).click()
 q.locator('#clearWingDuckSlot').click()
 assert q.evaluate("()=>!getFurnitureDuckDisplays().shelf['6']")
 assert q.evaluate("()=>JSON.stringify(currentRoomExpansionState().duckSlots)")==original
 # Original Duckipedia placement still uses the same save slot.
 q.evaluate("id=>{openDuckipedia();openDuckDetail(id)}",ducks[1][0])
 q.locator('#assignDuckToShelf').click()
 q.locator('#duckShelfPicker .duck-shelf-choice').nth(2).click()
 assert q.evaluate("()=>getFurnitureDuckDisplays().shelf['3']")==ducks[1][0]
 q.evaluate("()=>closeDuckipediaAll()")
 q.reload(wait_until='domcontentloaded')
 assert q.evaluate("()=>getFurnitureDuckDisplays().shelf['3']")==ducks[1][0]
 assert q.evaluate("()=>JSON.stringify(currentRoomExpansionState().duckSlots)")==original
 print('PASS main six-level bookshelf actual direct and Duckipedia placement, replace/remove/reload, expanded shelf unchanged',flush=True)

 # Character themes: all 35 boundaries, using the real Quest progression model.
 q.goto(URL+'/duck-quest/index.html',wait_until='domcontentloaded')
 q.wait_for_function("()=>typeof questThemeRequirementMet==='function'&&window.DuckieCharacterThemes?.length===35")
 boundary=q.evaluate("""()=>{const ts=DuckieCharacterThemes;function seed(n){hubSave.loveInterests=hubSave.loveInterests||{};for(const t of ts){const r=t.requirement;if(r.npc==='demon')hubSave.angelDemonReunion={totalEncounters:n,firstMet:true};else if(r.npc){hubSave.loveInterests[r.npc]={duckQuestEncountersV412:n,firstReunionComplete:true,repeatsCompleted:n-1};}else{const h=normalizeCharacterQuestProgress(questSave[r.character]||{});h.areas.meadow.unlockedRank=n+1;questSave[r.character]=h;}}}questSave.uiThemesUnlocked=['classic-cream','peep-picnic'];seed(9);normalizeQuestUiThemeState();const locked=ts.every(t=>!questSave.uiThemesUnlocked.includes(t.id));seed(10);normalizeQuestUiThemeState();const unlocked=ts.every(t=>questSave.uiThemesUnlocked.includes(t.id));return {locked,unlocked,old:questSave.uiThemesUnlocked.includes('peep-picnic'),ids:new Set(ts.map(t=>t.id)).size,total:QUEST_UI_THEMES.length}}""")
 assert boundary=={'locked':True,'unlocked':True,'old':True,'ids':35,'total':54},boundary
 q.evaluate("()=>{syncQuestThemeIntoHubSave();persistAll();openUiThemePicker()}")
 assert q.locator('[data-theme-id^=character-]').count()==35
 names=q.evaluate("()=>QUEST_UI_THEMES.filter(t=>t.requirement?.character||t.requirement?.npc).map(t=>({name:t.name,expected:questCharacterName(t.requirement.character||t.requirement.npc)+\"'s Theme\"}))")
 assert len(names)==40 and all(x['name']==x['expected'] for x in names),names
 assert q.locator('.ui-theme-card-copy small').count()==0
 assert q.locator('.ui-theme-card-copy em').filter(has_text='Tap to equip').count()==0
 assert q.locator('.ui-theme-card.unlocked:not(.selected) em').count()==0
 assert q.locator('.ui-theme-card').first.evaluate("e=>e.getBoundingClientRect().height<=90")
 assert q.evaluate("()=>questThemeRequirementText(questUiThemeById('character-shin'))")=='Encounters: 10/10'
 print('PASS uniform 40 character theme names, compact cards and condensed requirements',flush=True)
 palette_data=q.evaluate("()=>Object.fromEntries(DuckieCharacterThemes.map(t=>[t.id,t.swatches]))")
 assert len(palette_data)==35 and all(len(v)==5 and len(set(v))==5 for v in palette_data.values()),palette_data
 expected_palettes={'character-shiyu': ['#fff7eb', '#f5d9ff', '#ffe5e9', '#473325', '#d4bfb2'], 'character-angel': ['#454545', '#e9d9fa', '#8249bf', '#212121', '#f5f0fa'], 'character-momoko': ['#faefde', '#ffc2d0', '#f2c888', '#423326', '#ede39f'], 'character-lukio': ['#5d618f', '#e7a7bf', '#bababa', '#34465e', '#a8c7a6'], 'character-shinobu': ['#faecdc', '#db6366', '#a9bf8d', '#36230e', '#c7a997'], 'character-cheryln': ['#fffae5', '#e8d1ba', '#fff485', '#38332c', '#666462'], 'character-hibiki': ['#fff3f0', '#ffd287', '#ffbcab', '#9e1f00', '#e0c3ad'], 'character-devlin': ['#fcf5f6', '#a9b5c2', '#8e9499', '#3d4145', '#d9b9a0'], 'character-yuzuru': ['#fafeff', '#ceeaf5', '#e6c5fa', '#170a57', '#ffbdf5'], 'character-westley': ['#474747', '#fcf438', '#fffbad', '#40403c', '#fffff2'], 'character-circe': ['#47454d', '#b8f2e6', '#ffcce6', '#3e0e61', '#b383d6'], 'character-quin': ['#f2e0d5', '#c5e6ba', '#c6e3f5', '#4d2c1d', '#ffc9de'], 'character-kiri': ['#3e3842', '#c270db', '#ffade6', '#710791', '#9e6e62'], 'character-midori': ['#4e5251', '#a2e3b0', '#7ac28a', '#263f3d', '#f28d8d'], 'character-luka': ['#4b5254', '#7fc8f5', '#578cad', '#093047', '#77828d'], 'character-cybil': ['#f7fafc', '#4c6170', '#b9d9ee', '#2a2f33', '#f5c39d'], 'character-nico': ['#471d27', '#a11230', '#474247', '#171417', '#755449'], 'character-nene': ['#fcf2f6', '#ffe0ec', '#ffa6c8', '#4c021f', '#f55d97'], 'character-moriko': ['#f7eadf', '#d87579', '#bd4d52', '#3b0a01', '#94c27e'], 'character-jenson': ['#fcfbf7', '#9c9c9c', '#a8b3c4', '#0e1429', '#f7f3da'], 'character-shin': ['#fcfff0', '#abede3', '#a7b57b', '#1a2e2b', '#e3a19e'], 'character-bubble': ['#fffafc', '#ffbad8', '#c3edfa', '#473644', '#f7b0c1'], 'character-lain': ['#423c32', '#9ffc7e', '#5fab43', '#29342a', '#496136'], 'character-tamao': ['#fbf5ff', '#b96cf0', '#bd518b', '#170c06', '#755948'], 'character-ranger': ['#1f1f1f', '#ffde70', '#ff9e4a', '#0a0907', '#f0ede4'], 'character-lovell': ['#faffff', '#bdbfbf', '#dbcaef', '#32303d', '#e3dacc'], 'character-collin': ['#edf7fa', '#b0b0b0', '#facc9d', '#0e1b36', '#6985c2'], 'character-beau': ['#292929', '#4d945f', '#8a6853', '#331a09', '#e8cc76'], 'character-ein': ['#fffbed', '#e3dab1', '#bda08e', '#362b20', '#edb8ca'], 'character-ideno': ['#38383b', '#cc6758', '#7c87c2', '#131424', '#f5f5fc'], 'character-hinaru': ['#faf3e8', '#fcbe72', '#dbc4af', '#452701', '#f0dd89'], 'character-yukine': ['#292938', '#9ddff5', '#a1f0b0', '#0a0a3d', '#f2f2f7'], 'character-demon': ['#f7feff', '#b1ebfa', '#647fe3', '#453700', '#ffea94'], 'character-minako': ['#fff9e0', '#ffec9e', '#ffcd99', '#302511', '#ffc7d1'], 'character-osamu': ['#fff5df', '#d47c39', '#9c7959', '#592a06', '#ebce44']}
 assert palette_data==expected_palettes,(palette_data,expected_palettes)

 q.locator('[data-theme-id=character-angel]').click()
 assert q.evaluate("()=>document.body.dataset.questTheme")=='character-angel'
 contrast=q.evaluate("""()=>{const luminance=h=>{const v=h.match(/[0-9a-f]{2}/gi).map(x=>parseInt(x,16)/255).map(x=>x<=.04045?x/12.92:((x+.055)/1.055)**2.4);return .2126*v[0]+.7152*v[1]+.0722*v[2]};const ratio=(a,b)=>{const x=luminance(a),y=luminance(b);return (Math.max(x,y)+.05)/(Math.min(x,y)+.05)};return DuckieCharacterThemes.map(t=>{questSave.uiTheme=t.id;applyQuestUiTheme();const c=getComputedStyle(document.body),get=k=>c.getPropertyValue(k).trim();return {id:t.id,ratio:Math.min(...['--quest-bg-a','--quest-bg-b','--quest-surface','--quest-surface-2','--quest-button','--quest-selected'].flatMap(bg=>['--brown','--quest-muted'].map(fg=>ratio(get(fg),get(bg)))))} })}""")
 assert all(x['ratio']>=4.5 for x in contrast),contrast
 accent_contrast=q.evaluate("""()=>{const L=h=>h.match(/[0-9a-f]{2}/gi).map(x=>parseInt(x,16)/255).map(x=>x<=.04045?x/12.92:((x+.055)/1.055)**2.4).reduce((sum,x,i)=>sum+x*[.2126,.7152,.0722][i],0);const R=(a,b)=>(Math.max(L(a),L(b))+.05)/(Math.min(L(a),L(b))+.05);return DuckieCharacterThemes.map(t=>Math.min(R(t.palette.primary,t.palette.primaryInk),R(t.palette.secondary,t.palette.secondaryInk)))}""")
 assert all(x>=4.5 for x in accent_contrast),accent_contrast
 # Actual skill book and command styles, not just the palette variable table.
 q.evaluate("()=>{closeUiThemePicker();openSkillBook()}")
 panels=q.evaluate("""()=>{const rgb=h=>'rgb('+h.match(/[0-9a-f]{2}/gi).map(v=>parseInt(v,16)).join(', ')+')';const l=c=>c.match(/[0-9.]+/g).slice(0,3).map(Number).map(x=>x/255).map(x=>x<=.04045?x/12.92:((x+.055)/1.055)**2.4).reduce((s,x,i)=>s+x*[.2126,.7152,.0722][i],0);const ratio=(a,b)=>(Math.max(l(a),l(b))+.05)/(Math.min(l(a),l(b))+.05);const css=e=>getComputedStyle(e);return DuckieCharacterThemes.map(t=>{questSave.uiTheme=t.id;applyQuestUiTheme();const skill=document.querySelector('#skillBookModal .skill-summary'),mastery=document.querySelector('.attack-mastery-card-v318'),title=skill.querySelector('strong'),description=skill.querySelector('span'),bg=css(skill).backgroundColor, m=css(mastery).backgroundColor;const cards=[...document.querySelectorAll('#skillBookModal .skill-summary')];const ability=bg===rgb(t.swatches[4])&&m===bg&&cards.every(c=>css(c).opacity==='1')&&ratio(css(title).color,bg)>=4.5&&ratio(css(description).color,bg)>=4.5&&ratio(css(mastery.querySelector('strong')).color,m)>=4.5;const command=[...document.querySelectorAll('#commandGrid .command-button')].map(c=>({bg:css(c).backgroundColor,ratio:ratio(css(c.querySelector('strong')||c).color,css(c).backgroundColor)}));const dark=!t.palette.dark||command.every(c=>c.bg===rgb(t.palette.button)&&c.ratio>=4.5);return {id:t.id,ability,dark,command}})}""")
 assert all(x['ability'] and x['dark'] for x in panels),panels
 q.evaluate("()=>closeSkillBook()")
 print('PASS actual ability banners use fifth swatch and readable text across all 35 palettes, locked labels and dark command buttons',flush=True)
 q.evaluate("()=>{questSave.uiTheme='character-angel';applyQuestUiTheme();syncQuestThemeIntoHubSave();persistAll()}")
 q.goto(URL+'/index.html',wait_until='domcontentloaded')
 q.wait_for_function("()=>document.body.dataset.questTheme==='character-angel'")
 assert q.evaluate("()=>getComputedStyle(document.body).getPropertyValue('--hub-panel').trim()")=='#454545'
 # Inspect the actual Inventory book button under each of the 35 theme rules,
 # without writing any test theme selection to the real storage.
 inventory_styles=q.evaluate("""()=>{const buttons=[...document.querySelectorAll('.book-grid button[data-book-page]')],prev=document.body.dataset.questTheme;const rgb=h=>'rgb('+h.match(/[0-9a-f]{2}/gi).map(v=>parseInt(v,16)).join(', ')+')';const lum=h=>{const v=h.match(/[0-9a-f]{2}/gi).map(x=>parseInt(x,16)/255).map(x=>x<=.04045?x/12.92:((x+.055)/1.055)**2.4);return .2126*v[0]+.7152*v[1]+.0722*v[2]};const out=DuckieCharacterThemes.map(t=>{document.body.dataset.questTheme=t.id;const p=t.palette,l=lum(p.inventory),f=lum(p.inventoryInk);return {id:t.id,actual:buttons.length===12&&buttons.every(e=>{const s=getComputedStyle(e);return s.backgroundColor===rgb(t.swatches[4])&&s.color===rgb(p.inventoryInk)&&getComputedStyle(e.querySelector('span')).color===rgb(p.inventoryInk)}),distinct:t.swatches[4]!==t.swatches[0],ratio:(Math.max(l,f)+.05)/(Math.min(l,f)+.05)}});document.body.dataset.questTheme=prev;return out}""")
 assert len(inventory_styles)==35 and all(x['actual'] and x['distinct'] and x['ratio']>=4.5 for x in inventory_styles),inventory_styles
 print('PASS all 35 five-color palettes use their fifth swatch on the all 12 actual book buttons with readable foreground',flush=True)
 game_cards=q.evaluate("""()=>{const ratio=(a,b)=>{const L=c=>c.match(/[0-9.]+/g).slice(0,3).map(Number).map(x=>x/255).map(x=>x<=.04045?x/12.92:((x+.055)/1.055)**2.4).reduce((s,x,i)=>s+x*[.2126,.7152,.0722][i],0);return(Math.max(L(a),L(b))+.05)/(Math.min(L(a),L(b))+.05)};const prev=document.body.dataset.questTheme;const rows=DuckieCharacterThemes.map(t=>{document.body.dataset.questTheme=t.id;return [...document.querySelectorAll('.game-card')].map(c=>{const bg=getComputedStyle(c).backgroundColor;return {id:t.id,bg,ratios:[...c.querySelectorAll('.game-card-copy strong,.game-card-copy span')].map(e=>ratio(getComputedStyle(e).color,bg))}})}).flat();document.body.dataset.questTheme=prev;return rows}""")
 assert game_cards and all(min(x['ratios'])>=4.5 for x in game_cards),game_cards
 print('PASS actual all-theme Games menu title, category and description contrast',flush=True)


 # Open the real Hub menu destinations and check foreground against actual
 # opaque card/tab surfaces, not the theoretical swatch table.  All themes.
 audit_failures=[]
 hub_checks=[
  ('Tasks','tasks','.tasks-header-v257 h1,.task-tab,.task-empty strong,.task-empty p'),
  ('Dailies','dailies','.daily-card-title span,.daily-card-title h2,.shopping-state strong,.shopping-state p,.daily-main-button,.daily-small-note'),
  ('Inventory','inventory','.inventory-tab,.inventory-category-heading strong,.inventory-category-heading div>span,.inventory-item-card strong,.inventory-item-quantity'),
  ('Shop','shop','.shop-tab,.shop-intro strong,.shop-intro p,.shop-item-copy>strong,.shop-item-price,.shop-item-owned'),
  ('Crafter','crafter','.crafter-tab'),
  ('Duckipedia','duckipedia','.duckipedia-tab,.duckipedia-progress-top strong,.duckipedia-card>strong,.duckipedia-card-state'),
  ('Games','games','.game-card-copy strong,.game-card-copy span'),
  ('Gacha','gacha','.gacha-pity-card span,.gacha-pity-card strong,.gacha-rates,.gacha-note,.gacha-pull-button span,.gacha-pull-button small'),
  ('Achievements','achievements','.achievement-tab,.achievement-card-copy strong,.achievement-card-copy small'),
  ('Status','status','.status-name,.status-progress-copy,.status-stat-card>span,.status-stat-card>strong,.status-rank-row span,.status-rank-row strong'),
  ('Profiles','profiles','.profile-copy strong,.profile-copy small'),
  ('SaveData','save-data','.save-data-intro strong,.save-data-intro p,.save-data-action strong,.save-data-action small,.save-data-note strong,.save-data-note p')]
 # Separate strict sampling of nonempty, actual titles/subtitles/buttons, with
 # diagnostic rows rather than hiding unresolved contrasts behind a pass.
 hub_contrast_script="""([panel,selectors])=>{const rgb=c=>c.match(/[0-9.]+/g).map(Number);const L=c=>c.slice(0,3).map(x=>x/255).map(x=>x<=.04045?x/12.92:((x+.055)/1.055)**2.4).reduce((s,x,i)=>s+x*[.2126,.7152,.0722][i],0);const R=(a,b)=>(Math.max(L(a),L(b))+.05)/(Math.min(L(a),L(b))+.05);const root=document.getElementById(panel);return DuckieUiThemeIds.map(id=>{applyQuestThemeToHub({duckQuest:{uiTheme:id}});let labels=[...root.querySelectorAll(selectors)].filter(e=>e.getClientRects().length&&e.textContent.trim()&&!e.closest('[aria-hidden=true]'));const bad=[];let min=21;for(const e of labels){let background=null;const fg=rgb(getComputedStyle(e).color),layers=[];for(let n=e;n;n=n.parentElement){const c=rgb(getComputedStyle(n).backgroundColor);layers.push(c);if(c.length===3||c[3]===1){background=c.slice(0,3);break}}if(background)for(const c of layers.reverse().slice(1))background=c.slice(0,3).map((v,i)=>v*(c[3]??1)+background[i]*(1-(c[3]??1)));const ratio=background?R(fg,background):0;min=Math.min(min,ratio);if(ratio<4.5)bad.push({text:e.textContent.trim().slice(0,70),class:e.className,ratio})}return {id,count:labels.length,min,bad:bad.slice(0,8),applied:document.body.dataset.questTheme===id}})}"""
 for action,book,selectors in hub_checks:
  # Return to the actual book before triggering its menu button.
  q.evaluate("()=>document.getElementById('bookPanel').classList.remove('hidden')")
  q.locator('[data-book-page="'+book+'"]').evaluate('e=>e.click()')
  panel=action[0].lower()+action[1:]+'Panel'
  q.locator('#'+panel).wait_for(state='visible')
  rows=q.evaluate(hub_contrast_script,[panel,selectors])
  bad=[r for r in rows if not r['applied'] or not r['count'] or r['bad']]
  if len(rows)!=54 or bad:
   print('FAIL Hub '+action+' all-theme coverage',bad[:10],flush=True)
   audit_failures.append(('Hub '+action,len(bad),bad[:10]))
  else:print('PASS Hub '+action+' actual labels on all 54 themes',flush=True)
  q.evaluate("action=>{const close=window['close'+action+'ToBook'];if(typeof close==='function')close()}",action)
 q.evaluate("()=>applyQuestThemeToHub()")

 # v24.543: read the nearest painted surface and blend transparent layers.
 # Test real, visible nested DOM; result screens below are reached via gameplay.
 nested_contrast="""([selectors,kind])=>{
  const rgb=s=>{const n=s.match(/[0-9.]+/g)?.map(Number)||[];return [n[0]||0,n[1]||0,n[2]||0,n.length===4?n[3]:1]};
  const blend=(a,b)=>a.slice(0,3).map((v,i)=>v*a[3]+b[i]*(1-a[3])).concat(1);
  const L=c=>c.slice(0,3).map(v=>v/255).map(v=>v<=.04045?v/12.92:((v+.055)/1.055)**2.4).reduce((s,v,i)=>s+v*[.2126,.7152,.0722][i],0);
  const ratio=(a,b)=>(Math.max(L(a),L(b))+.05)/(Math.min(L(a),L(b))+.05);
  const old=document.documentElement.dataset.ddCharacterTheme,oldHub=document.body.dataset.questTheme;
  const out=[];
  if(DuckieUiThemeIds.length!==54)throw Error("expected exactly 54 themes");
  for(const id of DuckieUiThemeIds){
   if(kind==='hub')applyQuestThemeToHub({duckQuest:{uiTheme:id}});
   else if(kind==='quest'){questSave.uiTheme=id;applyQuestUiTheme()}
   else if(id==='classic-cream')delete document.documentElement.dataset.ddCharacterTheme;
   else document.documentElement.dataset.ddCharacterTheme=id;
   for(const sel of selectors){
    const labels=[...document.querySelectorAll(sel)].filter(e=>e.getClientRects().length&&getComputedStyle(e).visibility==='visible'&&(e.textContent.trim()||e.matches('select,input')));
    if(!labels.length){out.push({id,sel,error:'no matching label'});continue}
    for(const e of labels){
     const layers=[];let opaque=false;
     for(let n=e;n;n=n.parentElement){const cs=getComputedStyle(n),c=rgb(cs.backgroundColor);layers.push(c);if(c[3]===1){opaque=true;break}}
     let bg=[255,255,255,1];for(const c of layers.reverse())bg=blend(c,bg);
     const fg=blend(rgb(getComputedStyle(e).color),bg),r=ratio(fg,bg);
     if(!opaque||r<4.5)out.push({id,sel,text:e.textContent.trim().slice(0,60),r,opaque});
    }
   }
  }
  if(kind==='hub')applyQuestThemeToHub({duckQuest:{uiTheme:oldHub}});
  else if(kind==='quest'){questSave.uiTheme=oldHub;applyQuestUiTheme()}
  else if(old)document.documentElement.dataset.ddCharacterTheme=old;else delete document.documentElement.dataset.ddCharacterTheme;
  return out;
 }"""
 # Keep all diagnostics from the current batch even when one measured surface fails.
 def audit_state(page,label,selectors,kind='module'):
  issues=page.evaluate(nested_contrast,[selectors,kind])
  if issues:
   print('FAIL readability '+label,issues[:25],flush=True)
   audit_failures.append((label,len(issues),issues[:10]))
  else:print('PASS visible '+label+' across all 54 themes',flush=True)
 # v24.551: exercise the actual paid Gacha path with a disposable save.
 try:
  q.evaluate("""()=>{save.coins=10000;ensureDuckCollectionState();save.gacha.superMisses=40;persist();openGacha()}""")
  snapshot="k=>{const s=JSON.parse(localStorage.getItem(k));return {coins:s.coins,gacha:s.gacha,counts:s.duckCollectionCounts,inventory:s.inventory,rewarded:s.achievements?.rewarded||[],earned:s.stats?.coinsEarnedTotal||0}}"
  def gacha_disk():return q.evaluate(snapshot,SAVE)
  def assert_paid(before,after,count,cost):
   # A new discovery can legitimately grant an existing coin achievement.
   # Verify exact purchase cost after reconciling ONLY newly persisted,
   # defined achievement rewards; verify the lifetime earned ledger as well.
   new_ids=sorted(set(after['rewarded'])-set(before['rewarded']))
   assert set(before['rewarded']).issubset(after['rewarded'])
   coins=q.evaluate("ids=>ids.reduce((sum,id)=>{const a=ACHIEVEMENT_BY_ID[id];if(!a)throw Error('Unknown reward '+id);return sum+(a.reward?.type==='coins'?Number(a.reward.amount):0)},0)",new_ids)
   diag={'beforeCoins':before['coins'],'afterCoins':after['coins'],'cost':cost,'pullDelta':after['gacha']['totalPulls']-before['gacha']['totalPulls'],'achievementIds':new_ids,'achievementCoins':coins,'earnedDelta':after['earned']-before['earned']}
   assert after['coins']==before['coins']-cost+coins and after['gacha']['totalPulls']==before['gacha']['totalPulls']+count and after['earned']-before['earned']==coins,diag
   print('PASS Gacha paid ledger',diag,flush=True)
  before=gacha_disk()
  # Observe short-lived phases before the click; sequential remote locator
  # polling can miss a 260–380ms phase even when the animation runs correctly.
  q.emulate_media(reduced_motion='no-preference')
  q.evaluate("""()=>{
   const c=document.querySelector('#gachaCapsule'),clear=c.querySelector('.clear-half'),color=c.querySelector('.color-half');
   const trace=window.__gachaTrace={phases:[],frames:{},errors:[],machine:[]};
   const stage=document.querySelector('#gachaStage'),base=stage.querySelector('.gacha-machine-base'),knob=stage.querySelector('.gacha-machine-turn');
   const phases=['dropping','tilt-left','tilt-right','cracking'];
   const sample=()=>{if(stage.classList.contains('machine-turning'))trace.machine.push({base:getComputedStyle(base).transform,knob:getComputedStyle(knob).opacity,knobTransform:getComputedStyle(knob).transform,animation:getComputedStyle(knob).animationName});const phase=phases.find(p=>c.classList.contains(p));
    if(!phase)return;
    if(trace.phases.at(-1)!==phase)trace.phases.push(phase);
    const cs=getComputedStyle(c),pm=new DOMMatrix(cs.transform),cm=new DOMMatrix(getComputedStyle(color).transform);
    const frame={visible:cs.opacity==='1'&&c.getBoundingClientRect().width>0,angle:Math.atan2(pm.b,pm.a)*180/Math.PI,clear:getComputedStyle(clear).transform,shift:cm.e,width:color.offsetWidth,sparkles:c.querySelectorAll('.gacha-sparkle').length};
    (trace.frames[phase]??=[]).push(frame);
   };
   const observer=new MutationObserver(sample);observer.observe(c,{attributes:true,attributeFilter:['class']});
   let frame;const tick=()=>{sample();frame=requestAnimationFrame(tick)};frame=requestAnimationFrame(tick);
   const error=e=>trace.errors.push(String(e.reason||e.message||e));
   addEventListener('error',error);addEventListener('unhandledrejection',error);
   window.__stopGachaTrace=()=>{observer.disconnect();cancelAnimationFrame(frame);removeEventListener('error',error);removeEventListener('unhandledrejection',error);return trace};
  }""")
  q.locator('#gachaPullOne').click()
  try:
   q.locator('#gachaResultModal').wait_for(state='visible')
  finally:
   trace=q.evaluate('()=>window.__stopGachaTrace()')
   print('Gacha single reveal trace',{'phases':trace['phases'],'frameCounts':{k:len(v) for k,v in trace['frames'].items()},'errors':trace['errors']},flush=True)
  assert trace['phases']==['dropping','tilt-left','tilt-right','cracking'] and not trace['errors'],trace
  assert trace['machine'] and all(f['base']=='none' and f['knobTransform']=='none' for f in trace['machine']) and any(f['knob']=='1' and f['animation']=='gachaTurnFlash' for f in trace['machine']),trace['machine']
  frames=trace['frames']
  assert all(any(f['visible'] for f in frames[p]) for p in trace['phases']),trace
  assert any(f['angle']<-100 for f in frames['tilt-left']) and any(f['angle']>-80 for f in frames['tilt-right']),trace
  assert any(abs(f['angle']+90)<2 and f['clear']=='none' and f['width']>0 and f['shift']>=f['width']*.095 and f['sparkles']>=26 for f in frames['cracking']),trace
  assert q.locator('#gachaResultRarity').inner_text()=='SUPER RARE'
  assert q.locator('#gachaResultSkip').is_hidden()
  assert q.locator('#gachaResultClose').inner_text()=='Yay! ♡'
  committed=gacha_disk()
  assert_paid(before,committed,1,100)
  audit_state(q,'Gacha single paid super-rare result',['#gachaResultRarity','#gachaResultName','#gachaResultOwned','#gachaResultProgress','#gachaResultClose'],'hub')
  q.locator('#gachaResultClose').click()
  q.locator('#gachaResultModal').wait_for(state='hidden')
  assert gacha_disk()==committed
  # Reduced motion shortens animations, never the user-paced reward dialog.
  q.emulate_media(reduced_motion='reduce')
  q.locator('#gachaPullTen').click()
  q.locator('#gachaResultModal').wait_for(state='visible')
  committed=gacha_disk()
  assert_paid(before,committed,11,1000)
  audit_state(q,'Gacha ten-pull reward',['#gachaResultCounter','#gachaResultRarity','#gachaResultName','#gachaResultOwned','#gachaResultProgress','#gachaResultClose','#gachaResultSkip','#gachaSequenceProgress','#gachaSkip'],'hub')
  shown=[]
  q.evaluate("()=>{window.__previousGachaImage=null}")
  for n in range(1,11):
   q.wait_for_function("n=>document.querySelector('#gachaResultCounter').textContent===n+' / 10'&&!document.querySelector('#gachaResultModal').classList.contains('hidden')",arg=n)
   assert q.locator('#gachaPullTen').is_disabled() and q.locator('#gachaPanel').is_visible()
   assert q.evaluate("""()=>{const img=document.querySelector('#gachaResultDuck'),name=document.querySelector('#gachaResultName').textContent;const valid=img!==window.__previousGachaImage&&img.alt===name;window.__previousGachaImage=img;return valid}""")
   q.wait_for_function("()=>{const img=document.querySelector('#gachaResultDuck');return img.complete&&img.naturalWidth>0&&img.currentSrc===img.src}")
   assert q.locator('#gachaResultClose').inner_text()==('Show Results!' if n==10 else 'Next ♡')
   assert q.locator('#gachaResultSkip').is_hidden()==(n==10)
   assert q.locator('#gachaSkip').is_hidden()==(n==10)
   shown.append(q.locator('#gachaResultName').inner_text())
   assert gacha_disk()==committed
   if n==1:
    q.wait_for_timeout(350)
    assert q.locator('#gachaResultCounter').inner_text()=='1 / 10'
    # A stray click on the room's Book hotspot must not leave the paid sequence.
    q.evaluate("()=>document.querySelector('#bookHotspot').click()")
    assert q.locator('#gachaPanel').is_visible() and q.locator('#bookPanel').is_hidden()
   q.locator('#gachaResultClose').click()
  q.locator('#gachaSummaryModal').wait_for(state='visible')
  assert q.locator('.gacha-summary-item strong').all_inner_texts()==shown
  audit_state(q,'Gacha actual ten-pull summary',['.gacha-summary-card h2','.gacha-summary-item strong','.gacha-summary-item span','.gacha-summary-item small','#gachaSummaryClose'],'hub')
  q.locator('#gachaSummaryClose').click()
  assert gacha_disk()==committed
  # Skip from both a moving capsule and an individual acknowledgement.
  for skip in ['#gachaSkip','#gachaResultSkip']:
   prior=gacha_disk()
   q.emulate_media(reduced_motion='no-preference' if skip=='#gachaSkip' else 'reduce')
   q.locator('#gachaPullTen').click()
   q.locator(skip).wait_for(state='visible')
   q.locator(skip).click()
   q.locator('#gachaSummaryModal').wait_for(state='visible')
   assert q.locator('.gacha-summary-item').count()==10
   after=gacha_disk()
   assert_paid(prior,after,10,900)
   q.locator('#gachaSummaryClose').click()
   assert gacha_disk()==after
  # An external panel close cancels presentation, not the committed reward.
  prior=gacha_disk()
  q.locator('#gachaPullTen').click()
  q.locator('#gachaResultModal').wait_for(state='visible')
  q.evaluate("()=>closeGachaAll()")
  q.wait_for_function("()=>!gachaBusy")
  assert q.locator('#gachaSummaryModal').is_hidden()
  after=gacha_disk()
  assert_paid(prior,after,10,900)
  q.evaluate("()=>openGacha()")
  assert q.locator('#gachaResultModal').is_hidden() and q.locator('#gachaPullTen').is_enabled()
  q.evaluate("()=>closeGachaToBook()")
  q.emulate_media(reduced_motion='no-preference')
  print('PASS Gacha stationary machine with turning layer, fresh reward images, ten manual acknowledgements, final single Show Results, outside-tap guard, both skip paths, cancellation and committed rewards, 54-theme result checks',flush=True)
 except Exception as error:
  print('FAIL v24.551 Gacha',repr(error),flush=True)
  traceback.print_exc();audit_failures.append(('v24.551 Gacha',str(error)))
 finally:
  q.evaluate("()=>{closeGachaAll();if(window.__stopGachaTrace)window.__stopGachaTrace()}")
  q.emulate_media(reduced_motion='no-preference')
 # v24.548: phone-reported Hub submenus and card-pack responsive layout.
 try:
  q.evaluate("()=>{save.coins=Math.max(save.coins||0,5000);save.inventory??={};for(const id of ['buddy-pon','pink-heart-refill'])save.inventory[id]=Math.max(1,save.inventory[id]||0);openInventory()}")
  q.locator('[data-inventory-tab="battle"]').evaluate('e=>e.click()')
  audit_state(q,'Battle inventory group headings',['.inventory-group-heading-v265 strong','.inventory-group-heading-v265 small'],'hub')
  q.evaluate("()=>closeInventoryToBook()")
  q.evaluate("()=>{DuckieCompanions.unlock(save,'parapara');DuckieCompanions.get(save,'parapara').flags.earnedWelcomeAcknowledged=true}")
  q.locator('#companionPaw').evaluate('e=>e.click()')
  q.locator('#cmpOverlay .cmp-menu').wait_for(state='visible')
  audit_state(q,'Companions menu',['#cmpOverlay .cmp-title','#cmpOverlay .cmp-name'],'hub')
  q.locator('#cmpOverlay .cmp-tile').first.evaluate('e=>e.click()')
  audit_state(q,'Companion profile',['#cmpOverlay .cmp-name-h','#cmpOverlay .cmp-aff','#cmpOverlay .cmp-ab-item b','#cmpOverlay .cmp-link:not(:disabled)'],'hub')
  q.locator('#cmpOverlay .cmp-x').click();q.locator('#cmpOverlay .cmp-x').click()
  q.evaluate("()=>{save.homeRoomMakeover.unlocked=true;renderRoom()}")
  q.locator('#roomPickerButton').evaluate('e=>e.click()')
  q.locator('.home-makeover-dialog').wait_for(state='visible')
  audit_state(q,'Room Makeover',['.home-makeover-title','.home-makeover-balance','.home-makeover-fields select','.home-makeover-note','.home-makeover-color-tab.active','.home-makeover-bottom button'],'hub')
  assert q.locator('.home-makeover-fields select').last.locator('option').evaluate_all("a=>a.map(e=>e.value)")==['solid','gingham','ombre','checkers','stripes']
  q.locator('.home-makeover-close').click()
  q.evaluate("()=>openShop()")
  q.locator('[data-shop-tab="rooms"]').evaluate('e=>e.click()')
  assert q.evaluate("()=>shopStockForTab('rooms').every(x=>!x.wallpaperId)&&WALLPAPERS.some(x=>x.id==='pink-gingham-wallpaper')")
  q.locator('[data-shop-tab="cards"]').evaluate('e=>e.click()')
  q.locator('.tc-pack-shop-v268').wait_for(state='visible')
  audit_state(q,'Shop Cards',['.tc-shop-card>strong','.tc-shop-price','.tc-shop-buy:not(:disabled)','.tc-pack-shop-copy-v268 strong','.tc-pack-shop-copy-v268 small'],'hub')
  for w in [320,360,390,412,480,600]:
   q.set_viewport_size({'width':w,'height':844})
   assert q.locator('.tc-pack-shop-v268').evaluate("""e=>{const r=e.getBoundingClientRect(),c=e.querySelector('.tc-pack-shop-copy-v268').getBoundingClientRect(),a=e.querySelector('.tc-pack-shop-actions-v350').getBoundingClientRect();return a.top>=c.bottom-1&&a.left>=r.left&&a.right<=r.right+1&&c.right<=r.right+1&&e.scrollWidth<=e.clientWidth+1}"""),w
  q.set_viewport_size({'width':390,'height':844})
  q.evaluate("()=>closeShopToBook()")
  print('PASS targeted Hub layouts, retired wallpaper offers retained in legacy definitions, and card-pack non-overlap at six phone widths',flush=True)
 except Exception as error:
  print('FAIL v24.548 targeted Hub screens',repr(error),flush=True)
  traceback.print_exc();audit_failures.append(('v24.548 Hub',str(error)))
 # v24.546: actual Dailies spacing and Task Shop action contrast.
 try:
  q.evaluate("()=>openDailies()")
  q.locator('#dailiesPanel').wait_for(state='visible')
  assert q.evaluate("""()=>[...document.querySelectorAll('#dailiesPanel .daily-card')].every(card=>card.querySelector('.shopping-state').getBoundingClientRect().top-card.querySelector('.daily-card-top').getBoundingClientRect().bottom>=9)""")
  q.evaluate("()=>openTasks()")
  q.locator('#openTaskShopButton').evaluate('e=>e.click()')
  q.locator('#taskShopPanel').wait_for(state='visible')
  audit_state(q,'Task Shop purchase buttons',['.task-shop-item-foot-v254 button:not(.task-dresser-button-v260):not(.task-customize-btn-v393)'],'hub')
  q.locator('#closeTaskShop').evaluate('e=>e.click()')
 except Exception as exc:
  print('FAIL v24.546 Hub polish',str(exc),flush=True)
  audit_failures.append(('v24.546 Hub execution',str(exc)))
 finally:
  q.evaluate("()=>closePanels()")
 # Reopen actual Hub nested forms and populated rank/crafter panels. The
 # source fixture remains disposable; no change is written to a player save.
 try:
  q.evaluate("()=>openStatus()")
  audit_state(q,'Hub Status',['#statusPanel .status-rank-card strong','#statusPanel .status-coin-earned-card span','#statusPanel .status-coin-earned-card strong'],'hub')
  q.evaluate("()=>{if(typeof closeStatusToBook==='function')closeStatusToBook()}")
 except Exception as exc:
  print('FAIL Hub Status execution',str(exc),flush=True)
  audit_failures.append(('Hub Status execution',str(exc)))
 finally:
  q.evaluate("()=>closePanels()")
 try:
  q.evaluate("()=>openTaskForm()")
  audit_state(q,'Add Task',['#taskFormPanel .panel-header h1','#taskFormPanel .panel-header .eyebrow','#taskFormPanel .reward-grid b','#taskFormPanel #taskName'],'hub')
  q.locator('#closeTaskForm').evaluate('e=>e.click()')
 except Exception as exc:
  print('FAIL Hub Add Task execution',str(exc),flush=True)
  audit_failures.append(('Hub Add Task execution',str(exc)))
 finally:
  q.evaluate("()=>closePanels()")
 try:
  q.evaluate("()=>{closePanels();save.selectedCharacter='peep';save.roomExpansion.unlocked=true;save.unlockedDucks=[...new Set([...(save.unlockedDucks||[]),...Object.keys(DUCKS).slice(0,3)])];ensureRoomFurniture().left='bookshelf';persist();renderRoom()}")
  q.get_by_role('button',name=re.compile('Home bookshelf spot 1:')).click()
  q.locator('#wingDuckPicker').wait_for(state='visible')
  audit_state(q,'Shelf of Ducks',['#wingDuckPicker h2','#wingDuckPicker .eyebrow','#wingDuckPicker .wing-duck-picker-note','#wingDuckPicker .wing-duck-choice span','#clearWingDuckSlot'],'hub')
  q.locator('#closeWingDuckPicker').evaluate('e=>e.click()')
 except Exception as exc:
  print('FAIL Hub Shelf execution',str(exc),flush=True)
  audit_failures.append(('Hub Shelf execution',str(exc)))
 finally:
  q.evaluate("()=>closePanels()")
 try:
  q.evaluate("()=>openCrafter('ducks')")
  q.locator('#crafterPanel .crafter-item-card').first.wait_for(state='visible')
  audit_state(q,'Duck Crafter populated cards',['#crafterPanel .crafter-intro strong','#crafterPanel .crafter-intro p','#crafterPanel .crafter-item-card>strong','#crafterPanel .crafter-item-state','#crafterPanel .crafter-item-owned','#crafterPanel .crafter-discovered-count','#crafterPanel .crafter-missing-toggle'],'hub')
  # The Hub redraw must keep a grouped balance, not undo achievement formatting.
  assert q.evaluate("""()=>{const old=save.coins;try{save.coins=625686;renderRoom();return document.querySelector('#coinCount').textContent==='625,686'}finally{save.coins=old;renderRoom()}}""")
  for tab in ('ducks','paint','furniture'):
   q.locator('[data-crafter-tab="'+tab+'"]').click()
   audit_state(q,'Crafter '+tab+' cards',['#crafterPanel .crafter-intro strong','#crafterPanel .crafter-intro p','#crafterPanel .crafter-item-card>strong','#crafterPanel .crafter-item-state'],'hub')
   q.locator('#crafterPanel .crafter-item-card').first.click()
   q.locator('#craftSheet').wait_for(state='visible')
   audit_state(q,'Crafter '+tab+' ingredient sheet',['#craftSheetName','#craftSheetEyebrow','#craftSheetNote','#craftReadyBadge','.craft-requirement-copy strong','.craft-requirement-copy span','.craft-requirement-marker','#craftActionButton'],'hub')
   q.evaluate("()=>closeCraftSheet()")
  q.locator('[data-crafter-tab="recipes"]').click()
  audit_state(q,'Crafter recipe book',['.recipe-section-heading strong','.recipe-section-heading span','.recipe-guide-copy strong','.recipe-guide-copy span','.recipe-mini-chip>span:last-child','.recipe-special-note'],'hub')
  q.locator('[data-crafter-tab="clothing"]').click()
  audit_state(q,'Crafter clothing overview',['.uc-crafter-intro-v314 strong','.uc-crafter-intro-v314 p'],'hub')
  q.evaluate("""()=>{const a=DuckieUniversalClothingV311;const f=Object.values(a.families).find(f=>f.regions?.length&&!f.rewardOnly);addInventoryItem(f.itemId,1);renderCrafter()}""")
  audit_state(q,'Crafter owned clothing',['.uc-crafter-family-head-v314 strong','.uc-crafter-family-head-v314 span','.uc-crafter-card-v314 strong','.uc-crafter-card-v314 small','.uc-crafter-card-v314 button'],'hub')
  q.locator('.uc-crafter-card-v314 button:not(:disabled)').first.click()
  audit_state(q,'Crafter clothing paint choices',['#universalClothingPaintV311 h2','.uc-paint-copy-v311','.uc-color-button-v311 strong','.uc-color-button-v311 small','.uc-paint-note-v311'],'hub')
  q.locator('.uc-paint-close-v311').click()
  q.evaluate("()=>closeCrafterToBook()")
 except Exception as exc:
  print('FAIL Hub Crafter execution',str(exc),flush=True)
  audit_failures.append(('Hub Crafter execution',str(exc)))
 finally:
  q.evaluate("()=>closePanels()")
 try:
  q.evaluate("()=>{const tc=DuckieTradingCards;tc.grantPack(save,4);for(const c of tc.cards.filter(c=>c.rarity==='common').slice(0,3))tc.grantCard(save,c.id,2);persist();openDuckipedia()}")
  q.locator('[data-duck-filter="cards"]').click()
  q.locator('#tcGrid .tc-entry').first.wait_for(state='visible')
  audit_state(q,'Duckipedia populated trading cards',['#duckipediaPanel .tc-pack-bar>div>strong','#tcPackCount','#duckipediaPanel .tc-pack-chances','#tcCollectionCount','#tcRarity','#duckipediaPanel .tc-entry-label','#duckipediaPanel .tc-owned','#tcOpenPack','#tcOpenTenPacks'],'hub')
  q.locator('#tcGrid .tc-entry').first.click()
  q.locator('.tc-detail-layer:not(.hidden)').wait_for(state='visible')
  audit_state(q,'Trading card detail',['#tcDetailBody h2','#tcDetailBody>p','#tcDetailBody .tc-detail-fav'],'hub')
  q.locator('.tc-detail-close').click()
  q.evaluate("()=>closeDuckipediaToBook()")
 except Exception as exc:
  print('FAIL Hub Trading Cards execution',str(exc),flush=True)
  audit_failures.append(('Hub Trading Cards execution',str(exc)))
 finally:
  q.evaluate("()=>closePanels()")
 def open_module(path,viewport=None):
  page=fresh.new_page()
  if viewport:page.set_viewport_size(viewport)
  page.goto(URL+'/'+path,wait_until='domcontentloaded')
  page.wait_for_function("()=>!!document.getElementById('dd-nested-theme-style')")
  return page
 mod=None
 try:
  mod=open_module('bakery/index.html')
  audit_state(mod,'Bakery instructions and active goals',['.game-info-text','.merge-title','.chain-label','.merge-step','.merge-arrow','.play-goals-label','.energy-label'])
  # Near-final disposable board; original final-item merges, sweep and award.
  before=mod.evaluate("""()=>{state.board=Array(SIZE).fill(null);state.goals=[...GOAL_CHAINS];state.goalDone=Array(5).fill(false);state.endSweepStarted=false;state.roundSettled=false;GOAL_CHAINS.forEach((c,i)=>{state.board[i*2]=makeItem(c,CHAINS[c].length-2);state.board[i*2+1]=makeItem(c,CHAINS[c].length-2)});save();render();return {coins:state.coins,wins:state.bakeryWins}}""")
  for i in range(5):
   mod.evaluate('i=>moveOrMerge(i*2,i*2+1)',i)
   mod.wait_for_function('n=>completedGoalCount()===n',arg=i+1)
  mod.locator('#winModal.show').wait_for(state='visible',timeout=20000)
  assert mod.evaluate('()=>({coins:state.coins,wins:state.bakeryWins,settled:state.roundSettled})')=={'coins':before['coins']+100,'wins':before['wins']+1,'settled':True}
  audit_state(mod,'Bakery actual completed goals and reward',['#winModal h2','#winGoalSummary','#winModal p strong','#bakeryRewardName','#bakeryRewardRarity'])
  mod.close()
 except Exception as exc:
  print('FAIL actual completion bakery/index.html',str(exc),flush=True)
  audit_failures.append(('bakery/index.html execution',str(exc)))
 finally:
  if mod and not mod.is_closed():mod.close()
 mod=None
 try:
  mod=open_module('bao-cafe/index.html')
  assert mod.locator('#bearGrid .bearChoice').count()==9
  mod.locator('#duckieDaysCafeBackHome').click()
  mod.wait_for_url('**/duck-habit-hub-test/index.html',wait_until='domcontentloaded')
  mod.close()
  mod=open_module('bao-cafe/index.html')
  assert mod.evaluate("""()=>STATIONS_RAW===null&&!document.querySelector('script[src*="stations.js"]')"""), "Station payload should not be requested on the picker"
  mod.locator('.bearChoice').first.click()
  assert mod.evaluate("()=>{let a=document.querySelector('.bearChoice.selected'),b=document.querySelector('.bearChoice:not(.selected)');return a.getAttribute('aria-pressed')==='true'&&b.getAttribute('aria-pressed')==='false'&&getComputedStyle(a).boxShadow!=='none'&&getComputedStyle(a.querySelector('strong'),'::after').content.includes('✓')}")
  audit_state(mod,'Bao Café bear picker and navigation',['#startDrink','#duckieDaysCafeBackHome','.bearChoice strong','.pickIntro'])
  assert mod.evaluate("()=>getComputedStyle(document.querySelector('#startDrink')).backgroundColor!==getComputedStyle(document.querySelector('#duckieDaysCafeBackHome')).backgroundColor")
  mod.locator('#startDrink').click()
  mod.locator('#previewOrderTitle').wait_for(state='visible')
  # Seed the next-order customer in the disposable context, then use the
  # normal order renderer (no synthetic DOM or saved progress).
  mod.evaluate("""()=>{const favorite=CAFE_BEAR_FAVORITES[selectedBear].customers.find(n=>CUSTOMER_SPRITES.some(c=>c.name===n));customerBag.push(CUSTOMER_SPRITES.find(c=>c.name===favorite));prepareOrder()}""")
  assert mod.evaluate("""()=>{const e=document.querySelector('#orderPreview .cafeScene.bearFavoriteCustomer .counterBear');if(!e)return false;const initial=e.classList.contains("favorite-heart-up");try{e.classList.remove("favorite-heart-up");const a=new DOMMatrix(getComputedStyle(e,"::after").transform);e.classList.add("favorite-heart-up");const b=new DOMMatrix(getComputedStyle(e,"::after").transform);const p=getComputedStyle(e,"::after");return Math.abs(parseFloat(p.left)-e.clientWidth/2)<2&&a.e===b.e&&a.f===0&&b.f===-2&&p.animationName==="none"}finally{e.classList.toggle("favorite-heart-up",initial)}}""")
  mod.wait_for_function("()=>['previewBearSprite','previewCustomerSprite'].every(id=>{const i=document.getElementById(id);return i.complete&&i.naturalWidth>0&&i.getBoundingClientRect().width>0})")
  assert mod.evaluate("()=>{const e=document.querySelector('#orderPreview .bear.counterBear');return e.getBoundingClientRect().height>0&&getComputedStyle(e,'::after').backgroundImage.includes('Favorite-customer-heart.png')}")
  print('PASS actual favorite customer sprites and heart centered with vertical-only movement',flush=True)
  # Use the real order and station-complete protocol from its actual iframe;
  # the station touch gestures themselves are not covered by this fixture.
  before=mod.evaluate("()=>{localStorage.setItem(BAO_PERFECT_ORDERS_KEY,'7');return getCafePerfectOrders()}")
  assert before==7,before
  mod.locator('#beginOrder').click()
  for current,next_station in [('base','sweetness'),('sweetness','flavor'),('flavor',None),('ice','toppings'),('toppings','finish')]:
   if current=='ice' and mod.evaluate("()=>station==='toppings'"):continue
   mod.wait_for_function('s=>station===s&&frame.contentDocument?.readyState==="complete"&&frame.srcdoc===STATIONS_RAW[s]',arg=current)
   mod.wait_for_function("()=>!!frame.contentDocument?.getElementById('dd-station-theme')")
   assert mod.evaluate("()=>{const d=frame.contentDocument,w=d.defaultView,n=d.querySelector('#cafeQuickNav button');return !!n&&w.getComputedStyle(n).backgroundColor===getComputedStyle(document.body).getPropertyValue('--dd-theme-button').trim().replace(/#([0-9a-f]{6})/i,(_,v)=>'rgb('+v.match(/../g).map(h=>parseInt(h,16)).join(', ')+')')}")
   if current=='flavor':
    mod.frame_locator('#stationFrame').locator('#selectFlavor').evaluate('e=>e.click()')
    mod.frame_locator('#stationFrame').locator('#flavorOverlay.open').wait_for(state='visible')
    checks=mod.evaluate("""()=>{const key='dd-test:duckHabitHubSave_v1',old=localStorage.getItem(key),save=JSON.parse(old||'{}'),bad=[];save.duckQuest??={};try{for(const id of DuckieUiThemeIds){save.duckQuest.uiTheme=id;localStorage.setItem(key,JSON.stringify(save));dispatchEvent(new Event('storage'));const d=frame.contentDocument,w=d.defaultView,p=w.getComputedStyle(d.querySelector('#flavorOverlay.open')),tile=w.getComputedStyle(d.querySelector('.flavorCard:not(.blank)')),paper=getComputedStyle(document.body).getPropertyValue('--dd-theme-paper').trim(),rgb=paper.replace(/#([0-9a-f]{6})/i,(_,v)=>'rgb('+v.match(/../g).map(h=>parseInt(h,16)).join(', ')+')');if(p.backgroundColor!==rgb||tile.backgroundColor!=='rgb(255, 255, 255)')bad.push({id,panel:p.backgroundColor,tile:tile.backgroundColor,expected:rgb})}}finally{if(old===null)localStorage.removeItem(key);else localStorage.setItem(key,old);dispatchEvent(new Event('storage'))}return bad}""")
    assert not checks,checks
    assert mod.evaluate("()=>{let d=frame.contentDocument,el=d.querySelector('.flavorCard.cafeFavoritePick');return !!el&&parseFloat(d.defaultView.getComputedStyle(el).outlineOffset)<=-2}")
    print('PASS actual flavor overlay and unclipped inset favorite outlines on 54 palettes',flush=True)
   if current=='toppings':
    mod.frame_locator('#stationFrame').locator('.binHit.cafeFavoritePick').first.wait_for(state='visible')
    checks=mod.evaluate("""()=>{const key='dd-test:duckHabitHubSave_v1',old=localStorage.getItem(key),save=JSON.parse(old||'{}'),bad=[];save.duckQuest??={};try{for(const id of DuckieUiThemeIds){save.duckQuest.uiTheme=id;localStorage.setItem(key,JSON.stringify(save));dispatchEvent(new Event('storage'));const d=frame.contentDocument,w=d.defaultView,c=s=>w.getComputedStyle(d.querySelector(s));const bg=c('.previewRow').backgroundColor;const text=c('.previewText');const label=c('.binHit:not(.cafeFavoritePick) span');const favorite=c('.binHit.cafeFavoritePick span');const cup=c('.cupStage');const matrix=new DOMMatrix(cup.transform==='none'?undefined:cup.transform);if(text.backgroundColor!=='rgba(0, 0, 0, 0)'||text.color!==c('.previewRow').color||label.color!=='rgb(74, 48, 54)'||favorite.color!=='rgb(161, 17, 88)'||matrix.f!==0||bg==='rgba(0, 0, 0, 0)')bad.push({id,bg,textBg:text.backgroundColor,textColor:text.color,parentColor:c('.previewRow').color,labelColor:label.color,cupTransform:cup.transform})}}finally{if(old===null)localStorage.removeItem(key);else localStorage.setItem(key,old);dispatchEvent(new Event('storage'))}return bad}""")
    assert not checks,checks
    print('PASS active toppings frame surface, label ink and centered cup on 54 palettes',flush=True)
   mod.evaluate("""s=>{const visual=goalDrinkVisual(),msg={type:'station-complete',station:s,value:order[s],drinkColor:visual.color,drinkOpacity:visual.opacity};frame.contentWindow.eval('parent.postMessage('+JSON.stringify(msg)+', "*")')}""",current)
   if next_station:mod.wait_for_function('s=>station===s',arg=next_station)
   else:mod.wait_for_function("()=>station==='ice'||station==='toppings'")
  mod.wait_for_function("()=>station==='finish'&&frame.contentDocument?.readyState==='complete'")
  mod.frame_locator('#stationFrame').locator('.swatch.cafeFavoritePick').first.wait_for(state='visible')
  assert mod.evaluate("""()=>{const d=frame.contentDocument,w=d.defaultView,target=d.querySelector('.swatch.cafeFavoritePick');return w.getComputedStyle(target,'::before').color==='rgb(255, 22, 129)'&&w.getComputedStyle(target,'::before').fontSize==='13px'}""")
  print('PASS actual finishing favorite color heart is bright pink with larger marker',flush=True)
  readiness=mod.evaluate("()=>({mode:cafeOrderMode,order,state,checks:{base:state.base===order.base,sweetness:Math.abs(state.sweetness-order.sweetness)<=5,flavor:state.flavor===order.flavor,ice:normalizeIceForBase(state.base,state.ice)===normalizeIceForBase(order.base,order.ice),toppings:toppingsMatch(state.toppings,order.toppings)}})")
  print('Bao order before completion',readiness,flush=True)
  mod.evaluate("""()=>{const msg={type:'finishing-complete',value:{lid:'flat',lidColor:'#f5a9c2',lidPattern:'classic',strawColor:'#f5a9c2',strawPattern:'classic'}};frame.contentWindow.eval('parent.postMessage('+JSON.stringify(msg)+', "*")')}""")
  mod.locator('#resultTitle').wait_for(state='visible')
  audit_state(mod,'Bao Cafe actual order result via station protocol',['#resultTitle','#resultServedText','.statLabel','.statValue','#resultFinishInfo','#resultPerfectOrders'])
  for width,height in [(390,844),(360,700),(320,640)]:
   mod.set_viewport_size({'width':width,'height':height})
   layout=mod.evaluate("()=>{const card=document.querySelector('#result .resultCard'),home=document.querySelector('#duckieDaysCafeResultHome');return {scroll:card.scrollHeight,client:card.clientHeight,bottom:home.getBoundingClientRect().bottom,height:innerHeight}}")
   assert layout['scroll']<=layout['client']+2 and layout['bottom']<=layout['height']+2,(width,height,layout)
  mod.set_viewport_size({'width':390,'height':844})
  assert readiness['mode']!='choice' and all(readiness['checks'].values()),readiness
  reward=mod.evaluate("()=>({count:getCafePerfectOrders(),raw:localStorage.getItem(BAO_PERFECT_ORDERS_KEY),title:document.getElementById('resultTitle').textContent,recorded:countedPerfectOrder===order})")
  assert reward['count']==before+1 and reward['raw']==str(before+1) and reward['recorded'],(before,reward)
  print('PASS Bao actual perfect order counter',reward,flush=True)
  # A delayed station-init delivers an old counter snapshot after the parent earns the reward.
  late=mod.evaluate("""async old=>{const target=frame.contentWindow;const msg={type:'station-init',station:'finish',perfectOrders:old,order,state,orderText:fullGoal(),yourChoice:false};await new Promise((resolve,reject)=>{const timer=setTimeout(()=>reject(Error('station-init not received')),3000);target.addEventListener('message',function done(event){if(event.data?.type==='station-init'&&event.data.perfectOrders===old){target.removeEventListener('message',done);clearTimeout(timer);resolve()}});target.postMessage(msg,'*')});return {raw:localStorage.getItem(BAO_PERFECT_ORDERS_KEY),count:getCafePerfectOrders(),recorded:countedPerfectOrder===order}}""",before)
  assert late=={'raw':str(before+1),'count':before+1,'recorded':True},late
  duplicate=mod.evaluate("""async()=>{const msg={type:'finishing-complete',value:{lid:'flat',lidColor:'#f5a9c2',lidPattern:'classic',strawColor:'#f5a9c2',strawPattern:'classic'}};await new Promise((resolve,reject)=>{const timer=setTimeout(()=>reject(Error('duplicate finish not received')),3000);window.addEventListener('message',function done(event){if(event.source===frame.contentWindow&&event.data?.type==='finishing-complete'){window.removeEventListener('message',done);clearTimeout(timer);resolve()}});frame.contentWindow.eval('parent.postMessage('+JSON.stringify(msg)+', "*")')});return {raw:localStorage.getItem(BAO_PERFECT_ORDERS_KEY),count:getCafePerfectOrders()}}""")
  assert duplicate=={'raw':str(before+1),'count':before+1},duplicate
  print('PASS late Bao station initialization and duplicate result preserve exact perfect-order ledger',flush=True)
  mod.close()
 except Exception as exc:
  import traceback;traceback.print_exc()
  print('FAIL actual completion bao-cafe/index.html',repr(exc),flush=True)
  audit_failures.append(('bao-cafe/index.html execution',str(exc)))
 finally:
  if mod and not mod.is_closed():mod.close()
 mod=None
 try:
  mod=open_module('memory-game/index.html')
  mod.locator('#startOverlay').wait_for(state='visible')
  audit_state(mod,'Memory Match start',['#startOverlay h2','#startOverlay .overlay-text'])
  # Scope deterministic RNG to deck creation only; zero reproduces the split
  # first two slots in the shuffled base deck and forces the 3% special pair.
  for special,button in [(False,'#startOverlay [data-pairs="6"]'),(True,'#playAgainButton')]:
   mod.evaluate("""v=>{const original=createDeck;createDeck=function(n){createDeck=original;const random=Math.random;Math.random=()=>v;try{return original(n)}finally{Math.random=random}}}""",0 if special else .5)
   mod.locator(button).click()
   # Actual matched-pair invariant, including the rare trading-card replacement.
   info=mod.evaluate("""()=>{const pairs=Object.values(deck.reduce((m,c,i)=>{(m[c.matchKey]??=[]).push(i);return m},{}));const cards=deck.filter(c=>c.tradingCard);const id=cards[0]?.cardId;return {pairs,cards:cards.length,id,owned:id?(DuckieTradingCards.ensureState(save).owned[id]||0):0}}""")
   pairs=info['pairs']
   assert len(pairs)==6 and all(len(pair)==2 for pair in pairs),info
   assert info['cards']==(2 if special else 0),info
   for first,second in pairs:
    mod.locator('#board .card').nth(first).click()
    mod.locator('#board .card').nth(second).click()
    mod.wait_for_function('i=>document.querySelectorAll("#board .card")[i].classList.contains("is-matched")',arg=second)
   mod.locator('#endOverlay').wait_for(state='visible')
   assert mod.locator('#resultMoves').inner_text()=='6'
   if special:
    earned=mod.evaluate("id=>DuckieTradingCards.ensureState(DuckieTradingCards.readSave()).owned[id]||0",info['id'])
    assert earned==info['owned']+1,(info,earned)
    assert 'Card' in mod.locator('#rewardValue').inner_text()
    print('PASS Memory Match forced special pair is solvable and grants exactly one persisted trading card',flush=True)
   audit_state(mod,'Memory Match '+('special-card' if special else 'ordinary')+' completed round',['#endOverlay h2','#rewardValue','#resultMoves','#resultTime','#resultBoard','#endFlavor'])
  mod.close()
 except Exception as exc:
  print('FAIL actual completion memory-game/index.html',str(exc),flush=True)
  audit_failures.append(('memory-game/index.html execution',str(exc)))
 finally:
  if mod and not mod.is_closed():mod.close()
 mod=None
 try:
  mod=open_module('sort-game/index.html')
  mod.locator('#startOverlay').wait_for(state='visible')
  audit_state(mod,'Duck Sort start',['#startOverlay h1','#startOverlay .tip','#startOverlay .eyebrow'])
  mod.clock.install()
  mod.locator('[data-seconds="30"]').click()
  mod.locator('#startButton').click()
  mod.clock.fast_forward(31000)
  mod.locator('#resultOverlay').wait_for(state='visible')
  assert 'Pink Coins' in mod.locator('#resultCoins').inner_text()
  audit_state(mod,'Duck Sort completed timed round',['#resultOverlay h1','#resultScore','#resultCorrect','#resultCombo','#resultCoins','#bestMessage'])
  mod.close()
 except Exception as exc:
  print('FAIL actual completion sort-game/index.html',str(exc),flush=True)
  audit_failures.append(('sort-game/index.html execution',str(exc)))
 finally:
  if mod and not mod.is_closed():mod.close()
 mod=None
 try:
  mod=open_module('duckdoku/index.html?level=1')
  audit_state(mod,'Duckdoku active board',['#levelText','#scoreText','#coinText','#statusText'])
  mod.locator('#settingsButton').click()
  mod.locator('#settingsModal').wait_for(state='visible')
  audit_state(mod,'Duckdoku settings',['#settingsTitle','.howto p'])
  mod.locator('#settingsModal [data-close-modal]').click()
  # Exact original level-1 solution, using the real pointer double-tap handler.
  for row,col in enumerate([4,1,3,5,2,0]):
   cell=mod.locator('#board .cell').nth(6*row+col)
   cell.dblclick(delay=40)
   assert 'duck-cell' in cell.get_attribute('class'),(row,col)
  mod.locator('#resultModal').wait_for(state='visible')
  audit_state(mod,'Duckdoku completed puzzle',['#resultTitle','#resultScore','#resultDifficulty','#resultCopy'])
  mod.close()
 except Exception as exc:
  print('FAIL actual completion duckdoku/index.html?level=1',str(exc),flush=True)
  audit_failures.append(('duckdoku/index.html?level=1 execution',str(exc)))
 finally:
  if mod and not mod.is_closed():mod.close()
 mod=None
 try:
  mod=open_module('crane-game/play-v24-40.html')
  mod.locator('#rotateNotice').wait_for(state='visible')
  audit_state(mod,'Crane rotation instructions',['#rotateNotice strong','#rotateNotice span'])
  mod.evaluate("""()=>{const data=loadHubSave();data.unlockedDucks=[...new Set([...(data.unlockedDucks||[]),'angry-duck','apple-duck'])];data.coins=Math.max(100,Number(data.coins)||0);saveHubSave(data);localStorage.removeItem(CRANE_SAVE_KEY)}""")
  mod.reload(wait_until='domcontentloaded')
  mod.set_viewport_size({'width':844,'height':390})
  mod.wait_for_function("()=>prizes.some(p=>p.duckId)")
  # Deterministic catch in a disposable game, with original cost/reward path.
  before=mod.evaluate("()=>{const p=prizes.find(p=>p.duckId),d=loadHubSave();setClawPosition(p.x,CLAW_HOME_Y,false);Math.random=()=>0;return {id:p.duckId,coins:getCoins(),owned:Math.max(1,Number(d.duckCollectionCounts?.[p.duckId])||0)}}")
  mod.locator('#dropButton').click()
  mod.locator('#winToast.show').wait_for(state='visible',timeout=15000)
  assert mod.evaluate("b=>getCoins()===b.coins-10&&loadHubSave().duckCollectionCounts[b.id]===b.owned+1",before)
  audit_state(mod,'Crane actual caught prize',['#winName','#winRewardText','#winText'])
  mod.locator('#keepPlayingBtn').click()
  mod.close()
 except Exception as exc:
  print('FAIL actual completion crane-game/play-v24-40.html',str(exc),flush=True)
  audit_failures.append(('crane-game/play-v24-40.html execution',str(exc)))
 finally:
  if mod and not mod.is_closed():mod.close()
 q.evaluate("k=>{const d=JSON.parse(localStorage.getItem(k)||'{}');d.events=[{id:'ui-audit-gift',type:'gift',buddy:'moriko',item:'pudding',status:'pending',created:1},{id:'ui-audit-thanks',type:'thankyou',sender:'moriko',recipient:'peep',status:'pending',created:2},{id:'ui-audit-activity',type:'activity',buddy:'moriko',description:'Read a book',status:'accepted',progress:1,target:3,created:3}];d.ui={filter:'all',sort:'oldest',collapsed:{},selected:[]};localStorage.setItem(k,JSON.stringify(d))}",EVENTS)
 buddy=fresh.new_page();buddy.goto(URL+'/task-buddy-beta.html',wait_until='domcontentloaded')
 buddy.wait_for_function("()=>typeof giftMenu==='function'&&!!document.getElementById('dd-nested-theme-style')")
 buddy.evaluate("()=>{owner='moriko';inventory.pudding=1;inventory.cupcake=1;pickerGift='cupcake'}")
 for fn,selectors in [
  ('taskInventory()',['.inventory-quantity-card>span','.inventory-quantity-card .inventory-count']),
  ('giftMenu(true)',['#modal-content select','#modal-content .note']),
  ('giftMenu(false)',['#modal-content select','#modal-content .note']),
  ('characterStats()',['.compact-stat-details>strong','.compact-role','.compact-section-label','.stat-relationship strong','.stat-gift']),
  ('taskGames()',['#modal-content .note','#modal-content .game-card h3','#modal-content .game-card p']),
  ('dailyBoss(true)',['#modal-content .battle-status','#modal-content .note']),
  ("DuckieTaskBuddyEventsV424.showRequests('all')",['#modal-content .v424-menu-controls select','#modal-content .note','#modal-content .v424-section-toggle','#modal-content .v424-request-card strong','#modal-content .v424-request-card small','#modal-content .v424-request-card .small-action']),
 ]:
  try:
   buddy.evaluate('()=>{'+fn+'}')
   audit_state(buddy,'Task Buddy '+fn,selectors)
  except Exception as exc:
   print('FAIL Task Buddy '+fn+' execution',str(exc),flush=True)
   audit_failures.append(('Task Buddy '+fn+' execution',str(exc)))
 buddy.close()

 for path,selector in [('bakery/index.html','#bakeBtn'),('bao-cafe/index.html','#startDrink'),('duckdoku/index.html','#backButton'),('memory-game/index.html','#backButton'),('sort-game/index.html','#startButton'),('crane-game/play-v24-40.html','#keepPlayingBtn'),('task-buddy-beta.html','#room-screen')]:
  print('Checking theme module',path,flush=True)
  module=fresh.new_page()
  module.on('pageerror',lambda error: print('Theme module page error:',path,error,flush=True))
  module.goto(URL+'/'+path,wait_until='domcontentloaded')
  try:
   module.wait_for_function("()=>document.documentElement.dataset.ddCharacterTheme==='character-angel'",timeout=10000)
  except Exception:
   print('Theme module diagnostic',path,module.url,module.evaluate("()=>({theme:document.documentElement.dataset.ddCharacterTheme||null,saved:JSON.parse(localStorage.getItem('dd-test:duckHabitHubSave_v1')||'{}').duckQuest?.uiTheme||null,body:document.body?.className,script:!!window.DuckieCharacterThemes,themeScript:[...document.scripts].filter(s=>s.src.includes('character-ui-themes')).map(s=>s.src)})"),flush=True)
   raise
  assert module.evaluate("()=>getComputedStyle(document.body).getPropertyValue('--dd-theme-paper').trim()")=='#454545',path
  assert module.locator(selector).count()>0,path
  actual=module.locator(selector).evaluate("e=>{const s=getComputedStyle(e),rgb=h=>'rgb('+h.match(/[0-9a-f]{2}/gi).map(v=>parseInt(v,16)).join(', ')+')';return {bg:s.backgroundColor,fg:s.color,expected:e.id==='startDrink'?[rgb(s.getPropertyValue('--dd-theme-primary'))]:[rgb(s.getPropertyValue('--dd-theme-paper')),rgb(s.getPropertyValue('--dd-theme-button'))],ink:rgb(s.getPropertyValue(e.id==='startDrink'?'--dd-theme-primary-ink':'--dd-theme-ink'))}}")
  assert actual['bg'] in actual['expected'] and actual['fg']==actual['ink'],(path,actual)
  module_colors=module.locator(selector).evaluate("""e=>{const prev=document.documentElement.dataset.ddCharacterTheme;const rgb=h=>'rgb('+h.match(/[0-9a-f]{2}/gi).map(v=>parseInt(v,16)).join(', ')+')';const rows=DuckieCharacterThemes.map(t=>{document.documentElement.dataset.ddCharacterTheme=t.id;const s=getComputedStyle(e);return {id:t.id,bg:s.backgroundColor,fg:s.color,expected:e.id==='startDrink'?[rgb(t.palette.primary)]:[rgb(t.palette.paper),rgb(t.palette.button)],ink:rgb(e.id==='startDrink'?t.palette.primaryInk:t.palette.ink)}});document.documentElement.dataset.ddCharacterTheme=prev;return rows}""")
  assert len(module_colors)==35 and all(r['bg'] in r['expected'] and r['fg']==r['ink'] for r in module_colors),(path,module_colors)
  module.close()
 print('PASS 35 character themes unlock independently at 10, original unlock preserved, text contrast across palette surfaces, actual equip persisted into Hub and all seven separate game routes',flush=True)

 # Independently test the direct TEST-only unlock-all button; no actual encounter
 # counters or progression may change, including unsaved developer form controls.
 shortcut=browser.new_context(service_workers='block',viewport={'width':390,'height':844})
 shortcut.route('**/*',route)
 u=shortcut.new_page()
 u.goto(URL+'/index.html',wait_until='domcontentloaded')
 u.wait_for_function("()=>!!window.DuckieUiThemeIds&&!!DuckieCompanionHome")
 u.evaluate("([k,live])=>{save.duckQuest={uiTheme:'peep-picnic',uiThemesUnlocked:['classic-cream','peep-picnic'],testProgress:42};save.coins=1234;save.testThemeSentinel='keep';persist();localStorage.setItem(live,'LIVE-THEME-SENTINEL');openSaveData()}",[SAVE,LIVE])
 u.locator('#developerProfile summary').evaluate('e=>e.click()')
 u.wait_for_function("()=>document.querySelector('#developerProfile details').open&&document.querySelector('[name=coins]').value==='1234'")
 pre=u.evaluate('k=>JSON.parse(localStorage.getItem(k))',SAVE)
 u.locator('[name=coins]').fill('987654')
 u.evaluate("k=>{const orig=Storage.prototype.setItem;Storage.prototype.setItem=function(key,value){if(key===k)throw Error('TEST quota');return orig.call(this,key,value)};try{document.querySelector('#testUnlockAllThemes').click()}finally{Storage.prototype.setItem=orig}}",SAVE)
 assert 'Could not save' in u.locator('#developerProfile output').inner_text()
 assert u.evaluate('k=>JSON.parse(localStorage.getItem(k))',SAVE)==pre
 u.locator('#testUnlockAllThemes').evaluate('e=>e.click()')
 after=u.evaluate('k=>JSON.parse(localStorage.getItem(k))',SAVE)
 ids=u.evaluate('()=>DuckieUiThemeIds')
 assert len(ids)==54 and set(after['duckQuest']['uiThemesUnlocked'])==set(ids)
 assert after['duckQuest']['uiTheme']=='peep-picnic'
 after['duckQuest']['uiThemesUnlocked']=pre['duckQuest']['uiThemesUnlocked']
 assert after==pre,(after,pre)
 assert u.evaluate('k=>localStorage.getItem(k)',LIVE)=='LIVE-THEME-SENTINEL'
 u.goto(URL+'/duck-quest/index.html',wait_until='domcontentloaded')
 u.wait_for_function("()=>typeof openUiThemePicker==='function'")
 u.evaluate('()=>openUiThemePicker()')
 assert u.locator('.ui-theme-card.unlocked').count()==54
 assert u.locator('[data-theme-id=peep-picnic]').get_attribute('aria-pressed')=='true'
 shortcut.close()
 print('PASS TEST unlock-all 54 themes, failure rollback, unchanged selected theme/entire other save and live sentinel, persisted Quest picker',flush=True)
 # Real, non-substituted original scene sprites and the ordinary battle
 # counterpart, using a new disposable save (no scene reward is claimed).
 visual=browser.new_context(service_workers='block',viewport={'width':390,'height':844})
 # Source-only checkout deliberately excludes all PNGs. Load the original
 # scene and battle frames from the exact checked-out commit, not placeholders.
 visual_prefixes=('duck-quest/assets/characters/angel/base/','duck-quest/assets/encounters/demon/','duck-quest/assets/characters/momoko/base/','duck-quest/assets/love-interests/minako/')
 visual_paths=subprocess.check_output(['git','ls-tree','-r','--name-only','HEAD','--',*visual_prefixes],cwd=ROOT,text=True).splitlines()
 visual_assets={n:subprocess.check_output(['git','show','HEAD:'+n],cwd=ROOT) for n in visual_paths if n.endswith('.png')}
 for prefix in visual_prefixes:
  assert sum(n.startswith(prefix) for n in visual_assets)>=2,prefix
 def visual_route(r):
  rel=r.request.url.split('?')[0].removeprefix(URL+'/')
  if r.request.resource_type=='image' and rel in visual_assets:
   r.fulfill(status=200,content_type='image/png',body=visual_assets[rel]);return
  if r.request.resource_type=='image' and rel.startswith(visual_prefixes):
   r.abort();return  # Missing/miscased original art must fail, not pass with a substitute.
  route(r)
 visual.route('**/*',visual_route)
 v=visual.new_page()
 v.goto(URL+'/index.html',wait_until='domcontentloaded')
 v.wait_for_function("()=>!!window.DuckieUiThemeIds&&!!DuckieCompanionHome")
 v.evaluate("()=>{save.unlockedCharacters=['peep','angel','momoko'];save.selectedCharacter='angel';save.duckQuest={activeCharacter:'angel',uiTheme:'character-angel',uiThemesUnlocked:['classic-cream','character-angel']};persist()}")
 for oc,selector in [('angel','#siblingLeft'),('momoko','.love-interest-battle-left')]:
  v.goto(URL+'/index.html',wait_until='domcontentloaded')
  v.wait_for_function("()=>!!window.DuckieUiThemeIds")
  v.evaluate("oc=>{save.selectedCharacter=oc;save.duckQuest.activeCharacter=oc;persist()}",oc)
  v.goto(URL+'/duck-quest/index.html',wait_until='domcontentloaded')
  v.wait_for_function("()=>typeof beginRun==='function'&&!!window.DuckieLoveInterests&&!!window.DUCKIE_ANGEL_DEMON_V409")
  assert v.evaluate('()=>activeCharacterId')==oc
  v.evaluate("()=>{const old=Math.random;Math.random=()=>.99;try{beginRun();startEnemy('strawbunny',{suppressIntro:true})}finally{Math.random=old}}")
  try:
   v.wait_for_function("()=>{const im=document.querySelector('#battleHeroComposite img');return im?.complete&&im.naturalHeight>90&&im.getBoundingClientRect().height>30}")
  except Exception:
   print('Original battle sprite diagnostic',oc,v.evaluate("()=>{const im=document.querySelector('#battleHeroComposite img');return {src:im?.src,naturalHeight:im?.naturalHeight,renderedHeight:im?.getBoundingClientRect().height,screen:document.querySelector('#battleScreen')?.className,field:document.querySelector('#battlefield')?.className}}"),flush=True)
   raise
  measure="e=>({height:e.getBoundingClientRect().height,scale:e.getBoundingClientRect().height/e.naturalHeight,field:document.querySelector('#battlefield').clientHeight})"
  base=v.locator('#battleHeroComposite img').evaluate(measure)
  if oc=='angel':v.evaluate("()=>{currentRun.plan[currentRun.index]={type:'angel-demon-reunion'};startEncounter()}")
  else:v.evaluate("()=>DuckieLoveInterests.trigger('minako-first')")
  v.wait_for_function("sel=>{const im=document.querySelector(sel);return im?.complete&&im.naturalHeight>90&&im.getBoundingClientRect().height>30&&im.classList.contains('dq-scaled-scene-sprite')}",arg=selector)
  scene=v.locator(selector).evaluate(measure)
  right_selector='#siblingRight' if oc=='angel' else '.love-interest-battle-right'
  v.wait_for_function("sel=>{const im=document.querySelector(sel);return im?.complete&&im.naturalHeight>90&&im.getBoundingClientRect().height>30&&im.classList.contains('dq-scaled-scene-sprite')}",arg=right_selector)
  right=v.locator(right_selector).evaluate(measure)
  for sel in ('#battleHeroComposite img',selector,right_selector):
   src=v.locator(sel).evaluate("e=>e.src.split('?')[0]")
   assert src.removeprefix(URL+'/') in visual_assets,(oc,sel,src)
  print('Original scene sprite geometry',oc,base,scene,right,flush=True)
  assert abs(base['scale']/base['field']-scene['scale']/scene['field'])<.0002,(oc,base,scene)
  assert abs(right['scale']/right['field']-.5376/96)<.0002,(oc,right)
  v.wait_for_function("()=>!!document.querySelector('#battleMessage > strong')")
  dialogue=v.locator('#battleMessage').evaluate("""e=>{const n=e.querySelector('strong'),t=n.nextSibling,range=document.createRange();range.setStart(t,1);range.setEnd(t,2);return {name:n.textContent,space:t.textContent.startsWith(' '),inline:getComputedStyle(n).display==='inline',bold:Number(getComputedStyle(n).fontWeight)>=700,same:Math.abs(n.getBoundingClientRect().top-range.getBoundingClientRect().top)<2,layout:getComputedStyle(e).display}}""")
  assert dialogue['name'].endswith(':') and dialogue['space'] and dialogue['inline'] and dialogue['bold'] and dialogue['same'] and dialogue['layout']=='block',(oc,dialogue)
  print('PASS original '+oc+' battle/reunion native sprite scale and inline bold dialogue',flush=True)
 # Independently exercise the actual special encounter renderers, not mock DOM.
 v.goto(URL+'/duck-quest/index.html',wait_until='domcontentloaded')
 v.wait_for_function("()=>typeof beginRun==='function'&&!!window.DuckieLoversBattleV385")
 v.evaluate("""()=>{activeCharacterId='angel';questSave.uiThemesUnlocked=[...DuckieUiThemeIds];hubSave.angelDemonReunion={firstMet:true,totalEncounters:10};const old=Math.random;Math.random=()=>.99;try{beginRun()}finally{Math.random=old}}""")
 def encounter(kind,extra=None,assist=False):
  v.evaluate("""([kind,extra,assist])=>{const old=Math.random;Math.random=()=>assist?0:.99;try{currentRun.plan[currentRun.index]={type:kind,...extra};startEncounter()}finally{Math.random=old}}""",[kind,extra or {},assist])
 def contrast_visible(selectors,minimum):
  result=v.evaluate("""([selectors,minimum])=>{const L=c=>c.slice(0,3).map(x=>x/255).map(x=>x<=.04045?x/12.92:((x+.055)/1.055)**2.4).reduce((s,x,i)=>s+x*[.2126,.7152,.0722][i],0);const rgb=c=>c.match(/[0-9.]+/g).map(Number);const ratio=(a,b)=>(Math.max(L(a),L(b))+.05)/(Math.min(L(a),L(b))+.05);return DuckieUiThemeIds.map(id=>{questSave.uiTheme=id;applyQuestUiTheme();const labels=[...document.querySelectorAll(selectors)].filter(e=>e.getClientRects().length&&e.textContent.trim());const rows=labels.map(e=>{const fg=rgb(getComputedStyle(e).color);let bg,opacity=1;for(let n=e;n;n=n.parentElement){const css=getComputedStyle(n);opacity*=Number(css.opacity);const c=rgb(css.backgroundColor);if(!bg&&(c.length===3||c[3]===1))bg=c}return {text:e.textContent.trim(),ratio:bg?ratio(fg,bg):0,opacity}});return {id,applied:document.body.dataset.questTheme===id,count:rows.length,fail:rows.filter(r=>r.ratio<4.5||r.opacity<.99),minimum}})}""",[selectors,minimum])
  bad=[r for r in result if not r['applied'] or r['count']<minimum or r['fail']]
  if len(result)!=54 or bad:
   print('FAIL Quest rendered '+selectors,bad[:10],flush=True)
   audit_failures.append(('Quest '+selectors,len(bad),bad[:10]))
   return False
  return True
 encounter('enemy',{'enemyId':'strawbunny'})
 v.evaluate('()=>openEscapeConfirm()')
 v.locator('#escapeConfirm').wait_for(state='visible')
 audit_state(v,'Quest escape confirmation',['#escapeConfirmTitle','#escapeConfirmText','#escapeConfirm .mini-label'],'quest')
 v.evaluate('()=>closeEscapeConfirm()')
 for kind,extra,minimum in [('enemy',{'enemyId':'strawbunny'},6),('double-enemy',{'enemyIds':['bee','cat-slime']},9),('boss',{'enemyId':'tree-squirrel'},6)]:
  encounter(kind,extra)
  if contrast_visible('#battlefield .nameplate strong,#battlefield .nameplate span,#battlefield .peep-status-stack small,#battlefield .enemy-status-stack small',minimum):
   print('PASS real '+kind+' HUD on all 54 palettes',flush=True)
 encounter('boss',{'enemyId':'tree-squirrel'},True)
 v.wait_for_selector('#battlefield.lover-assist-battle-v385 #loverAssistHpV385',state='visible')
 if contrast_visible('#battlefield.lover-assist-battle-v385 .nameplate strong,#battlefield.lover-assist-battle-v385 .nameplate span,#battlefield.lover-assist-battle-v385 .peep-status-stack small,#battlefield.lover-assist-battle-v385 .enemy-status-stack small,#loverAssistHpV385 small',9):
  print('PASS real Angel/Demon friend-boss HUD names, levels and HP on all 54 theme palettes',flush=True)
 for kind in ['lucky-picnic','wishing-fountain','mysterious-merchant']:
  encounter(kind)
  sel='#eventChoiceActions .merchant-choice-v218' if kind=='mysterious-merchant' else '#eventChoiceActions .event-choice-button'
  v.wait_for_selector(sel,state='visible')
  assert v.locator(sel).count()==3
  if contrast_visible(sel+' strong,'+sel+' small',6):
   print('PASS actual '+kind+' titles and descriptions on all 54 theme palettes',flush=True)
 for gimmick in ['rotten-egg','lucky-cat','ghost-girl','pippa','artist-friend','angy-duck','quackers','ufono']:
  encounter('gimmick',{'gimmick':gimmick})
  v.wait_for_selector('#gimmickMenuV288',state='visible')
  if contrast_visible('#gimmickMenuV288>strong,#gimmickMenuV288>p',2):
   print('PASS real '+gimmick+' gimmick heading and instruction contrast on all 54 palettes',flush=True)
 # Targeted follow-up: real collection, charms, shop, route and egg dialog.
 polish=fresh.new_page()
 try:
  polish.goto(URL+'/duck-quest/index.html',wait_until='domcontentloaded')
  polish.wait_for_function("()=>!!window.DuckieHatchApiV178&&!!document.getElementById('dd-nested-theme-style')")
  polish.evaluate("()=>{questSave.uiThemesUnlocked=QUEST_UI_THEMES.map(t=>t.id);showScreen('buddy');document.querySelector('[data-buddy-filter=shiny]').click()}")
  assert polish.locator('[id="backFromLil Guys"]').count()==0
  assert polish.locator('.buddy-family-tile.shiny').count()>0
  assert polish.evaluate("""()=>{const old=questSave.uiTheme;const rgb=h=>'rgb('+h.match(/../g).map(v=>parseInt(v,16)).join(', ')+')';const bad=[];for(const t of QUEST_UI_THEMES){document.body.dataset.questTheme=t.id;const tile=document.querySelector('.buddy-family-tile.shiny');if(getComputedStyle(tile).backgroundColor!==rgb(t.swatches.at(-1).slice(1)))bad.push(t.id)}questSave.uiTheme=old;applyQuestUiTheme();return bad.length===0}""")
  audit_state(polish,'Quest shiny collection',['.buddy-family-tile.shiny strong','.buddy-family-tile.shiny small'],'quest')
  polish.locator('[data-buddy-filter=meadow]').evaluate('e=>e.click()')
  assert polish.locator('.buddy-family-tile.boss').count()>0
  assert polish.evaluate("""()=>{const old=questSave.uiTheme;const rgb=h=>'rgb('+h.match(/../g).map(v=>parseInt(v,16)).join(', ')+')';const bad=[];for(const t of QUEST_UI_THEMES){questSave.uiTheme=t.id;applyQuestUiTheme();if([...document.querySelectorAll('.buddy-family-tile.boss')].some(tile=>getComputedStyle(tile).backgroundColor!==rgb(t.swatches.at(-1).slice(1))))bad.push(t.id)}questSave.uiTheme=old;applyQuestUiTheme();return bad.length===0}""")
  audit_state(polish,'Quest boss collection tiles and badges',['.buddy-family-tile.boss strong','.buddy-family-tile.boss small','.buddy-tile-badge'],'quest')
  polish.evaluate("()=>showScreen('home')")
  polish.locator('#openBuddyBoxHomeV269').evaluate('e=>e.click()')
  polish.locator('#buddyBoxLayerV265').wait_for(state='visible')
  audit_state(polish,'Quest Your Buddies box',['.buddy-box-head-v265 h2','.buddy-box-dust-v265 strong','.buddy-box-filters-v265 button','#buddyBoxSortV265','#closeBuddyBoxV265'],'quest')
  polish.locator('#closeBuddyBoxV265').evaluate('e=>e.click()')
  polish.evaluate("()=>showScreen('home')")
  polish.locator('#iconBackgroundButton').evaluate('e=>e.click()')
  assert polish.evaluate("""()=>{const old=questSave.uiTheme;const bad=[];const picker=document.querySelector('#iconBackgroundPicker');for(const id of DuckieUiThemeIds){questSave.uiTheme=id;applyQuestUiTheme();const probe=document.createElement('span');probe.style.background='var(--quest-surface)';picker.append(probe);if(getComputedStyle(picker).backgroundColor!==getComputedStyle(probe).backgroundColor)bad.push(id);probe.remove()}questSave.uiTheme=old;applyQuestUiTheme();return bad.length===0}""")
  polish.locator('#iconBackgroundButton').evaluate('e=>e.click()')
  polish.evaluate("()=>showScreen('charm')")
  audit_state(polish,'Quest charm book',['.charm-book-heading h2','.charm-book-heading small','.charm-equipped-panel strong','.charm-equip-slot small','.charm-message','.charm-family-heading h3','.charm-family-heading p','.charm-tier-copy strong','.charm-tier-copy small','.charm-tier-action'],'quest')
  polish.evaluate("()=>{showScreen('home');openRoutePicker('meadow')}")
  assert polish.locator('#startCurrentRoute').evaluate("e=>getComputedStyle(e).textShadow")=='none'
  polish.evaluate("()=>{closeRoutePicker();document.querySelector('#openTokenShopV200').click()}")
  assert polish.locator('#tokenShopModalV200 .token-shop-buy-v200').first.evaluate("e=>getComputedStyle(e).textShadow")=='none'
  polish.locator('#closeTokenShopV200').evaluate('e=>e.click()')
  polish.locator('#openHatchery').click()
  polish.locator('#hatcheryScreenV179').wait_for(state='visible')
  audit_state(polish,'Quest Hatching Area',['.hatchery-v179-title','#hatchInventoryButton','#hatchInventoryCount'],'quest')
  polish.locator('#hatchInventoryButton').evaluate('e=>e.click()')
  audit_state(polish,'Quest Egg Inventory',['#eggInventoryTitle','#eggInventoryModal .mini-label','#eggInventoryModal .hatch-modal-heading small','.egg-inventory-card strong','.egg-inventory-card small','.egg-inventory-card button','#eggInventoryNote'],'quest')
  assert polish.locator('.egg-inventory-card button').first.evaluate("e=>getComputedStyle(e).textShadow")=='none'
  polish.locator('#closeEggInventory').evaluate('e=>e.click()')
  polish.locator('#backGames').click()
  polish.locator('#hatcheryScreenV179').wait_for(state='hidden')
  polish.locator('#homeScreen').wait_for(state='visible')
  polish.evaluate("()=>{endlessProgress().record=0;endlessProgress().checkpoint=1;renderMeta()}")
  assert polish.locator('#continueEndless').is_enabled()
  polish.evaluate("()=>{const old=Math.random;try{Math.random=()=>.5;document.querySelector('#continueEndless').click()}finally{Math.random=old}}")
  polish.wait_for_function("()=>currentRun?.mode==='endless'&&currentRun.floor===1&&!!currentEnemy&&!actionLocked")
  polish.locator('#attackMenuButton').evaluate('e=>e.click()')
  polish.locator('#commandWindow[data-kind=attack]').wait_for(state='visible')
  # The legacy battle title is intentionally hidden; audit the real visible Back and move labels.
  assert polish.locator('#commandWindowTitle').text_content()=='Attack'
  audit_state(polish,'Quest actual Floor 1 battle Attack menu',['#closeCommandWindow','#commandWindow .skill-button strong','#commandWindow .skill-button span'],'quest')
  assert polish.evaluate("""()=>{const old=questSave.uiTheme,menu=document.querySelector('#commandWindow');try{return DuckieUiThemeIds.every(id=>{questSave.uiTheme=id;applyQuestUiTheme();return getComputedStyle(menu,'::before').backgroundColor===getComputedStyle(menu).backgroundColor})}finally{questSave.uiTheme=old;applyQuestUiTheme()}}""")
  print('PASS actual Continue from Floor 1 starts a battle',flush=True)
  print('PASS focused Quest shiny colors, removed broken navigation and crisp action labels',flush=True)
 except Exception as exc:
  print('FAIL targeted Quest polish',str(exc),flush=True)
  audit_failures.append(('targeted Quest polish',str(exc)))
 finally:
  polish.close()
 # Duckie Dash runs inside Quest and is not in the standalone route list.
 dashpage=None
 try:
  dashpage=fresh.new_page()
  dashpage.goto(URL+'/duck-quest/index.html',wait_until='domcontentloaded')
  dashpage.wait_for_function("()=>!!window.DUCKIE_DASH_API_V269&&!!document.getElementById('dd-nested-theme-style')")
  dashpage.evaluate("()=>{hubSave.inventory=hubSave.inventory||{};hubSave.inventory['jump-token']=10;questSave.dash.freeRuns=0;DUCKIE_DASH_API_V269.setDuration(30);DUCKIE_DASH_API_V269.refresh()}")
  dashpage.locator('#openDuckieDash').click()
  dashpage.locator('#dashStartMenuV269').wait_for(state='visible')
  audit_state(dashpage,'Duckie Dash setup',['#dashConfigV269 label','#dashRunDurationV235','#dashConfigV269 .dash-balances-v269 span','#dashConfigV269 .dash-balances-v269 strong','#dashHelpV269','#dashStartMenuV269','#dashSummaryV184 .dash-v184-stat span','#dashSummaryV184 .dash-v184-stat strong','#dashCompactSelectors .dash-selector-card span','#dashCompactSelectors .dash-selector-card strong'],'quest')
  before=dashpage.evaluate("()=>({tokens:DUCKIE_DASH_API_V269.getStatus().tokens,runs:Number(questSave.dash.runs)||0})")
  assert before['tokens']==10,before
  dashpage.clock.install()
  dashpage.evaluate("()=>{Math.random=()=>.99}")
  dashpage.locator('#dashStartMenuV269').click()
  dashpage.locator('#dashScreen.dash-run-stage-v193 .dash-hud').wait_for(state='visible')
  audit_state(dashpage,'Duckie Dash active HUD',['#dashScreen .dash-hud>span','#dashScreen .dash-hud strong'],'quest')
  dashpage.clock.run_for(35000)
  dashpage.locator('#dashRunMenuV193').wait_for(state='visible',timeout=10000)
  assert 'Time’s Up!' in dashpage.locator('#dashOverlay strong').inner_text()
  assert dashpage.evaluate("()=>({tokens:DUCKIE_DASH_API_V269.getStatus().tokens,runs:Number(questSave.dash.runs)||0})")=={'tokens':before['tokens']-3,'runs':before['runs']+1}
  audit_state(dashpage,'Duckie Dash actual completed timed run',['#dashOverlay .dash-overlay-card>strong','#dashOverlay .dash-overlay-card>small','#dashAgain','#dashRunMenuV193'],'quest')
 except Exception as exc:
  print('FAIL actual completion Duckie Dash',str(exc),flush=True)
  audit_failures.append(('Duckie Dash execution',str(exc)))
 finally:
  if dashpage and not dashpage.is_closed():dashpage.close()
 assert not audit_failures,[(x[0],x[1]) for x in audit_failures]
 visual.close()
 fresh.close()
 browser.close()
server.shutdown()
