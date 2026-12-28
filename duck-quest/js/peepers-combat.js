/* Duckie Days Update 1 — Peepers' Lucky Boost for Peep (04-Combat.md §10).
   Implemented here: selection lifecycle, Attack / Defense / Max HP / Dodge /
   Regeneration / EXP / Coin boosts, the 1% SUPER Lucky Jackpot with a persisted
   celebration, and the battle banner.    Crit, Shiny, Mimic, Loot and Rare hooks are wired. */
(function(){
  "use strict";
  const A=window.DuckieCompanionAbilities;
  if(!A||typeof applyRewards!=="function") return;

  const NAMES={attack:"Attack",defense:"Defense",maxHp:"Maximum HP",dodge:"Dodge",critChance:"Critical Chance",
    critDamage:"Critical Damage",regeneration:"Regeneration",exp:"EXP",coin:"Coin",loot:"Loot",
    shiny:"Shiny Encounter",rare:"Rare Encounter",mimic:"Mimic Encounter"};

  function record(){
    const rec=hubSave?.companions?.items?.peepers;
    if(!rec) return null;
    if(!rec.flags||typeof rec.flags!=="object") rec.flags={};
    return rec;
  }
  function state(){
    const rec=record();
    const active=!!rec&&rec.unlocked===true&&rec.placement==="placed"&&activeCharacterId==="peep";
    return {rec,active,affection:rec?rec.affection:0,value:A.peepersStrength(rec?rec.affection:0)};
  }
  function runFx(){
    if(!currentRun) return null;
    if(!currentRun.companionFx) currentRun.companionFx={};
    const fx=currentRun.companionFx;
    if(!fx.runId) fx.runId=`${Date.now().toString(36)}${Math.random().toString(36).slice(2,8)}`;
    if(!Number.isInteger(fx.cycle)) fx.cycle=0;
    if(!Number.isInteger(fx.victories)) fx.victories=0;
    return fx;
  }

  // Selects once per boss cycle while Peepers is active; the saved selection
  // survives refresh and removal inside the same cycle.
  let planPick=null,pendingPick=null;
  function currentBoost(){
    const s=state();
    const fx=runFx();
    if(!s.active||!fx) return null;
    const sel=s.rec.flags.selection;
    if(sel&&sel.runId===fx.runId&&sel.cycle===fx.cycle) return sel.boost;
    const history=Array.isArray(s.rec.flags.history)?s.rec.flags.history:[];
    // A fresh run adopts the boost already used to generate its encounter plan.
    const adopt=pendingPick&&fx.cycle===0&&fx.victories===0?pendingPick.boost:null;
    pendingPick=null;
    const boost=adopt||A.selectBoost(s.affection,history,Math.random);
    s.rec.flags.history=[...history,boost].slice(-8);
    s.rec.flags.selection={boost,runId:fx.runId,cycle:fx.cycle};
    scaleMaxHp();
    persistAll();
    return boost;
  }
  let scaling=false;
  function scaleMaxHp(){
    if(!currentRun||scaling) return;
    scaling=true;
    try{
      const oldMax=currentRun.maxHp,next=peepStats().maxHp;
      if(next!==oldMax&&currentRun.hp>0){
        currentRun.hp=Math.min(next,Math.ceil(currentRun.hp/oldMax*next));
        currentRun.maxHp=next;
        renderPeepHp();
      }
    }finally{scaling=false;}
  }

  const oldStats=peepStats;
  peepStats=function(){
    const s=oldStats.apply(this,arguments);
    if(activeCharacterId!=="peep") return s;
    const st=state();
    const sel=st.active&&currentRun?st.rec.flags.selection:null;
    const fx=currentRun?.companionFx;
    if(!sel||!fx||sel.runId!==fx.runId||sel.cycle!==fx.cycle) return s;
    const mul=v=>Math.ceil(v*(1+st.value/100)-1e-9);
    if(sel.boost==="attack") return {...s,attack:mul(s.attack)};
    if(sel.boost==="defense") return {...s,defense:mul(s.defense)};
    if(sel.boost==="maxHp") return {...s,maxHp:mul(s.maxHp)};
    return s;
  };

  const oldBegin=beginRun;
  beginRun=function(){
    const result=oldBegin.apply(this,arguments);
    if(currentRun?.mode==="normal"&&typeof globalThis.crypto?.randomUUID==="function")
      currentRun.victoryRunId ||= crypto.randomUUID();
    if(currentRun&&state().active){runFx();currentBoost();renderBanner();}
    return result;
  };
  function rotateForNextStage(){
    const fx=runFx();
    if(fx?.rotateAfterBoss){fx.rotateAfterBoss=false;fx.cycle++;currentBoost();}
  }
  // Endless generates the next encounter before startEncounter.
  if(typeof makeEndlessEncounter==="function"){
    const oldEndless=makeEndlessEncounter;
    makeEndlessEncounter=function(){rotateForNextStage();return oldEndless.apply(this,arguments);};
  }
  const oldStart=startEncounter;
  startEncounter=function(){
    rotateForNextStage();
    const result=oldStart.apply(this,arguments);
    currentBoost();
    renderBanner();
    if(pendingChest?.kind==="rare"&&!pendingChest.revealMimic&&!pendingChest.victoryId&&eligibleVictory(pendingChest)){
      try{checkpointDefeat(pendingChest);}catch(error){console.warn("Could not save rare chest",error);}
    }
    return result;
  };

  const oldAttack=performEnemyAttack;
  async function peepersDirectAttack(original,multiplier,label,lifeDrainHeal){
    if(currentBoost()==="dodge"&&currentEnemy&&Math.random()<state().value/100){
      const refs=activeEnemyUi();
      setMessage(label||`${currentEnemy.name} attacks!`);
      refs.sprite?.classList.add("attack-pop");await sleep(300);refs.sprite?.classList.remove("attack-pop");
      setMessage("Peep dodged the attack!");
      await sleep(500);
      return 0;
    }
    return original.call(this,multiplier,label,lifeDrainHeal);
  }
  // Do not roll a dodge before v313 chooses between a direct hit and Guard.
  performEnemyAttack=async function(multiplier=1,label="",lifeDrainHeal=0){
    if(!label&&window.DuckieV313HasNormalMove?.())return oldAttack.apply(this,arguments);
    return peepersDirectAttack.call(this,oldAttack,multiplier,label,lifeDrainHeal);
  };
  const selectedDirect=window.DuckieMomokoEnemyMove?.resolveDirectAttack;
  if(selectedDirect)window.DuckieMomokoEnemyMove.resolveDirectAttack=function(original,multiplier,label,lifeDrainHeal){
    const resolve=(m,l,h)=>selectedDirect.call(this,original,m,l,h);
    return peepersDirectAttack.call(this,resolve,multiplier,label,lifeDrainHeal);
  };

  const oldSequence=enemyTurnSequence;
  enemyTurnSequence=async function(){
    const result=await oldSequence.apply(this,arguments);
    if(currentBoost()==="regeneration"&&currentRun?.hp>0&&currentEnemy&&currentEnemy.hpNow>0){
      const amount=Math.min(currentRun.maxHp-currentRun.hp,Math.ceil(currentRun.maxHp*state().value/100-1e-9));
      if(amount>0){
        currentRun.hp+=amount;renderPeepHp();showFloat(`+${amount}`,"heal","peep");
        await sleep(450);
      }
    }
    return result;
  };

  // --- Jackpot ---------------------------------------------------------------
  function levelRoom(p){return p.level>=MAX_LEVEL?0:MAX_LEVEL-p.level;}
  function raise(p,levels){
    const oldLevel=p.level,newLevel=Math.min(MAX_LEVEL,oldLevel+levels);
    p.exp=newLevel>=MAX_LEVEL?0:A.carryFraction(p.exp,expNeeded(oldLevel),expNeeded(newLevel));
    p.level=newLevel;
    return {from:oldLevel,to:newLevel,gained:newLevel-oldLevel};
  }

  function runJackpot(boost,st){
    const result={success:false,affection:st.affection,boost,grants:[],coins:0,overflowCoins:0,acknowledged:false};
    if(!A.jackpotRolls(boost,Math.random)) return result;
    result.success=true;
    if(boost==="coin"){
      result.coins=A.jackpotCoinAmount(st.affection);
      hubSave.coins=Math.max(0,Number(hubSave.coins)||0)+result.coins;
      return result;
    }
    const unlocked=availableQuestCharacters();
    const others=unlocked.filter(id=>id!=="peep"&&questSave[id]&&typeof questSave[id]==="object")
      .map(id=>({id,room:levelRoom(questSave[id])}));
    const plan=A.distributeJackpotLevels({affection:st.affection,peepRoom:levelRoom(activeHeroProgress()),others},Math.random);
    plan.grants.forEach(g=>{
      const p=g.id==="peep"?activeHeroProgress():questSave[g.id];
      const r=raise(p,g.levels);
      result.grants.push({id:g.id,name:QUEST_CHARACTER_NAMES[g.id]||g.id,from:r.from,to:r.to,gained:r.gained});
      if(g.id==="peep"&&currentRun){
        const levels=[];for(let l=r.from+1;l<=r.to;l++) levels.push(l);
        currentRun.levelsGained.push(...levels);
        try{unlockLevelIconBackgrounds(levels);}catch(e){}
      }
    });
    result.totalLevels=plan.total;
    result.overflowCoins=plan.overflowCoins;
    if(plan.overflowCoins>0) hubSave.coins=Math.max(0,Number(hubSave.coins)||0)+plan.overflowCoins;
    return result;
  }

  window.DuckiePeepersReward={
    adjust(rewards){
      const st=state();
      if(!st.active||!pendingChest?.enemy)return;
      const boost=currentBoost();
      if(boost==="exp"&&rewards.exp>0)rewards.exp=Math.ceil(rewards.exp*(1+st.value/100)-1e-9);
      if(boost==="coin"&&rewards.coins>0)rewards.coins=Math.ceil(rewards.coins*(1+st.value/100)-1e-9);
    }
  };
  const oldApply=applyRewards;
  function applyCompanionBattleRewards(rewards){
    const st=state();
    const victory=!!pendingChest?.enemy;
    const boss=!!pendingChest?.enemy?.boss;
    const boost=st.active&&rewards&&victory?currentBoost():null;
    const fx=runFx();
    const result=oldApply.apply(this,arguments);
    if(boss&&fx) fx.rotateAfterBoss=true;
    if((boost==="exp"||boost==="coin")&&fx){
      fx.victories++;
      const key=`${fx.runId}:${fx.victories}`;
      if(st.rec.flags.processedKey!==key){
        const jackpot=runJackpot(boost,st);
        st.rec.flags.processedKey=key;
        st.rec.flags.jackpot=jackpot;
        persistAll();
        renderMeta();
        if(jackpot.success) window.DuckieBattleRewardAfterCommit(()=>showCelebration(record().flags.jackpot,false));
      }
    }
    return result;
  };

  // Synchronous eligible battle reward transaction. The prior reward chain
  // writes the shared TEST/normal hub key several times; defer those writes
  // until the complete award (including Mushi/Jackpot) is ready.
  const battleCommits=new WeakMap();
  let afterCommit=null;
  const clone=value=>JSON.parse(JSON.stringify(value));
  const replace=(target,data)=>{for(const key of Object.keys(target))delete target[key];Object.assign(target,clone(data));};
  const snapshot=()=>({hub:clone(hubSave),quest:clone(questSave),run:clone(currentRun),pendingPick:pendingPick?clone(pendingPick):null});
  function restore(s){
    replace(hubSave,s.hub);replace(questSave,s.quest);hubSave.duckQuest=questSave;
    replace(currentRun,s.run);pendingPick=s.pendingPick?clone(s.pendingPick):null;
  }
  window.DuckieBattleRewardAfterCommit=(fn,presentation)=>{if(afterCommit)afterCommit.push({fn,presentation});else fn();};
  // Bounded saved-victory journal: ordinary single-enemy Peep/Shiyu
  // companion victories, from completed defeat through Open. All phases share the authoritative save key.
  // Explicit normal families from v313, spooky v354, shared v356 and extra v359
  // pools: no rare/gimmick families, even when a rare encounter uses type enemy.
  const ORDINARY_VICTORY_FAMILIES=new Set([
    "bee","cat-slime","flower","acorn-mouse","catterpillar","feathertail","strawbunny",
    "cool-seagull","sea-turtle","seaunicorn","sea-star","catfish","puffer","shrimpie",
    "apple-baby","gummy-worm","pudding-pig","gingerlolly","candycane-deer","licorunt","pretzette","pudding-snatcher","jellybeanie",
    "star-mouse","puff-fairy","asterfox","horse","tulipa","snoud","star-glider","cloud-bunny","lunar-moth","whispurr",
    "chonk","skater-squirrel","bearista","cool-dee","traffic-cone-witch","trashcat",
    "pumpkitty","vampire-bat","webby","voodoo-dollie","dizzy-mushie","nurse-boo-boo","flame-spirit"
  ]);
  function mushiActive(){
    const rec=hubSave?.companions?.items?.mushi;
    return activeCharacterId==="shiyu"&&rec?.unlocked===true&&rec.placement==="placed";
  }
  function showSavedMushiNotice(j){
    if(j.hero==="shiyu"&&Array.isArray(j.mushiNotice)&&j.mushiNotice.length)
      window.DuckieCompanionNotes?.mushi(j.mushiNotice);
  }
  const VICTORY="duckQuestVictoryV1";
  let observedVictoryRaw=null;
  function diskState(){const raw=localStorage.getItem(HUB_SAVE_KEY);return {raw,data:JSON.parse(raw||"{}")};}
  function withoutVictory(data){const copy={...data};delete copy[VICTORY];return JSON.stringify(copy);}
  const BOSS_VICTORY_FAMILIES=new Set([
    "mushroom-cat","tree-squirrel","scarrie","vampire-squid","jellybun","bottle-fairy",
    "gummy-shark","cream-fox","aries","cherub-duck","three-mice-trench-coat","stoplight-owl","lil-king",
    "miss-wick","spider-maid","pumpkin-knight","pancake-ray"
  ]);
  const beforeVictoryDefeat=enemyDefeated;
  enemyDefeated=async function(options={}){
    if(options.captured&&currentEnemy){
      currentEnemy.victoryCaptured=true;
      // Only a previously committed ordinary capture is eligible. The catch
      // itself is never replayed by chest recovery.
      const owned=diskState().data.buddies?.collection?.[buddyKeyForEnemy(currentEnemy)];
      if(owned&&Number(owned.quantity)>0)currentEnemy.victoryCaptureCommitted=true;
    }
    const finished=await beforeVictoryDefeat.apply(this,arguments);
    if(finished===true&&pendingChest?.enemy){
      try{
        const j=hubSave[VICTORY];
        if(options.captured&&j?.phase==="defeated"&&j.runId===currentRun?.victoryRunId&&j.chest.enemy.id===pendingChest.enemy.id)
          pendingChest.victoryId=j.id;
        if(stagedCapture?.j?.id&&stagedCapture.j.id===pendingChest.victoryId)return finished;
        checkpointDefeat(pendingChest);
      }
      catch(error){console.warn("Could not save unopened victory; retry Open in this page",error);setMessage("Could not save this victory yet. Tap Open to retry.");}
    }
    return finished;
  };
  function ordinaryFoe(enemy){
    return enemy?._defeated===true&&(!enemy.victoryCaptured||enemy.victoryCaptureCommitted===true)&&!enemy.specialAssistV385;
  }
  function eligibleVictory(chest,run=currentRun,hero=activeCharacterId){
    if(run?.mode!=="normal"||!Number.isInteger(run.index)||!chest||
       chest.revealMimic||chest.mystery||chest.specialAssistV385)return false;
    const encounter=run.plan?.[run.index];
    if(chest.kind==="event"&&!chest.enemy&&["lucky-picnic","wishing-fountain"].includes(chest.eventType))
      return encounter?.type===chest.eventType&&typeof EVENT_CHOICE_SETS!=="undefined"&&EVENT_CHOICE_SETS[chest.eventType]?.some(c=>c.id===chest.eventChoice);
    if(!chest.enemy&&chest.kind==="rare"&&encounter?.type==="rare-chest"&&chest.mimicChestStyle==="lucky")return true;
    if(!chest.enemy&&chest.kind==="hidden-treasure"&&chest.hiddenTreasure===true&&encounter?.type==="mystery-chest"&&chest.mimicChestStyle==="amethyst")return true;
    if(chest.eventType||!ordinaryFoe(chest.enemy))return false;
    if(chest.kind==="normal")
      return !chest.enemy.boss&&!chest.doubleTrouble&&(
        encounter?.type==="enemy"&&encounter.enemyId===chest.enemy.id&&(ORDINARY_VICTORY_FAMILIES.has(chest.enemy.id)||chest.enemy.id==="plushbun"||chest.enemy.id==="porcupin"&&chest.enemy._cozyDropV298&&typeof chest.cozyDropV298==="string")||
        encounter?.type==="enemy"&&encounter.enemyId==="gift-mimic"&&chest.enemy.id==="gift-mimic"&&!chest.enemy.victoryCaptured&&["regular","lucky","shiny"].includes(chest.enemy.giftStyle)&&chest.giftReward&&JSON.stringify(chest.giftReward)===JSON.stringify(chest.enemy.giftReward)||
        chest.enemy.id==="mimic"&&(
          encounter?.type==="mimic"&&chest.enemy.mimicChestStyle==="regular"||
          encounter?.type==="rare-chest"&&chest.enemy.mimicChestStyle==="lucky"||
          encounter?.type==="healthy-chest"&&chest.enemy.mimicChestStyle==="healthy"||
          encounter?.type==="mystery-chest"&&chest.enemy.mimicChestStyle==="amethyst"&&chest.enemy.shiny===true)
      );
    // A fully defeated two-enemy ordinary encounter only, with slot identities
    // matching the plan. A partial double battle never creates a victory receipt.
    if(chest.kind==="double-trouble"&&chest.doubleTrouble&&encounter?.type==="double-enemy"){
      const foes=chest.enemies;
      return Array.isArray(foes)&&foes.length===2&&encounter.enemyIds?.length===2&&
        foes.every(e=>ordinaryFoe(e)&&!e.shiny&&!e.victoryCaptured&&!e.boss&&ORDINARY_VICTORY_FAMILIES.has(e.id)&&[0,1].includes(e._doubleSlot)&&encounter.enemyIds[e._doubleSlot]===e.id)&&
        new Set(foes.map(e=>e._doubleSlot)).size===2&&foes.some(e=>e._doubleSlot===chest.enemy._doubleSlot&&e.id===chest.enemy.id);
    }
    // Shiyu's boss continuation supports the single Yukine reunion only,
    // excluding Luv Birdie focus until that independent mutation is covered.
    return (hero==="peep"||hero==="shiyu"&&window.DuckieLoveInterests?.canRecoverShiyuBoss?.())&&run.index===3&&chest.kind==="boss"&&encounter?.type==="boss"&&
      encounter.enemyId===chest.enemy.id&&chest.enemy.boss&&!chest.enemy.shiny&&!chest.enemy.victoryCaptured&&!chest.doubleTrouble&&BOSS_VICTORY_FAMILIES.has(chest.enemy.id);
  }
  function matchingVictory(chest){
    const j=hubSave[VICTORY];
    return j&&chest?.victoryId===j.id&&currentRun?.victoryRunId===j.runId?j:null;
  }
  // The production catch and Trading Card wrappers run synchronously with
  // intermediate writes suppressed. A selected successful catch is prepared
  // against the original save, then the full award and defeat receipt commit
  // together. Unselected throws and mid-battle continuation are not replayed.
  let stagedCapture=null;
  function capturePatch(before,after){
    const patch={};
    for(const key of new Set([...Object.keys(before.hub),...Object.keys(after.hub)]))
      if(key!==VICTORY&&key!=="duckQuest"&&JSON.stringify(before.hub[key])!==JSON.stringify(after.hub[key]))
        patch[key]=Object.hasOwn(after.hub,key)?{value:after.hub[key]}:{remove:true};
    if(JSON.stringify(before.quest)!==JSON.stringify(after.quest))patch.duckQuest={value:after.quest};
    return patch;
  }
  function commitCapture(j){
    const {data}=diskState();
    if(JSON.stringify(data[VICTORY])!==JSON.stringify(j)||withoutVictory(data)!==j.base)
      throw saveError(new Error("Catch conflicts with newer save"));
    for(const [key,change] of Object.entries(j.patch)){
      if(change.remove)delete data[key];else data[key]=change.value;
    }
    const receipt={version:1,phase:"defeated",id:j.id,runId:j.runId,hero:j.hero,run:j.run,chest:j.chest,base:withoutVictory(data)};
    data[VICTORY]=receipt;
    localStorage.setItem(HUB_SAVE_KEY,JSON.stringify(data));
    replace(hubSave,data);replace(questSave,data.duckQuest);hubSave.duckQuest=questSave;
    if(j.phase==="defeat-prepared")replace(currentRun,j.run);
    stagedCapture=null;
  }
  function prepareCapture(tx){
    const {raw,data}=diskState();
    if(data[VICTORY]?.id===tx.j.id&&data[VICTORY].phase===tx.j.phase){
      if(JSON.stringify(data[VICTORY])!==JSON.stringify(tx.j))throw saveError(new Error("Catch receipt changed"));
      commitCapture(tx.j);return;
    }
    if(raw!==tx.raw||data[VICTORY])throw saveError(new Error("Catch conflicts with newer save"));
    data[VICTORY]=tx.j;
    localStorage.setItem(HUB_SAVE_KEY,JSON.stringify(data));hubSave[VICTORY]=tx.j;
    commitCapture(tx.j);
  }
  window.DuckieCaptureStart=(pon,target,shinySave=false)=>{
    if(shinySave&&(pon.id!=="buddy-pon"||!canShinySave(target)))return null;
    if(!(state().active||mushiActive())||currentRun?.mode!=="normal"||
       currentRun.plan?.[currentRun.index]?.type!=="enemy"||
       currentRun.plan[currentRun.index].enemyId!==target.id||!ORDINARY_VICTORY_FAMILIES.has(target.id)||
       target.boss||target.specialAssistV385||typeof crypto?.randomUUID!=="function")return null;
    const {raw,data}=diskState();
    if(data[VICTORY])return null;
    currentRun.victoryRunId ||= crypto.randomUUID();
    const before=snapshot(),realPersist=persistAll;
    try{persistAll=()=>{};if(!shinySave&&!consumeHubItem(pon.id,1))return null;}
    finally{persistAll=realPersist;}
    return {raw,before,pon:pon.id};
  };
  window.DuckieCaptureResolve=(tx,success,target)=>{
    try{
      if(!tx.after){
        const realPersist=persistAll;
        try{
          persistAll=()=>{};
          if(success)tx.buddy=clone(captureBuddy(target));
          tx.after=snapshot();
        }finally{persistAll=realPersist;}
        restore(tx.before);
        if(success){
          const enemy=clone(target);enemy._defeated=true;enemy.hpNow=0;enemy.victoryCaptured=true;enemy.victoryCaptureCommitted=true;
          const id=currentRun.victoryRunId+":"+currentRun.index;
          const chest={kind:"normal",revealMimic:false,enemy,enemies:[enemy],doubleTrouble:false,victoryId:id};
          tx.j={version:1,phase:"capture-prepared",id,runId:currentRun.victoryRunId,hero:activeCharacterId,
            base:withoutVictory(JSON.parse(tx.raw||"{}")),run:clone(currentRun),chest,patch:capturePatch(tx.before,tx.after)};
        }
      }
      if(success){stagedCapture=tx;prepareCapture(tx);target.victoryCaptureCommitted=true;}
      else{
        if(diskState().raw!==tx.raw)throw saveError(new Error("Throw conflicts with newer save"));
        const before=snapshot();
        try{restore(tx.after);persistAll();}catch(error){restore(before);throw error;}
      }
      return {buddy:tx.buddy};
    }catch(error){
      console.warn("Could not save selected catch/throw",error);
      if(success&&tx.j){
        currentEnemy=clone(tx.j.chest.enemy);actionLocked=false;
        ui.commandGrid.classList.add("hidden");ui.enemyCombatant.classList.add("hidden");showChest(clone(tx.j.chest));
      }
      setMessage(success?"Could not save catch. Tap Open to retry.":"Could not save throw. Tap Retry save.");
      return {pending:true};
    }
  };
  // A rescue outside the bounded single-encounter recovery path uses the
  // original capture, Box and card wrappers in one save. No inventory grant/debit.
  window.DuckieShinySaveCapture=(target,raw)=>{
    const before=snapshot(),realPersist=persistAll;
    try{
      const saved=diskState();
      if(saved.raw!==raw||saved.data[VICTORY]||!canShinySave(target))throw new Error("Shiny Save conflicts with current save");
      persistAll=()=>{};
      const buddy=clone(captureBuddy(target));
      persistAll=realPersist;
      if(diskState().raw!==raw)throw new Error("Shiny Save conflicts with newer save");
      persistAll();
      return {buddy};
    }catch(error){
      restore(before);
      console.warn("Could not save rescued shiny",error);
      return {pending:true};
    }finally{persistAll=realPersist;}
  };
  // Select Porcupin's existing separate cozy award once at completed defeat.
  window.DuckiePorcupinDefeat=(defeated,rollDrop)=>{
    if(!(state().active||mushiActive())||currentRun?.mode!=="normal"||
       currentRun.plan?.[currentRun.index]?.type!=="enemy"||currentRun.plan[currentRun.index].enemyId!=="porcupin"||
       defeated.id!=="porcupin"||defeated.victoryCaptured||defeated.specialAssistV385||defeated.boss||
       pendingChest?.kind!=="normal"||pendingChest.doubleTrouble||diskState().data[VICTORY]||typeof crypto?.randomUUID!=="function")return false;
    const {raw,data}=diskState();currentRun.victoryRunId ||= crypto.randomUUID();
    const before=snapshot(),realPersist=persistAll;let after,reward;
    try{persistAll=()=>{};reward=rollDrop(defeated);after=snapshot();}
    finally{persistAll=realPersist;restore(before);}
    pendingChest.cozyDropV298=reward;
    pendingChest.victoryId=currentRun.victoryRunId+":"+currentRun.index;
    const j={version:1,phase:"defeat-prepared",id:pendingChest.victoryId,runId:currentRun.victoryRunId,hero:activeCharacterId,
      base:withoutVictory(data),run:after.run,chest:clone(pendingChest),patch:capturePatch(before,after)};
    stagedCapture={j,raw};
    try{prepareCapture(stagedCapture);setMessage(`Porcupin left behind ${reward}! ♡`);ui.chestCaption.textContent="Porcupin's Cozy Drop!";}
    catch(error){console.warn("Could not save cozy reward",error);setMessage("Could not save cozy reward. Tap Open to retry.");}
    return true;
  };
  window.DuckieVictoryBegin=chest=>{
    try{
      if(stagedCapture&&stagedCapture.j.id===chest?.victoryId)prepareCapture(stagedCapture);
      else if(["capture-prepared","defeat-prepared"].includes(matchingVictory(chest)?.phase))commitCapture(matchingVictory(chest));
    }catch(error){throw saveError(error);}

    const existing=matchingVictory(chest);
    if(existing?.phase==="defeated"){
      const {data}=diskState();
      if(!(state().active||mushiActive())||JSON.stringify(data[VICTORY])!==JSON.stringify(existing)||withoutVictory(data)!==existing.base)
        throw saveError(new Error("Saved defeat conflicts with newer save"));
      return;
    }
    if(!(state().active||mushiActive())||!eligibleVictory(chest)||typeof globalThis.crypto?.randomUUID!=="function"||
       (typeof befriendAttempted!=="undefined"&&befriendAttempted))return;
    const {data}=diskState();
    if(data[VICTORY]){
      if(data[VICTORY].id!==chest.victoryId)throw saveError(new Error("Another victory is pending"));
      if(data[VICTORY].phase==="defeated"&&withoutVictory(data)!==data[VICTORY].base)
        throw saveError(new Error("Saved defeat conflicts with newer save"));
      return;
    }
    currentRun.victoryRunId ||= crypto.randomUUID();
    chest.victoryId ||= currentRun.victoryRunId+":"+currentRun.index;
  };
  function checkpointDefeat(chest){
    window.DuckieVictoryBegin(chest);
    if(!chest.victoryId)return;
    const {data}=diskState();
    if(data[VICTORY])return;
    const j={version:1,phase:"defeated",id:chest.victoryId,runId:currentRun.victoryRunId,
      hero:activeCharacterId,base:withoutVictory(data),run:clone(currentRun),chest:clone(chest)};
    data[VICTORY]=j;
    try{localStorage.setItem(HUB_SAVE_KEY,JSON.stringify(data));}
    catch(error){throw saveError(error);}
    hubSave[VICTORY]=j;
  }
  window.DuckieVictoryCheckpointEvent=chest=>{if(eligibleVictory(chest))checkpointDefeat(chest);return Boolean(chest.victoryId);};
  function prepareVictory(chest,tx){
    const {raw,data}=diskState();
    const previous=data[VICTORY];
    if(raw!==tx.savedBefore||(previous&&(previous.phase!=="defeated"||previous.id!==chest.victoryId||previous.base!==withoutVictory(data)||JSON.stringify(previous)!==JSON.stringify(matchingVictory(chest)))))
      throw saveError(new Error("Save changed since reward selection"));
    const base=withoutVictory(data),patch={};
    const a=tx.after.hub,b=tx.before.hub;
    // Only fields actually changed by the production reward chain are replayed.
    for(const key of new Set([...Object.keys(a),...Object.keys(b)])){
      if(key!==VICTORY&&key!=="duckQuest"&&JSON.stringify(a[key])!==JSON.stringify(b[key]))
        patch[key]=Object.hasOwn(a,key)?{value:a[key]}:{remove:true};
    }
    if(JSON.stringify(tx.after.quest)!==JSON.stringify(tx.before.quest))patch.duckQuest={value:tx.after.quest};
    const j={version:1,phase:"prepared",id:chest.victoryId,runId:currentRun.victoryRunId,
      hero:activeCharacterId,base,patch,run:tx.before.run,chest:clone(chest),
      afterRun:tx.after.run,input:tx.input,output:tx.output,pendingPick:tx.after.pendingPick,
      mushiNotice:tx.notifications.find(n=>n.presentation?.kind==="mushi")?.presentation?.lines||[]};
    data[VICTORY]=j;
    try{localStorage.setItem(HUB_SAVE_KEY,JSON.stringify(data));}
    catch(error){throw saveError(error);}
    hubSave[VICTORY]=j;
    return j;
  }
  function commitVictory(j,tx,rewards){
    const {data}=diskState();
    if(data[VICTORY]?.id!==j.id||data[VICTORY]?.phase!=="prepared"||
       JSON.stringify(data[VICTORY])!==JSON.stringify(j)||withoutVictory(data)!==j.base)
      throw saveError(new Error("Saved victory conflicts with newer save"));
    const before=snapshot();
    const receipt={version:1,phase:"committed",id:j.id,runId:j.runId,hero:j.hero,
      run:j.afterRun,chest:j.chest,output:j.output,mushiNotice:j.mushiNotice||[]};
    try{
      for(const [key,change] of Object.entries(j.patch)){
        if(change.remove)delete data[key];else data[key]=change.value;
      }
      data[VICTORY]=receipt;
      replace(hubSave,data);replace(questSave,data.duckQuest);hubSave.duckQuest=questSave;
      replace(currentRun,j.afterRun);pendingPick=j.pendingPick?clone(j.pendingPick):null;
      persistAll();
    }catch(error){restore(before);throw saveError(error);}
    observedVictoryRaw=localStorage.getItem(HUB_SAVE_KEY);
    if(tx)finishCommit(tx,rewards);
    else{replace(rewards,j.output);renderMeta();showSavedMushiNotice(receipt);restorePending();}
  }
  let stagedBossFinish=null,stagedSceneChoice=null;
  function guardedReceipt(j){
    const {raw,data}=diskState();
    if(raw!==observedVictoryRaw||JSON.stringify(data[VICTORY])!==JSON.stringify(j))
      throw saveError(new Error("Victory continuation conflicts with newer save"));
    return {raw,data};
  }
  function persistSceneChoice(j){
    const {raw,data}=guardedReceipt(j);
    if(Object.hasOwn(j,"reunion"))return j;
    const selected=stagedSceneChoice?.id===j.id&&stagedSceneChoice.raw===raw?stagedSceneChoice.selected:
      window.DuckieLoveInterests.selectShiyuBossScene();
    stagedSceneChoice={id:j.id,raw,selected};
    const receipt={...j,reunion:{scene:selected,rewarded:false}};
    data[VICTORY]=receipt;
    try{localStorage.setItem(HUB_SAVE_KEY,JSON.stringify(data));}catch(error){throw saveError(error);}
    hubSave[VICTORY]=receipt;observedVictoryRaw=localStorage.getItem(HUB_SAVE_KEY);stagedSceneChoice=null;
    return receipt;
  }
  function showSavedReunion(j){
    const close=()=>{
      try{window.DuckieVictoryFinishBoss(pendingChest);}
      catch(error){console.warn("Could not finish saved boss",error);setMessage("Could not save run completion. Please retry Continue.");}
    };
    return window.DuckieLoveInterests.trigger(j.reunion.scene,close,j.reunion);
  }
  window.DuckieVictoryCommitReunion=(repeat,reward)=>{
    const j=matchingVictory(pendingChest);
    if(j?.phase!=="committed"||j.reunion?.scene!=="yukine")return false;
    if(j.reunion.rewarded)return true;
    guardedReceipt(j);
    const before=snapshot(),realPersist=persistAll,notices=[];
    try{
      persistAll=()=>{};
      window.DuckieVictoryReunionLoad=()=>clone(hubSave);
      window.DuckieVictoryReunionNotices=notices;
      reward();
      hubSave[VICTORY]={...j,reunion:{scene:"yukine",rewarded:true,repeat:Boolean(repeat)}};
      persistAll=realPersist;realPersist();
    }catch(error){restore(before);throw saveError(error);}
    finally{persistAll=realPersist;delete window.DuckieVictoryReunionLoad;delete window.DuckieVictoryReunionNotices;}
    observedVictoryRaw=localStorage.getItem(HUB_SAVE_KEY);
    for(const notice of notices){try{notice();}catch(error){console.warn("Reunion presentation failed",error);}}
    return true;
  };
  window.DuckieVictoryFinishBoss=chest=>{
    let j=matchingVictory(chest);
    if(!j||j.phase!=="committed"||j.chest.kind!=="boss"||!["peep","shiyu"].includes(j.hero)||j.run.index!==3)return false;
    guardedReceipt(j);
    if(j.hero==="shiyu"){
      j=persistSceneChoice(j);
      if(j.reunion.scene&&!j.reunion.rewarded){showSavedReunion(j);return true;}
    }
    const {raw}=guardedReceipt(j);
    const before=snapshot(),realPersist=persistAll;
    try{
      if(stagedBossFinish?.id===j.id&&stagedBossFinish.raw===raw){
        restore(stagedBossFinish.after);persistAll=()=>{};
        renderMeta();renderResult(true);showScreen("result");
      }else{
        delete hubSave[VICTORY];
        persistAll=()=>{};
        if(j.hero==="shiyu")window.DuckieLoveInterests.skipNextRoll();
        nextEncounter();
        if(!currentRun?.bossWon)throw Error("Expected completed boss run");
        stagedBossFinish={id:j.id,raw,after:snapshot()};
      }
      persistAll=realPersist;realPersist();
    }catch(error){
      persistAll=realPersist;restore(before);restoreVictory();
      throw saveError(error);
    }finally{persistAll=realPersist;}
    pendingChest=null;observedVictoryRaw=null;stagedBossFinish=null;
    return true;
  };
  window.DuckieVictoryAcknowledge=chest=>{
    const j=matchingVictory(chest);
    if(!j)return;
    const {raw,data}=diskState();
    if(j.phase!=="committed"||raw!==observedVictoryRaw||data[VICTORY]?.id!==j.id)
      throw saveError(new Error("Victory acknowledgment conflicts with newer save"));
    delete data[VICTORY];
    try{localStorage.setItem(HUB_SAVE_KEY,JSON.stringify(data));}
    catch(error){throw saveError(error);}
    delete hubSave[VICTORY];observedVictoryRaw=null;
    if(j.hero==="shiyu")window.DuckieCompanionNotes?.clear?.();
  };
  window.DuckieBattleRewardRetryInput=()=>{
    const j=matchingVictory(pendingChest);
    if(j&&["prepared","committed"].includes(j.phase))return clone(j.phase==="prepared"?j.input:j.output);
    const tx=pendingChest&&battleCommits.get(pendingChest);return tx&&!tx.committed?clone(tx.input):null;
  };
  window.DuckieBattleRewardCommitted=chest=>!!(matchingVictory(chest)?.phase==="committed"||chest&&battleCommits.get(chest)?.committed);
  function restoreVictory(){
    const {raw,data}=diskState(),j=data[VICTORY];
    if(!j||j.version!==1||j.hero!==activeCharacterId||!["peep","shiyu"].includes(j.hero)||
       !["capture-prepared","defeat-prepared","defeated","prepared","committed"].includes(j.phase)||!eligibleVictory(j.chest,j.run,j.hero)||
       j.run?.victoryRunId!==j.runId||j.chest.victoryId!==j.id||j.id!==j.runId+":"+j.run.index)return;
    if(j.phase!=="committed"&&withoutVictory(data)!==j.base){
      console.warn("Saved victory conflicts with newer save; not replayed.");return;
    }
    hubSave[VICTORY]=j;observedVictoryRaw=raw;
    currentRun=clone(j.run);currentEnemy=j.chest.enemy?clone(j.chest.enemy):null;
    actionLocked=false;pendingDefeatedEnemy=null;befriendAttempted=false;
    showScreen("battle");resetDoubleBattleUi();hideEventChoices();
    ui.commandGrid.classList.add("hidden");ui.enemyCombatant.classList.add("hidden");
    ui.enemyCombatant2?.classList.add("hidden");ui.buddyCombatant?.classList.add("hidden");
    setQuestSpriteFrame(ui.battleBg,currentAreaConfig().backgrounds[currentRun.index]);
    updateEncounterHeader(currentRun.plan[currentRun.index]);
    ui.peepLevelCombat.textContent="Lv. "+activeHeroProgress().level;
    renderPeepHp();startPeepIdle();renderMeta();showChest(clone(j.chest));
    // Do not select a new boost during restoration.
    if(record()?.flags?.selection?.runId===currentRun.companionFx?.runId)renderBanner();
    if(j.phase==="committed"){
      window.DuckieVictoryRenderOpened?.(j.output);showSavedMushiNotice(j);
      if(j.reunion?.scene)showSavedReunion(j);
    }
  }
  function saveError(error){const e=new Error("Companion battle reward save failed; retry the same chest.");e.duckieBattleRewardRetry=true;e.cause=error;return e;}
  function finishCommit(tx,rewards){
    tx.committed=true;
    replace(rewards,tx.output);
    for(const {fn} of tx.notifications){try{fn();}catch(error){console.warn("Companion reward presentation failed",error);}}
    tx.notifications=[];
  }
  applyRewards=function(rewards){
    const chest=pendingChest;
    if((!chest?.enemy&&!chest?.victoryId)||!currentRun||!rewards)return applyCompanionBattleRewards.apply(this,arguments);
    let tx=battleCommits.get(chest);
    const journal=matchingVictory(chest);
    if(journal?.phase==="defeated")window.DuckieVictoryBegin(chest);
    if(journal?.phase==="committed"){replace(rewards,journal.output);return;}
    if(journal?.phase==="prepared"){commitVictory(journal,tx,rewards);return;}
    if(tx&&!tx.committed&&chest.victoryId){
      const j=prepareVictory(chest,tx);commitVictory(j,tx,rewards);return;
    }
    if(tx?.committed){replace(rewards,tx.output);return;}
    if(tx){
      // Never replace newer persistent data while retrying a failed write.
      if(localStorage.getItem(HUB_SAVE_KEY)!==tx.savedBefore)throw saveError(new Error("Save changed since reward attempt"));
      const before=snapshot();
      try{restore(tx.after);persistAll();}
      catch(error){restore(before);throw saveError(error);}
      finishCommit(tx,rewards);return;
    }
    const eligible=state().active||(mushiActive()&&(Number(rewards.exp)>0||chest.victoryId));
    if(!eligible)return applyCompanionBattleRewards.apply(this,arguments);
    const before=snapshot(),savedBefore=localStorage.getItem(HUB_SAVE_KEY),input=clone(rewards);
    const realPersist=persistAll;
    afterCommit=[];
    try{
      persistAll=()=>{};
      applyCompanionBattleRewards.apply(this,arguments);
      tx={savedBefore,input,before,after:snapshot(),output:clone(rewards),notifications:afterCommit,committed:false};
      battleCommits.set(chest,tx);
    }catch(error){
      restore(before);replace(rewards,input);throw error;
    }finally{persistAll=realPersist;afterCommit=null;}
    if(chest.victoryId){
      restore(before);
      const j=prepareVictory(chest,tx);commitVictory(j,tx,rewards);return;
    }
    try{realPersist();}
    catch(error){restore(before);replace(rewards,input);throw saveError(error);}
    finishCommit(tx,rewards);
  };

  // --- Celebration popup --------------------------------------------------------
  function showCelebration(jackpot,restored){
    if(document.getElementById("peepers-jackpot")) return;
    const wrap=document.createElement("div");
    wrap.id="peepers-jackpot";
    wrap.style.cssText="position:fixed;inset:0;z-index:100000;display:flex;align-items:center;justify-content:center;background:rgba(40,24,10,.55);font-family:inherit";
    const card=document.createElement("div");
    card.style.cssText="position:relative;max-width:min(92vw,380px);max-height:90vh;overflow:auto;background:#fff8dc;border:4px solid #e0b43c;border-radius:18px;padding:18px;text-align:center;box-shadow:0 10px 30px rgba(0,0,0,.35)";
    const h=document.createElement("h2");h.textContent="YOU HIT THE JACKPOT!";h.style.cssText="margin:0 0 4px;color:#b07a10";
    const m=document.createElement("p");m.textContent="Today must be your lucky day!";m.style.margin="0 0 8px";
    const stage=document.createElement("div");stage.style.cssText="position:relative;height:150px;margin:6px 0";
    const sprite=document.createElement("img");
    sprite.src="assets/companions/Peeper.png";sprite.alt="Peepers";
    sprite.style.cssText="height:120px;position:absolute;left:50%;bottom:0;transform:translateX(-50%)";
    stage.append(sprite);
    card.append(h,m,stage);

    const totalLevels=jackpot.grants.reduce((n,g)=>n+g.gained,0);
    if(jackpot.boost==="exp"){
      const t=document.createElement("div");t.textContent=`+${totalLevels} Levels`;t.style.cssText="font-size:22px;font-weight:700;margin:6px 0";
      card.append(t);
      jackpot.grants.forEach(g=>{
        const row=document.createElement("div");row.style.cssText="display:flex;align-items:center;gap:8px;justify-content:center;margin:4px 0";
        const src=QUEST_NPC_HEROES[g.id]?.idle?.[0];
        if(src){const im=document.createElement("img");im.src=src;im.alt="";im.style.cssText="width:32px;height:32px;object-fit:contain";row.append(im);}
        const tx=document.createElement("span");tx.textContent=`${g.name}: Lv ${g.from} → Lv ${g.to} (+${g.gained})`;
        row.append(tx);card.append(row);
      });
    }
    const coinLine=(amount,label)=>{
      const box=document.createElement("div");box.style.cssText="margin:8px 0;font-weight:700";
      if(label){const l=document.createElement("div");l.textContent=label;l.style.cssText="font-size:12px;font-weight:400";box.append(l);}
      const im=document.createElement("img");im.src="../assets/ui/pink-coin.webp";im.alt="Coins";im.style.cssText="width:28px;height:28px;vertical-align:middle;margin-right:6px";
      box.append(im,document.createTextNode(`+${Number(amount).toLocaleString("en-US")} Coins`));
      card.append(box);
    };
    if(jackpot.coins>0) coinLine(jackpot.coins);
    if(jackpot.overflowCoins>0) coinLine(jackpot.overflowCoins,"Converted from unused Jackpot levels");

    // A restored popup must never write an older in-memory Hub snapshot
    // over newer data saved elsewhere while the popup was open.
    const savedAtPresentation=localStorage.getItem(HUB_SAVE_KEY);
    const next=document.createElement("button");
    next.type="button";next.textContent="Next";next.style.cssText="margin-top:10px;padding:8px 26px;font-size:16px;border-radius:12px;border:2px solid #e0b43c;background:#ffe9a0;cursor:pointer";
    let ackError=null;
    next.addEventListener("click",()=>{
      const rec=record();if(!rec)return;
      if(localStorage.getItem(HUB_SAVE_KEY)!==savedAtPresentation){
        if(!ackError){
          ackError=document.createElement("p");
          ackError.role="alert";
          ackError.textContent="Save changed since this Jackpot opened. Reopen Duck Quest to continue with the saved rewards.";
          card.append(ackError);
        }
        return;
      }
      const previous=rec.flags.jackpot;
      rec.flags.jackpot={...jackpot,acknowledged:true};
      try{persistAll();}
      catch(error){rec.flags.jackpot=previous;next.textContent="Next";setMessage("Could not save Jackpot acknowledgment. Please try Next again.");return;}
      if(observedVictoryRaw===savedAtPresentation)observedVictoryRaw=localStorage.getItem(HUB_SAVE_KEY);
      wrap.remove();
    });
    card.append(next);
    wrap.append(card);
    document.body.append(wrap);
    if(!restored) animate(stage,sprite);
    else sprite.src="assets/companions/Peepers-squish.png";
  }

  // Normal → Squish → Normal → Squish → Idle at 250ms, then 20 sparkles.
  function animate(stage,sprite){
    const frames=["Peepers-squish.png","Peeper.png","Peepers-squish.png","Peeper.png"];
    sprite.src="assets/companions/Peeper.png";
    frames.forEach((f,i)=>setTimeout(()=>{sprite.src=`assets/companions/${f}`;},250*(i+1)));
    const burst=(count,startMs,durMs,spread,size)=>{
      for(let i=0;i<count;i++) setTimeout(()=>{
        const s=document.createElement("div");
        const dir=(i%2?1:-1)*(0.25+Math.random()*spread);
        s.textContent="✦";
        s.style.cssText=`position:absolute;left:50%;top:30px;color:#f2b705;font-size:${size}px;pointer-events:none;transition:transform ${durMs}ms ease-out,opacity ${durMs}ms ease-in;opacity:1`;
        stage.append(s);
        requestAnimationFrame(()=>{
          s.style.transform=`translate(${dir*90}px,${40+Math.random()*30}px)`;
          s.style.opacity="0";
        });
        setTimeout(()=>s.remove(),durMs+50);
      },startMs);
    };
    burst(10,250,750,1.0,18);
    burst(6,450,550,0.8,12);
    burst(4,550,450,0.6,8);
  }

  function restorePending(){
    const rec=record();
    const j=rec?.flags?.jackpot;
    if(j&&j.success&&!j.acknowledged) showCelebration(j,true);
  }

  // --- Banner --------------------------------------------------------------------
  function bannerText(boost,v){
    if(boost==="mimic") return `Peeper's Ability: Mimic Encounter Boost! +${v/2}% / +${v}%`;
    return `Peeper's Ability: ${NAMES[boost]} Boost! +${v}%`;
  }
  function renderBanner(){
    let el=document.getElementById("peepers-banner");
    const st=state();
    const boost=st.active&&currentRun?currentBoost():null;
    if(!boost){el?.remove();return;}
    if(!el){
      el=document.createElement("div");el.id="peepers-banner";
      el.style.cssText="display:flex;align-items:center;gap:8px;margin:4px 0;padding:4px 8px;border-radius:10px;background:#FFFAEC;border:1.5px solid #DFC5A0;color:#9C7746;font-weight:700;font-size:13px";
      const im=document.createElement("img");im.alt="";im.style.cssText="width:28px;height:28px;object-fit:contain;border-radius:8px";
      if(window.DuckieTrimSprite) window.DuckieTrimSprite("assets/companions/Peeper.png","full",u=>{im.src=u;});
      else im.src="assets/companions/Peeper.png";
      const tx=document.createElement("span");tx.className="peepers-banner-text";
      el.append(im,tx);
      document.getElementById("commandStage")?.after(el);
    }
    el.querySelector(".peepers-banner-text").textContent=bannerText(boost,st.value);
  }

  // Mimic Encounter Boost (§5.1/5.2): additive probability points as fractions, 0 unless
  // Peepers is active and Mimic is the selected boost for this cycle.
  function mimicBonus(full){
    if(currentBoost()!=="mimic") return 0;
    const v=state().value/100;
    return full?v:v/2;
  }
  window.DuckiePeepersMimic={half:()=>mimicBonus(false),full:()=>mimicBonus(true)};

  // Critical boosts (§10.2): chance is additive points, damage multiplies the crit multiplier once.
  window.DuckiePeepersCrit={
    chance:()=>currentBoost()==="critChance"?state().value/100:0,
    mult:()=>currentBoost()==="critDamage"?1+state().value/100:1
  };

  // Loot Boost: additive points on existing random battle loot rolls (item, card, bonus chest tokens/eggs); read at reward generation.
  window.DuckiePeepersLoot={bonus:()=>currentBoost()==="loot"?state().value/100:0};

  // Shiny Encounter Boost: every encounter shiny roll reads currentShinyRate(); hatching uses BASE_SHINY_RATE and is unaffected.
  if(typeof currentShinyRate==="function"){
    const oldShiny=currentShinyRate;
    currentShinyRate=function(){
      const r=oldShiny.apply(this,arguments);
      return currentBoost()==="shiny"?Math.min(1,r+state().value/100):r;
    };
  }

  // Rare Encounter Boost (§5.3): conversion happens while encounters are generated.
  // Stage plans are built before the run exists, so the boost is preselected there and
  // adopted by the new run's first currentBoost() call.
  const ANGEL_AREAS=["meadow","ocean","candy","cloud","city","spooky"];
  const planArea=()=>typeof selectedArea==="string"?selectedArea:"";
  function planExtraArea(area){
    const x=window.DuckieExtraContentV359;
    return !!(x&&Array.isArray(x.ids)&&x.ids.find(k=>x.specs?.[k]?.area===area));
  }
  function overwriteChance(area){
    const q1=["meadow","candy","city"].includes(area)?.38:0;
    const q2=planExtraArea(area)?.40:0;
    return 1-(1-q1)*(1-q2);
  }
  function rareValue(){
    if(planPick) return planPick.boost==="rare"?state().value:0;
    return currentBoost()==="rare"?state().value:0;
  }
  if(typeof makeEncounterPlan==="function"){
    const oldPlan=makeEncounterPlan;
    makeEncounterPlan=function(){
      const s=state();
      planPick=null;
      if(s.active){
        const history=Array.isArray(s.rec.flags.history)?s.rec.flags.history:[];
        planPick={boost:A.selectBoost(s.affection,history,Math.random)};
      }
      try{return oldPlan.apply(this,arguments);}
      finally{pendingPick=planPick;planPick=null;}
    };
  }
  if(typeof makeStageEncounter==="function"){
    const oldStage=makeStageEncounter;
    makeStageEncounter=function(){
      const v=rareValue();
      const G=window.DuckieGimmickRare;
      const cd=G?G.cooldown():0;
      const result=oldStage.apply(this,arguments);
      if(!(v>0)||!result||result.type!=="enemy"||result.enemyId==="porcupin"||result.enemyId==="plushbun") return result;
      const area=planArea();
      const wonder=window.DUCKIE_ENCOUNTER_FIXES_V289?.wonderRate?.()||.04;
      const conv=A.stageRareConversion({
        p:.07,
        a:activeCharacterId==="angel"&&ANGEL_AREAS.includes(area)?.05:0,
        gb:.05,m:1/50,
        g:G&&cd===0&&G.hasEligible()?G.rate():0,
        b:Math.max(0,wonder-.04),s:.06,q:overwriteChance(area),v
      });
      const roll=Math.random();
      if(roll<conv.porcupin){if(G)G.setCooldown(cd);return {type:"enemy",enemyId:"porcupin"};}
      if(roll<conv.porcupin+conv.plushbun){if(G)G.setCooldown(cd);return {type:"enemy",enemyId:"plushbun"};}
      if(roll<conv.porcupin+conv.plushbun+conv.gimmick&&G){const g=G.roll();if(g)return g;}
      return result;
    };
  }
  // The final Endless generator has 35 equiprobable distinct enemies. Both
  // single and double outcomes can contain Porcupin; split one additive budget
  // proportionally between their original rare masses, never change category.
  if(typeof buildEncounterFromPool==="function"){
    const oldBuild=buildEncounterFromPool;
    buildEncounterFromPool=function(pool,mode){
      const result=oldBuild.apply(this,arguments);
      if(mode!=="endless"||!result) return result;
      const v=currentBoost()==="rare"?state().value:0;
      if(!(v>0)) return result;
      const single=(1-MYSTERY_CHEST_RATE)*.67, double=(1-MYSTERY_CHEST_RATE)*.10;
      const rSingle=single/35, rDouble=double*2/35, r=rSingle+rDouble;
      const oSingle=single*34/35, oDouble=double*33/35;
      const delta=Math.min(v/100,oSingle+oDouble,1-r,oSingle*r/rSingle,oDouble*r/rDouble);
      if(result.type==="enemy"&&result.enemyId!=="porcupin"){
        return Math.random()<delta*rSingle/r/oSingle?{type:"enemy",enemyId:"porcupin"}:result;
      }
      if(result.type==="double-enemy"&&result.enemyIds?.length===2&&
         result.enemyIds[0]!==result.enemyIds[1]&&!result.enemyIds.includes("porcupin")){
        const chance=delta*rDouble/r/oDouble, roll=Math.random();
        if(roll<chance){
          const enemyIds=[...result.enemyIds];
          enemyIds[roll<chance/2?0:1]="porcupin";
          return {...result,enemyIds};
        }
      }
      return result;
    };
  }

  restoreVictory();
  restorePending();
})();
