// Executes current production reward functions and companion wrappers in an
// isolated Node VM. DOM presentation and unrelated engine dependencies are stubs.
// No real save, browser, or deployment. A browser rerun is still required.
const test=require('node:test'), assert=require('node:assert/strict'), fs=require('node:fs'), path=require('node:path'),vm=require('node:vm');
const A=require('../companion-abilities.js');
const root=process.env.DD_QUEST_SOURCE||path.join(__dirname,'../duck-quest/js');
const engine=fs.readFileSync(path.join(root,'game-v96.js'),'utf8');
function source(name){
 const re=new RegExp('^(?:async )?function '+name+'\\([^]*?^}', 'm');
 const m=engine.match(re);assert.ok(m,name);return m[0];
}
function fixture(hero, boost='coin'){
 const ids=['peep','momoko','shiyu','nico'], records={};
 for(const [id,owner] of [['peepers','peep'],['mushi','shiyu'],['parapara','momoko'],['renji','momoko'],['nemunemu','momoko'],['mimori','momoko']])records[id]={owner,unlocked:true,placement:'inventory',affection:0,flags:{}};
 records[hero==='peep'?'peepers':hero==='shiyu'?'mushi':'parapara'].placement='placed';
 records.peepers.flags.selection={boost,runId:'TEST-run',cycle:0};
 const questSave=Object.fromEntries(ids.map(id=>[id,{level:1,exp:0,areas:{meadow:{unlockedRank:1,lastRank:1}},lastArea:'meadow',iconBackground:'white'}]));
 const hubSave={coins:200,duckQuest:questSave,unlockedCharacters:ids.slice(0,3),companions:{items:records},unrelated:'preserve'};
 const key='dd-test:duckHabitHubSave_v1', live='duckHabitHubSave_v1';let writes=0,fail=0;
 const files=new Map([[key,JSON.stringify(hubSave)],[live,'LIVE-SENTINEL']]);
 const elements=[]; function elem(tag){const e={tag,style:{},children:[],classList:{add(){},remove(){}},append(...v){this.children.push(...v)},addEventListener(k,f){this[k]=f},remove(){this.removed=true}};elements.push(e);return e}
 let rolls=[],calls=0;const math=Object.create(Math);math.random=()=>{calls++;return rolls.length?rolls.shift():.99};
 const c={console,Math:math,MAX_LEVEL:999,HUB_SAVE_KEY:key,hubSave,questSave,activeCharacterId:hero,QUEST_CHARACTER_IDS:ids,QUEST_NPC_HEROES:{nico:{idle:['nico.png']}},QUEST_CHARACTER_NAMES:Object.fromEntries(ids.map(x=>[x,x])),npcQuestUnlocked:id=>id==='nico',currentRun:{mode:'stage',hp:42,maxHp:42,coinsEarned:0,expEarned:0,happinessEarned:0,companionFx:{runId:'TEST-run',cycle:0,victories:0}},currentEnemy:{name:'TEST Enemy',id:'strawbunny',hpNow:100,maxHp:100,attackNow:100},pendingChest:{enemy:{id:'strawbunny'}},skillState:{},modifiers:{},notes:[],localStorage:{getItem(k){return files.get(k)||null},setItem(k,v){assert.equal(k,key);writes++;if(fail&&writes===fail)throw Error('TEST write fault');files.set(k,v)}},document:{createElement:elem,createTextNode:x=>x,body:elem('body'),getElementById:id=>elements.find(e=>e.id===id&&!e.removed)},setTimeout(){},requestAnimationFrame(){},activeHeroProgress(){return c.questSave[c.activeCharacterId]},affectionRewardMultiplier(id=hero){return c.modifiers[id]||1},grantQuestHappiness:n=>n,unlockLevelIconBackgrounds:()=>[],renderMeta(){},renderBattleItems(){},renderPeepHp(){},renderEnemyHp(){},setMessage(){},showFloat(){},sleep:async()=>{},activeEnemyUi:()=>({sprite:elem('img')}),activeHeroVisual:()=>elem('img'),heroDisplayName:()=>hero,heroSkillDealsDamage:()=>true,peepStats:()=>({attack:10,defense:2,maxHp:42}),activeCharmByFamily:()=>null,setHeroFrame(){},heroHurtFrame(){},addHeroVisualClass(){},removeHeroVisualClass(){},restoreHeroIdleFrame(){},applyEnemyBurnTick:async()=>false,enemyTurn:async()=>{},useSkill:async()=>{},enemyTurnSequence:async()=>{},endRun(){},enemyDefeated:async()=>{},beginRun(){},startEncounter(){},DuckieCompanionAbilities:A,DuckieCompanionNotes:{mushi:lines=>c.notes.push(lines)}};
 c.window=c;vm.createContext(c);
 for(const n of ['persistAll','expNeeded','ensureCurrentRunRewardCollections','grantExp','availableQuestCharacters','applyRewards','tryEnemySpecialVariantMove','performEnemyAttack'])vm.runInContext(source(n),c);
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
