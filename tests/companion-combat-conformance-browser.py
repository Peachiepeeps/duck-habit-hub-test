"""Combat conformance test for TEST only; Python Playwright, Chromium, repository source root.
Localhost disposable save; media/CSS substituted; no phone/artwork or live deployment.
CHROMIUM_EXECUTABLE=/path/to/chromium python tests/companion-combat-conformance-browser.py
"""
import base64,http.server,os,pathlib,sys,threading
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else pathlib.Path(__file__).resolve().parents[1]).resolve()
SAVE='dd-test:duckHabitHubSave_v1';LIVE='duckHabitHubSave_v1'
PNG=base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAACklEQVR4nGNgAAIAAAUAAQ0KLa4AAAAASUVORK5CYII=')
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
  elif r.request.resource_type=='image':r.fulfill(status=200,content_type='image/png',body=PNG)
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
 page.evaluate("""([k,live])=>{const d=JSON.parse(localStorage.getItem(k)||'{}');d.unlockedCharacters=['peep','momoko','shiyu'];d.duckQuest={...d.duckQuest,activeCharacter:'momoko'};d.testSentinel='preserve';const C=window.DuckieCompanions;for(const id of ['parapara','renji','nemunemu','mimori','mushi','peepers']){C.unlock(d,id);Object.assign(C.get(d,id),{placement:'inventory',affection:0})}localStorage.setItem(k,JSON.stringify(d));localStorage.setItem(live,'TEST-LIVE-SENTINEL')}""",[SAVE,LIVE])
 failures=[]
 def check(name,value):
  print(('PASS' if value else 'FAIL')+' '+name,flush=True)
  if not value:failures.append(name)
 quest('momoko')
 result=page.evaluate("""async()=>{let c=hubSave.companions.items;c.parapara.placement='placed';const rng=Math.random;Math.random=()=>.99;try{
 const skill={id:'test-multi',name:'TEST multi-hit',type:'multi-hit',hits:2,multiplier:2};
 async function trial(ready,guard,dodge,move){startEnemy('strawbunny',{suppressIntro:true});currentEnemy.hpNow=currentEnemy.maxHp=1000;currentEnemy.attackNow=1;currentRun.hp=currentRun.maxHp;currentRun.companionFx.momentum=ready;currentEnemy.variantGuardHitsRemaining=guard?2:0;currentEnemy.variantGuardMultiplier=.4;currentEnemy.variantDodgeReady=dodge;await useSkill(move);return {damage:1000-currentEnemy.hpNow,ready:currentRun.companionFx.momentum}}
 currentRun.companionFx=currentRun.companionFx||{};
 const plain=await trial(false,true,false,skill),boost=await trial(true,true,false,skill),missThenHit=await trial(true,false,true,skill);
 const smack=MOMOKO_SKILLS.find(s=>s.id==='just-a-smack');
 const plainSmack=await trial(false,false,false,smack),boostSmack=await trial(true,false,false,smack),missSmack=await trial(true,false,true,smack);
 return {plain,boost,missThenHit,plainSmack,boostSmack,missSmack};
 }finally{Math.random=rng}}""")
 print(result,flush=True)
 import math
 check('Momentum boosts each guard-adjusted hit and consumes once',result['boost']['damage']==2*math.ceil(result['plain']['damage']/2*1.25) and not result['boost']['ready'])
 check('nonlethal selected move consumes boosted Momentum',result['boostSmack']['damage']==math.ceil(result['plainSmack']['damage']*1.25) and not result['boostSmack']['ready'])
 check('fully dodged move retains Momentum',result['missSmack']['damage']==0 and result['missSmack']['ready'])
 # Actual variant special move, with a lethal first hit.
 result=page.evaluate("""async()=>{const c=hubSave.companions.items;c.parapara.placement='inventory';c.mimori.placement='placed';startEnemy('strawbunny',{suppressIntro:true});currentRun.companionFx.emergencyUsed=false;currentRun.hp=1;currentEnemy.attackNow=10000;currentEnemy.variantSpecial={type:'double-hit',name:'TEST Double Bonk',chance:1,hits:2,multiplier:1};const r=Math.random;Math.random=()=>.99;try{await tryEnemySpecialVariantMove();return {hp:currentRun?.hp||0,used:currentRun?.companionFx?.emergencyUsed}}finally{Math.random=r}}""")
 print(result,flush=True);check('Mimori emergency prevents remaining direct hits',result['hp']>0 and result['used'])
 # One eligible enemy action, not a separate roll per hit. First dodge prevents both hits.
 result=page.evaluate("""async()=>{const c=hubSave.companions.items;c.mimori.placement='inventory';c.parapara.placement='placed';startEnemy('strawbunny',{suppressIntro:true});currentRun.hp=currentRun.maxHp;currentRun.companionFx.momentum=false;currentEnemy.attackNow=5;currentEnemy.variantSpecial={type:'double-hit',name:'TEST Double Bonk',chance:1,hits:2,multiplier:1};const r=Math.random;let n=0;Math.random=()=>++n<=2?0:.99;try{let hp=currentRun.hp;await tryEnemySpecialVariantMove();return {hp,after:currentRun.hp,ready:currentRun.companionFx.momentum}}finally{Math.random=r}}""")
 print(result,flush=True);check('Para dodge prevents entire double-hit action',result['hp']==result['after'] and result['ready'])
 # New v313 move-order regression through the actual browser wrapper chain.
 result=page.evaluate("""async()=>{const c=hubSave.companions.items;const rng=Math.random;const level=activeHeroProgress().level;try{
 activeHeroProgress().level=25;c.parapara.placement='placed';c.renji.placement='placed';c.nemunemu.placement='placed';c.mimori.placement='inventory';
 startEnemy('puffer',{suppressIntro:true});currentEnemy.variantGuardHitsRemaining=0;currentRun.hp=1;currentRun.companionFx.momentum=false;
 let before=currentEnemy.hpNow;Math.random=()=>0;await performEnemyAttack();const guard={hits:currentEnemy.variantGuardHitsRemaining,hp:currentRun.hp,enemyHp:currentEnemy.hpNow,before,ready:!!currentRun.companionFx.momentum,sleep:currentEnemy.nemuSleepTurns||0};
 Math.random=rng;startEnemy('feathertail',{suppressIntro:true});currentRun.hp=currentRun.maxHp;currentRun.companionFx.momentum=false;skillState.heroNextAttackMultiplier=1;
 before=currentRun.hp;Math.random=()=>0;await performEnemyAttack();return {guard,tail:{hp:currentRun.hp,before,ready:currentRun.companionFx.momentum,weaken:skillState.heroNextAttackMultiplier}};
 }finally{Math.random=rng;activeHeroProgress().level=level;c.renji.placement='inventory';c.nemunemu.placement='inventory';skillState.heroNextAttackMultiplier=1}}""")
 print(result,flush=True)
 check('v313 Guard is not a dodge/counter/Sleep opportunity',result['guard']['hits']==1 and result['guard']['hp']==1 and result['guard']['enemyHp']==result['guard']['before'] and not result['guard']['ready'] and not result['guard']['sleep'])
 check('v313 normal Tail Sweep selected before Para dodge, accompanying weaken retained',result['tail']['hp']==result['tail']['before'] and result['tail']['ready'] and result['tail']['weaken']==.8)
 # Actual AoE requires the live double-encounter model.
 result=page.evaluate("""async()=>{const r=Math.random;Math.random=()=>.99;try{const move=MOMOKO_SKILLS.find(s=>s.id==='momoko-tsunami');async function trial(ready){currentRun.plan[currentRun.index]={type:'double-enemy',enemyIds:['strawbunny','bee']};startDoubleBattle(['strawbunny','bee']);for(const e of doubleBattleEnemies){e.hpNow=e.maxHp=1000;e.attackNow=1}currentRun.hp=currentRun.maxHp;currentRun.companionFx.momentum=ready;await useSkill(move);return doubleBattleEnemies.map(e=>1000-e.hpNow)}return {base:await trial(false),boosted:await trial(true),ready:currentRun.companionFx.momentum}}finally{Math.random=r}}""")
 print(result,flush=True);check('actual Momoko Tsunami boosts both targets',result['boosted']==[math.ceil(x*1.25) for x in result['base']] and not result['ready'])
 quest('shiyu')
 result=page.evaluate("""async()=>{const c=hubSave.companions.items.mushi;c.placement='placed';const r=Math.random;Math.random=()=>0;const original=affectionRewardMultiplier;affectionRewardMultiplier=(id=activeCharacterId)=>id==='shiyu'?1.1:1;try{
 for(const id of availableQuestCharacters())if(id!=='shiyu'){questSave[id].level=MAX_LEVEL;questSave[id].exp=0}
 const hero=activeHeroProgress();hero.level=MAX_LEVEL-1;hero.exp=expNeeded(hero.level)-1;
 async function reward(){currentRun.plan[currentRun.index]={type:'enemy',enemyId:'strawbunny'};resetDoubleBattleUi();startEnemy('strawbunny',{suppressIntro:true});await enemyDefeated();if(!pendingChest?.enemy)throw Error('Expected victory chest');let before=hubSave.coins;const rewards={coins:0,exp:13,items:[],happiness:0};applyRewards(rewards);return {exp:rewards.exp,coins:hubSave.coins-before,level:activeHeroProgress().level}}
 return {below:await reward(),capped:await reward(),cap:MAX_LEVEL}
 }finally{Math.random=r;affectionRewardMultiplier=original}}""")
 print(result,flush=True);check('Mushi rounds combined potential once, pre-cap 50%, later capped 100%, no-recipient coins',result['below']=={'exp':16,'coins':8,'level':result['cap']} and result['capped']=={'exp':16,'coins':16,'level':result['cap']})
 quest('peep')
 result=page.evaluate("""async()=>{const c=hubSave.companions.items.peepers;c.placement='placed';const fx=currentRun.companionFx; c.flags.selection={boost:'coin',runId:fx.runId,cycle:fx.cycle};const rng=Math.random;Math.random=()=>.99;try{
 currentRun.plan[currentRun.index]={type:'boss',enemyId:'strawbunny'};resetDoubleBattleUi();startEnemy('strawbunny',{suppressIntro:true});currentEnemy.boss=true;let cycle=fx.cycle;await enemyDefeated();if(!pendingChest?.enemy)throw Error('Expected boss victory chest');let afterDefeat=fx.cycle;let rewards={coins:100,exp:10,items:[],happiness:0};applyRewards(rewards);
 let bossCoins=rewards.coins,afterReward=fx.cycle,oldKey=c.flags.processedKey; c.flags.selection={boost:'coin',runId:fx.runId,cycle:fx.cycle};showChest({kind:'normal',enemy:null});rewards={coins:100,exp:10,items:[],happiness:0};applyRewards(rewards);return {cycle,afterDefeat,afterReward,bossCoins,otherCoins:rewards.coins,oldKey,newKey:c.flags.processedKey,expected:Math.ceil(Math.round(100*affectionRewardMultiplier())*1.10-1e-9),base:Math.round(100*affectionRewardMultiplier())}
 }finally{Math.random=rng}}""")
 print(result,flush=True)
 check('Peepers boss victory retains pre-rotation Coin boost',result['cycle']==result['afterDefeat']==result['afterReward'] and result['bossCoins']==result['expected'])
 check('Peepers nonbattle chest does not boost or process Jackpot',result['otherCoins']==result['base'] and result['oldKey']==result['newKey'])
 result=page.evaluate("""async()=>{const fx=currentRun.companionFx,c=hubSave.companions.items.peepers;let cycle=fx.cycle;startEncounter();const after=fx.cycle;startEncounter();const twice=fx.cycle;c.flags.selection={boost:'coin',runId:fx.runId,cycle:fx.cycle};currentRun.plan[currentRun.index]={type:'enemy',enemyId:'strawbunny'};resetDoubleBattleUi();startEnemy('strawbunny',{suppressIntro:true});await enemyDefeated();if(!pendingChest?.enemy)throw Error('Expected victory chest');const before=hubSave.coins;const r=Math.random;Math.random=()=>0;try{const rewards={coins:100,exp:10,items:[],happiness:0};applyRewards(rewards);return {cycle,after,twice,delta:hubSave.coins-before,reward:rewards.coins,jackpot:c.flags.jackpot}}finally{Math.random=r}}""")
 print(result,flush=True)
 check('Peepers rotates once upon next stage and Coin Jackpot adds exact unmodified amount',result['after']==result['cycle']+1==result['twice'] and result['delta']==result['reward']+250000 and result['jackpot']['success'])
 before=read()['coins'];page.reload(wait_until='domcontentloaded');wait('#peepers-jackpot')
 check('pending Jackpot reload preserves original reward',read()['coins']==before)
 page.locator('#peepers-jackpot').get_by_role('button',name='Next',exact=True).evaluate('(el)=>el.click()')
 page.reload(wait_until='domcontentloaded')
 check('acknowledged Jackpot does not resurface or pay again',page.locator('#peepers-jackpot').count()==0 and read()['coins']==before)


 # Actual Open handler fault/retry, with a real generated award and TEST-only save.
 quest('peep')
 result=page.evaluate("""async k=>{const c=hubSave.companions.items.peepers;c.placement='placed';const fx=currentRun.companionFx;c.flags.selection={boost:'coin',runId:fx.runId,cycle:fx.cycle};currentRun.plan[currentRun.index]={type:'enemy',enemyId:'strawbunny'};resetDoubleBattleUi();startEnemy('strawbunny',{suppressIntro:true});await enemyDefeated();if(!pendingChest?.enemy)throw Error('Expected victory chest');
 const oldRng=Math.random,oldSet=Storage.prototype.setItem,oldGenerate=generateRewards;let generated=0,attempts=0;
 const before=localStorage.getItem(k);generateRewards=function(){generated++;return oldGenerate.apply(this,arguments)};
 try{Math.random=()=>.99;Storage.prototype.setItem=function(key,v){if(key===k&&++attempts===1)throw new DOMException('TEST fault','QuotaExceededError');return oldSet.call(this,key,v)};
 await openPendingChest();const failed={same:localStorage.getItem(k)===before,unopened:!pendingChest.opened,enabled:!ui.openChest.disabled,locked:actionLocked,staged:!!window.DuckieBattleRewardRetryInput()};
 let retryWrites=0;Storage.prototype.setItem=function(key,v){if(key===k&&++retryWrites>1)throw new DOMException('TEST redundant write fault','QuotaExceededError');return oldSet.call(this,key,v)};
 Math.random=()=>0;let retryError=null;try{await openPendingChest()}catch(error){retryError=String(error)}return {failed,generated,retryWrites,retryError,opened:!!pendingChest.opened,coins:JSON.parse(localStorage.getItem(k)).coins,prior:JSON.parse(before).coins,popup:!!document.getElementById('peepers-jackpot')};
 }finally{Math.random=oldRng;Storage.prototype.setItem=oldSet;generateRewards=oldGenerate}}""",SAVE)
 print(result,flush=True)
 check('actual victory Open failure rolls back, same-page retry keeps original reward without reroll',result['failed']=={'same':True,'unopened':True,'enabled':True,'locked':False,'staged':True} and result['generated']==1 and result['retryWrites']==1 and result['retryError'] is None and result['opened'] and result['coins']>result['prior'] and not result['popup'])
 # Deliberately interrupt a second victory, then reload a fresh page. No restore
 # is claimed until a durable adventure/encounter identity exists.
 result=page.evaluate("""async k=>{const fx=currentRun.companionFx,c=hubSave.companions.items.peepers;c.flags.selection={boost:'coin',runId:fx.runId,cycle:fx.cycle};currentRun.plan[currentRun.index]={type:'enemy',enemyId:'strawbunny'};resetDoubleBattleUi();startEnemy('strawbunny',{suppressIntro:true});await enemyDefeated();if(!pendingChest?.enemy)throw Error('Expected victory chest');
 const old=Storage.prototype.setItem,rng=Math.random,before=localStorage.getItem(k);
 try{Math.random=()=>.99;Storage.prototype.setItem=function(key,v){if(key===k)throw new DOMException('TEST fault','QuotaExceededError');return old.call(this,key,v)};await openPendingChest();return {before,staged:!!window.DuckieBattleRewardRetryInput(),unchanged:localStorage.getItem(k)===before};}
 finally{Storage.prototype.setItem=old;Math.random=rng}}""",SAVE)
 check('interrupted precommit victory keeps durable save unchanged',result['staged'] and result['unchanged'])
 page.reload(wait_until='domcontentloaded')
 restored=page.evaluate("""k=>({save:localStorage.getItem(k),run:!!currentRun,chest:!!pendingChest,popup:!!document.getElementById('peepers-jackpot')})""",SAVE)
 check('fresh browser after failed reward does not create phantom payout',__import__('json').loads(restored['save'])['coins']==__import__('json').loads(result['before'])['coins'] and not restored['popup'])
 print('SAVED VICTORY RECOVERY PROBE: '+('restored' if restored['run'] and restored['chest'] else 'KNOWN GAP: run/chest not restored after precommit reload'),flush=True)

 assert read()['testSentinel']=='preserve' and page.evaluate('k=>localStorage.getItem(k)',LIVE)=='TEST-LIVE-SENTINEL'
 assert not errors,errors
 ctx.close();browser.close()
 assert not failures,failures
server.shutdown()
