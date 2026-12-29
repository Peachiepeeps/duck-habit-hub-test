// Executes current production reward functions and companion wrappers in an
// isolated Node VM. DOM presentation and unrelated engine dependencies are stubs.
// No real save, browser, or deployment. A browser rerun is still required.
const test=require('node:test'), assert=require('node:assert/strict'), fs=require('node:fs'), path=require('node:path'),vm=require('node:vm');
const A=require('../companion-abilities.js'), C=require('../companion-state.js');
const root=process.env.DD_QUEST_SOURCE||path.join(__dirname,'../duck-quest/js');
const engine=fs.readFileSync(path.join(root,'game-v96.js'),'utf8');
function source(name){
 const re=new RegExp('^(?:async )?function '+name+'\\([^]*?^}', 'm');
 const m=engine.match(re);assert.ok(m,name);return m[0];
}
function fixture(hero, boost='coin', options={}){
 const ids=['peep','momoko','shiyu','nico'], records={};
 for(const [id,owner] of [['peepers','peep'],['mushi','shiyu'],['parapara','momoko'],['renji','momoko'],['nemunemu','momoko'],['mimori','momoko']])records[id]={owner,unlocked:true,placement:'inventory',affection:0,flags:{}};
 records[hero==='peep'?'peepers':hero==='shiyu'?'mushi':'parapara'].placement='placed';
 records.peepers.flags.selection={boost,runId:'TEST-run',cycle:0};
 let questSave=Object.fromEntries(ids.map(id=>[id,{level:1,exp:0,areas:{meadow:{unlockedRank:1,lastRank:1}},lastArea:'meadow',iconBackground:'white'}]));
 let hubSave={coins:200,duckQuest:questSave,unlockedCharacters:ids.slice(0,3),companions:{items:records},unrelated:'preserve'};
 if(options.saved){hubSave=JSON.parse(JSON.stringify(options.saved));questSave=hubSave.duckQuest;}
 const key='dd-test:duckHabitHubSave_v1', live='duckHabitHubSave_v1';let writes=0,fail=0;
 const files=new Map([[key,JSON.stringify(hubSave)],[live,'LIVE-SENTINEL']]);
 const elements=[]; function elem(tag){const e={tag,style:{},children:[],classList:{add(){},remove(){}},append(...v){this.children.push(...v)},addEventListener(k,f){this[k]=f},remove(){this.removed=true;for(const child of this.children)child?.remove?.()}};elements.push(e);return e}
 let rolls=[],calls=0;const math=Object.create(Math);math.random=()=>{calls++;return rolls.length?rolls.shift():.99};
 const c={console,Math:math,MAX_LEVEL:999,HUB_SAVE_KEY:key,hubSave,questSave,activeCharacterId:hero,QUEST_CHARACTER_IDS:ids,QUEST_NPC_HEROES:{nico:{idle:['nico.png']}},QUEST_CHARACTER_NAMES:Object.fromEntries(ids.map(x=>[x,x])),npcQuestUnlocked:id=>id==='nico',currentRun:{mode:'stage',hp:42,maxHp:42,coinsEarned:0,expEarned:0,happinessEarned:0,companionFx:{runId:'TEST-run',cycle:0,victories:0}},currentEnemy:{name:'TEST Enemy',id:'strawbunny',hpNow:100,maxHp:100,attackNow:100},pendingChest:{enemy:{id:'strawbunny'}},skillState:{},modifiers:{},notes:[],localStorage:{getItem(k){return files.get(k)||null},setItem(k,v){assert.equal(k,key);writes++;if(fail&&writes===fail)throw Error('TEST write fault');files.set(k,v)}},document:{createElement:elem,createTextNode:x=>x,body:elem('body'),getElementById:id=>elements.find(e=>e.id===id&&!e.removed)},setTimeout(){},requestAnimationFrame(){},activeHeroProgress(){return c.questSave[c.activeCharacterId]},affectionRewardMultiplier(id=hero){return c.modifiers[id]||1},grantQuestHappiness:n=>n,unlockLevelIconBackgrounds:()=>[],renderMeta(){},renderBattleItems(){},renderPeepHp(){},renderEnemyHp(){},setMessage(){},showFloat(){},sleep:async()=>{},activeEnemyUi:()=>({sprite:elem('img')}),activeHeroVisual:()=>elem('img'),heroDisplayName:()=>hero,heroSkillDealsDamage:()=>true,peepStats:()=>({attack:10,defense:2,maxHp:42}),activeCharmByFamily:()=>null,setHeroFrame(){},heroHurtFrame(){},addHeroVisualClass(){},removeHeroVisualClass(){},restoreHeroIdleFrame(){},applyEnemyBurnTick:async()=>false,enemyTurn:async()=>{},useSkill:async()=>{},enemyTurnSequence:async()=>{},endRun(){},enemyDefeated:async()=>options.defeatReady?true:undefined,beginRun(){},startEncounter(){},DuckieCompanionAbilities:A,DuckieCompanionNotes:{mushi:lines=>c.notes.push(lines)}};
 c.window=c;c.DuckieCompanions=C;vm.createContext(c);
 for(const n of ['syncWarmComfort','persistAll','expNeeded','ensureCurrentRunRewardCollections','grantExp','availableQuestCharacters','applyRewards','tryEnemySpecialVariantMove','performEnemyAttack'])vm.runInContext(source(n),c);
 if(options.v313){
  // Load the exact production v313 move table and wrapper block before the
  // companion wrappers, in the order used by Quest HTML. Unrelated UI/scene
  // code is intentionally excluded, not rewritten as a mock combat algorithm.
  const v=fs.readFileSync(path.join(root,'new-enemies-v313.js'),'utf8');
  vm.runInContext(v.match(/^  const NORMAL_MOVES=Object.freeze\(\{[^]*?^  \}\);/m)[0],c);
  vm.runInContext(v.slice(v.indexOf('  const previousTryEnemySpecialVariantMoveV313='),v.indexOf('  // Spawn new families')),c);
 }
 for(const f of ['companion-combat.js','peepers-combat.js'])vm.runInContext(fs.readFileSync(path.join(root,f),'utf8'),c);
 return {c,files,key,live,elements,save:()=>JSON.parse(files.get(key)),roll(...r){rolls=r;calls=0},calls:()=>calls,writes:()=>writes,failAt(n){fail=n},reward(exp=10,coins=100){return {exp,coins,items:[],happiness:0}},next(){return elements.find(e=>e.tag==='button'&&e.textContent==='Next'&&!e.removed)}};
}
test('Mushi recipient modifier then partial overflow: exactly one coin/EXP allocation',()=>{
 const f=fixture('shiyu'),{c}=f;c.questSave.shiyu.level=999;c.questSave.peep.level=999;c.questSave.momoko.level=999;c.questSave.nico.level=998;c.questSave.nico.exp=c.expNeeded(998)-3;c.modifiers.nico=1.25;
 f.roll(0,0);c.applyRewards(f.reward(10,0));let s=f.save();
 assert.equal(s.duckQuest.nico.level,999);assert.equal(s.coins,211); // ceil(11*1.25)=14, 3 fit, 11 converted
 assert.equal(s.duckQuest.nico.exp,0);assert.equal(f.calls(),2);assert.equal(f.files.get(f.live),'LIVE-SENTINEL');
});
test('Peepers EXP jackpot redistributes after ordinary EXP, includes eligible NPC and converts remainder',()=>{
 const f=fixture('peep','exp'),{c}=f;c.questSave.peep.level=998;c.questSave.peep.exp=c.expNeeded(998)-1;c.questSave.shiyu.level=999;c.questSave.momoko.level=998;c.questSave.nico.level=998;f.roll(0,0,0);
 c.applyRewards(f.reward(2,0));const s=f.save(),j=s.companions.items.peepers.flags.jackpot;
 assert.equal(s.duckQuest.peep.level,999);assert.equal(s.duckQuest.nico.level,999);assert.equal(s.duckQuest.momoko.level,999);assert.equal(j.overflowCoins,240000);assert.equal(s.coins,240200);assert.equal(j.grants.length,2);
});
test('Mushi normal award and sharing commit atomically; failed write restores RAM, retry retains exact outcome',()=>{
 const f=fixture('shiyu'),{c}=f;f.roll(0,0);f.failAt(1);const r=f.reward();assert.throws(()=>c.applyRewards(r));assert.equal(c.hubSave.coins,200);assert.equal(f.save().coins,200);assert.equal(c.questSave.shiyu.exp,0);assert.equal(c.notes.length,0);
 f.failAt(0);f.roll(.99);c.applyRewards(f.reward());assert.equal(c.questSave.shiyu.exp,11);assert.equal(c.questSave.peep.exp,6);assert.equal(c.hubSave.coins,300);assert.equal(f.calls(),0);assert.equal(c.notes.length,1);
 c.applyRewards(f.reward());assert.equal(c.hubSave.coins,300);assert.equal(f.writes(),2);
});
test('Peepers normal award plus Jackpot one commit; failed write has no popup; exact retry and duplicate guard',()=>{
 const f=fixture('peep'),{c}=f;f.roll(0);f.failAt(1);assert.throws(()=>c.applyRewards(f.reward()));assert.equal(c.hubSave.coins,200);assert.equal(f.save().coins,200);assert.equal(f.next(),undefined);
 f.failAt(0);f.roll(.99);c.applyRewards(f.reward());assert.equal(f.save().coins,250310);assert.equal(f.calls(),0);assert.ok(f.next());assert.equal(f.writes(),2);c.applyRewards(f.reward());assert.equal(f.save().coins,250310);assert.equal(f.writes(),2);
});
test('failed Jackpot roll is committed once with normal rewards, duplicate invocation cannot reroll',()=>{
 const f=fixture('peep'),{c}=f;f.roll(.99);c.applyRewards(f.reward());assert.equal(f.writes(),1);assert.equal(f.save().coins,310);assert.equal(f.save().companions.items.peepers.flags.jackpot.success,false);f.roll(0);c.applyRewards(f.reward());assert.equal(f.save().coins,310);assert.equal(f.calls(),0);
});
test('Jackpot acknowledgment failure leaves the saved popup pending and retry available',()=>{
 const f=fixture('peep'),{c}=f;f.roll(0);c.applyRewards(f.reward());const next=f.next();assert.ok(next);f.failAt(f.writes()+1);next.click();assert.equal(c.hubSave.companions.items.peepers.flags.jackpot.acknowledged,false);assert.equal(f.save().companions.items.peepers.flags.jackpot.acknowledged,false);f.failAt(0);next.click();assert.equal(f.save().companions.items.peepers.flags.jackpot.acknowledged,true);
});
test('Para status-only dodge prevents harmful status and earns momentum',async()=>{
 const f=fixture('momoko'),{c}=f;c.currentEnemy.variantSpecial={type:'hero-sleep-chance',chance:1,statusChance:1,sleepTurns:2,name:'TEST Sleep'};f.roll(0,0,0);await c.tryEnemySpecialVariantMove();assert.equal(c.skillState.heroSleepTurns||0,0);assert.equal(c.currentRun.companionFx.momentum,true);
});
test('Mimori lethal attack cleanses old status and prevents same-attack stun',async()=>{
 const f=fixture('momoko'),{c}=f;c.hubSave.companions.items.parapara.placement='inventory';c.hubSave.companions.items.mimori.placement='placed';c.currentRun.hp=1;c.skillState.heroSleepTurns=2;c.skillState.heroNextAttackMultiplier=.8;c.currentEnemy.variantSpecial={type:'attack-stun',chance:1,stunChance:1,name:'TEST stun'};f.roll(0,0,0,0);await c.tryEnemySpecialVariantMove();assert.ok(c.currentRun.hp>0);assert.equal(c.skillState.heroSleepTurns,0);assert.equal(c.skillState.heroStunTurns||0,0);assert.equal(c.skillState.heroNextAttackMultiplier,1);
});
test('actual v207 Open handler releases lock on a failed write, retries selected award without generation again',async()=>{
 const f=fixture('peep'),{c}=f;let generated=0;
 Object.assign(c,{actionLocked:false,ui:{chestLayer:{classList:{contains:()=>false}},openChest:{disabled:false,textContent:'Open'},chestSprite:{classList:{add(){}}}},
  styleId:()=> 'normal',visual:()=>({open:'open.png'}),generateRewards:()=>{generated++;return f.reward()},rewardParts:()=>[],patchMimicBuddyAssets(){},refillActiveHeroHpV210(){},nextEncounter(){}});
 const raw=fs.readFileSync(path.join(root,'quest-fixes-v207.js'),'utf8');
 vm.runInContext(raw.match(/^  async function openPendingChestV207\([^]*?^  }/m)[0],c);
 f.roll(0);f.failAt(1);await c.openPendingChestV207();assert.equal(c.actionLocked,false);assert.equal(c.ui.openChest.disabled,false);assert.equal(c.pendingChest.opened,undefined);assert.equal(f.save().coins,200);
 f.failAt(0);f.roll(.99);await c.openPendingChestV207();assert.equal(generated,1);assert.equal(c.pendingChest.opened,true);assert.equal(c.ui.openChest.textContent,'Continue');assert.equal(f.save().coins,250310);
});
test('failed commit cannot overwrite a newer persisted save on retry',()=>{
 const f=fixture('peep'),{c}=f;f.roll(0);f.failAt(1);assert.throws(()=>c.applyRewards(f.reward()));let newer=f.save();newer.coins=555;f.files.set(f.key,JSON.stringify(newer));f.failAt(0);
 assert.throws(()=>c.applyRewards(f.reward()),/save failed/);assert.equal(f.save().coins,555);assert.equal(c.hubSave.coins,200);assert.equal(f.next(),undefined);
});
test('EXP Jackpot preserves fractional progress for recipients not capped',()=>{
 const f=fixture('peep','exp'),{c}=f;c.questSave.peep.level=999;c.questSave.momoko.level=10;c.questSave.momoko.exp=100;f.roll(0,0);c.applyRewards(f.reward(1,0));
 const p=f.save().duckQuest.momoko;assert.equal(p.level,60);assert.equal(p.exp,Math.floor(100/c.expNeeded(10)*c.expNeeded(60)));
});
test('v313 Sugar Snare: emergency cleanses and blocks same-attack weaken/stun, not later attacks',async()=>{
 const f=fixture('momoko','coin',{v313:true}),{c}=f;
 c.hubSave.companions.items.parapara.placement='inventory';c.hubSave.companions.items.mimori.placement='placed';
 c.currentEnemy.id='licorunt';c.currentEnemy.variantSpecial={type:'attack-stun-weaken',chance:1,maxUses:2,multiplier:.95,stunChance:1,heroAttackMultiplier:.8,name:'Sugar Snare!'};
 c.currentRun.hp=1;c.skillState.heroNextAttackMultiplier=.7;c.skillState.heroSleepTurns=2;f.roll(0,.99,.99,0);
 await c.tryEnemySpecialVariantMove();assert.ok(c.currentRun.hp>0);assert.equal(c.skillState.heroNextAttackMultiplier,1);assert.equal(c.skillState.heroStunTurns||0,0);assert.equal(c.skillState.heroSleepTurns,0);
 c.currentRun.hp=42;c.currentEnemy.attackNow=5;f.roll(0,.99,.99,0);await c.tryEnemySpecialVariantMove();
 assert.equal(c.skillState.heroNextAttackMultiplier,.8);assert.equal(c.skillState.heroStunTurns,1);
});
test('v313 Big Bump: emergency prevents new armor-break, and status-lethal emergency clears existing armor-break',async()=>{
 const f=fixture('momoko','coin',{v313:true}),{c}=f;
 c.hubSave.companions.items.parapara.placement='inventory';c.hubSave.companions.items.mimori.placement='placed';
 c.questSave.momoko.level=25;c.currentEnemy.id='chonk';c.currentRun.hp=1;
 f.roll(0,.99,.99,0);await c.performEnemyAttack();assert.ok(c.currentRun.hp>0);
 assert.equal(vm.runInContext('v313BattleState.heroArmorBreakHits',c),0);
 c.currentRun.companionFx.emergencyUsed=false;c.currentRun.hp=42;c.currentEnemy.attackNow=5;
 f.roll(0,.99,.99,0);await c.performEnemyAttack();assert.equal(vm.runInContext('v313BattleState.heroArmorBreakHits',c),1);
 c.currentRun.hp=0;c.endRun(false);assert.ok(c.currentRun.hp>0);
 assert.equal(vm.runInContext('v313BattleState.heroArmorBreakHits',c),0);
 assert.equal(vm.runInContext('v313BattleState.heroArmorBreakMultiplier',c),1);
});
test('v313 normal weaken remains eligible when emergency is unavailable',async()=>{
 const f=fixture('momoko','coin',{v313:true}),{c}=f;c.hubSave.companions.items.parapara.placement='inventory';
 c.hubSave.companions.items.mimori.placement='placed';c.currentRun.companionFx.emergencyUsed=true;
 c.questSave.momoko.level=25;c.currentEnemy.id='feathertail';c.currentEnemy.attackNow=5;
 f.roll(0,.99,.99,0);await c.performEnemyAttack();assert.equal(c.skillState.heroNextAttackMultiplier,.8);
});
test('committed Jackpot reload restores pending celebration without reward replay; acknowledgment survives another reload',()=>{
 const f=fixture('peep');f.roll(0);f.c.applyRewards(f.reward());const saved=f.save();
 const g=fixture('peep','coin',{saved});assert.ok(g.next());assert.equal(g.save().coins,saved.coins);assert.equal(g.calls(),0);assert.equal(g.writes(),0);
 g.next().click();assert.equal(g.save().companions.items.peepers.flags.jackpot.acknowledged,true);
 const h=fixture('peep','coin',{saved:g.save()});assert.equal(h.next(),undefined);assert.equal(h.save().coins,saved.coins);assert.equal(h.writes(),0);assert.equal(h.files.get(h.live),'LIVE-SENTINEL');
});
test('failed reward commit reload retains pre-award save; same-page pending stage is not a restored run',()=>{
 const f=fixture('peep');f.roll(0);f.failAt(1);assert.throws(()=>f.c.applyRewards(f.reward()));
 const g=fixture('peep','coin',{saved:f.save()});assert.equal(g.save().coins,200);assert.equal(g.next(),undefined);assert.equal(g.c.DuckieBattleRewardRetryInput(),null);assert.equal(g.files.get(g.live),'LIVE-SENTINEL');
});

test('Para direct-damage dodge still permits accompanying stun; status-only dodge remains separate',async()=>{
 const f=fixture('momoko'),{c}=f;c.hubSave.companions.items.nemunemu.placement='placed';
 c.currentEnemy.variantSpecial={type:'attack-stun',chance:1,stunChance:1,name:'TEST stun'};
 f.roll(0,0,0);const hp=c.currentRun.hp;await c.tryEnemySpecialVariantMove();
 assert.equal(c.currentRun.hp,hp);assert.equal(c.skillState.heroStunTurns,1);assert.equal(c.currentRun.companionFx.momentum,true);assert.equal(c.currentEnemy.nemuSleepTurns||0,0);assert.equal(f.calls(),3);
});
test('Renji counter prevents damage, not the accompanying paralysis; Nemu does not roll',async()=>{
 const f=fixture('momoko'),{c}=f;c.hubSave.companions.items.parapara.placement='inventory';c.hubSave.companions.items.renji.placement='placed';c.hubSave.companions.items.nemunemu.placement='placed';
 c.currentRun.hp=10;c.currentEnemy.variantSpecial={type:'attack-paralyze',chance:1,paralyzeChance:1,paralyzeMoves:5,name:'TEST paralysis'};
 f.roll(0,0,.99,0);await c.tryEnemySpecialVariantMove();assert.equal(c.currentRun.hp,10);assert.ok(c.currentEnemy.hpNow<100);assert.equal(c.skillState.heroParalysisMoves,5);assert.equal(c.currentEnemy.nemuSleepTurns||0,0);assert.equal(f.calls(),4);
});
test('v313 Sugar Snare still applies accompanying statuses after a Para dodge',async()=>{
 const f=fixture('momoko','coin',{v313:true}),{c}=f;c.currentEnemy.variantSpecial={type:'attack-stun-weaken',chance:1,stunChance:1,heroAttackMultiplier:.8,name:'Sugar Snare!'};
 f.roll(0,0,0);await c.tryEnemySpecialVariantMove();
 assert.equal(c.currentRun.hp,42);assert.equal(c.skillState.heroNextAttackMultiplier,.8);assert.equal(c.skillState.heroStunTurns,1);
});
test('restored Jackpot acknowledgment cannot overwrite a newer independently saved balance',()=>{
 const f=fixture('peep');f.roll(0);f.c.applyRewards(f.reward());
 const g=fixture('peep','coin',{saved:f.save()});const newer=g.save();newer.coins+=123;newer.unrelated='newer';g.files.set(g.key,JSON.stringify(newer));
 g.next().click();assert.equal(g.save().coins,newer.coins);assert.equal(g.save().unrelated,'newer');assert.equal(g.save().companions.items.peepers.flags.jackpot.acknowledged,false);assert.equal(g.writes(),0);
 const h=fixture('peep','coin',{saved:g.save()});h.next().click();assert.equal(h.save().coins,newer.coins);assert.equal(h.save().companions.items.peepers.flags.jackpot.acknowledged,true);assert.equal(h.files.get(h.live),'LIVE-SENTINEL');
});
test('ordinary engine accuracy miss following a Para dodge cannot inherit status eligibility',async()=>{
 const f=fixture('momoko'),{c}=f;c.currentEnemy.variantSpecial={type:'attack-stun',chance:1,maxUses:2,stunChance:1,name:'TEST stun'};
 f.roll(0,0,0);await c.tryEnemySpecialVariantMove();assert.equal(c.skillState.heroStunTurns,1);
 c.skillState.heroStunTurns=0;c.skillState.enemyAccuracyDownTurns=1;c.skillState.enemyMissChance=1;
 f.roll(0,.99,0);await c.tryEnemySpecialVariantMove();assert.equal(c.skillState.heroStunTurns,0);assert.equal(c.currentRun.hp,42);
});

test('v313 Puffer selects guard before companion reactions; no dodge, counter, Sleep or Momentum',async()=>{
 const f=fixture('momoko','coin',{v313:true}),{c}=f;
 c.questSave.momoko.level=25;c.currentEnemy.id='puffer';c.currentRun.hp=10;
 c.hubSave.companions.items.renji.placement='placed';c.hubSave.companions.items.nemunemu.placement='placed';
 f.roll(0,0,0,0);await c.performEnemyAttack();
 assert.equal(c.currentEnemy.variantGuardHitsRemaining,1);
 assert.equal(c.currentEnemy.hpNow,100);assert.equal(c.currentRun.hp,10);
 assert.equal(!!c.currentRun.companionFx.momentum,false);assert.equal(c.currentEnemy.nemuSleepTurns||0,0);assert.equal(f.calls(),1);
});
test('v313 Tail Sweep is selected before Para dodge and still rolls its accompanying weaken',async()=>{
 const f=fixture('momoko','coin',{v313:true}),{c}=f;
 c.questSave.momoko.level=25;c.currentEnemy.id='feathertail';
 f.roll(0,0,0);await c.performEnemyAttack();
 assert.equal(c.currentRun.hp,42);assert.equal(c.skillState.heroNextAttackMultiplier,.8);
 assert.equal(c.currentRun.companionFx.momentum,true);assert.equal(f.calls(),3);
});
test('v313 Big Bump is selected before Renji counter and still rolls armor break',async()=>{
 const f=fixture('momoko','coin',{v313:true}),{c}=f;
 c.questSave.momoko.level=25;c.currentEnemy.id='chonk';c.currentRun.hp=10;
 c.hubSave.companions.items.parapara.placement='inventory';c.hubSave.companions.items.renji.placement='placed';
 c.hubSave.companions.items.nemunemu.placement='placed';
 f.roll(0,0,.99,0);await c.performEnemyAttack();
 assert.equal(c.currentRun.hp,10);assert.ok(c.currentEnemy.hpNow<100);
 assert.equal(vm.runInContext('v313BattleState.heroArmorBreakHits',c),1);
 assert.equal(c.currentEnemy.nemuSleepTurns||0,0);assert.equal(f.calls(),4);
});

test('v207 committed companion victory does not perform a second fallible shared save',async()=>{
 const f=fixture('peep'),{c}=f;
 Object.assign(c,{actionLocked:false,ui:{chestLayer:{classList:{contains:()=>false}},openChest:{disabled:false,textContent:'Open'},chestSprite:{classList:{add(){}}}},
  styleId:()=> 'normal',visual:()=>({open:'open.png'}),generateRewards:()=>f.reward(),rewardParts:()=>[],patchMimicBuddyAssets(){},refillActiveHeroHpV210(){},nextEncounter(){}});
 const raw=fs.readFileSync(path.join(root,'quest-fixes-v207.js'),'utf8');
 vm.runInContext(raw.match(/^  async function openPendingChestV207\([^]*?^  }/m)[0],c);
 f.roll(0);f.failAt(2);await c.openPendingChestV207();
 assert.equal(f.writes(),1);assert.equal(f.save().coins,250310);assert.equal(c.pendingChest.opened,true);
 assert.equal(c.ui.openChest.textContent,'Continue');assert.equal(c.actionLocked,false);assert.ok(f.next());assert.equal(f.files.get(f.live),'LIVE-SENTINEL');
});

function boundedVictory(f){
 const {c}=f;c.crypto={randomUUID:()=>'TEST-unique-run'};
 Object.assign(c.currentRun,{mode:'normal',index:0,area:'meadow',rank:1,plan:[{type:'enemy',enemyId:'strawbunny'}]});
 c.pendingChest={kind:'normal',enemy:{id:'strawbunny',_defeated:true,hpNow:0}};
 c.DuckieVictoryBegin(c.pendingChest);
 assert.equal(c.pendingChest.victoryId,'TEST-unique-run:0');
}
test('bounded prepared victory cannot overwrite a newer saved balance or unrelated state',()=>{
 const f=fixture('peep'),{c}=f;boundedVictory(f);f.roll(.99);f.failAt(2);
 assert.throws(()=>c.applyRewards(f.reward()),/save failed/);
 const staged=f.save();assert.equal(staged.duckQuestVictoryV1.phase,'prepared');assert.equal(staged.coins,200);
 staged.coins=777;staged.unrelated='newer';f.files.set(f.key,JSON.stringify(staged));
 f.failAt(0);f.roll(0);assert.throws(()=>c.applyRewards(f.reward()),/save failed/);
 assert.equal(f.calls(),0);assert.equal(f.save().coins,777);assert.equal(f.save().unrelated,'newer');
 assert.equal(f.save().duckQuestVictoryV1.phase,'prepared');assert.equal(f.files.get(f.live),'LIVE-SENTINEL');
});
test('failed journal preparation retains selected outcome in RAM; retry stores and awards exactly once',()=>{
 const f=fixture('peep'),{c}=f;boundedVictory(f);f.roll(0);f.failAt(1);
 assert.throws(()=>c.applyRewards(f.reward()),/save failed/);
 assert.equal(f.save().coins,200);assert.equal(f.save().duckQuestVictoryV1,undefined);
 f.failAt(0);f.roll(.99);c.applyRewards(f.reward());
 assert.equal(f.calls(),0);assert.equal(f.save().coins,250310);
 assert.equal(f.save().duckQuestVictoryV1.phase,'committed');assert.ok(f.next());
 c.applyRewards(f.reward());assert.equal(f.save().coins,250310);assert.equal(f.writes(),3);
});
test('Peepers v313 Puffer Guard cannot be dodged; selected direct attack can',async()=>{
 const f=fixture('peep','dodge',{v313:true}),{c}=f;c.questSave.peep.level=25;c.currentEnemy.id='puffer';
 f.roll(0,0);await c.performEnemyAttack();assert.equal(c.currentEnemy.variantGuardHitsRemaining,1);assert.equal(c.currentRun.hp,42);assert.equal(f.calls(),1);
 c.currentEnemy.variantGuardHitsRemaining=0;f.roll(.99,0);await c.performEnemyAttack();assert.equal(c.currentRun.hp,42);assert.equal(f.calls(),2);
});


test('Mushi prepared journal retains exact selected share and notification without duplicate',()=>{
 const f=fixture('shiyu'),{c}=f;boundedVictory(f);f.roll(0,0);f.failAt(2);
 assert.throws(()=>c.applyRewards(f.reward()),/save failed/);
 const j=f.save().duckQuestVictoryV1;assert.equal(j.phase,'prepared');assert.deepEqual(j.mushiNotice,['peep gained +6 EXP!']);assert.equal(f.save().duckQuest.peep.exp,0);assert.equal(c.notes.length,0);
 f.failAt(0);f.roll(.99);c.applyRewards(f.reward());assert.equal(f.calls(),0);assert.equal(f.save().duckQuest.peep.exp,6);
 assert.deepEqual(f.save().duckQuestVictoryV1.mushiNotice,j.mushiNotice);assert.equal(c.notes.length,1);
 c.applyRewards(f.reward());assert.equal(f.save().duckQuest.peep.exp,6);assert.equal(c.notes.length,1);
});
test('Mushi failed share stores an empty notification even following an earlier success',()=>{
 const f=fixture('shiyu'),{c}=f;boundedVictory(f);c.hubSave.companions.items.mushi.flags.lastBattleReward={success:true,recipient:'peep',exp:7,coins:0};f.roll(.99);
 c.applyRewards(f.reward());assert.equal(f.save().companions.items.mushi.flags.lastBattleReward.success,false);assert.deepEqual(f.save().duckQuestVictoryV1.mushiNotice,[]);assert.equal(c.notes.length,0);
});
test('normal family eligibility extends but protected enemy/encounter types remain excluded',()=>{
 const f=fixture('peep'),{c}=f;boundedVictory(f);
 for(const id of ['puffer','licorunt','star-glider','trashcat','pumpkitty','flame-spirit','pudding-snatcher','plushbun']){
   c.currentRun.plan[0]={type:'enemy',enemyId:id};c.pendingChest={kind:'normal',enemy:{id,_defeated:true}};c.DuckieVictoryBegin(c.pendingChest);assert.ok(c.pendingChest.victoryId,id);
 }
 for(const [id,flags,type] of [['porcupin',{},'enemy'],['mimic',{},'enemy'],['bee',{boss:true},'enemy'],['bee',{victoryCaptured:true},'enemy'],['bee',{specialAssistV385:{}},'enemy'],['bee',{},'double-enemy'],['bee',{},'boss']]){
   c.currentRun.plan[0]={type,enemyId:id};c.pendingChest={kind:'normal',enemy:{id,_defeated:true,...flags}};c.DuckieVictoryBegin(c.pendingChest);assert.equal(c.pendingChest.victoryId,undefined,id+' '+type);
 }
});

test('pre-Open defeat checkpoint writes identity only and preserves original prepared output',async()=>{
 const f=fixture('peep','coin',{defeatReady:true}),{c}=f;boundedVictory(f);f.roll(0);
 await c.enemyDefeated();const defeat=f.save().duckQuestVictoryV1;
 assert.equal(defeat.phase,'defeated');assert.equal(defeat.id,'TEST-unique-run:0');assert.equal(f.save().coins,200);assert.equal(f.calls(),0);
 f.failAt(3);assert.throws(()=>c.applyRewards(f.reward()),/save failed/);
 const prepared=f.save().duckQuestVictoryV1;assert.equal(prepared.phase,'prepared');assert.equal(prepared.id,defeat.id);assert.equal(f.save().coins,200);
 f.failAt(0);f.roll(.99);c.applyRewards(f.reward());assert.equal(f.calls(),0);assert.equal(f.save().coins,250310);assert.equal(f.save().duckQuestVictoryV1.phase,'committed');
});
test('newer save following pre-Open defeat cannot be overwritten',async()=>{
 const f=fixture('peep','coin',{defeatReady:true}),{c}=f;boundedVictory(f);await c.enemyDefeated();
 const newer=f.save();newer.coins=555;f.files.set(f.key,JSON.stringify(newer));f.roll(0);
 assert.throws(()=>c.applyRewards(f.reward()),/save failed/);assert.equal(f.calls(),0);assert.equal(f.save().coins,555);
});
