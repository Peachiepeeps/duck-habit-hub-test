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
 page.on('console',lambda msg:print('DIRECT diagnostic:',msg.text,flush=True) if 'direct gimmick reward' in msg.text.lower() or 'direct reward acknowledgment' in msg.text.lower() or 'TEST legacy direct reward' in msg.text else None)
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
 async function reward(){currentRun.victoryRunId=crypto.randomUUID();persistAll();currentRun.plan[currentRun.index]={type:'enemy',enemyId:'strawbunny'};resetDoubleBattleUi();startEnemy('strawbunny',{suppressIntro:true});persistAll();await enemyDefeated();if(!pendingChest?.enemy)throw Error('Expected victory chest');let before=hubSave.coins;const rewards={coins:0,exp:13,items:[],happiness:0};applyRewards(rewards);window.DuckieVictoryAcknowledge(pendingChest);return {exp:rewards.exp,coins:hubSave.coins-before,level:activeHeroProgress().level}}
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
 result=page.evaluate("""async()=>{const fx=currentRun.companionFx,c=hubSave.companions.items.peepers;let cycle=fx.cycle;startEncounter();const after=fx.cycle;startEncounter();const twice=fx.cycle;c.flags.selection={boost:'coin',runId:fx.runId,cycle:fx.cycle};currentRun.plan[currentRun.index]={type:'enemy',enemyId:'strawbunny'};resetDoubleBattleUi();startEnemy('strawbunny',{suppressIntro:true});persistAll();await enemyDefeated();if(!pendingChest?.enemy)throw Error('Expected victory chest');const before=hubSave.coins;const r=Math.random;Math.random=()=>0;try{const rewards={coins:100,exp:10,items:[],happiness:0};applyRewards(rewards);return {cycle,after,twice,delta:hubSave.coins-before,reward:rewards.coins,jackpot:c.flags.jackpot}}finally{Math.random=r}}""")
 print(result,flush=True)
 check('Peepers rotates once upon next stage and Coin Jackpot adds exact unmodified amount',result['after']==result['cycle']+1==result['twice'] and result['delta']==result['reward']+250000 and result['jackpot']['success'])
 before=read()['coins'];page.reload(wait_until='domcontentloaded');wait('#peepers-jackpot')
 check('pending Jackpot reload preserves original reward',read()['coins']==before)
 page.locator('#peepers-jackpot').get_by_role('button',name='Next',exact=True).evaluate('(el)=>el.click()')
 page.reload(wait_until='domcontentloaded')
 check('acknowledged Jackpot does not resurface or pay again',page.locator('#peepers-jackpot').count()==0 and read()['coins']==before)
 page.evaluate("()=>{if(pendingChest?.opened)window.DuckieVictoryAcknowledge(pendingChest)}")


 # Peepers' dodge must not intercept a non-damaging v313 Guard.
 quest('peep')
 result=page.evaluate("""async()=>{const c=hubSave.companions.items.peepers;c.placement='placed';const fx=currentRun.companionFx;c.flags.selection={boost:'dodge',runId:fx.runId,cycle:fx.cycle};const hero=activeHeroProgress(),level=hero.level,rng=Math.random;try{hero.level=25;startEnemy('puffer',{suppressIntro:true});currentEnemy.variantGuardHitsRemaining=0;currentRun.hp=currentRun.maxHp;let calls=0;Math.random=()=>{calls++;return 0};await performEnemyAttack();const guard={hits:currentEnemy.variantGuardHitsRemaining,calls,hp:currentRun.hp};currentEnemy.variantGuardHitsRemaining=0;calls=0;Math.random=()=>++calls===1?.99:0;await performEnemyAttack();return {guard,direct:{hp:currentRun.hp,calls},max:currentRun.maxHp}}finally{Math.random=rng;hero.level=level}}""")
 print(result,flush=True)
 check('Peepers selected v313 Guard does not roll dodge; selected damaging move does',result['guard']=={'hits':1,'calls':1,'hp':result['max']} and result['direct']=={'hp':result['max'],'calls':2})

 # Real victory, prepared receipt survives a failed award write and full reload.
 quest('peep')
 result=page.evaluate("""async k=>{const c=hubSave.companions.items.peepers;c.placement='placed';const fx=currentRun.companionFx;c.flags.selection={boost:'coin',runId:fx.runId,cycle:fx.cycle};currentRun.plan[currentRun.index]={type:'enemy',enemyId:'strawbunny'};resetDoubleBattleUi();startEnemy('strawbunny',{suppressIntro:true});persistAll();await enemyDefeated();if(!pendingChest?.enemy)throw Error('Expected victory chest');
 persistAll();const oldRng=Math.random,oldSet=Storage.prototype.setItem,oldGenerate=generateRewards;let generated=0,attempts=0;
 const before=JSON.parse(localStorage.getItem(k));generateRewards=function(){generated++;return oldGenerate.apply(this,arguments)};
 try{Math.random=()=>.99;Storage.prototype.setItem=function(key,v){if(key===k&&++attempts===2)throw new DOMException('TEST final award fault','QuotaExceededError');return oldSet.call(this,key,v)};
 await openPendingChest();const saved=JSON.parse(localStorage.getItem(k)),j=saved.duckQuestVictoryV1;
 return {generated,attempts,phase:j?.phase,id:j?.id,runId:j?.runId,output:j?.output,input:j?.input,prior:before.coins,coins:saved.coins,unopened:!pendingChest.opened,enabled:!ui.openChest.disabled,locked:actionLocked,staged:!!window.DuckieBattleRewardRetryInput()};
 }finally{Math.random=oldRng;Storage.prototype.setItem=oldSet;generateRewards=oldGenerate}}""",SAVE)
 print(result,flush=True)
 check('actual Open saves original selected outcome before failed award write',result['generated']==1 and result['attempts']==2 and result['phase']=='prepared' and result['id'] and result['runId'] and result['coins']==result['prior'] and result['unopened'] and result['enabled'] and not result['locked'] and result['staged'])
 page.reload(wait_until='domcontentloaded')
 restored=page.evaluate("""()=>({run:currentRun?.victoryRunId,chest:pendingChest?.victoryId,opened:pendingChest?.opened||false,input:window.DuckieBattleRewardRetryInput()})""")
 print(restored,flush=True)
 check('prepared victory restores same run, encounter and original reward input',restored['run']==result['runId'] and restored['chest']==result['id'] and not restored['opened'] and restored['input']==result['input'])
 commit=page.evaluate("""async k=>{const old=generateRewards,rng=Math.random;let generated=0;generateRewards=()=>{generated++;throw Error('TEST reroll')};Math.random=()=>0;try{await openPendingChest();const d=JSON.parse(localStorage.getItem(k)),j=d.duckQuestVictoryV1;return {generated,phase:j?.phase,id:j?.id,output:j?.output,coins:d.coins,opened:!!pendingChest?.opened,popup:!!document.getElementById('peepers-jackpot')}}finally{generateRewards=old;Math.random=rng}}""",SAVE)
 print(commit,flush=True)
 check('reload retry commits exact original reward once with opposite RNG',commit['generated']==0 and commit['phase']=='committed' and commit['id']==result['id'] and commit['output']==result['output'] and commit['coins']==result['prior']+result['output']['coins'] and commit['opened'] and not commit['popup'])
 page.reload(wait_until='domcontentloaded')
 check('committed victory reload presents Continue without replay',page.evaluate("()=>pendingChest?.opened&&ui.openChest.textContent==='Continue'") and read()['coins']==commit['coins'])
 # Failed acknowledgement leaves receipt, and second reload still shows it.
 ack=page.evaluate("""async k=>{const old=Storage.prototype.setItem;try{Storage.prototype.setItem=function(key,v){if(key===k)throw new DOMException('TEST ack fault','QuotaExceededError');return old.call(this,key,v)};await openPendingChest();return {opened:pendingChest?.opened,id:JSON.parse(localStorage.getItem(k)).duckQuestVictoryV1?.id}}finally{Storage.prototype.setItem=old}}""",SAVE)
 check('failed Continue acknowledgment retains committed receipt',ack['opened'] and ack['id']==result['id'])
 page.reload(wait_until='domcontentloaded')
 page.evaluate("async()=>{const old=Math.random;Math.random=()=>.99;try{await openPendingChest()}finally{Math.random=old}}")
 check('successful Continue clears receipt and next refresh cannot replay it','duckQuestVictoryV1' not in read() and read()['coins']==commit['coins'])
 page.reload(wait_until='domcontentloaded')
 check('acknowledged victory does not restore again',page.evaluate("()=>!pendingChest") and read()['coins']==commit['coins'])

 # Actual non-shiny single-enemy victory receipts for every normal family in
 # the six area pools, including v313/v354/v356/v359 additions.
 quest('peep')
 family_results=page.evaluate("""async k=>{const pools={meadow:['bee','cat-slime','flower','acorn-mouse','catterpillar','feathertail','strawbunny'],ocean:['cool-seagull','sea-turtle','seaunicorn','sea-star','catfish','puffer','shrimpie'],candy:['apple-baby','gummy-worm','pudding-pig','gingerlolly','candycane-deer','licorunt','pretzette','pudding-snatcher','jellybeanie'],cloud:['star-mouse','puff-fairy','asterfox','horse','tulipa','snoud','star-glider','cloud-bunny','lunar-moth','whispurr'],city:['chonk','skater-squirrel','bearista','cool-dee','traffic-cone-witch','trashcat'],spooky:['pumpkitty','vampire-bat','webby','voodoo-dollie','dizzy-mushie','nurse-boo-boo','flame-spirit']};
 const rng=Math.random,out=[];try{Math.random=()=>.99;
 for(const [area,ids] of Object.entries(pools))for(const id of ids){
  currentRun.area=area;currentRun.index=0;currentRun.rank=1;currentRun.victoryRunId=crypto.randomUUID();currentRun.plan[0]={type:'enemy',enemyId:id};
  const c=hubSave.companions.items.peepers,fx=currentRun.companionFx;c.placement='placed';c.flags.selection={boost:'attack',runId:fx.runId,cycle:fx.cycle};
  resetDoubleBattleUi();startEnemy(id,{suppressIntro:true,v313Variant:'base',sharedVariant:'base',extraVariant:'base'});persistAll();await enemyDefeated();
  const before=hubSave.coins;await openPendingChest();const d=JSON.parse(localStorage.getItem(k)),j=d.duckQuestVictoryV1;
  if(j?.phase!=='committed'||j.chest.enemy.id!==id||!pendingChest?.opened||d.coins<before)throw Error('ordinary family receipt '+area+'/'+id+' '+JSON.stringify({phase:j?.phase,chest:pendingChest?.kind,enemy:pendingChest?.enemy?.id,shiny:pendingChest?.enemy?.shiny}));
  window.DuckieVictoryAcknowledge(pendingChest);
  if(JSON.parse(localStorage.getItem(k)).duckQuestVictoryV1)throw Error('receipt not cleared '+id);
  out.push(id);
 }
 return out;}finally{Math.random=rng}}""",SAVE)
 print('Ordinary family receipts:',family_results,flush=True)
 check('all 46 ordinary families commit and clear real Open receipts',len(family_results)==46 and len(set(family_results))==46)

 # Recover selected Mushi share (recipient, failed roll, no-recipient overflow)
 # and both successful Jackpot flavors. Fault the award write after preparation.
 for hero,mode,enemy in [('shiyu','share','puffer'),('shiyu','miss','licorunt'),('shiyu','overflow','trashcat'),('peep','coin','pumpkitty'),('peep','exp','star-glider')]:
  quest(hero)
  initial=page.evaluate("""async ([k,hero,mode,enemy])=>{const oldRng=Math.random,oldSet=Storage.prototype.setItem;let attempts=0;
   try{Math.random=()=>.99;currentRun.plan[currentRun.index]={type:'enemy',enemyId:enemy};resetDoubleBattleUi();startEnemy(enemy,{suppressIntro:true,v313Variant:'base',sharedVariant:'base',extraVariant:'base'});
   for(const id of availableQuestCharacters()){questSave[id].level=MAX_LEVEL;questSave[id].exp=0;}
   if(mode==='share'||mode==='miss'){questSave.shiyu.level=1;questSave.momoko.level=1;}
   if(mode==='exp')questSave.momoko.level=MAX_LEVEL-2;
   if(hero==='shiyu'){hubSave.companions.items.mushi.placement='placed';}
   else{const c=hubSave.companions.items.peepers,fx=currentRun.companionFx;c.placement='placed';c.flags.selection={boost:mode,runId:fx.runId,cycle:fx.cycle};}
   persistAll();await enemyDefeated();const before=JSON.parse(localStorage.getItem(k));Math.random=()=>mode==='miss'?.99:0;
   Storage.prototype.setItem=function(key,v){if(key===k&&++attempts===2)throw Error('TEST award fault');return oldSet.call(this,key,v)};
   await openPendingChest();const d=JSON.parse(localStorage.getItem(k)),j=d.duckQuestVictoryV1;
   const outcome=hero==='shiyu'?j?.patch?.companions?.value?.items?.mushi?.flags?.lastBattleReward:j?.patch?.companions?.value?.items?.peepers?.flags?.jackpot;
   return {attempts,phase:j?.phase,id:j?.id,input:j?.input,output:j?.output,outcome,notice:j?.mushiNotice,patch:j?.patch,beforeCoins:before.coins,coins:d.coins,unopened:!pendingChest.opened,popup:!!document.getElementById('peepers-jackpot'),note:!!document.getElementById('companionNote')};
   }finally{Math.random=oldRng;Storage.prototype.setItem=oldSet}}""",[SAVE,hero,mode,enemy])
  print('Prepared',mode,{k:v for k,v in initial.items() if k not in ('patch','input','output')},flush=True)
  check(mode+' original outcome is prepared before award, no phantom payout or notification',initial['phase']=='prepared' and initial['attempts']==2 and initial['coins']==initial['beforeCoins'] and initial['unopened'] and not initial['popup'] and not initial['note'])
  outcome=initial['outcome']
  if mode=='share':check('Mushi original recipient and positive EXP selected',outcome['success'] and outcome['recipient']=='momoko' and outcome['exp']>0 and len(initial['notice'])==1)
  if mode=='miss':check('Mushi failed share records no notice',not outcome['success'] and initial['notice']==[])
  if mode=='overflow':check('Mushi capped no-recipient share records exact coin overflow',outcome['success'] and outcome['shiyuCappedBefore'] and outcome['coins']==outcome['boostedExp'] and len(initial['notice'])==1)
  if mode=='coin':check('successful Coin Jackpot original payout',outcome['success'] and outcome['coins']==250000)
  if mode=='exp':check('successful EXP Jackpot original two levels plus overflow',outcome['success'] and outcome['grants'][0]['id']=='momoko' and outcome['grants'][0]['gained']==2 and outcome['overflowCoins']==240000)
  page.reload(wait_until='domcontentloaded')
  check(mode+' prepared chest restores original input and encounter',page.evaluate("""()=>({id:pendingChest?.victoryId,input:window.DuckieBattleRewardRetryInput()})""")=={'id':initial['id'],'input':initial['input']})
  committed=page.evaluate("""async ([k,mode])=>{const r=Math.random,g=generateRewards;let generation=0;try{Math.random=()=>mode==='miss'?0:.99;generateRewards=()=>{generation++;throw Error('TEST reroll')};await openPendingChest();const d=JSON.parse(localStorage.getItem(k)),j=d.duckQuestVictoryV1;return {generation,phase:j?.phase,output:j?.output,notice:j?.mushiNotice,opened:!!pendingChest?.opened,popup:!!document.getElementById('peepers-jackpot'),note:document.getElementById('companionNote')?.textContent||'',coins:d.coins}}finally{Math.random=r;generateRewards=g}}""",[SAVE,mode])
  d=read()
  check(mode+' reload commits exactly original selected outcome and changed reward fields',committed['generation']==0 and committed['phase']=='committed' and committed['output']==initial['output'] and committed['notice']==initial['notice'] and committed['opened'] and all((key not in d if change.get('remove') else d.get(key)==change['value']) for key,change in initial['patch'].items()))
  check(mode+' restored presentation matches saved result',committed['popup']==(hero=='peep') and all(line in committed['note'] for line in initial['notice']) and bool(committed['note'])==bool(initial['notice']))
  page.reload(wait_until='domcontentloaded')
  check(mode+' committed reload preserves award and restores presentation',read()['coins']==committed['coins'] and page.evaluate("()=>!!pendingChest?.opened") and page.locator('#peepers-jackpot').count()==(1 if hero=='peep' else 0) and all(line in page.locator('#companionNote').inner_text() for line in initial['notice']))
  if hero=='peep':
   page.locator('#peepers-jackpot').get_by_role('button',name='Next',exact=True).evaluate('(e)=>e.click()')
   check(mode+' Jackpot Next dismisses only popup, leaves original chest',page.locator('#peepers-jackpot').count()==0 and page.evaluate("()=>!!pendingChest?.opened") and read()['coins']==committed['coins'])
   page.reload(wait_until='domcontentloaded')
   check(mode+' acknowledged popup never resurfaces',page.locator('#peepers-jackpot').count()==0 and read()['coins']==committed['coins'])
  page.evaluate("async()=>{const r=Math.random;Math.random=()=>.99;try{await openPendingChest()}finally{Math.random=r}}")
  check(mode+' Continue acknowledges only once','duckQuestVictoryV1' not in read() and read()['coins']==committed['coins'])
  page.reload(wait_until='domcontentloaded')
  check(mode+' acknowledged chest no longer restores',page.evaluate("()=>!pendingChest") and read()['coins']==committed['coins'])

 # Pre-Open ordinary recovery: preserve exact defeat identity without selecting
 # any reward until explicit Open. Exercise both owners, opposite later RNG.
 for hero in ['peep','shiyu']:
  quest(hero)
  defeated=page.evaluate("""async ([k,hero])=>{const old=generateRewards,rng=Math.random;let generated=0;try{Math.random=()=>.99;
   currentRun.plan[currentRun.index]={type:'enemy',enemyId:'strawbunny'};resetDoubleBattleUi();startEnemy('strawbunny',{suppressIntro:true});
   if(hero==='peep'){const c=hubSave.companions.items.peepers,fx=currentRun.companionFx;c.placement='placed';c.flags.selection={boost:'attack',runId:fx.runId,cycle:fx.cycle};}else hubSave.companions.items.mushi.placement='placed';
   persistAll();const before=JSON.parse(localStorage.getItem(k));generateRewards=function(){generated++;return old.apply(this,arguments)};
   await enemyDefeated();const d=JSON.parse(localStorage.getItem(k)),j=d.duckQuestVictoryV1;return {id:j?.id,phase:j?.phase,runId:j?.runId,generated,coins:d.coins,before:before.coins,input:j?.input||null,battles:d.duckQuest.totalBattlesWon,priorBattles:before.duckQuest.totalBattlesWon};
   }finally{generateRewards=old;Math.random=rng}}""",[SAVE,hero])
  check(hero+' defeat writes unopened identity, no reward selection or payout',defeated['phase']=='defeated' and defeated['id'] and defeated['generated']==0 and defeated['input'] is None and defeated['coins']==defeated['before'] and defeated['battles']==defeated['priorBattles'])
  page.reload(wait_until='domcontentloaded')
  check(hero+' pre-Open reload restores same unopened encounter',page.evaluate("""()=>pendingChest?.victoryId""")==defeated['id'] and page.evaluate("""()=>ui.openChest.textContent==='Open'&&!pendingChest.opened&&!window.DuckieBattleRewardRetryInput()"""))
  page.evaluate("""async()=>{const rng=Math.random;Math.random=()=>.99;try{await openPendingChest()}finally{Math.random=rng}}""")
  saved=read()
  check(hero+' first Open after pre-Open reload commits one battle',saved['duckQuestVictoryV1']['phase']=='committed' and saved['duckQuestVictoryV1']['id']==defeated['id'] and saved['duckQuest']['totalBattlesWon']==defeated['battles']+1)
  page.reload(wait_until='domcontentloaded')
  check(hero+' award reload preserves committed balance and count',read()['coins']==saved['coins'] and read()['duckQuest']['totalBattlesWon']==saved['duckQuest']['totalBattlesWon'] and page.evaluate("()=>!!pendingChest?.opened"))
  page.evaluate("async()=>{const rng=Math.random;Math.random=()=>.99;try{await openPendingChest()}finally{Math.random=rng}}")
  check(hero+' continuation clears pre-Open receipt','duckQuestVictoryV1' not in read())

 # Genuine two-slot double encounter. Partial defeat must never journal; both
 # defeated slots are preserved through reload and the original combined grant.
 quest('peep')
 double=page.evaluate("""async k=>{const rng=Math.random;Math.random=()=>.99;try{const c=hubSave.companions.items.peepers,fx=currentRun.companionFx;c.placement='placed';c.flags.selection={boost:'attack',runId:fx.runId,cycle:fx.cycle};
  currentRun.plan[currentRun.index]={type:'double-enemy',enemyIds:['bee','cat-slime'],defeatedEnemies:[]};startDoubleBattle(['bee','cat-slime']);persistAll();
  const before=JSON.parse(localStorage.getItem(k)),first=await enemyDefeated(),partial=JSON.parse(localStorage.getItem(k)).duckQuestVictoryV1||null;
  const second=await enemyDefeated(),j=JSON.parse(localStorage.getItem(k)).duckQuestVictoryV1;return {first,second,partial,id:j?.id,kind:j?.chest?.kind,foes:j?.chest?.enemies?.map(e=>[e.id,e._doubleSlot]),phase:j?.phase,coins:before.coins,battles:before.duckQuest.totalBattlesWon};
 }finally{Math.random=rng}}""",SAVE)
 print('double defeat',double,flush=True)
 check('double receipt only after both slots are defeated',not double['first'] and double['second'] and double['partial'] is None and double['phase']=='defeated' and double['kind']=='double-trouble' and double['foes']==[['bee',0],['cat-slime',1]])
 page.reload(wait_until='domcontentloaded')
 check('double reload retains both defeated slots',page.evaluate("""()=>pendingChest?.enemies?.map(e=>[e.id,e._doubleSlot])""")==double['foes'])
 page.evaluate("""async k=>{const rng=Math.random,old=Storage.prototype.setItem;let n=0;Math.random=()=>.99;try{Storage.prototype.setItem=function(key,v){if(key===k&&++n===2)throw Error('TEST double award fault');return old.call(this,key,v)};await openPendingChest()}finally{Math.random=rng;Storage.prototype.setItem=old}}""",SAVE)
 staged=read()['duckQuestVictoryV1']
 check('double combined reward prepared with no early award',staged['phase']=='prepared' and read()['coins']==double['coins'])
 page.reload(wait_until='domcontentloaded')
 page.evaluate("""async()=>{const old=generateRewards;generateRewards=()=>{throw Error('TEST double reroll')};try{await openPendingChest()}finally{generateRewards=old}}""")
 d=read()
 check('double reload awards exactly two battle credits and same output',d['duckQuestVictoryV1']['output']==staged['output'] and d['duckQuest']['totalBattlesWon']==double['battles']+2 and d['coins']==double['coins']+staged['output']['coins'])
 page.evaluate("async()=>{const rng=Math.random;Math.random=()=>.99;try{await openPendingChest()}finally{Math.random=rng}}")
 check('double Continue clears receipt and advances once','duckQuestVictoryV1' not in read() and page.evaluate("()=>currentRun.index")==1)

 # Actual Peep final-stage boss, separately verify chest and run-completion
 # transaction including a failed final progression write.
 quest('peep')
 boss=page.evaluate("""async k=>{const rng=Math.random;Math.random=()=>.99;try{const c=hubSave.companions.items.peepers,fx=currentRun.companionFx;c.placement='placed';c.flags.selection={boost:'coin',runId:fx.runId,cycle:fx.cycle};currentRun.area='meadow';currentRun.index=3;currentRun.plan[3]={type:'boss',enemyId:'mushroom-cat'};resetDoubleBattleUi();startEnemy('mushroom-cat',{suppressIntro:true});persistAll();const b=JSON.parse(localStorage.getItem(k));await enemyDefeated();const j=JSON.parse(localStorage.getItem(k)).duckQuestVictoryV1;return {phase:j?.phase,id:j?.id,kind:j?.chest?.kind,cycle:fx.cycle,coins:b.coins,wins:b.duckQuest.bossWins||0,runs:b.duckQuest.completedRuns||0};
 }finally{Math.random=rng}}""",SAVE)
 print('boss defeat',boss,flush=True)
 check('Peep final boss journals unopened defeat before payout',boss['phase']=='defeated' and boss['kind']=='boss' and read()['coins']==boss['coins'])
 page.reload(wait_until='domcontentloaded')
 check('boss pre-Open reload retains original run and boss chest',page.evaluate("()=>pendingChest?.victoryId")==boss['id'])
 page.evaluate("""async k=>{const rng=Math.random,old=Storage.prototype.setItem;let n=0;Math.random=()=>.99;try{Storage.prototype.setItem=function(key,v){if(key===k&&++n===2)throw Error('TEST boss award fault');return old.call(this,key,v)};await openPendingChest()}finally{Math.random=rng;Storage.prototype.setItem=old}}""",SAVE)
 staged=read()['duckQuestVictoryV1']
 check('boss original reward prepared before payout; retains pre-rotation boost',staged['phase']=='prepared' and staged['afterRun']['companionFx']['cycle']==boss['cycle'] and staged['afterRun']['companionFx']['rotateAfterBoss'] and read()['coins']==boss['coins'])
 page.reload(wait_until='domcontentloaded')
 page.evaluate("""async()=>{const old=generateRewards;generateRewards=()=>{throw Error('TEST boss reroll')};try{await openPendingChest()}finally{generateRewards=old}}""")
 d=read()
 check('boss chest awarded once, progression not yet counted',d['duckQuestVictoryV1']['output']==staged['output'] and d['coins']==boss['coins']+staged['output']['coins'] and (d['duckQuest'].get('bossWins') or 0)==boss['wins'])
 page.reload(wait_until='domcontentloaded')
 before_fail=read()
 page.evaluate("""async k=>{const old=Storage.prototype.setItem,rng=Math.random;Math.random=()=>.99;try{Storage.prototype.setItem=function(key,v){if(key===k)throw Error('TEST boss completion write fault');return old.call(this,key,v)};await openPendingChest()}finally{Storage.prototype.setItem=old;Math.random=rng}}""",SAVE)
 check('failed boss completion retains committed chest and unchanged progression',read()==before_fail and page.evaluate("()=>!!pendingChest?.opened"))
 page.reload(wait_until='domcontentloaded')
 page.evaluate("async()=>{const rng=Math.random;Math.random=()=>.99;try{await openPendingChest()}finally{Math.random=rng}}")
 complete=read()
 check('boss completion clears receipt and grants one run clear and boss win','duckQuestVictoryV1' not in complete and complete['duckQuest']['bossWins']==boss['wins']+1 and complete['duckQuest']['completedRuns']==boss['runs']+1 and complete['coins']==d['coins'] and page.evaluate("()=>!ui.result.classList.contains('hidden')"))
 page.reload(wait_until='domcontentloaded')
 check('completed boss cannot rerun or pay again',read()['duckQuest']['bossWins']==complete['duckQuest']['bossWins'] and read()['coins']==complete['coins'] and page.evaluate("()=>!pendingChest"))

 # Independent Shiyu + Mushi complete double battle: original two foes,
 # successful share, failed payout and reload with forbidden reroll.
 quest('shiyu')
 shdouble=page.evaluate("""async k=>{const r=Math.random;Math.random=()=>.99;try{hubSave.companions.items.mushi.placement='placed';currentRun.plan[0]={type:'double-enemy',enemyIds:['bee','cat-slime'],defeatedEnemies:[]};startDoubleBattle(['bee','cat-slime']);persistAll();const before=JSON.parse(localStorage.getItem(k));const first=await enemyDefeated(),partial=JSON.parse(localStorage.getItem(k)).duckQuestVictoryV1||null;await enemyDefeated();return {first,partial,j:JSON.parse(localStorage.getItem(k)).duckQuestVictoryV1,battles:before.duckQuest.totalBattlesWon,coins:before.coins}}finally{Math.random=r}}""",SAVE)
 check('Shiyu double stores only completed defeat and both slots',not shdouble['first'] and shdouble['partial'] is None and shdouble['j']['phase']=='defeated' and len(shdouble['j']['chest']['enemies'])==2)
 page.reload(wait_until='domcontentloaded')
 page.evaluate("""async k=>{const rng=Math.random,old=Storage.prototype.setItem;let n=0;Math.random=()=>0;try{Storage.prototype.setItem=function(key,v){if(key===k&&++n===2)throw Error('TEST Mushi double award fault');return old.call(this,key,v)};await openPendingChest()}finally{Math.random=rng;Storage.prototype.setItem=old}}""",SAVE)
 staged=read()['duckQuestVictoryV1']
 check('Shiyu double prepares original successful sharing without early grant',staged['phase']=='prepared' and bool(staged['mushiNotice']) and read()['coins']==shdouble['coins'])
 page.reload(wait_until='domcontentloaded')
 page.evaluate("""async()=>{const old=generateRewards,rng=Math.random;Math.random=()=>.99;generateRewards=()=>{throw Error('TEST Shiyu double reroll')};try{await openPendingChest()}finally{generateRewards=old;Math.random=rng}}""")
 d=read()
 check('Shiyu double restores original share and awards two battle credits',d['duckQuestVictoryV1']['output']==staged['output'] and d['duckQuestVictoryV1']['mushiNotice']==staged['mushiNotice'] and d['duckQuest']['totalBattlesWon']==shdouble['battles']+2)
 page.evaluate("async()=>{const r=Math.random;Math.random=()=>.99;try{await openPendingChest()}finally{Math.random=r}}")
 check('Shiyu double Continue advances exactly once','duckQuestVictoryV1' not in read() and page.evaluate("()=>currentRun.index")==1)

 # Boss with actual Yukine reunion selected on original Continue roll. Run
 # first and repeat scenes through existing buttons, fail Finish and result writes.
 for repeat in [False,True]:
  quest('shiyu')
  shboss=page.evaluate("""async k=>{const r=Math.random;Math.random=()=>.99;try{hubSave.companions.items.mushi.placement='placed';currentRun.index=3;currentRun.area='meadow';currentRun.plan[3]={type:'boss',enemyId:'mushroom-cat'};resetDoubleBattleUi();startEnemy('mushroom-cat',{suppressIntro:true});persistAll();const before=JSON.parse(localStorage.getItem(k));await enemyDefeated();return {j:JSON.parse(localStorage.getItem(k)).duckQuestVictoryV1,before}}finally{Math.random=r}}""",SAVE)
  check('Shiyu boss unopened identity persists',shboss['j']['phase']=='defeated')
  page.reload(wait_until='domcontentloaded')
  page.evaluate("async()=>{const r=Math.random;Math.random=()=>.99;try{await openPendingChest()}finally{Math.random=r}}")
  chest=read();check('Shiyu boss chest committed before reunion',chest['duckQuestVictoryV1']['phase']=='committed')
  page.evaluate("async()=>{const r=Math.random;Math.random=()=>0;try{await openPendingChest()}finally{Math.random=r}}")
  selected=read()
  check('Shiyu boss Continue retains selected Yukine reunion',selected['duckQuestVictoryV1']['reunion']=={'scene':'yukine','rewarded':False,'srCardId':'sr-shiyu-yukine'})
  page.reload(wait_until='domcontentloaded')
  check('Shiyu boss reload reopens selected Yukine dialogue without reward',page.locator('.love-interest-dialogue-actions button').inner_text()=='Next' and read()['coins']==chest['coins'])
  for _ in range(12):
   b=page.locator('.love-interest-dialogue-actions button')
   if b.inner_text()=='Finish':break
   b.evaluate('(b)=>b.click()')
  before=read()
  page.evaluate("""k=>{const old=Storage.prototype.setItem;try{Storage.prototype.setItem=function(key,v){if(key===k)throw Error('TEST Yukine Finish fault');return old.call(this,key,v)};document.querySelector('.love-interest-dialogue-actions button').click()}finally{Storage.prototype.setItem=old}}""",SAVE)
  check('failed Yukine Finish leaves reward and interaction count unchanged',read()==before and page.locator('.love-interest-dialogue-actions button').is_enabled())
  page.locator('.love-interest-dialogue-actions button').evaluate('(b)=>b.click()')
  rewarded=read()
  prior=before.get('loveInterests',{}).get('yukine',{}).get('duckQuestEncountersV412',0)
  prior_ducks=before.get('duckCollectionCounts',{}).get('yukine-duck',0)
  prior_cards=before.get('tradingCards',{}).get('owned',{}).get('r-love-yukine',0)
  check('Yukine Finish commits original interaction, duck and repeat-card rewards',rewarded['duckQuestVictoryV1']['reunion']['rewarded'] and rewarded['duckQuestVictoryV1']['reunion']['repeat']==repeat and rewarded['loveInterests']['yukine']['duckQuestEncountersV412']==min(10,prior+1) and rewarded['duckCollectionCounts']['yukine-duck']==(max(1,prior_ducks)+1 if repeat else max(1,prior_ducks)) and rewarded['tradingCards']['owned'].get('r-love-yukine',0)==prior_cards+int(repeat))
  check('saved Yukine SR reward is one original selected copy',rewarded['duckQuestVictoryV1']['reunion']['srCardId']=='sr-shiyu-yukine' and rewarded['tradingCards']['owned'].get('sr-shiyu-yukine',0)==before['tradingCards']['owned'].get('sr-shiyu-yukine',0)+1 and rewarded['tradingCards']['crafting']['rarity']['sr-shiyu-yukine']=='super-rare')
  page.reload(wait_until='domcontentloaded')
  check('rewarded Yukine scene reload restores original popup without replay',page.locator('.love-interest-reward-popup-v290 button').inner_text()=='Continue' and read()['duckCollectionCounts']['yukine-duck']==rewarded['duckCollectionCounts']['yukine-duck'])
  before=read()
  page.evaluate("""k=>{const old=Storage.prototype.setItem;try{Storage.prototype.setItem=function(key,v){if(key===k)throw Error('TEST Shiyu final run fault');return old.call(this,key,v)};document.querySelector('.love-interest-reward-popup-v290 button').click()}finally{Storage.prototype.setItem=old}}""",SAVE)
  check('Shiyu run-clear failure retains rewarded reunion and boss receipt',read()==before)
  if not repeat:page.reload(wait_until='domcontentloaded')
  page.locator('.love-interest-reward-popup-v290 button').evaluate('(b)=>b.click()')
  complete=read()
  check('Shiyu boss and reunion final Continue clears once without replay','duckQuestVictoryV1' not in complete and complete['duckQuest']['bossWins']==chest['duckQuest']['bossWins']+1 and complete['duckQuest']['completedRuns']==chest['duckQuest']['completedRuns']+1 and complete['coins']==chest['coins'] and complete['duckCollectionCounts']['yukine-duck']==rewarded['duckCollectionCounts']['yukine-duck'])

 # Shiyu boss miss: first original roll is a miss and must not silently
 # become a reunion after a failed run-clear write and opposite RNG.
 quest('shiyu')
 page.evaluate("""async()=>{const r=Math.random;Math.random=()=>.99;try{hubSave.companions.items.mushi.placement='placed';currentRun.index=3;currentRun.area='meadow';currentRun.plan[3]={type:'boss',enemyId:'mushroom-cat'};resetDoubleBattleUi();startEnemy('mushroom-cat',{suppressIntro:true});persistAll();await enemyDefeated();await openPendingChest()}finally{Math.random=r}}""")
 boss_before=read()
 page.evaluate("""async k=>{const r=Math.random,old=Storage.prototype.setItem;let n=0;Math.random=()=>.99;try{Storage.prototype.setItem=function(key,v){if(key===k&&++n===2)throw Error('TEST no-reunion result fault');return old.call(this,key,v)};await openPendingChest()}finally{Math.random=r;Storage.prototype.setItem=old}}""",SAVE)
 check('Shiyu boss missed reunion is saved before failed final progression',read()['duckQuestVictoryV1']['reunion']=={'scene':None,'rewarded':False,'srCardId':None} and read()['duckQuest']['bossWins']==boss_before['duckQuest']['bossWins'])
 page.reload(wait_until='domcontentloaded')
 page.evaluate("async()=>{const r=Math.random;Math.random=()=>0;try{await openPendingChest()}finally{Math.random=r}}")
 check('Shiyu saved missed reunion never rerolls after reload','duckQuestVictoryV1' not in read() and read()['duckQuest']['bossWins']==boss_before['duckQuest']['bossWins']+1 and page.locator('.love-interest-dialogue-actions').count()==0)

 # Real successful ordinary capture. Catch grant is already durable before the
 # recovery boundary; reopening the chest must not consume another Pon or catch.
 quest('peep')
 caught=page.evaluate("""async k=>{const r=Math.random;Math.random=()=>.99;try{hubSave.companions.items.peepers.placement='placed';currentRun.plan[0]={type:'enemy',enemyId:'strawbunny'};resetDoubleBattleUi();startEnemy('strawbunny',{suppressIntro:true});hubSave.inventory['boss-buddy-pon']=2;persistAll();const key=buddyKeyForEnemy(currentEnemy),before=hubSave.buddies?.collection?.[key]?.quantity||0;await attemptBattleCapture('boss-buddy-pon');const d=JSON.parse(localStorage.getItem(k));return {key,before,qty:d.buddies.collection[key].quantity,pons:d.inventory['boss-buddy-pon'],j:d.duckQuestVictoryV1,battles:d.duckQuest.totalBattlesWon,coins:d.coins}}finally{Math.random=r}}""",SAVE)
 check('actual ordinary capture consumes one Pon and persists one catch and defeat',caught['qty']==caught['before']+1 and caught['pons']==1 and caught['j']['phase']=='defeated' and caught['j']['chest']['enemy']['victoryCaptureCommitted'])
 page.reload(wait_until='domcontentloaded')
 page.evaluate("""async k=>{const rng=Math.random,old=Storage.prototype.setItem;let n=0;Math.random=()=>.99;try{Storage.prototype.setItem=function(key,v){if(key===k&&++n===2)throw Error('TEST capture award fault');return old.call(this,key,v)};await openPendingChest()}finally{Math.random=rng;Storage.prototype.setItem=old}}""",SAVE)
 staged=read()['duckQuestVictoryV1']
 check('capture payout failure retains prepared output and original catch',staged['phase']=='prepared' and read()['buddies']['collection'][caught['key']]['quantity']==caught['qty'])
 page.reload(wait_until='domcontentloaded')
 page.evaluate("""async()=>{const old=generateRewards;generateRewards=()=>{throw Error('TEST capture reroll')};try{await openPendingChest()}finally{generateRewards=old}}""")
 c=read()
 check('capture reload grants original chest without another catch or Pon',c['duckQuestVictoryV1']['output']==staged['output'] and c['buddies']['collection'][caught['key']]['quantity']==caught['qty'] and c['inventory']['boss-buddy-pon']>=1 and c['duckQuest']['totalBattlesWon']==caught['battles']+1)
 page.evaluate("async()=>{const r=Math.random;Math.random=()=>.99;try{await openPendingChest()}finally{Math.random=r}}")
 check('captured chest Continue clears receipt','duckQuestVictoryV1' not in read())

 # Fault during the original successful catch commit: no debit, buddy, or
 # card before the prepared receipt is accepted, then exactly one of each.
 quest('peep')
 capture_fault=page.evaluate("""async k=>{const r=Math.random,old=Storage.prototype.setItem;Math.random=()=>.99;try{
 hubSave.companions.items.peepers.placement='placed';currentRun.plan[0]={type:'enemy',enemyId:'strawbunny'};resetDoubleBattleUi();startEnemy('strawbunny',{suppressIntro:true,forceShiny:true});hubSave.inventory['boss-buddy-pon']=2;persistAll();
 const key=buddyKeyForEnemy(currentEnemy),card=DuckieTradingCards.cardIdForEnemy(currentEnemy),before=JSON.parse(localStorage.getItem(k));
 Storage.prototype.setItem=function(key,v){if(key===k&&JSON.parse(v).duckQuestVictoryV1?.phase==='defeated')throw Error('TEST atomic catch commit');return old.call(this,key,v)};
 await attemptBattleCapture('boss-buddy-pon');return {key,card,before,shiny:currentEnemy.shiny};
 }finally{Math.random=r;Storage.prototype.setItem=old}}""",SAVE)
 catch_before=capture_fault['before']; prepared=read()['duckQuestVictoryV1']
 check('shiny capture fault prepares same shiny identity without any partial debit/catch/card',capture_fault['shiny'] and prepared['phase']=='capture-prepared' and read()['inventory']==catch_before['inventory'] and read().get('buddies')==catch_before.get('buddies') and read().get('tradingCards')==catch_before.get('tradingCards'))
 page.reload(wait_until='domcontentloaded')
 page.evaluate("""()=>{const old=captureBuddy;captureBuddy=()=>{throw Error('TEST catch replay')};try{DuckieVictoryBegin(pendingChest)}finally{captureBuddy=old}}""")
 awarded=read(); key=capture_fault['key'];card=capture_fault['card']
 check('shiny capture reload commits exactly original debit, buddy and trading card',awarded['duckQuestVictoryV1']['phase']=='defeated' and awarded['inventory']['boss-buddy-pon']==1 and awarded['buddies']['collection'][key]['quantity']==catch_before.get('buddies',{}).get('collection',{}).get(key,{}).get('quantity',0)+1 and awarded['tradingCards']['owned'][card]==catch_before.get('tradingCards',{}).get('owned',{}).get(card,0)+1)
 page.evaluate("async()=>{const r=Math.random;Math.random=()=>.99;try{await openPendingChest();await openPendingChest()}finally{Math.random=r}}")
 check('shiny captured chest acknowledges once','duckQuestVictoryV1' not in read())
 # Failed first capture preparation, then original selected catch retry.
 quest('peep')
 first=page.evaluate("""async k=>{const old=Storage.prototype.setItem,r=Math.random;Math.random=()=>.99;try{
 hubSave.companions.items.peepers.placement='placed';currentRun.plan[0]={type:'enemy',enemyId:'strawbunny'};resetDoubleBattleUi();startEnemy('strawbunny',{suppressIntro:true});hubSave.inventory['boss-buddy-pon']=2;persistAll();
 const raw=localStorage.getItem(k),key=buddyKeyForEnemy(currentEnemy),card=DuckieTradingCards.cardIdForEnemy(currentEnemy);
 Storage.prototype.setItem=function(key,v){if(key===k&&JSON.parse(v).duckQuestVictoryV1?.phase==='capture-prepared')throw Error('TEST first catch prepare');return old.call(this,key,v)};
 await attemptBattleCapture('boss-buddy-pon');return {raw,key,card,unchanged:raw===localStorage.getItem(k),ram:hubSave.inventory['boss-buddy-pon'],id:pendingChest?.victoryId,enabled:!ui.openChest.disabled};
 }finally{Math.random=r;Storage.prototype.setItem=old}}""",SAVE)
 check('first capture preparation failure retains disk and Open retry',first['unchanged'] and first['ram']==2 and bool(first['id']) and first['enabled'])
 first_before=read()
 page.evaluate("""()=>{const old=captureBuddy;captureBuddy=()=>{throw Error('TEST first capture reroll')};try{DuckieVictoryBegin(pendingChest)}finally{captureBuddy=old}}""")
 first_after=read()
 check('first capture retry commits same identity and one Pon buddy card',first_after['duckQuestVictoryV1']['id']==first['id'] and first_after['inventory']['boss-buddy-pon']==1 and first_after['buddies']['collection'][first['key']]['quantity']==first_before.get('buddies',{}).get('collection',{}).get(first['key'],{}).get('quantity',0)+1 and first_after['tradingCards']['owned'][first['card']]==first_before.get('tradingCards',{}).get('owned',{}).get(first['card'],0)+1)
 page.evaluate("async()=>{const r=Math.random;Math.random=()=>.99;try{await openPendingChest();await openPendingChest()}finally{Math.random=r}}")
 quest('peep')
 missed=page.evaluate("""async k=>{const old=Storage.prototype.setItem,r=Math.random,seq=enemyTurnSequence;let turns=0;Math.random=()=>.99;enemyTurnSequence=async()=>{turns++;};try{
 hubSave.companions.items.peepers.placement='placed';currentRun.plan[0]={type:'enemy',enemyId:'strawbunny'};resetDoubleBattleUi();startEnemy('strawbunny',{suppressIntro:true});hubSave.inventory['buddy-pon']=2;persistAll();const raw=localStorage.getItem(k);
 Storage.prototype.setItem=function(key,v){if(key===k&&JSON.parse(v).inventory['buddy-pon']===1)throw Error('TEST missed Pon debit');return old.call(this,key,v)};
 await attemptBattleCapture('buddy-pon');const retry=[...ui.commandGrid.querySelectorAll('button')].find(b=>b.textContent==='Retry save');
 const failed={unchanged:raw===localStorage.getItem(k),qty:hubSave.inventory['buddy-pon'],turns,available:!!retry&&!retry.disabled};
 Storage.prototype.setItem=old;Math.random=()=>0;await retry.onclick();
 const data=JSON.parse(localStorage.getItem(k)),before=JSON.parse(raw);
 return {failed,qty:data.inventory['buddy-pon'],sameBuddies:JSON.stringify(data.buddies)===JSON.stringify(before.buddies),sameCards:JSON.stringify(data.tradingCards)===JSON.stringify(before.tradingCards),turns,locked:actionLocked};
 }finally{Math.random=r;Storage.prototype.setItem=old;enemyTurnSequence=seq}}""",SAVE)
 check('missed Pon debit failure preserves disk and prevents enemy turn',missed['failed']=={'unchanged':True,'qty':2,'turns':0,'available':True})
 check('miss retry spends one Pon and gives one enemy opportunity without reroll',missed['qty']==1 and missed['sameBuddies'] and missed['sameCards'] and missed['turns']==1 and not missed['locked'])
 # Actual regular Mimic and rare chest, not fabricated rewards.
 for encounter,enemy in [('mimic','mimic'),('rare-chest',None)]:
  quest('peep')
  page.evaluate("""async args=>{const [type,id]=args,r=Math.random;Math.random=()=>.99;try{hubSave.companions.items.peepers.placement='placed';currentRun.plan[0]={type};persistAll();startEncounter();if(id){await openPendingChest();await enemyDefeated()}}finally{Math.random=r}}""",[encounter,enemy])
  receipt=read().get('duckQuestVictoryV1',{})
  check(encounter+' actual pre-Open reward identity',receipt.get('phase')=='defeated' and (receipt['chest'].get('enemy') or {}).get('id')==enemy)
  if receipt.get('phase')=='defeated':
   page.reload(wait_until='domcontentloaded')
   page.evaluate("async()=>{const r=Math.random;Math.random=()=>.99;try{await openPendingChest()}finally{Math.random=r}}")
   check(encounter+' reward opens following reload',read().get('duckQuestVictoryV1',{}).get('phase')=='committed')
   page.evaluate("async()=>{const r=Math.random;Math.random=()=>.99;try{await openPendingChest()}finally{Math.random=r}}")
 # Independently drive the other eligible Mimic styles.
 for type_,style in [('rare-chest','lucky'),('healthy-chest','healthy'),('mystery-chest','amethyst')]:
  quest('peep')
  page.evaluate("""async type=>{const r=Math.random;try{hubSave.companions.items.peepers.placement='placed';currentRun.plan[0]={type};persistAll();Math.random=()=>0;startEncounter();Math.random=()=>type==='mystery-chest'?0:.99;await openPendingChest();Math.random=()=>.99;await enemyDefeated()}finally{Math.random=r}}""",type_)
  j=read().get('duckQuestVictoryV1',{})
  check(style+' Mimic actual defeat preserves style',j.get('phase')=='defeated' and j['chest']['enemy']['mimicChestStyle']==style and (style!='amethyst' or j['chest']['enemy']['shiny']))
  if j.get('phase')=='defeated':
   page.reload(wait_until='domcontentloaded')
   page.evaluate("async()=>{const r=Math.random;Math.random=()=>.99;try{await openPendingChest()}finally{Math.random=r}}")
   check(style+' Mimic reward commits after reload',read().get('duckQuestVictoryV1',{}).get('phase')=='committed')
   page.evaluate("async()=>{const r=Math.random;Math.random=()=>.99;try{await openPendingChest()}finally{Math.random=r}}")
 for enemy in ['strawbunny','plushbun','gift-mimic']:
  quest('peep')
  page.evaluate("""async enemy=>{const r=Math.random;try{hubSave.companions.items.peepers.placement='placed';currentRun.plan[0]=enemy==='gift-mimic'?{type:'gift-box'}:{type:'enemy',enemyId:enemy};persistAll();
 if(enemy==='gift-mimic'){Math.random=()=>0;startEncounter();await openPendingChest();}
 else{Math.random=()=>.99;resetDoubleBattleUi();startEnemy(enemy,{suppressIntro:true,forceShiny:enemy==='strawbunny'});}
 Math.random=()=>enemy==='plushbun'?0:.99;await enemyDefeated()}finally{Math.random=r}}""",enemy)
  j=read().get('duckQuestVictoryV1',{})
  check(enemy+' defeat preserves selected special reward identity',j.get('phase')=='defeated' and (j['chest']['enemy'].get('shiny') if enemy=='strawbunny' else bool(j['chest'].get('plushbunSurprise') if enemy=='plushbun' else j['chest'].get('giftReward'))))
  if j.get('phase')=='defeated':
   page.reload(wait_until='domcontentloaded')
   page.evaluate("""async k=>{const old=Storage.prototype.setItem,r=Math.random;Math.random=()=>.99;try{Storage.prototype.setItem=function(key,v){if(key===k&&JSON.parse(v).duckQuestVictoryV1?.phase==='committed')throw Error('TEST special award commit');return old.call(this,key,v)};await openPendingChest()}finally{Storage.prototype.setItem=old;Math.random=r}}""",SAVE)
   staged=read()['duckQuestVictoryV1']
   if enemy=='gift-mimic':
    check('Gift Mimic does not show uncommitted card visuals',page.locator('#giftRewardVisualV264').count()==0)
   check(enemy+' selected special payout survives fault',staged['phase']=='prepared' and (enemy!='gift-mimic' or staged['output']['v264GiftGranted']['cardResults']))
   page.reload(wait_until='domcontentloaded')
   page.evaluate("""async()=>{const old=generateRewards;generateRewards=()=>{throw Error('TEST special reroll')};try{await openPendingChest()}finally{generateRewards=old}}""")
   check(enemy+' reload uses original selected special output',read()['duckQuestVictoryV1']['phase']=='committed' and read()['duckQuestVictoryV1']['output']==staged['output'])
   if enemy=='gift-mimic':
    page.reload(wait_until='domcontentloaded')
    check('Gift Mimic committed card visual restored',page.locator('#giftRewardVisualV264').count()==1 and read()['duckQuestVictoryV1']['output']==staged['output'])
   page.evaluate("async()=>{const r=Math.random;Math.random=()=>.99;try{await openPendingChest()}finally{Math.random=r}}")
 quest('peep')
 cozy=page.evaluate("""async k=>{const r=Math.random,old=Storage.prototype.setItem;Math.random=()=>.99;try{
 hubSave.companions.items.peepers.placement='placed';currentRun.plan[0]={type:'enemy',enemyId:'porcupin'};resetDoubleBattleUi();startEnemy('porcupin',{suppressIntro:true});persistAll();const before=JSON.parse(localStorage.getItem(k));
 Math.random=()=>0;Storage.prototype.setItem=function(key,v){if(key===k&&JSON.parse(v).duckQuestVictoryV1?.phase==='defeated')throw Error('TEST cozy commit');return old.call(this,key,v)};await enemyDefeated();return {coins:before.coins,run:currentRun.victoryRunId};
 }finally{Math.random=r;Storage.prototype.setItem=old}}""",SAVE)
 j=read()['duckQuestVictoryV1']
 check('Porcupin cozy selection persists without early grant',j['phase']=='defeat-prepared' and j['chest']['cozyDropV298']=='12 bonus Pink Coins' and read()['coins']==cozy['coins'])
 page.reload(wait_until='domcontentloaded')
 page.evaluate("""()=>{const r=Math.random;Math.random=()=>.99;try{DuckieVictoryBegin(pendingChest)}finally{Math.random=r}}""")
 check('Porcupin cozy reload commits original coins before chest',read()['duckQuestVictoryV1']['phase']=='defeated' and read()['coins']==cozy['coins']+12)
 page.evaluate("async()=>{const r=Math.random;Math.random=()=>.99;try{await openPendingChest();await openPendingChest()}finally{Math.random=r}}")
 # Actual event choice auto-opens the original Picnic/Fountain reward. No
 # companion battle credits or Jackpot/Sharing on nonbattle events.
 for event in ['lucky-picnic','wishing-fountain']:
  quest('peep')
  page.evaluate("""event=>{const r=Math.random;Math.random=()=>.99;try{hubSave.companions.items.peepers.placement='placed';currentRun.plan[0]={type:event};startEncounter();persistAll()}finally{Math.random=r}}""",event)
  before=read()
  page.evaluate("""async k=>{const rng=Math.random,old=Storage.prototype.setItem;let n=0;Math.random=()=>.99;try{Storage.prototype.setItem=function(key,v){if(key===k&&++n===3)throw Error('TEST event award fault');return old.call(this,key,v)};document.querySelector('.event-choice-button').click();await sleep(900)}finally{Math.random=rng;Storage.prototype.setItem=old}}""",SAVE)
  staged=read()['duckQuestVictoryV1']
  check(event+' selected reward durably prepared without payout',staged['phase']=='prepared' and staged['chest']['eventType']==event and read()['coins']==before['coins'])
  page.reload(wait_until='domcontentloaded')
  page.evaluate("""async()=>{const old=generateRewards;generateRewards=()=>{throw Error('TEST event reroll')};try{await openPendingChest()}finally{generateRewards=old}}""")
  c=read()
  check(event+' restores original choice and award without battle credit',c['duckQuestVictoryV1']['output']==staged['output'] and c['coins']==before['coins']+staged['output']['coins'] and c['duckQuest']['totalBattlesWon']==before['duckQuest']['totalBattlesWon'])
  page.reload(wait_until='domcontentloaded')
  check(event+' committed reload restores original post-floor Continue and does not replay reward',read()['coins']==c['coins'] and page.evaluate("()=>!!pendingChest?.opened&&!ui.postFloorActions.classList.contains('hidden')"))
  page.evaluate("()=>{const r=Math.random;Math.random=()=>.99;try{ui.continueButton.click()}finally{Math.random=r}}")
  check(event+' Continue clears receipt and advances once','duckQuestVictoryV1' not in read() and page.evaluate("()=>currentRun.index")==1)

 # Recorded completed UFONO minigame, not a simulated reward implementation.
 quest('peep')
 page.evaluate("""()=>{hubSave.ufonoChallengeV298={version:'24.298',status:'return',createdAt:Date.now(),activeCharacterId:'peep',variant:'base',shiny:false,game:'memory',gameName:'Memory Match',run:JSON.parse(JSON.stringify(currentRun))};hubSave.inventory['boss-buddy-pon']=2;sessionStorage.setItem('TEST-UFONO-mode','commit');sessionStorage.removeItem('TEST-UFONO-phase');persistAll()}""")
 ufono_before=read()
 ctx.add_init_script("""(()=>{if(!location.search.includes('ufono-return=1'))return;const old=Storage.prototype.setItem;const mode=sessionStorage.getItem('TEST-UFONO-mode'),phase=sessionStorage.getItem('TEST-UFONO-phase');Math.random=()=>phase==='prepared'?0:.99;Storage.prototype.setItem=function(k,v){const c=k==='dd-test:duckHabitHubSave_v1'?JSON.parse(v).ufonoChallengeV298:null;if(c&&sessionStorage.getItem('TEST-UFONO-phase')!=='prepared'&&(mode==='commit'&&c.rewardGranted||mode==='prepare'&&c.rewardPrepared)){sessionStorage.setItem('TEST-UFONO-phase','prepared');throw Error('TEST UFONO award fault')}return old.call(this,k,v)}})()""")
 page.goto(URL+'/duck-quest/index.html?ufono-return=1',wait_until='domcontentloaded')
 page.get_by_role('button',name='Retry reward').wait_for(state='attached')
 ufono_prepared=read()['ufonoChallengeV298']['rewardPrepared']
 check('UFONO selected minigame card remains ungranted at interrupted commit',ufono_prepared['reward']['kind']=='card' and read().get('tradingCards')==ufono_before.get('tradingCards'))
 page.reload(wait_until='domcontentloaded')
 page.locator('.ufono-result-v298').wait_for(state='attached')
 ufono_after=read()
 check('UFONO reload commits original card once despite changed RNG',ufono_after['ufonoChallengeV298']['reward']==ufono_prepared['reward'] and ufono_after['tradingCards']['owned']['r-ufono']==ufono_before.get('tradingCards',{}).get('owned',{}).get('r-ufono',0)+1)
 page.reload(wait_until='domcontentloaded')
 page.locator('.ufono-result-v298').wait_for(state='attached')
 check('UFONO committed return does not duplicate the card',read()['tradingCards']==ufono_after['tradingCards'])
 optional_before=read()
 page.evaluate("""async k=>{const old=Storage.prototype.setItem,r=Math.random;Math.random=()=>.99;try{Storage.prototype.setItem=function(key,v){if(key===k&&JSON.parse(v).ufonoChallengeV298?.catchAttempted)throw Error('TEST UFONO catch commit');return old.call(this,key,v)};[...document.querySelectorAll('.special-catch-choices-v298 button')].find(b=>b.textContent.includes('Boss Lil Pon')).click();await sleep(1050)}finally{Storage.prototype.setItem=old;Math.random=r}}""",SAVE)
 special=read()['ufonoChallengeV298']['catchPrepared']
 check('UFONO optional catch prepared without partial debit buddy or card',special['success'] and special['pon']=='boss-buddy-pon' and read()['inventory']==optional_before['inventory'] and read().get('buddies')==optional_before.get('buddies') and read().get('tradingCards')==optional_before.get('tradingCards'))
 page.reload(wait_until='domcontentloaded');page.locator('.ufono-result-v298').wait_for(state='attached')
 optional_after=read()
 check('normal UFONO optional catch restores original patch and one Pon without a new card',optional_after['ufonoChallengeV298']['catchAttempted'] and optional_after['ufonoChallengeV298']['catchResult']==special['resultText'] and optional_after['inventory']['boss-buddy-pon']==1 and optional_after['buddies']==special['patch']['buddies']['value'] and 'tradingCards' not in special['patch'] and optional_after['tradingCards']==optional_before['tradingCards'])
 page.reload(wait_until='domcontentloaded');page.locator('.ufono-result-v298').wait_for(state='attached')
 check('UFONO committed catch cannot throw another Pon',page.locator('.special-catch-choices-v298 button').count()==0 and read()['buddies']==optional_after['buddies'] and read()['tradingCards']==optional_after['tradingCards'])
 ack=page.evaluate("""k=>{const old=Storage.prototype.setItem,r=Math.random;Math.random=()=>.99;const raw=localStorage.getItem(k),index=currentRun.index;try{Storage.prototype.setItem=function(key,v){if(key===k&&!JSON.parse(v).ufonoChallengeV298)throw Error('TEST UFONO acknowledgment');return old.call(this,key,v)};document.querySelector('.special-catch-continue-v298').click();const failed=raw===localStorage.getItem(k)&&currentRun.index===index;Storage.prototype.setItem=old;document.querySelector('.special-catch-continue-v298').click();return {failed,advanced:currentRun.index===index+1,c:JSON.parse(localStorage.getItem(k)).ufonoChallengeV298||null}}finally{Math.random=r;Storage.prototype.setItem=old}}""",SAVE)
 check('UFONO failed Continue retries exactly one advance',ack=={'failed':True,'advanced':True,'c':None})
 quest('peep')
 page.evaluate("""()=>{hubSave.ufonoChallengeV298={version:'24.298',status:'return',createdAt:Date.now(),activeCharacterId:'peep',variant:'blue',shiny:false,game:'memory',gameName:'Memory Match',run:JSON.parse(JSON.stringify(currentRun))};hubSave.inventory['buddy-pon']=2;sessionStorage.setItem('TEST-UFONO-mode','prepare');sessionStorage.removeItem('TEST-UFONO-phase');persistAll()}""")
 page.goto(URL+'/duck-quest/index.html?ufono-return=1',wait_until='domcontentloaded')
 page.get_by_role('button',name='Retry reward').wait_for(state='attached')
 first_ufono=read()
 newer=page.evaluate("""k=>{const raw=localStorage.getItem(k),d=JSON.parse(raw);d.coins+=911;d.newerUfonoTest='preserve';localStorage.setItem(k,JSON.stringify(d));const changed=localStorage.getItem(k);Math.random=()=>0;document.querySelector('#eventChoiceActions button').click();return {raw,unchanged:localStorage.getItem(k)===changed,locked:actionLocked}}""",SAVE)
 check('UFONO first prep fault refuses newer save without reroll',newer['unchanged'] and newer['locked'] and not first_ufono['ufonoChallengeV298'].get('rewardPrepared') and not first_ufono['ufonoChallengeV298'].get('rewardGranted'))
 page.evaluate("""([k,raw])=>{localStorage.setItem(k,raw);document.querySelector('#eventChoiceActions button').click()}""",[SAVE,newer['raw']])
 page.locator('.ufono-result-v298').wait_for(state='attached')
 check('UFONO same-page retry retains original card with opposite RNG',read()['ufonoChallengeV298']['reward']['kind']=='card' and read()['tradingCards']['owned']['r-ufono']==first_ufono.get('tradingCards',{}).get('owned',{}).get('r-ufono',0)+1)
 miss_before=read()
 miss_detail=page.evaluate("""async k=>{const warn=console.warn,r=Math.random,diagnostics=[];console.warn=(...args)=>{diagnostics.push(args.map(String).join(' '));warn.apply(console,args)};try{Math.random=()=>.99;const b=[...document.querySelectorAll('.special-catch-choices-v298 button')].find(b=>b.textContent.includes('Lil Pon')&&!b.textContent.includes('Super')&&!b.textContent.includes('Boss'));const before={disabled:b.disabled,text:b.textContent,qty:hubInventoryQty('buddy-pon')};b.click();await sleep(1250);const c=JSON.parse(localStorage.getItem(k)).ufonoChallengeV298;return {before,attempted:!!c.catchAttempted,prepared:!!c.catchPrepared,diagnostics,buttons:[...document.querySelectorAll('.special-catch-v298 button')].map(b=>({text:b.textContent,disabled:b.disabled}))}}finally{console.warn=warn;Math.random=r}}""",SAVE)
 print('UFONO miss diagnostic',miss_detail,flush=True)
 miss_result=read()
 check('UFONO optional miss spends one Pon with no catch or card',miss_result['ufonoChallengeV298'].get('catchAttempted') and 'slipped out' in miss_result['ufonoChallengeV298'].get('catchResult','') and miss_result['inventory'].get('buddy-pon')==1 and miss_result['buddies']==miss_before['buddies'] and miss_result['tradingCards']==miss_before['tradingCards'])
 if miss_result['ufonoChallengeV298'].get('catchAttempted'):
  page.evaluate("()=>document.querySelector('.special-catch-continue-v298').click()")
 else:
  # Only discard this disposable fixture so later independent cases can run.
  page.evaluate("k=>{const d=JSON.parse(localStorage.getItem(k));delete d.ufonoChallengeV298;localStorage.setItem(k,JSON.stringify(d))}",SAVE)

 # Independently exercise the original shiny catch card mapping, not a new normal UFONO card rule.
 quest('peep')
 page.evaluate("""()=>{hubSave.ufonoChallengeV298={version:'24.298',status:'return',createdAt:Date.now(),activeCharacterId:'peep',variant:'shiny',shiny:true,game:'memory',gameName:'Memory Match',run:JSON.parse(JSON.stringify(currentRun))};hubSave.inventory['buddy-pon']=2;sessionStorage.setItem('TEST-UFONO-mode','none');persistAll()}""")
 page.goto(URL+'/duck-quest/index.html?ufono-return=1',wait_until='domcontentloaded')
 page.locator('.ufono-result-v298').wait_for(state='attached')
 shiny_before=read()
 page.evaluate("""async k=>{const old=Storage.prototype.setItem;try{Storage.prototype.setItem=function(key,v){if(key===k&&JSON.parse(v).ufonoChallengeV298?.catchAttempted)throw Error('TEST shiny UFONO catch commit');return old.call(this,key,v)};[...document.querySelectorAll('.special-catch-choices-v298 button')].find(b=>b.textContent.includes('Lil Pon')&&!b.textContent.includes('Super')&&!b.textContent.includes('Boss')).click();await sleep(1050)}finally{Storage.prototype.setItem=old}}""",SAVE)
 shiny=read()['ufonoChallengeV298'].get('catchPrepared',{})
 print('shiny UFONO receipt',{'prepared':bool(shiny),'keys':list(shiny.get('patch',{}))},flush=True)
 check('shiny UFONO prepares the original catch card without early payout',shiny.get('success') and shiny['patch'].get('tradingCards',{}).get('value',{}).get('owned',{}).get('r-ufono')==shiny_before['tradingCards']['owned']['r-ufono']+1 and read()['tradingCards']==shiny_before['tradingCards'] and read()['inventory']==shiny_before['inventory'])
 page.reload(wait_until='domcontentloaded');page.locator('.ufono-result-v298').wait_for(state='attached')
 check('shiny UFONO reload commits one Pon, buddy and original catch card',bool(shiny) and read()['ufonoChallengeV298'].get('catchAttempted') and read()['tradingCards']==shiny['patch']['tradingCards']['value'] and read()['buddies']==shiny['patch']['buddies']['value'] and read()['inventory']['buddy-pon']==1)
 page.evaluate("()=>document.querySelector('.special-catch-continue-v298').click()")

 # Mystery chest has already selected its non-Mimic outcome before this fault.
 quest('peep')
 before=page.evaluate("""async k=>{const c=hubSave.companions.items.peepers,fx=currentRun.companionFx,r=Math.random,old=Storage.prototype.setItem;c.placement='placed';c.flags.selection={boost:'coin',runId:fx.runId,cycle:fx.cycle};currentRun.plan[0]={type:'mystery-chest'};persistAll();const before=JSON.parse(localStorage.getItem(k));Math.random=()=>.99;try{startEncounter();Storage.prototype.setItem=function(key,v){if(key===k&&JSON.parse(v).duckQuestVictoryV1?.phase==='committed')throw Error('TEST hidden treasure commit');return old.call(this,key,v)};await openPendingChest();return before}finally{Math.random=r;Storage.prototype.setItem=old}}""",SAVE)
 hidden=read().get('duckQuestVictoryV1',{})
 check('hidden treasure chosen and reward prepared without early payout',hidden.get('phase')=='prepared' and hidden.get('chest',{}).get('hiddenTreasure') and read()['coins']==before['coins'])
 if hidden.get('phase')=='prepared':
  page.reload(wait_until='domcontentloaded')
  page.evaluate("""async()=>{const old=generateRewards,r=Math.random;generateRewards=()=>{throw Error('TEST hidden treasure reroll')};Math.random=()=>0;try{await openPendingChest()}finally{generateRewards=old;Math.random=r}}""")
  after=read()
  check('hidden treasure restores original award without battle credit',after.get('duckQuestVictoryV1',{}).get('output')==hidden['output'] and after['coins']==before['coins']+hidden['output']['coins'] and after['duckQuest']['totalBattlesWon']==before['duckQuest']['totalBattlesWon'])
  page.reload(wait_until='domcontentloaded')
  check('hidden treasure committed reload remains result-only',read()['coins']==after['coins'] and page.evaluate("()=>!!pendingChest?.opened"))
  page.evaluate("""async()=>{const r=Math.random;Math.random=()=>.99;try{await openPendingChest()}finally{Math.random=r}}""")
  check('hidden treasure Continue acknowledges exactly one floor','duckQuestVictoryV1' not in read() and page.evaluate("()=>currentRun.index")==1)

 # Genuine recorded fashion judging return; deliberately interrupt reward/capture
 # writes in the actual handlers, not a simulated grant.
 ctx.add_init_script("""(()=>{if(!location.search.includes('sock-gremlin-return=1'))return;const old=Storage.prototype.setItem;Math.random=()=>sessionStorage.getItem('TEST-FASHION-fault')==='done'?.99:0;Storage.prototype.setItem=function(k,v){const c=k==='dd-test:duckHabitHubSave_v1'?JSON.parse(v).sockGremlinChallengeV297:null;if(c&&c.rewardGranted&&sessionStorage.getItem('TEST-FASHION-fault')==='commit'){sessionStorage.setItem('TEST-FASHION-fault','done');throw Error('TEST fashion commit')}return old.call(this,k,v)}})()""")
 for source,shiny in [('sock-gremlin',False),('bownny',True)]:
  quest('peep')
  page.evaluate("""([source,shiny])=>{hubSave.sockGremlinChallengeV297={version:'24.298',status:'judging',createdAt:Date.now(),activeCharacterId:'peep',participantId:'peep',source,variant:shiny?'shiny':'base',shiny,score:3,criteria:[],run:JSON.parse(JSON.stringify(currentRun))};hubSave.inventory['buddy-pon']=2;hubSave.inventory['boss-buddy-pon']=2;sessionStorage.setItem('TEST-FASHION-fault','commit');persistAll()}""",[source,shiny])
  before=read()
  page.goto(URL+'/duck-quest/index.html?sock-gremlin-return=1',wait_until='domcontentloaded')
  page.wait_for_timeout(450)
  prepared=read().get('sockGremlinChallengeV297',{}).get('rewardPrepared',{})
  check(source+' original reward prepared atomically',bool(prepared) and prepared.get('reward',{}).get('coins')==(195 if shiny else 130) and read()['coins']==before['coins'] and read()['inventory']==before['inventory'] and read().get('tradingCards')==before.get('tradingCards'))
  if not prepared:continue
  page.reload(wait_until='domcontentloaded')
  page.locator('.sock-gremlin-judge-v297').wait_for(state='attached')
  after=read()
  check(source+' original clothing EXP candy coins and card committed despite opposite RNG',after['sockGremlinChallengeV297'].get('reward')==prepared['reward'] and after['coins']==before['coins']+prepared['reward']['coins'] and all(after.get(k)==v.get('value') for k,v in prepared['patch'].items() if not v.get('remove')) and after['tradingCards']['owned']['r-'+source]==before.get('tradingCards',{}).get('owned',{}).get('r-'+source,0)+1)
  page.reload(wait_until='domcontentloaded')
  page.locator('.sock-gremlin-judge-v297').wait_for(state='attached')
  check(source+' repeated return does not duplicate reward',read()['coins']==after['coins'] and read()['inventory']==after['inventory'] and read()['tradingCards']==after['tradingCards'])
  page.evaluate("""async ([k,shiny])=>{const old=Storage.prototype.setItem,r=Math.random;Math.random=()=>shiny?0:.99;try{Storage.prototype.setItem=function(key,v){if(key===k&&JSON.parse(v).sockGremlinChallengeV297?.catchAttempted)throw Error('TEST fashion catch commit');return old.call(this,key,v)};const b=[...document.querySelectorAll('.special-catch-choices-v298 button')].find(b=>b.textContent.includes(shiny?'Boss Lil Pon':'Lil Pon')&&(shiny||!b.textContent.includes('Boss')&&!b.textContent.includes('Super')));b.click();await sleep(1250)}finally{Storage.prototype.setItem=old;Math.random=r}}""",[SAVE,shiny])
  caught=read().get('sockGremlinChallengeV297',{}).get('catchPrepared',{})
  check(source+' optional catch outcome prepared with no early debit',bool(caught) and caught.get('success')==shiny and read()['inventory']==after['inventory'] and read().get('buddies')==after.get('buddies') and read()['tradingCards']==after['tradingCards'])
  if not caught:continue
  page.reload(wait_until='domcontentloaded')
  page.locator('.sock-gremlin-judge-v297').wait_for(state='attached')
  result=read()
  pon='boss-buddy-pon' if shiny else 'buddy-pon'
  check(source+' missed or successful catch restores original patch exactly once',result['sockGremlinChallengeV297'].get('catchAttempted') and result['sockGremlinChallengeV297'].get('catchResult')==caught['resultText'] and result['inventory'][pon]==1 and all(result.get(k)==v.get('value') for k,v in caught['patch'].items() if not v.get('remove')) and (shiny or result['tradingCards']==after['tradingCards'] and result.get('buddies')==after.get('buddies')))
  page.reload(wait_until='domcontentloaded')
  page.locator('.sock-gremlin-judge-v297').wait_for(state='attached')
  check(source+' committed catch is result-only',page.locator('.special-catch-choices-v298 button').count()==0 and read()['inventory']==result['inventory'] and read().get('buddies')==result.get('buddies') and read()['tradingCards']==result['tradingCards'])
  ack=page.evaluate("""k=>{const old=Storage.prototype.setItem,r=Math.random;Math.random=()=>.99;const raw=localStorage.getItem(k),index=currentRun.index;try{Storage.prototype.setItem=function(key,v){if(key===k&&!JSON.parse(v).sockGremlinChallengeV297)throw Error('TEST fashion acknowledge');return old.call(this,key,v)};document.querySelector('.special-catch-continue-v298').click();const failed=raw===localStorage.getItem(k)&&currentRun.index===index;Storage.prototype.setItem=old;document.querySelector('.special-catch-continue-v298').click();return {failed,advanced:currentRun.index===index+1,c:JSON.parse(localStorage.getItem(k)).sockGremlinChallengeV297||null}}finally{Math.random=r;Storage.prototype.setItem=old}}""",SAVE)
  check(source+' interrupted Continue advances exactly once',ack=={'failed':True,'advanced':True,'c':None})

 # Paired seeded sampling of the actual final generators (not formula-only).
 quest('peep')
 probabilities=page.evaluate("""()=>{const c=hubSave.companions.items.peepers,fx=currentRun.companionFx,r=Math.random;const area=selectedArea,G=window.DuckieGimmickRare,cd=G.cooldown();c.placement='placed';c.affection=1000;const N=20000;function sample(boost,mode){c.flags.selection={boost,runId:fx.runId,cycle:fx.cycle};const totals={rare:0,rareSingle:0,rareDouble:0,double:0,duplicates:0,protected:{},gimmicks:{}};for(let i=0;i<N;i++){let seed=Math.imul(i+1,0x9e3779b9)>>>0;Math.random=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296};G.setCooldown(0);const e=mode==='endless'?buildEncounterFromPool([],'endless'):makeStageEncounter(['cool-seagull','sea-turtle','catfish','seaunicorn','sea-star','puffer','shrimpie']);if(e.type==='enemy'){if(['porcupin','plushbun'].includes(e.enemyId)){totals.rare++;totals.rareSingle++}}else if(e.type==='double-enemy'){totals.double++;if(new Set(e.enemyIds).size!==e.enemyIds.length)totals.duplicates++;if(e.enemyIds.includes('porcupin')){totals.rare++;totals.rareDouble++}}else if(e.type==='gimmick'){totals.rare++;totals.gimmicks[e.gimmick]=(totals.gimmicks[e.gimmick]||0)+1}else totals.protected[e.type]=(totals.protected[e.type]||0)+1}return totals}try{selectedArea='ocean';return {N,endlessBase:sample('attack','endless'),endlessRare:sample('rare','endless'),stageBase:sample('attack','stage'),stageRare:sample('rare','stage')}}finally{Math.random=r;selectedArea=area;G.setCooldown(cd)}}""")
 print('Paired encounter counts',probabilities,flush=True)
 n=probabilities['N'];base=probabilities['endlessBase'];boost=probabilities['endlessRare']
 check('Endless Rare adds one 20 percentage point budget',abs((boost['rare']-base['rare'])/n-.20)<.015)
 check('Endless rare budget includes Double Trouble proportionally',abs((boost['rareDouble']-base['rareDouble'])/n-.20*.20/.87)<.012)
 check('Endless protected categories and distinct doubles unchanged',base['protected']==boost['protected'] and base['double']==boost['double'] and boost['duplicates']==0 and not boost['gimmicks'])
 base=probabilities['stageBase'];boost=probabilities['stageRare']
 check('Ocean stage Rare adds one shared budget, not per family',abs((boost['rare']-base['rare'])/n-.20)<.025)
 check('Ocean stage Rare leaves protected categories unchanged',base['protected']==boost['protected'] and base['double']==boost['double'])

 # Check current earned boost against real shiny rate and original Mimic half/full.
 hooks=page.evaluate("""()=>{const c=hubSave.companions.items.peepers,fx=currentRun.companionFx;function set(boost){c.flags.selection={boost,runId:fx.runId,cycle:fx.cycle}}set('attack');const baseline=currentShinyRate();set('shiny');const shiny=currentShinyRate();set('mimic');const half=DuckiePeepersMimic.half(),full=DuckiePeepersMimic.full();c.placement='inventory';return {baseline,shiny,half,full,inactive:DuckiePeepersMimic.full(),inactiveShiny:currentShinyRate()}}""")
 check('Shiny current rate adds 20 points; removal restores original rate',abs(hooks['shiny']-hooks['baseline']-.20)<1e-9 and hooks['inactiveShiny']==hooks['baseline'])
 check('Mimic half and full earned bonuses are additive and inactive when removed',hooks['half']==.1 and hooks['full']==.2 and hooks['inactive']==0)

 isolated_probe_save=page.evaluate('k=>localStorage.getItem(k)',SAVE)
 # The prepared checkpoint must not overwrite a newer save from another tab.
 quest('peep')
 conflict=page.evaluate("""async k=>{const c=hubSave.companions.items.peepers;c.placement='placed';const fx=currentRun.companionFx;c.flags.selection={boost:'coin',runId:fx.runId,cycle:fx.cycle};const old=Storage.prototype.setItem,rng=Math.random;try{Math.random=()=>.99;currentRun.plan[currentRun.index]={type:'enemy',enemyId:'strawbunny'};resetDoubleBattleUi();startEnemy('strawbunny',{suppressIntro:true});persistAll();await enemyDefeated();Storage.prototype.setItem=function(key,v){if(key===k&&JSON.parse(v).duckQuestVictoryV1?.phase==='committed')throw Error('TEST final award fault');return old.call(this,key,v)};await openPendingChest();}finally{Storage.prototype.setItem=old;Math.random=rng}
 const d=JSON.parse(localStorage.getItem(k));d.coins+=1234;d.newerTestField='keep';localStorage.setItem(k,JSON.stringify(d));const newer=localStorage.getItem(k);await openPendingChest();return {phase:d.duckQuestVictoryV1?.phase,unchanged:localStorage.getItem(k)===newer,unopened:!pendingChest.opened,enabled:!ui.openChest.disabled}}""",SAVE)
 print('prepared victory conflict diagnostic',conflict,flush=True)
 check('prepared victory retry rejects newer persisted save without overwriting it',conflict=={'phase':'prepared','unchanged':True,'unopened':True,'enabled':True})

 # Restore the disposable pre-conflict fixture only; the conflict assertions above
 # have already verified the intentionally newer save byte-for-byte.
 page.evaluate('([k,raw])=>localStorage.setItem(k,raw)',[SAVE,isolated_probe_save])
 # Actual reveal boundaries in existing encounter handlers, not only hooks.
 for kind,roll in [('rare-chest',.30),('healthy-chest',.25),('gift-box',.40)]:
  quest('peep')
  reveal=page.evaluate("""([kind,roll])=>{const c=hubSave.companions.items.peepers,fx=currentRun.companionFx,r=Math.random;c.placement='placed';c.affection=1000;function trial(boost){c.flags.selection={boost,runId:fx.runId,cycle:fx.cycle};currentRun.plan[0]={type:kind};Math.random=()=>roll;startEncounter();return Boolean(kind==='gift-box'?pendingChest?.revealGiftMimic:pendingChest?.revealMimic)}try{return {base:trial('attack'),boosted:trial('mimic')}}finally{Math.random=r}}""",[kind,roll])
  check(kind+' actual protected reveal boundary shifts by approved points',reveal=={'base':False,'boosted':True})
 # Incubation uses one original roll, shifting only the friendly/non-shiny
 # boundary; retain the two original shiny intervals.
 for roll,boost,want in [(.40,'attack','friendly'),(.40,'mimic','normal'),(.95,'mimic','egg'),(.98,'mimic','shiny')]:
  page.evaluate('([k,raw])=>localStorage.setItem(k,raw)',[SAVE,isolated_probe_save])
  quest('peep')
  egg=page.evaluate("""async ([roll,boost])=>{const c=hubSave.companions.items.peepers,fx=currentRun.companionFx,r=Math.random;c.placement='placed';c.affection=1000;c.flags.selection={boost,runId:fx.runId,cycle:fx.cycle};currentRun.plan[0]={type:'gimmick',gimmick:'rotten-egg'};try{Math.random=()=>.99;startEncounter();const before=hubInventoryQty('shiny-egg');Math.random=()=>roll;[...document.querySelectorAll('.gimmick-actions-v288 button')].find(b=>b.textContent==='Incubate it!').click();await sleep(450);return currentEnemy?.id==='rotten-egg'?(currentEnemy.shiny?'shiny':'normal'):hubInventoryQty('shiny-egg')>before?'egg':'friendly'}finally{Math.random=r}}""",[roll,boost])
  check('actual Strange Egg incubation '+str(roll)+' '+boost+' preserves expected '+want,egg==want)
  if read().get('duckQuestGimmickRewardV1'):
   page.evaluate("()=>{const r=Math.random;Math.random=()=>.99;try{ui.continueButton.click()}finally{Math.random=r}}")
   check('actual Strange Egg chosen direct result acknowledges once',not read().get('duckQuestGimmickRewardV1'))


 # Direct special rewards: actual button/defeat handlers, not a simulated grant.
 # Take an independent disposable snapshot; each case starts from those same
 # exact data, not a previous result or synthetic prepared receipt.
 DIRECT='duckQuestGimmickRewardV1'
 direct_fixture=isolated_probe_save
 cross_fixture=direct_fixture
 for kind,choice,selector,roll,want in [
  ('pippa','accept','Accept Letter',0,'letter'),
  ('ghost-girl','food:apple','Apple',0,'food'),
  ('artist-friend','supply:yarn','Yarn',0,'paints'),
  ('lucky-cat','gamble','Give 10 Coins',.995,'gamble'),
  ('quackers','pick:0','pond',0,'pond'),
  ('rotten-egg','leave','Leave it!',0,'egg'),
  ('rotten-egg','incubate-shiny-item','Incubate it!',.95,'shiny-egg'),
  ('rotten-egg','incubate-friendly','Incubate it!',.1,'friendly'),
  ('angy-duck','defeat:angy-duck:base','Bring it on!',0,'duck'),
  ('lucky-cat','defeat:lucky-cat:base','Battle!',0,'battle-coins'),
  ('rotten-egg','defeat:rotten-egg:base','Incubate it!',0,'battle-egg')
 ]:
  page.evaluate('([k,raw])=>localStorage.setItem(k,raw)',[SAVE,direct_fixture])
  quest('peep')
  before=page.evaluate("""([k,kind])=>{const r=Math.random;Math.random=()=>kind==='angy-duck'||kind==='lucky-cat'?.01:.99;try{hubSave.coins=10000;hubSave.inventory.apple=3;hubSave.inventory.yarn=3;hubSave.companions.items.peepers.placement='inventory';currentRun.plan[0]={type:'gimmick',gimmick:kind};persistAll();startEncounter();return JSON.parse(localStorage.getItem(k))}finally{Math.random=r}}""",[SAVE,kind])
  page.evaluate("""async ([k,kind,choice,selector,roll])=>{const r=Math.random,old=Storage.prototype.setItem;try{
    if(choice.startsWith('defeat:')){Math.random=()=>kind==='rotten-egg'?.7:.99;[...document.querySelectorAll('.gimmick-actions-v288 button')].find(b=>b.textContent===selector).click();}
    const before=localStorage.getItem(k);const errors=[];Math.random=()=>roll;
    Storage.prototype.setItem=function(key,v){if(key===k){const d=JSON.parse(v);if(d.duckQuestGimmickRewardV1?.phase==='committed'||(!d.duckQuestGimmickRewardV1&&v!==before))throw Error('TEST direct award commit')}return old.call(this,key,v)};
    if(choice.startsWith('defeat:'))await enemyDefeated();
    else {const b=selector==='pond'?document.querySelector('.quack-pond-v356 button'):[...document.querySelectorAll('.gimmick-actions-v288 button')].find(b=>b.textContent.trim()===selector||b.textContent.trim().startsWith(selector+'×'));if(!b)throw Error('TEST direct action missing '+selector);b.click();await sleep(200);}
  }catch(e){console.warn('TEST legacy direct reward',e)}finally{Storage.prototype.setItem=old;Math.random=r}}""",[SAVE,kind,choice,selector,roll])
  receipt=read().get(DIRECT,{})
  print('direct receipt',kind,choice,receipt.get('phase'),receipt.get('choice'),list(receipt.get('patch',{})),'prior direct',bool(before.get(DIRECT)),'prior ordinary',bool(before.get('duckQuestVictoryV1')),flush=True)
  check(kind+' '+choice+' prepared original reward without early payout',receipt.get('phase')=='prepared' and receipt.get('choice')==choice and all(read().get(k)==before.get(k) for k in ['coins','inventory','tradingCards','gimmicksV288','buddies','buddyBoxV265','duckCollectionCounts']))
  if receipt.get('phase')!='prepared':continue
  outcome=receipt['outcome']['message'];patch=receipt['patch']
  original={'letter':lambda:patch['inventory']['value'].get('love-letter-peep',0)==before['inventory'].get('love-letter-peep',0)+1,
   'food':lambda:patch['inventory']['value']['apple']==2 and patch['inventory']['value'].get('bread-loaf',0)==before['inventory'].get('bread-loaf',0)+1,
   'paints':lambda:patch['inventory']['value']['yarn']==2 and patch['inventory']['value'].get('red-paint',0)==before['inventory'].get('red-paint',0)+3,
   'gamble':lambda:patch['coins']['value']==10990 and '1,000' in outcome,
   'pond':lambda:patch['coins']['value']==10075 and '75 Pink Coins' in outcome,
   'egg':lambda:patch['inventory']['value'].get('common-egg',0)==before['inventory'].get('common-egg',0)+1,
   'shiny-egg':lambda:patch['inventory']['value'].get('shiny-egg',0)==before['inventory'].get('shiny-egg',0)+1,
   'friendly':lambda:'buddies' in patch and 'hatched instantly' in outcome,
   'duck':lambda:patch['duckCollectionCounts']['value'].get('standard-duck',0)==before.get('duckCollectionCounts',{}).get('standard-duck',0)+1,
   'battle-coins':lambda:patch['coins']['value']==10020,
   'battle-egg':lambda:patch['inventory']['value'].get('common-egg',0)==before['inventory'].get('common-egg',0)+1}
  try:valid=original[want]()
  except (KeyError,TypeError):valid=False
  check(kind+' '+choice+' retains the original selected reward mechanics',valid)
  page.reload(wait_until='domcontentloaded');page.wait_for_timeout(350)
  after=read()
  check(kind+' '+choice+' reload commits exact original patch',after.get(DIRECT,{}).get('phase')=='committed' and after.get(DIRECT,{}).get('outcome')==receipt['outcome'] and all((k not in after if v.get('remove') else after.get(k)==v.get('value')) for k,v in patch.items()))
  if after.get(DIRECT,{}).get('phase')!='committed':continue
  page.reload(wait_until='domcontentloaded');page.wait_for_timeout(350)
  check(kind+' '+choice+' committed reload cannot replay or reselect',all(read().get(k)==after.get(k) for k in patch) and page.evaluate("()=>!ui.postFloorActions.classList.contains('hidden')&&!document.querySelector('#gimmickMenuV288')"))
  ack=page.evaluate("""k=>{const r=Math.random,old=Storage.prototype.setItem,raw=localStorage.getItem(k),index=currentRun.index;Math.random=()=>.99;try{Storage.prototype.setItem=function(key,v){if(key===k&&!JSON.parse(v).duckQuestGimmickRewardV1)throw Error('TEST direct acknowledge');return old.call(this,key,v)};ui.continueButton.click();const failed=localStorage.getItem(k)===raw&&currentRun.index===index;Storage.prototype.setItem=old;ui.continueButton.click();return {failed,advanced:currentRun.index===index+1,cleared:!JSON.parse(localStorage.getItem(k)).duckQuestGimmickRewardV1}}finally{Storage.prototype.setItem=old;Math.random=r}}""",SAVE)
  check(kind+' '+choice+' failed Continue refuses advance and retry clears receipt',ack=={'failed':True,'advanced':True,'cleared':True})
  if want=='friendly' and ack['cleared']:cross_fixture=page.evaluate('k=>localStorage.getItem(k)',SAVE)
 # Remaining alternate selected direct rewards, isolated from the earlier cases.
 for mode in ['golden-new','golden-owned','recolor-coins','recolor-paint','shiny-egg-defeat','shiny-cat-defeat','shiny-duck-defeat']:
  page.evaluate('([k,raw])=>localStorage.setItem(k,raw)',[SAVE,direct_fixture])
  quest('momoko' if mode=='golden-owned' else 'peep')
  setup=page.evaluate("""([k,mode])=>{const r=Math.random;try{
    hubSave.coins=10000;hubSave.companions.items.peepers.placement='inventory';
    const TC=DuckieTradingCards,t=TC.ensureState(hubSave);let choice,oldKey,targetKey,paint,instanceId;
    if(mode.startsWith('golden')){if(mode==='golden-new')delete t.owned['r-gimmick-quackers'];else t.owned['r-gimmick-quackers']=1;
      currentRun.plan[0]={type:'gimmick',gimmick:'quackers'};Math.random=()=>0;choice='pick:0';
    }else if(mode.startsWith('recolor')){
      // One valid disposable instance with both the aggregate and individual
      // equipped slot, plus a nickname/level that must survive recoloring.
      const target=BUDDY_CATALOG.find(e=>!e.shiny&&!e.boss&&['blue','pink','red','mint','green','purple'].includes(e.variantId)&&BUDDY_CATALOG.some(x=>x.enemyId===e.enemyId&&x.variantId==='base'&&!x.shiny));
      const origin=BUDDY_CATALOG.find(e=>e.enemyId===target.enemyId&&e.variantId==='base'&&!e.shiny);
      oldKey=origin.key;targetKey=target.key;paint=target.variantId+'-paint';instanceId='TEST-recolor-instance';
      ensureBuddySave();const record={...origin,quantity:1,capturedAt:123};
      hubSave.buddies.collection={[oldKey]:record};hubSave.buddies.equippedByCharacter.peep=[oldKey,null,null,null,null,null];
      hubSave.buddyBoxV265={version:1,entries:[{...record,id:instanceId,level:17,nickname:'TEST Buddy',gender:'female',favorite:true,locked:false}],equippedInstanceByCharacter:{peep:[instanceId,null,null,null,null,null]}};
      hubSave.inventory[paint]=2;window.DUCKIE_BUDDY_BOX_V265.ensure();currentRun.plan[0]={type:'gimmick',gimmick:'artist-friend'};Math.random=()=>0;choice=mode+':'+instanceId+':'+targetKey;
    }else{
      const kind=mode==='shiny-egg-defeat'?'rotten-egg':mode==='shiny-cat-defeat'?'lucky-cat':'angy-duck';
      currentRun.plan[0]={type:'gimmick',gimmick:kind};Math.random=()=>0;choice='defeat:'+kind+':shiny';
    }
    persistAll();startEncounter();
    if(mode.startsWith('recolor')){
      document.querySelector('.gimmick-item-grid-v288 button').click();
      const row=[...document.querySelectorAll('.gimmick-recolor-row-v288')].find(e=>e.querySelector('small').textContent.startsWith(paint.replace('-paint','')+' ·'));
      if(!row)throw Error('TEST missing recolor target '+targetKey);
      window.TESTAlternateButton=[...row.querySelectorAll('button')].find(b=>mode==='recolor-coins'?b.textContent==='75 Pink Coins':b.textContent.startsWith('Use '));
    }else if(mode.startsWith('golden'))window.TESTAlternateButton=document.querySelector('[aria-label="Pick the golden duck"]');
    else{Math.random=()=>mode==='shiny-egg-defeat'?.98:.99;const label=mode==='shiny-egg-defeat'?'Incubate it!':mode==='shiny-cat-defeat'?'Battle!':'Bring it on!';
      [...document.querySelectorAll('.gimmick-actions-v288 button')].find(b=>b.textContent===label).click();}
    return {before:JSON.parse(localStorage.getItem(k)),choice,oldKey,targetKey,paint,instanceId,shiny:!!currentEnemy?.shiny,button:!!window.TESTAlternateButton};
  }finally{Math.random=r}}""",[SAVE,mode])
  before=setup['before']
  page.evaluate("""async ([k,mode])=>{const r=Math.random,old=Storage.prototype.setItem,raw=localStorage.getItem(k);try{Math.random=()=>0;
    Storage.prototype.setItem=function(key,v){if(key===k){const d=JSON.parse(v);if(d.duckQuestGimmickRewardV1?.phase==='committed'||(!d.duckQuestGimmickRewardV1&&v!==raw))throw Error('TEST alternate award commit')}return old.call(this,key,v)};
    if(mode.startsWith('shiny'))await enemyDefeated();else window.TESTAlternateButton.click();
    await sleep(150);
  }finally{Storage.prototype.setItem=old;Math.random=r}}""",[SAVE,mode])
  receipt=read().get(DIRECT,{})
  check(mode+' prepared selected reward without early payout',receipt.get('phase')=='prepared' and receipt.get('choice')==setup['choice'] and all(read().get(k)==before.get(k) for k in ['coins','inventory','tradingCards','buddies','buddyBoxV265','duckCollectionCounts']))
  if receipt.get('phase')!='prepared':continue
  patch=receipt['patch'];outcome=receipt['outcome']['message'];valid=False
  if mode.startswith('golden'):
   card='r-gimmick-quackers';cards=patch.get('tradingCards',{}).get('value',{});prev=before['tradingCards']
   valid=patch.get('coins',{}).get('value')==10150 and (cards.get('owned',{}).get(card,0)==1 and 'NEW Rare Quackers Card' in outcome if mode=='golden-new' else cards.get('owned',{}).get(card,0)==1 and cards.get('unopenedPacks',0)==prev.get('unopenedPacks',0)+1 and '1 Card Pack' in outcome)
  elif mode.startswith('recolor'):
   box=patch.get('buddyBoxV265',{}).get('value',{});buddies=patch.get('buddies',{}).get('value',{});entries=box.get('entries',[]);new=setup['targetKey'];old=setup['oldKey'];iid=setup['instanceId']
   valid=(len(entries)==1 and entries[0]['key']==new and entries[0]['id']==iid and entries[0]['level']==17 and entries[0]['nickname']=='TEST Buddy' and old not in buddies.get('collection',{}) and buddies.get('collection',{}).get(new,{}).get('quantity')==1 and buddies.get('equippedByCharacter',{}).get('peep',[None])[0]==new and box.get('equippedInstanceByCharacter',{}).get('peep',[None])[0]==iid and (patch.get('coins',{}).get('value')==9925 if mode=='recolor-coins' else patch.get('inventory',{}).get('value',{}).get(setup['paint'])==1))
  else:
   valid=setup['shiny'] and (patch.get('inventory',{}).get('value',{}).get('shiny-egg',0)==before['inventory'].get('shiny-egg',0)+1 if mode=='shiny-egg-defeat' else patch.get('coins',{}).get('value')==10020 if mode=='shiny-cat-defeat' else patch.get('duckCollectionCounts',{}).get('value',{}).get('standard-duck',0)==before.get('duckCollectionCounts',{}).get('standard-duck',0)+1)
  check(mode+' original selected reward and identity',valid)
  page.reload(wait_until='domcontentloaded');page.wait_for_timeout(350);after=read()
  if after.get(DIRECT,{}).get('phase')!='committed':
   expected=__import__('json').loads(receipt['base'])
   changed=[k for k in set(after)|set(expected) if k!=DIRECT and after.get(k)!=expected.get(k)]
   print('alternate recovery diagnostic',mode,after.get(DIRECT,{}).get('phase'),changed,flush=True)
   for k in changed:
    if isinstance(after.get(k),dict) and isinstance(expected.get(k),dict):
     print('changed nested fields',k,[x for x in set(after[k])|set(expected[k]) if after[k].get(x)!=expected[k].get(x)],flush=True)
  check(mode+' exact reload commit and no additional payout',after.get(DIRECT,{}).get('phase')=='committed' and after.get(DIRECT,{}).get('outcome')==receipt['outcome'] and all(k not in after if v.get('remove') else after.get(k)==v.get('value') for k,v in patch.items()))
  if after.get(DIRECT,{}).get('phase')!='committed':continue
  page.reload(wait_until='domcontentloaded');page.wait_for_timeout(350)
  check(mode+' committed reload does not replay',all(read().get(k)==after.get(k) for k in patch))
  page.evaluate("()=>{const r=Math.random;Math.random=()=>.99;try{ui.continueButton.click()}finally{Math.random=r}}")
  check(mode+' Continue acknowledges once',not read().get(DIRECT))
 # Actual plan wrapper order, including both late shared-family overwrites.
 # Force only the selected boost as a fixture, not the generator or its RNG.
 page.evaluate('([k,raw])=>localStorage.setItem(k,raw)',[SAVE,direct_fixture])
 quest('peep')
 plan_results=page.evaluate("""()=>{const A=DuckieCompanionAbilities,G=DuckieGimmickRare,c=hubSave.companions.items.peepers,fx=currentRun.companionFx,original=A.selectBoost,r=Math.random,area=selectedArea,cd=G.cooldown();const N=12000;const result={};c.placement='placed';c.affection=1000;function sample(areaId,boost,blocked,wonder){selectedArea=areaId;A.selectBoost=()=>boost;c.flags.selection={boost,runId:fx.runId,cycle:fx.cycle};const charms=charmState();charms.owned['wonder-rose-gold']=true;charms.equippedByCharacter.peep=wonder?['wonder-rose-gold']:[];let count={rare:0,types:{},gimmicks:{},duplicates:0,bosses:0};for(let i=0;i<N;i++){let seed=Math.imul(i+1,0x9e3779b9)>>>0;Math.random=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296};G.setCooldown(blocked?4:0);const plan=makeEncounterPlan(1,areaId),e=plan[0];count.types[e.type]=(count.types[e.type]||0)+1;if(e.type==='enemy'&&['porcupin','plushbun'].includes(e.enemyId)||e.type==='gimmick')count.rare++;if(e.type==='gimmick')count.gimmicks[e.gimmick]=(count.gimmicks[e.gimmick]||0)+1;if(e.type==='double-enemy'&&new Set(e.enemyIds).size!==e.enemyIds.length)count.duplicates++;if(plan[3]?.type==='boss')count.bosses++;}return count;}try{for(const id of ['meadow','ocean','candy','cloud','city','spooky']){result[id]={base:sample(id,'attack',false,false),boost:sample(id,'rare',false,false)};}result.cooldown={base:sample('city','attack',true,false),boost:sample('city','rare',true,false)};result.wonder={base:sample('candy','attack',false,true),boost:sample('candy','rare',false,true)};return {N,result};}finally{A.selectBoost=original;Math.random=r;selectedArea=area;G.setCooldown(cd)}}""")
 print('actual area plan samples',plan_results,flush=True)
 for area,counts in plan_results['result'].items():
  base,boost=counts['base'],counts['boost'];n=plan_results['N']
  check(area+' actual first-stage rare budget within 2.5 points of approved +20',abs((boost['rare']-base['rare'])/n-.20)<.025)
  check(area+' mandatory boss and protected categories remain unchanged',base['bosses']==boost['bosses']==n and base['duplicates']==boost['duplicates']==0 and all(abs(base['types'].get(k,0)-boost['types'].get(k,0))/n<.012 for k in set(base['types'])|set(boost['types']) if k not in ['enemy','gimmick']))
  if area=='cooldown':check('active cooldown excludes rare gimmicks from first-stage bonus',not base['gimmicks'] and not boost['gimmicks'])

 # Independent preparation failure and newer-save guard for an actual Pippa action.
 page.evaluate('([k,raw])=>localStorage.setItem(k,raw)',[SAVE,direct_fixture])
 quest('peep')
 pippa=page.evaluate("""async k=>{const r=Math.random,old=Storage.prototype.setItem;Math.random=()=>.99;try{hubSave.companions.items.peepers.placement='inventory';currentRun.plan[0]={type:'gimmick',gimmick:'pippa'};persistAll();startEncounter();const initial=localStorage.getItem(k);Math.random=()=>0;Storage.prototype.setItem=function(key,v){if(key===k&&JSON.parse(v).duckQuestGimmickRewardV1?.phase==='prepared')throw Error('TEST first direct prepare');return old.call(this,key,v)};[...document.querySelectorAll('.gimmick-actions-v288 button')].find(b=>b.textContent==='Accept Letter').click();const unchanged=localStorage.getItem(k)===initial;Storage.prototype.setItem=old;const d=JSON.parse(initial);d.coins+=4321;d.directNewerTest='keep';localStorage.setItem(k,JSON.stringify(d));const newer=localStorage.getItem(k);Math.random=()=>.99;[...ui.eventChoiceActions.querySelectorAll('button')].find(b=>b.textContent==='Retry reward')?.click();const protectedSave=localStorage.getItem(k)===newer;localStorage.setItem(k,initial);[...ui.eventChoiceActions.querySelectorAll('button')].find(b=>b.textContent==='Retry reward')?.click();const after=JSON.parse(localStorage.getItem(k));return {unchanged,protectedSave,phase:after.duckQuestGimmickRewardV1?.phase,letter:after.inventory['love-letter-peep']-(JSON.parse(initial).inventory['love-letter-peep']||0),card:(after.tradingCards?.owned?.['r-gimmick-pippa']||0)-(JSON.parse(initial).tradingCards?.owned?.['r-gimmick-pippa']||0)}}finally{Math.random=r;Storage.prototype.setItem=old}}""",SAVE)
 print('first direct prepare conflict',pippa,flush=True)
 check('Pippa first preparation failure preserves selected card across conflict and opposite RNG',pippa=={'unchanged':True,'protectedSave':True,'phase':'committed','letter':1,'card':1})

 # Original cross-fixture anomaly: independent ordinary victory after the direct
 # reward state, with warning causes captured, not just a write-count fault.
 page.evaluate('([k,raw])=>localStorage.setItem(k,raw)',[SAVE,cross_fixture])
 quest('peep')
 cross=page.evaluate("""async k=>{const r=Math.random,old=Storage.prototype.setItem,warn=console.warn,diagnostics=[];console.warn=(...args)=>{diagnostics.push(args.map(x=>String(x?.cause||x)).join(' '));warn.apply(console,args)};try{Math.random=()=>.99;const c=hubSave.companions.items.peepers,fx=currentRun.companionFx;c.placement='placed';c.flags.selection={boost:'coin',runId:fx.runId,cycle:fx.cycle};currentRun.plan[0]={type:'enemy',enemyId:'strawbunny'};resetDoubleBattleUi();startEnemy('strawbunny',{suppressIntro:true});persistAll();await enemyDefeated();Storage.prototype.setItem=function(key,v){if(key===k&&JSON.parse(v).duckQuestVictoryV1?.phase==='committed')throw Error('TEST cross award commit');return old.call(this,key,v)};await openPendingChest();Storage.prototype.setItem=old;const data=JSON.parse(localStorage.getItem(k));data.coins+=123;data.crossFixtureNewer='keep';localStorage.setItem(k,JSON.stringify(data));const newer=localStorage.getItem(k);await openPendingChest();return {phase:data.duckQuestVictoryV1?.phase,unchanged:localStorage.getItem(k)===newer,unopened:!pendingChest?.opened,diagnostics}}finally{Math.random=r;Storage.prototype.setItem=old;console.warn=warn}}""",SAVE)
 print('cross-fixture direct then ordinary conflict',cross,flush=True)
 check('independent ordinary conflict after direct fixture preserves newer save',cross['unchanged'] and cross['unopened'] and cross['phase']=='prepared')
 page.evaluate('([k,raw])=>localStorage.setItem(k,raw)',[SAVE,direct_fixture])
 quest('peep')
 # Actual wardrobe pool eligibility via the production compatibility helper.
 wardrobe=page.evaluate("""()=>{const G=DuckieGimmickRare,S=DuckieSockFashionShared,r=Math.random;const before=JSON.parse(JSON.stringify(hubSave));const cd=G.cooldown();function pool(){const seen={};for(let i=0;i<100;i++){Math.random=()=>i/100;const e=G.roll();seen[e.gimmick]=(seen[e.gimmick]||0)+1;}return Object.keys(seen).sort()}try{hubSave.universalClothingV311={copies:{}};for(const id of Object.keys(hubSave.inventory))if(id.startsWith('uclothes-'))delete hubSave.inventory[id];const unavailable=S.achievable(hubSave,'peep'),without=pool();hubSave.universalClothingV311={copies:{glasses:[{id:'TEST-glasses',familyId:'glasses'}]}};hubSave.inventory['uclothes-r-bow']=1;const available=S.achievable(hubSave,'peep'),withWardrobe=pool();return {unavailable,without,available,withWardrobe}}finally{for(const k of Object.keys(hubSave))delete hubSave[k];Object.assign(hubSave,before);hubSave.duckQuest=questSave;Math.random=r;G.setCooldown(cd)}}""")
 check('actual gimmick selector excludes unavailable fashion and includes both eligible wanderers',not wardrobe['unavailable'] and wardrobe['available'] and len(wardrobe['without'])==8 and len(wardrobe['withWardrobe'])==10 and {'sock-gremlin','bownny'}==set(wardrobe['withWardrobe'])-set(wardrobe['without']))
 # Equipped real Shimmer tiers are retained under the additive Shiny Boost.
 shimmer=page.evaluate("""()=>{const c=hubSave.companions.items.peepers,fx=currentRun.companionFx;c.placement='placed';c.affection=1000;const rows=[];for(const id of ['shimmer-bronze','shimmer-silver','shimmer-gold','shimmer-rose-gold']){const state=charmState();state.owned[id]=true;state.equippedByCharacter.peep=[id];c.flags.selection={boost:'attack',runId:fx.runId,cycle:fx.cycle};const base=currentShinyRate();c.flags.selection.boost='shiny';rows.push([base,currentShinyRate()]);}return rows}""")
 print('actual shimmer rates',shimmer,flush=True)
 check('all four actual Shimmer charm tiers retain original rate plus 20 points',all(abs(a-base)<1e-9 and abs(b-base-.20)<1e-9 for (a,b),base in zip(shimmer,[1/400,1/300,1/200,1/100])))

 assert read()['testSentinel']=='preserve' and page.evaluate('k=>localStorage.getItem(k)',LIVE)=='TEST-LIVE-SENTINEL'
 assert not errors,errors
 ctx.close()
 # Pre-release audit on real Git objects: sparse checkout excludes media, but
 # the checked-out commit's tree and blobs remain authoritative.
 import subprocess,json,re,mimetypes,urllib.parse
 from html.parser import HTMLParser
 def git_bytes(*args):
  return subprocess.check_output(['git','-C',str(ROOT),*args])
 paths=set(git_bytes('ls-tree','-r','--name-only','HEAD').decode().splitlines())
 def exact_bytes(path):
  assert path in paths,path
  f=ROOT/path
  return f.read_bytes() if f.is_file() else git_bytes('show','HEAD:'+path)
 worker=exact_bytes('sw.js').decode()
 shell=json.loads(re.search(r'const ESSENTIAL_SHELL=(\[[\s\S]*?\]);',worker)[1])
 shell_paths={urllib.parse.unquote(urllib.parse.urlsplit(u).path.removeprefix('./')) for u in shell}
 missing=sorted(shell_paths-paths)
 print('PWA shell paths',len(shell_paths),'missing',missing,flush=True)
 check('all service worker precache paths exist with exact case',not missing)
 class Resources(HTMLParser):
  def __init__(self):super().__init__();self.urls=[]
  def handle_starttag(self,tag,attrs):
   a=dict(attrs);u=a.get('src') if tag=='script' else a.get('href') if tag=='link' and a.get('rel') in ['stylesheet','manifest'] else None
   if u and not urllib.parse.urlsplit(u).netloc and not urllib.parse.urlsplit(u).scheme:self.urls.append(u)
 gaps=[]
 for path in sorted(p for p in shell_paths if p.endswith('.html') and p in paths):
  parser=Resources();parser.feed(exact_bytes(path).decode())
  for u in parser.urls:
   resolved='./'+urllib.parse.urljoin('https://test.invalid/'+path,u).removeprefix('https://test.invalid/')
   if resolved not in shell:gaps.append((path,resolved))
 print('PWA unprecached document resources',gaps,flush=True)
 check('all precached HTML script CSS and manifest query keys match the shell',not gaps)
 manifest=json.loads(exact_bytes('manifest.webmanifest'))
 build=json.loads(exact_bytes('version.json'))['version'];html=exact_bytes('index.html').decode()
 check('PWA TEST manifest scope and build/version/cache/registration agree',manifest['scope']=='./' and manifest['id']=='./' and manifest['start_url']=='./?appVersion='+build and 'TEST' in manifest['name'] and 'content="'+build+'"' in html and 'DUCK_HUB_BUILD = "'+build+'"' in html and 'sw.js?v='+build in html and "'dd-test-app-"+build+"'" in worker and "'dd-test-media-"+build+"'" in worker)
 # Exact active paths for all twelve companion frames, all six reunion
 # expressions and two parent ducks, five outfit files and manifest icons.
 companion_names=['Para-Para.png','Para-para-bounce.png','Nemu-Nemu.png','Nemu-nemu-bounce.png','Renji.png','Renji-neutral.png','Mimori.png','Mimori-laugh.png','Mushi.png','Mushi-pout.png','Peeper.png','Peepers-squish.png']
 originals=['assets/companions/'+n for n in companion_names]
 originals += ['duck-quest/assets/love-interests/'+name.lower()+'/'+name+'-'+frame+'.png' for name in ['Minako','Osamu'] for frame in ['idle-1','idle-2','happy','duck']]
 outfit_names=['Momoko-Minako-outfit-hairpin.png','Momoko-Minako-outfit-sandals.png','Momoko-Minako-outfit-yukata.png','Momoko-outfit-Osamu-shorts.png','Momoko-outfit-Osamu-sweater.png']
 originals += ['assets/momoko/'+name for name in outfit_names]
 originals += [x['src'] for x in manifest['icons']]
 missing_art=sorted(set(originals)-paths);print('Update 1 exact art paths',originals,'missing',missing_art,flush=True)
 check('all 28 Update 1 original art and PWA icon paths exist',len(originals)==28 and not missing_art)
 # Serve exact candidate bytes beneath a realistic app scope; no deployment.
 # Use Git blobs for sparse-omitted resources, never placeholder media.
 scope='/duck-habit-hub-test/'
 class Scoped(http.server.BaseHTTPRequestHandler):
  def log_message(self,*args):pass
  def do_GET(self):
   target=urllib.parse.unquote(urllib.parse.urlsplit(self.path).path)
   if target=='/fixture.html':
    body=b'<!doctype html><title>Disposable TEST fixture</title>';mime='text/html'
   elif target.startswith(scope):
    path=target[len(scope):]
    if not path or path.endswith('/'):path+='index.html'
    if path not in paths:self.send_error(404);return
    try:body=exact_bytes(path)
    except (OSError,subprocess.CalledProcessError):self.send_error(500);return
    mime='application/manifest+json' if path.endswith('.webmanifest') else mimetypes.guess_type(path)[0] or 'application/octet-stream'
   else:self.send_error(404);return
   self.send_response(200);self.send_header('Content-Type',mime);self.send_header('Content-Length',str(len(body)));self.end_headers()
   try:self.wfile.write(body)
   except (BrokenPipeError,ConnectionResetError):pass
 pwa_server=http.server.ThreadingHTTPServer(('127.0.0.1',0),Scoped)
 threading.Thread(target=pwa_server.serve_forever,daemon=True).start()
 origin=f'http://127.0.0.1:{pwa_server.server_port}';base=origin+scope
 pwa=browser.new_context(viewport={'width':390,'height':844},service_workers='allow',is_mobile=True,has_touch=True)
 pwa.route('**/*',lambda r:r.continue_() if r.request.url.startswith(origin+'/') else r.abort())
 tab=pwa.new_page();tab.set_default_timeout(20000)
 pwa_errors=[];tab.on('pageerror',lambda e:pwa_errors.append(str(e)))
 try:
  tab.goto(origin+'/fixture.html',wait_until='domcontentloaded')
  tab.evaluate("""async ([test,live,raw])=>{localStorage.setItem(test,raw);localStorage.setItem(live,'TEST-LIVE-PWA');for(const n of ['dd-test-app-old-fixture','dd-test-media-old-fixture','duck-habit-hub-app-live-fixture','duck-habit-hub-media-live-fixture']){const c=await caches.open(n);await c.put('/fixture.html',new Response(n))}}""",[SAVE,LIVE,direct_fixture])
  tab.goto(base+'index.html',wait_until='domcontentloaded')
  tab.wait_for_function("()=>Boolean(navigator.serviceWorker.controller)",timeout=90000)
  tab.wait_for_function("()=>!!window.DuckieCompanions&&!!document.querySelector('#companionPaw')",timeout=30000)
  cache=tab.evaluate("""async ([build,urls])=>{const n=await caches.keys(),app=await caches.open('dd-test-app-'+build),entries=await app.keys();return {names:n,missing:urls.filter(u=>!entries.some(r=>r.url===new URL(u,location.href).href)),live:await (await (await caches.open('duck-habit-hub-app-live-fixture')).match('/fixture.html')).text(),scope:(await navigator.serviceWorker.ready).scope}}""",[build,shell])
  print('actual worker activation',cache,flush=True)
  check('real worker installs complete exact shell and claims only TEST scope',not cache['missing'] and cache['scope']==base)
  check('real worker removes only old TEST caches and preserves live cache and save',not any(n.endswith('old-fixture') for n in cache['names']) and 'duck-habit-hub-media-live-fixture' in cache['names'] and cache['live']=='duck-habit-hub-app-live-fixture' and tab.evaluate('k=>localStorage.getItem(k)',LIVE)=='TEST-LIVE-PWA')
  # New companion frames must already be in the TEST media cache before
  # any companion detail view has been opened, and match the Git blobs.
  new_art=['assets/companions/'+name for name in ['Fuwa-Fuwa.png','Fuwa-Fuwa-wink.png','Pep-idle-1.png','Pep-squish.png']]
  import hashlib
  expected_art={name:hashlib.sha256(exact_bytes(name)).hexdigest() for name in new_art}
  cached_art=tab.evaluate("""async ([build,paths])=>{const c=await caches.open('dd-test-media-'+build),out={};for(const path of paths){const r=await c.match(new URL(path,location.href));out[path]=r?Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',await r.arrayBuffer())),v=>v.toString(16).padStart(2,'0')).join(''):null}return out}""",[build,new_art])
  check('all four exact new companion art files are precached before first use',cached_art==expected_art)
  images=tab.evaluate("""async paths=>await Promise.all(paths.map(async path=>{const im=new Image();im.src=new URL(path,location.href).href;try{await im.decode();return [path,im.naturalWidth,im.naturalHeight]}catch(e){return [path,0,0]}}))""",originals)
  print('actual original asset decode',images,flush=True)
  check('all 28 original artwork and icon files decode in Chromium',len(images)==28 and all(w>0 and h>0 for _,w,h in images))
  check('manifest icon decoded dimensions match declaration',all(next((w==int(icon['sizes'].split('x')[0]) and h==int(icon['sizes'].split('x')[1]) for path,w,h in images if path==icon['src']),False) for icon in manifest['icons']))
  for width in [320,390,420]:
   tab.set_viewport_size({'width':width,'height':844})
   responsive=tab.evaluate("""()=>{const p=document.querySelector('#companionPaw'),r=p?.getBoundingClientRect();return {width:innerWidth,doc:document.documentElement.scrollWidth,paw:!!p,css:getComputedStyle(p).position,display:getComputedStyle(p).display}}""")
   print('actual CSS viewport',width,responsive,flush=True)
   check('real Hub CSS loads at '+str(width)+' CSS px with companion control present',responsive['paw'] and responsive['width']>0 and responsive['css']!='static')
  # Phone report: Peep's visible feet should share Peepers' resting baseline.
  # Compare decoded art, not the canvas box or a hard-coded viewport offset.
  old=tab.evaluate("""()=>{const C=DuckieCompanions, prior={oc:save.selectedCharacter,unlocked:[...save.unlockedCharacters],shoes:getCharacterOutfit('peep').shoes,place:C.get(save,'peepers').placement};save.unlockedCharacters=Object.keys(CHARACTERS);save.selectedCharacter='peep';getCharacterOutfit('peep').shoes='shoes-loafer';C.unlock(save,'peepers');C.setPlacement(save,'peepers','placed');renderPeep();DuckieCompanionHome.sync();return prior}""")
  tab.locator('button[aria-label="Pet Peepers"]').wait_for(state='attached',timeout=15000)
  floor_probe="""()=>{function bottom(im){const w=im.naturalWidth,h=im.naturalHeight;if(!im.complete||!w||!h)return null;const c=document.createElement('canvas');c.width=w;c.height=h;const x=c.getContext('2d');x.drawImage(im,0,0);const d=x.getImageData(0,0,w,h).data;let end=0;outer:for(let y=h-1;y>=0;y--)for(let i=0;i<w;i++)if(d[(y*w+i)*4+3]>20){end=y+1;break outer}const r=im.getBoundingClientRect();const cs=getComputedStyle(im),paint=cs.objectFit==='fill'?r.height:Math.min(r.height,r.width*h/w),pos=parseFloat(cs.objectPosition.split(' ')[1])/100;return r.top+(r.height-paint)*(Number.isFinite(pos)?pos:.5)+end/h*paint}const wrap=document.querySelector('#peepWrap'),ids=getCharacterCloset(save.selectedCharacter).find(g=>g.id==='shoes').options,p=[...wrap.querySelectorAll('#peepLayers img[data-asset]')].filter(im=>im.dataset.asset==='base'||ids.includes(im.dataset.asset)).map(bottom),buddy=document.querySelector('button[aria-label="Pet Peepers"]')?.parentElement.querySelector('img');return {peep:p.some(v=>v===null)?null:Math.max(...p),peepers:buddy?bottom(buddy):null,shift:wrap.style.getPropertyValue('--cmp-oc-floor-shift'),translate:getComputedStyle(wrap).translate}}"""
  for width,height in [(320,844),(390,844),(420,920),(430,760)]:
   tab.set_viewport_size({'width':width,'height':height})
   tab.wait_for_timeout(850)
   floor=tab.evaluate(floor_probe)
   print('Peep actual floor alignment',width,height,floor,flush=True)
   check('Peep and Peepers visible feet share floor at '+str(width)+'x'+str(height),floor['peep'] is not None and floor['peepers'] is not None and abs(floor['peep']-floor['peepers'])<=1 and bool(floor['shift']))
  tab.evaluate("""()=>{getCharacterOutfit('peep').shoes='shoes-white-mary-jane';renderPeep();DuckieCompanionHome.sync()}""")
  tab.wait_for_timeout(900)
  floor=tab.evaluate(floor_probe);check('Peep alternate shoes retain Peepers floor line',floor['peep'] is not None and floor['peepers'] is not None and abs(floor['peep']-floor['peepers'])<=1)
  tab.evaluate("""()=>{getCharacterOutfit('peep').shoes=null;renderPeep();DuckieCompanionHome.sync()}""")
  tab.wait_for_timeout(850)
  floor=tab.evaluate(floor_probe);check('Peep barefoot retains Peepers floor line',floor['peep'] is not None and floor['peepers'] is not None and abs(floor['peep']-floor['peepers'])<=1)
  tab.evaluate("""()=>{document.querySelector('#stage').classList.add('closet-open');DuckieCompanionHome.sync()}""")
  check('Peep closet does not inherit Hub floor adjustment',tab.evaluate("""()=>getComputedStyle(document.querySelector('#peepWrap')).translate==='none'"""))
  tab.evaluate("()=>{document.querySelector('#stage').classList.remove('closet-open');DuckieCompanionHome.sync()}")
  # The arrows move down 4 px, but the approved Peep/Peepers floor must not move.
  arrow_probe="""()=>{const st=document.querySelector('#stage'),arrows=['#roomWingButton','#taskShelfButton'].map(s=>document.querySelector(s)),pos=()=>arrows.map(e=>e.getBoundingClientRect().top),floor=()=>[document.querySelector('#peepWrap').getBoundingClientRect().bottom,document.querySelector('button[aria-label=\"Pet Peepers\"]').parentElement.querySelector('img').getBoundingClientRect().bottom];const after=pos(),floorAfter=floor();st.style.setProperty('--hub-main-arrow-drop','0px');DuckieCompanionHome.sync();const before=pos(),floorBefore=floor();st.style.removeProperty('--hub-main-arrow-drop');DuckieCompanionHome.sync();return {arrows:after.map((v,i)=>v-before[i]),floor:floorAfter.map((v,i)=>v-floorBefore[i])}}"""
  delta=tab.evaluate(arrow_probe);print('bottom arrow deltas',delta,flush=True)
  check('both bottom Home Hub arrows lower exactly four CSS pixels',all(abs(x-4)<=.1 for x in delta['arrows']))
  check('moving bottom arrows preserves original Peep and Peepers floor heights',all(abs(x)<=.25 for x in delta['floor']))
  for width,height in [(320,844),(390,844),(420,920),(430,760)]:
   tab.set_viewport_size({'width':width,'height':height})
   tab.evaluate("()=>{save.selectedCharacter='peep';renderPeep();DuckieCompanionHome.sync()}")
   tab.wait_for_timeout(850)
   reference=tab.evaluate(floor_probe)
   check('Peep and Peepers floor remains aligned after arrow adjustment '+str(width),reference['peep'] is not None and reference['peepers'] is not None and abs(reference['peep']-reference['peepers'])<=1)
   for oc in ['miko','io','miho','annika','angel','shiyu','momoko']:
    tab.evaluate("id=>{save.selectedCharacter=id;renderPeep();DuckieCompanionHome.sync()}",oc)
    tab.evaluate("""async()=>{const ids=getCharacterCloset(save.selectedCharacter).find(g=>g.id==='shoes').options;await Promise.all([...document.querySelectorAll('#peepLayers img[data-asset]')].filter(im=>im.dataset.asset==='base'||ids.includes(im.dataset.asset)).map(im=>im.decode()));DuckieCompanionHome.sync()}""")
    tab.wait_for_timeout(450)
    actual=tab.evaluate(floor_probe)
    print('OC actual floor alignment',oc,width,height,actual,flush=True)
    check(oc+' visible feet share Peep floor at '+str(width)+'x'+str(height),actual['peep'] is not None and reference['peep'] is not None and abs(actual['peep']-reference['peep'])<=1)
  # Shiyu's original shirt, skirt and cardigan are rendered in the requested order.
  layers=tab.evaluate("""async()=>{const prior=structuredClone(getCharacterOutfit('shiyu'));save.selectedCharacter='shiyu';Object.assign(getCharacterOutfit('shiyu'),{dress:null,top:'top-shirt',bottom:'bottom-skirt',outer:'outer-cardigan'});renderPeep();const ids=['top-shirt','bottom-skirt','outer-cardigan'],imgs=ids.map(id=>document.querySelector('#peepLayers img[data-asset="'+id+'"]'));try{await Promise.all(imgs.map(x=>x.decode()));return imgs.map(x=>[Number(getComputedStyle(x).zIndex),x.naturalWidth])}finally{save.characterOutfits.shiyu=prior;renderPeep()}}""")
  print('Shiyu actual clothing layer order',layers,flush=True)
  check('Shiyu shirt below skirt below cardigan with decoded original assets',all(w>0 for z,w in layers) and layers[0][0]<layers[1][0]<layers[2][0])
  # Status must use the same profile-grid icon markup, original art, crop and frame.
  for oc in ['peep','miko','io','miho','annika','angel','shiyu','momoko']:
   result=tab.evaluate("""id=>{save.selectedCharacter=id;renderPeep();renderProfiles();renderStatus();const a=document.querySelector('.profile-card[data-character-id="'+id+'"] .profile-avatar'),b=document.querySelector('#statusPeepPreview');return {match:a.innerHTML===b.innerHTML,background:a.style.background===b.style.background,border:a.querySelector('.profile-icon-border-layer')?.style.cssText===b.querySelector('.profile-icon-border-layer')?.style.cssText,icon:b.classList.contains('profile-avatar')&&b.dataset.characterId===id,ratio:getComputedStyle(b).aspectRatio,images:b.querySelectorAll('img').length}}""",oc)
   print('Status profile avatar',oc,result,flush=True)
   check(oc+' Status uses identical profile icon content and square crop',result['match'] and result['background'] and result['border'] and result['icon'] and result['ratio']=='1 / 1' and result['images']>0)
  tab.evaluate("""()=>{document.querySelector('#stage').classList.add('closet-open');DuckieCompanionHome.sync()}""")
  check('other OC closet does not inherit Hub floor adjustment',tab.evaluate("()=>getComputedStyle(document.querySelector('#peepWrap')).translate==='none'"))
  tab.evaluate("""prior=>{document.querySelector('#stage').classList.remove('closet-open');getCharacterOutfit('peep').shoes=prior.shoes;DuckieCompanions.setPlacement(save,'peepers',prior.place);save.selectedCharacter=prior.oc;save.unlockedCharacters=prior.unlocked;renderPeep();DuckieCompanionHome.sync()}""",old)
  # Fill the media cache beyond its bound, then let actual worker fetches
  # trigger pruning. Essential companion art must not be evicted.
  tab.evaluate("""async build=>{const c=await caches.open('dd-test-media-'+build);await Promise.all(Array.from({length:410},(_,i)=>c.put(new URL('fixture-media-'+i+'.png',location.href),new Response('fixture'))))}""",build)
  tab.evaluate("""async paths=>{for(let i=0;i<25;i++){const r=await fetch(new URL(paths[0]+'?prune-fixture='+i,location.href));await r.arrayBuffer()}}""",new_art)
  tab.wait_for_function("""async build=>(await (await caches.open('dd-test-media-'+build)).keys()).length<=424""",arg=build)
  pinned=tab.evaluate("""async ([build,paths])=>{const c=await caches.open('dd-test-media-'+build);return await Promise.all(paths.map(async path=>!!(await c.match(new URL(path,location.href)))))}""",[build,new_art])
  check('TEST media eviction keeps all four essential new sprites',all(pinned))
  pwa.set_offline(True)
  tab.goto(base+'?appVersion='+build,wait_until='domcontentloaded')
  tab.wait_for_function("()=>!!window.DuckieCompanions&&!!document.querySelector('#companionPaw')")
  offline_art=tab.evaluate("""async paths=>await Promise.all(paths.map(async path=>{const im=new Image();im.src=new URL(path,location.href);try{await im.decode();return [im.naturalWidth,im.naturalHeight]}catch(e){return [0,0]}}))""",new_art)
  check('all four original new companion frames decode offline',offline_art==[[1080,1920]]*4)
  check('offline launch URL restores the Hub with real scripts and TEST save',tab.evaluate('k=>JSON.parse(localStorage.getItem(k)).testSentinel',SAVE)=='preserve')
  tab.goto(base+'duck-quest/index.html',wait_until='domcontentloaded')
  tab.wait_for_function("()=>typeof beginRun==='function'&&!!window.DuckieCompanionAbilities")
  check('offline Quest loads real production modules within TEST scope',tab.evaluate('()=>typeof startEncounter==="function"&&typeof enemyDefeated==="function"'))
  check('live save sentinel survives offline Hub and Quest',tab.evaluate('k=>localStorage.getItem(k)',LIVE)=='TEST-LIVE-PWA')
  # Return online and exercise real roster geometry and the original Bao Café flow.
  pwa.set_offline(False)
  tab.evaluate("""()=>{hubSave.loveInterests={};hubSave.angelDemonReunion={};hubSave.unlockedCharacters=['peep'];activeCharacterId='peep';renderSwitchOcButton()}""")
  tab.locator('#switchQuestOc').click()
  roster_probe="""()=>({expected:QUEST_NPC_IDS.slice(),rows:[...document.querySelectorAll('#questOcPicker .quest-oc-choice')].filter(b=>QUEST_NPC_HEROES[b.dataset.characterId]).map(b=>({id:b.dataset.characterId,locked:b.disabled,text:b.textContent,src:b.querySelector('img').getAttribute('src')})),selectable:availableQuestCharacters(),excluded:QUEST_NPC_IDS.some(id=>['ghost-girl','gentleman-duck'].includes(id))})"""
  roster=tab.evaluate(roster_probe)
  check('all 32 implemented NPCs visible locked at zero encounters with original portraits',len(roster['expected'])==32 and [r['id'] for r in roster['rows']]==roster['expected'] and all(r['locked'] and '0/10' in r['text'] and r['src'] for r in roster['rows']) and roster['selectable']==['peep'] and not roster['excluded'])
  sprite_results=tab.evaluate("""async()=>await Promise.all(QUEST_NPC_IDS.map(async id=>{const im=new Image();im.src=questCharacterIconPreviewSrc(id);try{await im.decode();return [id,im.naturalWidth]}catch(e){return [id,0]}}))""")
  print('actual NPC portrait decodes',sprite_results,flush=True)
  check('all 32 implemented NPC original roster portraits decode',len(sprite_results)==32 and all(w>0 for _,w in sprite_results))
  for width in [320,390,420,430]:
   tab.set_viewport_size({'width':width,'height':844})
   geom=tab.evaluate("""()=>{const q=s=>document.querySelector(s),d=q('.quest-character-dialog').getBoundingClientRect(),h=q('#questCharacterHeading').getBoundingClientRect(),x=q('#questCharacterClose').getBoundingClientRect(),g=q('#questOcPicker');return {center:(h.left+h.right-d.left-d.right)/2,overlap:Math.max(0,Math.min(h.right,x.right)-Math.max(h.left,x.left))*Math.max(0,Math.min(h.bottom,x.bottom)-Math.max(h.top,x.top)),up:h.top-x.top,right:d.right-x.right,scroll:g.scrollHeight>g.clientHeight}}""")
   print('actual Change OC geometry',width,geom,flush=True)
   check('Change OC title centered, close X clear and roster scrollable '+str(width),abs(geom['center'])<=1 and geom['overlap']==0 and geom['up']>0 and geom['right']>=0 and geom['scroll'])
  # Independent thresholds: fixture values only, no grants into actual saves.
  for count in [9,10]:
   tab.evaluate("""n=>{for(const id of QUEST_NPC_IDS){if(id==='demon')hubSave.angelDemonReunion={firstMet:true,totalEncounters:n};else hubSave.loveInterests[id]={encountered:true,duckQuestEncountersV412:n}}renderQuestOcPicker()}""",count)
   roster=tab.evaluate(roster_probe)
   check('every existing NPC '+str(count)+'/10 lock matches actual selectable roster',len(roster['rows'])==32 and all(r['locked']==(count<10) and (('9/10' if count<10 else 'Playable unlocked') in r['text']) for r in roster['rows']) and len(roster['selectable'])==(1 if count<10 else 33))
  tab.locator('#questCharacterClose').click()
  check('Change OC close X closes the actual modal',tab.locator('#questCharacterModal').is_hidden())
  # Real phone-sized battle panel: compact companion icons under the hero HP meter,
  # read-only tap details and the original Attack overlay.
  def fresh_shiny_quest(hero,coins=500,pon=None,placed=()):
   tab.evaluate("""([key,raw,hero,coins,pon,placed])=>{const d=JSON.parse(raw);delete d.duckQuestVictoryV1;d.unlockedCharacters=['peep','momoko','shiyu'];d.duckQuest.activeCharacter=hero;d.coins=coins;d.inventory=d.inventory||{};for(const id of ['buddy-pon','super-buddy-pon','boss-buddy-pon'])delete d.inventory[id];if(pon)d.inventory[pon]=1;for(const [id,r] of Object.entries(d.companions.items))Object.assign(r,{unlocked:true,placement:placed.includes(id)?'placed':'inventory'});localStorage.setItem(key,JSON.stringify(d))}""",[SAVE,direct_fixture,hero,coins,pon,list(placed)])
   tab.goto(base+'duck-quest/index.html',wait_until='domcontentloaded')
   tab.evaluate("""()=>{const rng=Math.random;Math.random=()=>.99;try{beginRun()}finally{Math.random=rng}}""")
  # Measure the actual opaque pixels of decoded original idle layers, not just
  # their transparent canvas boxes. Account for object-fit and the rendered size.
  sprite_probe="""async()=>{
   const rect=s=>document.querySelector(s).getBoundingClientRect();
   const f=rect('#battlefield'),row=rect('#companionBanners'),enemyHp=rect('#enemyHpText');
   async function bounds(selector){
    const images=[...document.querySelectorAll(selector)].filter(im=>im.checkVisibility({checkOpacity:true,checkVisibilityCSS:true})&&im.getBoundingClientRect().width>0&&im.getBoundingClientRect().height>0);
    const result=[];
    for(const im of images){
     // Animated idle frames can swap src while decode is pending. Retry the
     // current frame, but still fail if none can decode or the art is absent.
     let loaded=false;
     for(let attempt=0;attempt<4;attempt++){const src=im.currentSrc||im.src;try{await im.decode();if((im.currentSrc||im.src)===src&&im.naturalWidth){loaded=true;break}}catch(e){}}
     if(!loaded)return {error:'decode '+im.src};
     const r=im.getBoundingClientRect(),w=im.naturalWidth,h=im.naturalHeight;
     if(!w||!h||!r.width||!r.height)return {error:'empty '+im.src};
     const style=getComputedStyle(im),fit=style.objectFit;
     let dw=r.width,dh=r.height;
     if(fit==='contain'||fit==='cover'||fit==='scale-down'){
      const scale=(fit==='cover'?Math.max:Math.min)(r.width/w,r.height/h,fit==='scale-down'?1:Infinity);
      // cover uses only the two box ratios, not the scale-down bound
      const k=fit==='cover'?Math.max(r.width/w,r.height/h):scale;dw=w*k;dh=h*k;
     }else if(fit==='none'){dw=w;dh=h}
     const pos=style.objectPosition.split(' '), offset=(v,d)=>v?.endsWith('%')?parseFloat(v)*d/100:parseFloat(v)||0;
     const x=offset(pos[0],r.width-dw),y=offset(pos[1],r.height-dh);
     const c=document.createElement('canvas');c.width=Math.ceil(r.width);c.height=Math.ceil(r.height);
     const ctx=c.getContext('2d',{willReadFrequently:true});ctx.imageSmoothingEnabled=false;
     ctx.drawImage(im,x,y,dw,dh);
     const data=ctx.getImageData(0,0,c.width,c.height).data;
     let ymin=c.height,ymax=-1,xmin=c.width,xmax=-1;
     for(let yy=0;yy<c.height;yy++)for(let xx=0;xx<c.width;xx++)if(data[(yy*c.width+xx)*4+3]>16){ymin=Math.min(ymin,yy);ymax=Math.max(ymax,yy);xmin=Math.min(xmin,xx);xmax=Math.max(xmax,xx)}
     if(ymax>=0)result.push({asset:im.src.split('/').pop(),top:r.top+ymin,bottom:r.top+ymax+1,left:r.left+xmin,right:r.left+xmax+1});
    }
    if(!result.length)return {error:'no visible opaque image '+selector};
    return {top:Math.min(...result.map(a=>a.top)),bottom:Math.max(...result.map(a=>a.bottom)),layers:result.length};
   }
   const hero=await bounds('#peepSprite,#battleHeroComposite img'),enemy=await bounds('#enemySprite');
   return {hero,enemy,rowBottom:row.bottom,enemyHpBottom:enemyHp.bottom,fieldBottom:f.bottom,heroClearance:hero.top-row.bottom,enemyClearance:enemy.top-enemyHp.bottom};
  }"""
  for hero,placed in [('momoko',('parapara','renji','nemunemu','mimori')),('shiyu',('mushi',)),('peep',('peepers',))]:
   fresh_shiny_quest(hero,placed=placed)
   banner='#companionBanners'
   tab.locator(banner).wait_for(state='visible')
   tab.wait_for_function("()=>[...document.querySelectorAll('.cb-icon img')].every(im=>im.complete&&im.naturalWidth>0)")
   check(hero+' actual companion icons match owner and placed original art',tab.locator('.cb-icon').evaluate_all("els=>els.map(e=>e.dataset.companion)")==list(placed))
   for width,height in [(320,844),(390,844),(430,760),(390,650)]:
    tab.set_viewport_size({'width':width,'height':height})
    g=tab.evaluate("""()=>{const r=x=>document.querySelector(x).getBoundingClientRect(),a=r('#attackMenuButton'),e=r('#escapeButton'),b=r('.cb-icon-strip'),bar=r('.peep-status-stack .hp-bar'),f=r('#battlefield'),hp=r('#peepHpText'),m=r('#battleMessage'),c=r('#commandStage');return {attack:a.top,escape:e.bottom,icons:b.toJSON(),hp:hp.toJSON(),bar:bar.toJSON(),field:f.toJSON(),message:m.bottom,stage:c.toJSON(),fit:b.left>=bar.left-1&&b.right<=bar.right+1&&b.top>=bar.bottom-1&&b.bottom<=f.bottom&&hp.right<=bar.right+1&&((hp.left>=b.right-1)||(hp.top>=b.bottom-1)),buttons:[...document.querySelectorAll('.cb-icon')].map(x=>x.getBoundingClientRect().toJSON())}}""")
    sprite=tab.evaluate(sprite_probe)
    print('actual opaque battle sprite clearance',hero,width,height,sprite,flush=True)
    check(hero+' opaque idle sprites clear HUD and stay inside battlefield '+str(width)+'x'+str(height),not sprite['hero'].get('error') and not sprite['enemy'].get('error') and sprite['heroClearance']>=-1 and sprite['enemyClearance']>=-1 and sprite['hero']['bottom']<=sprite['fieldBottom']+1 and sprite['enemy']['bottom']<=sprite['fieldBottom']+1)
    print('actual compact companion HUD',hero,width,height,g,flush=True)
    check(hero+' companion HUD under HP, no overlap and Attack under text '+str(width)+'x'+str(height),g['fit'] and g['field']['height']>=(260 if hero=='momoko' and width<=360 else 232) and g['message']<=g['attack']+1 and g['field']['bottom']<=g['message'] and all(x['width']>=24 and x['height']>=24 for x in g['buttons']) and max(x['top'] for x in g['buttons'])-min(x['top'] for x in g['buttons'])<=1)
   expected={'parapara':['Dodge:', 'Momentum:'],'renji':['ATK Boost:', 'Counterattack:'],'nemunemu':['DEF Boost:', 'Sleep:'],'mimori':['Regeneration:', 'Emergency HP:'],'mushi':['EXP Boost!', 'EXP Sharing! 50% Chance'],'peepers':["Peeper's Ability:", 'Boost!']}
   for id in placed:
    before=tab.evaluate("k=>({raw:localStorage.getItem(k),hp:currentRun.hp,fx:JSON.stringify(currentRun.companionFx),enemy:currentEnemy?.hpNow})",SAVE)
    tab.locator('.cb-icon[data-companion="'+id+'"]').click()
    d=tab.locator('#companionEffectDialog')
    d.wait_for(state='visible')
    check(id+' tap opens contained effect window with current values',all(t in d.inner_text() for t in expected[id]) and d.evaluate("e=>{const r=e.getBoundingClientRect();return r.left>=0&&r.top>=0&&r.right<=innerWidth&&r.bottom<=innerHeight}"))
    tab.wait_for_function("()=>document.querySelector('#companionEffectDialog .cb-portrait')?.naturalWidth>0")
    exact=tab.evaluate("""id=>{const A=window.DuckieCompanionAbilities,T=A.TABLES,r=hubSave.companions.items[id],a=r.affection,p=t=>A.pick(t,a),fx=currentRun.companionFx||{};
     const names={attack:'Attack',defense:'Defense',maxHp:'Maximum HP',dodge:'Dodge',critChance:'Critical Chance',critDamage:'Critical Damage',regeneration:'Regeneration',exp:'EXP',coin:'Coin',loot:'Loot',shiny:'Shiny Encounter',rare:'Rare Encounter',mimic:'Mimic Encounter'};
     const expected={parapara:[`Dodge: +${p(T.speedBoostDodgePoints)}%`,`Momentum: +${A.swiftMomentumBonus(a)}%`+(fx.momentum?'Ready':'Not ready')],renji:[`ATK Boost: +${p(T.renjiAtkPct)}%`,`Counterattack: ${p(T.renjiCounterChance)}%`],nemunemu:[`DEF Boost: +${p(T.nemuDefPct)}%`,`Sleep: ${p(T.nemuSleepChance)}%`],mimori:[`Regeneration: ${p(T.mimoriRegenPct)}%`,`Emergency HP: ${p(T.mimoriEmergencyPct)}%`+(fx.emergencyUsed?'Used this cycle':'Ready')],mushi:[`EXP Boost! +${p(T.mushiExpPct)}% EXP`,'EXP Sharing! 50% Chance']};
     if(id==='peepers'){const v=A.peepersStrength(a),b=r.flags.selection.boost;expected.peepers=[b==='mimic'?`Peeper's Ability: Mimic Encounter Boost! +${v/2}% / +${v}%`:`Peeper's Ability: ${names[b]} Boost! +${v}%`]}
     return {actual:[...document.querySelectorAll('#companionEffectDialog .cb-effect-lines>div')].map(x=>x.textContent),expected:expected[id],portrait:document.querySelector('#companionEffectDialog .cb-portrait').naturalWidth>0};
    }""",id)
    check(id+' popup shows exact current effect percentages and readiness',exact['actual']==exact['expected'] and exact['portrait'])
    d.locator('.cb-effect-close').click()
    d.wait_for(state='detached')
    after=tab.evaluate("k=>({raw:localStorage.getItem(k),hp:currentRun.hp,fx:JSON.stringify(currentRun.companionFx),enemy:currentEnemy?.hpNow})",SAVE)
    check(id+' effect window closes without state or save changes',before==after)
   tab.locator('#attackMenuButton').click()
   g=tab.evaluate("""()=>{const r=x=>document.querySelector(x).getBoundingClientRect(),w=r('#commandWindow'),b=r('#companionBanners'),c=r('#commandStage');return {top:w.top,stage:c.top,bottom:w.bottom,stageBottom:c.bottom,icons:b.bottom}}""")
   check(hero+' Attack overlay stays in command stage without covering icons',g['top']>=g['stage']-1 and g['bottom']<=g['stageBottom']+1 and g['icons']<=g['top']+1)
   tab.locator('#closeCommandWindow').click()
   tab.evaluate("id=>{hubSave.companions.items[id].placement='inventory';window.DuckieRefreshCompanionHud()}",placed[0])
   check(hero+' removing a companion hides its icon',tab.locator('.cb-icon[data-companion="'+placed[0]+'"]').count()==0 and tab.locator('.cb-icon').count()==len(placed)-1)
  fresh_shiny_quest('momoko')
  check('no companion HUD or enlarged field without placed companions',tab.locator('#companionBanners').count()==0 and tab.locator('#peepHpText').is_visible())
  def force_rescue_enemy(shiny=True):
   tab.evaluate("""shiny=>{const rng=Math.random;Math.random=()=>.99;try{currentRun.plan[currentRun.index]={type:'enemy',enemyId:'strawbunny'};resetDoubleBattleUi();startEnemy('strawbunny',{forceShiny:shiny})}finally{Math.random=rng}}""",shiny)
  # Existing ordinary catches, cash purchasing and special rescue eligibility.
  for coins,pon,shiny in [(50,None,True),(0,'super-buddy-pon',True),(0,None,False)]:
   fresh_shiny_quest('momoko',coins,pon)
   force_rescue_enemy(shiny)
   tab.wait_for_timeout(150)
   check('Shiny Save excluded '+str((coins,pon,shiny)),tab.locator('#shinySaveDialog').count()==0 and not tab.locator('#attackMenuButton').is_disabled())
  fresh_shiny_quest('momoko',49)
  force_rescue_enemy()
  tab.locator('#shinySaveDialog').wait_for()
  def rescue_record():
   return tab.evaluate("""k=>{const d=JSON.parse(localStorage.getItem(k));const card=window.DuckieTradingCards.cardIdForEnemy(currentEnemy);return {coins:d.coins,inventory:d.inventory,qty:d.buddies?.collection?.['strawbunny:shiny']?.quantity||0,card:d.tradingCards?.owned?.[card]||0,cardId:card,raw:localStorage.getItem(k)}}""",SAVE)
  before=rescue_record()
  check('Shiny Save exact active character copy and blocks commands',tab.locator('#shinySaveDialog').inner_text().find('Momoko has given you an extra pon! Go ahead and use it!')>=0 and tab.locator('#attackMenuButton').is_disabled())
  # Fail the first actual rescue commit; no partial writes or phantom award.
  tab.evaluate("""k=>{const old=Storage.prototype.setItem;Storage.prototype.setItem=function(key,v){if(key===k){Storage.prototype.setItem=old;throw Error('TEST rescue save failure')}return old.call(this,key,v)}}""",SAVE)
  tab.locator('#shinySaveDialog button').click()
  tab.locator('#shinySaveDialog').wait_for(state='visible')
  check('failed Shiny Save commit retries without partial award',rescue_record()['raw']==before['raw'])
  tab.locator('#shinySaveDialog button').click()
  tab.locator('#openChest').wait_for(state='visible')
  after=rescue_record()
  check('Shiny Save consumes no owned pon or coins and awards one shiny and card',after['coins']==before['coins'] and after['inventory']==before['inventory'] and after['qty']==before['qty']+1 and after['card']==before['card']+1)
  check('Shiny Save closes prompt and returns to normal chest',tab.locator('#shinySaveDialog').count()==0 and tab.evaluate('()=>pendingChest.enemy.victoryCaptured===true'))
  tab.reload(wait_until='domcontentloaded')
  check('rescued buddy and card survive reload',tab.evaluate("""([k,qty,cardId,card])=>{const d=JSON.parse(localStorage.getItem(k));return d.buddies.collection['strawbunny:shiny'].quantity===qty&&d.tradingCards.owned[cardId]===card}""",[SAVE,after['qty'],after['cardId'],after['card']]))
  fresh_shiny_quest('peep',0,placed=('peepers',))
  force_rescue_enemy()
  tab.locator('#shinySaveDialog').wait_for()
  before=rescue_record();tab.locator('#shinySaveDialog button').click();tab.locator('#openChest').wait_for(state='visible')
  after=rescue_record()
  check('companion eligible rescue uses durable ordinary capture without debit',after['qty']==before['qty']+1 and after['card']==before['card']+1 and after['inventory']==before['inventory'] and tab.evaluate("""k=>JSON.parse(localStorage.getItem(k)).duckQuestVictoryV1?.phase==='defeated'""",SAVE))
  # Restore a clean disposable fixture before unrelated cafe PWA checks.
  tab.evaluate('([k,raw])=>localStorage.setItem(k,raw)',[SAVE,direct_fixture])
  # Standalone café menu actions are equal-row buttons, and normal order/back behavior remains.
  tab.goto(base+'bao-cafe/index.html',wait_until='domcontentloaded')
  tab.locator('#duckieDaysCafeBackHome').wait_for()
  for width in [320,390,420,430]:
   tab.set_viewport_size({'width':width,'height':844})
   g=tab.evaluate("""()=>{const a=document.querySelector('#duckieDaysCafeBackHome'),b=document.querySelector('#startDrink'),x=a.getBoundingClientRect(),y=b.getBoundingClientRect();return {dy:x.top-y.top,height:x.height-y.height,gap:y.left-x.right,fit:x.left>=0&&y.right<=innerWidth,disabled:b.disabled}}""")
   print('actual cafe button row',width,g,flush=True)
   check('Bao Cafe back and order buttons share one compact row '+str(width),abs(g['dy'])<=1 and abs(g['height'])<=1 and g['gap']>0 and g['fit'] and g['disabled'])
  tab.locator('#bearGrid .bearChoice').first.click()
  check('selecting a bear enables original Start Order action',tab.locator('#startDrink').is_enabled())
  tab.locator('#startDrink').click()
  tab.locator('#orderPreview').wait_for(state='visible')
  check('original Start Order opens actual order preview',tab.locator('#orderPreview').is_visible())
  tab.goto(base+'bao-cafe/index.html',wait_until='domcontentloaded')
  tab.locator('#duckieDaysCafeBackHome').click()
  tab.wait_for_function("()=>!!window.DuckieCompanions&&!!document.querySelector('#companionPaw')")
  check('Bao Cafe Back to Duckie Days returns to TEST Hub and preserves sentinel',tab.evaluate('k=>JSON.parse(localStorage.getItem(k)).testSentinel',SAVE)=='preserve')
  print('real PWA page errors',pwa_errors,flush=True)
  check('real PWA Hub and Quest have no uncaught page errors',not pwa_errors)
 except Exception as exc:
  print('PWA runtime diagnostic',repr(exc),flush=True)
  check('real service worker and offline launch audit completes',False)
 finally:
  pwa.close();pwa_server.shutdown()
 browser.close()
 assert not failures,failures
server.shutdown()
