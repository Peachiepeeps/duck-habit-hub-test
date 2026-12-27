// Duckie Days v24.297 — Sock Gremlin encounter + return-to-run judging
(function(){
  "use strict";
  const VERSION="24.298",KEY="sockGremlinChallengeV297",TC=window.DuckieTradingCards,NORMAL_VARIANTS=["base","blue","pink","black","gold"];
  let returnTimer=null;
  function pick(list){return list[Math.floor(Math.random()*list.length)];}
  function randInt(a,b){return Math.floor(a+Math.random()*(b-a+1));}
  function sprite(variant,frame=1,source="sock-gremlin"){return `assets/gimmicks/${source}/${variant}/idle-${frame}.png`;} 
  function challenge(){return hubSave?.[KEY];}
  function heroName(id){return (typeof QUEST_CHARACTER_NAMES==="object"&&QUEST_CHARACTER_NAMES[id])||(id?id[0].toUpperCase()+id.slice(1):"Peep");}
  function chooseVariant(source="sock-gremlin"){
    const variants=source==='bownny'?['base','blue','purple','yellow','mint']:NORMAL_VARIANTS;
    const shiny=Math.random()<currentShinyRate(),id=shiny?'shiny':pick(variants);
    const family=source==='bownny'?'Bownny':'Sock Gremlin';
    return {id,shiny,name:id==='base'?family:id==='shiny'?`Shiny ${family} ✨`:`${id[0].toUpperCase()+id.slice(1)} ${family}`};
  }
  function beginFashionChallenge(variant,source="sock-gremlin"){if(!currentRun)return;hubSave[KEY]={version:VERSION,status:"closet",createdAt:Date.now(),activeCharacterId,participantId:activeCharacterId,previousHubCharacter:hubSave.selectedCharacter||"peep",source,variant:variant.id,shiny:Boolean(variant.shiny),run:JSON.parse(JSON.stringify(currentRun))};persistAll();window.location.href="../?sock-gremlin=1";}
  function show(api){
    const source=api.bownny?"bownny":"sock-gremlin",name=heroName(activeCharacterId);
    // Eligibility is validated before selection; this is only a safety net.
    if(!window.DuckieSockFashionShared?.achievable(hubSave,activeCharacterId)){api.finish(`${source==='bownny'?'Bownny':'Sock Gremlin'} peeks at the wardrobe, realizes ${name} is not ready for a fashion battle right now, and scampers away.`);return;}
    const variant=chooseVariant(source);api.animateScene([sprite(variant.id,1,source),sprite(variant.id,2,source)],390);ui.chestCaption.textContent=variant.name;setMessage(`${variant.name} leaps into the path and points dramatically toward Miko's closet!`);
    const m=api.menu(variant.shiny?"A SHINY Fashion Battle! ✨":"Fashion Battle!",`${source==='bownny'?'Bownny':'Sock Gremlin'} demands that ${name} prove ${name==='Miko'?'his':'their'} fashion sense. You'll get a surprise style prompt in the Closet!`);api.button(m,"Accept Challenge!",()=>beginFashionChallenge(variant,source),"primary");api.button(m,"Not this time",()=>api.finish(`${variant.name} waves and hops away.`));
  }
  function stopReturnIdle(){if(returnTimer){clearInterval(returnTimer);returnTimer=null;}}
  function startReturnIdle(variant,source="sock-gremlin"){stopReturnIdle();let frame=1;[1,2].forEach(n=>warmQuestImage(sprite(variant,n)));setQuestSpriteFrame(ui.chestSprite,sprite(variant,1,source));returnTimer=setInterval(()=>{frame=frame===1?2:1;if(ui.chestSprite)setQuestSpriteFrame(ui.chestSprite,sprite(variant,frame,source));},390);}
  function addInventory(id,qty=1){if(!hubSave.inventory||typeof hubSave.inventory!=="object")hubSave.inventory={};hubSave.inventory[id]=Math.max(0,Number(hubSave.inventory[id])||0)+Math.max(1,Math.floor(Number(qty)||1));const existing=currentRun?.itemsEarned?.find(item=>item.id===id);if(existing)existing.qty+=qty;else if(currentRun?.itemsEarned)currentRun.itemsEarned.push({id,qty});}
  const clone=v=>JSON.parse(JSON.stringify(v));
  const replace=(target,data)=>{for(const key of Object.keys(target))delete target[key];Object.assign(target,clone(data));};
  const base=data=>{const copy={...data};delete copy[KEY];return JSON.stringify(copy);};
  const disk=()=>JSON.parse(localStorage.getItem(HUB_SAVE_KEY)||"{}");
  let staged=null,stagedCatch=null,observedReturn=null;
  const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
  function identity(c){return JSON.stringify([c?.createdAt,c?.activeCharacterId,c?.participantId,c?.source,c?.variant,c?.shiny,c?.score,c?.criteria]);}
  function install(data,run){
    replace(hubSave,data);replace(questSave,data.duckQuest);hubSave.duckQuest=questSave;
    if(run)replace(currentRun,run);
    observedReturn=localStorage.getItem(HUB_SAVE_KEY);
  }
  function stageMutation(c,data,select){
    const before=clone(hubSave),quest=clone(questSave),run=clone(currentRun),realPersist=persistAll;
    try{
      persistAll=()=>{};
      const outcome=select(),patch={};
      for(const key of new Set([...Object.keys(before),...Object.keys(hubSave)])){
        if(key!==KEY&&!same(before[key],hubSave[key])){
          if(!same(before[key],data[key]))throw Error("Fashion reward fields changed");
          patch[key]=Object.hasOwn(hubSave,key)?{value:clone(hubSave[key])}:{remove:true};
        }
      }
      return {identity:identity(c),record:clone(data[KEY]),base:base(data),patch,run:clone(currentRun),...outcome};
    }finally{persistAll=realPersist;replace(hubSave,before);replace(questSave,quest);hubSave.duckQuest=questSave;replace(currentRun,run);}
  }
  function prepareField(prepared,field){
    const data=disk(),saved=data[KEY];
    if(base(data)!==prepared.base||!same(saved,prepared.record))throw Error("Fashion save changed");
    data[KEY]={...saved,[field]:prepared};
    localStorage.setItem(HUB_SAVE_KEY,JSON.stringify(data));hubSave[KEY]=data[KEY];
  }
  function commitField(prepared,field,fields){
    const latest=disk();
    if(base(latest)!==prepared.base||!same(latest[KEY]?.[field],prepared))throw Error("Fashion outcome conflicts with newer save");
    const rest={...latest[KEY]};delete rest[field];
    if(prepared.record&&!same(rest,prepared.record))throw Error("Fashion challenge changed");
    for(const [key,change] of Object.entries(prepared.patch)){
      if(change.remove)delete latest[key];else latest[key]=change.value;
    }
    const receipt={...latest[KEY],...fields,run:prepared.run};delete receipt[field];
    latest[KEY]=receipt;
    localStorage.setItem(HUB_SAVE_KEY,JSON.stringify(latest));install(latest,prepared.run);
    return receipt;
  }
  // Only a recorded completed fashion challenge is eligible. Do not repeat a challenge
  // or optional catch, and keep the original selected reward on retry.
  function grantReward(c){
    const data=disk(),saved=data[KEY];
    if(!saved||saved.status!=="judging"||identity(saved)!==identity(c))throw Error("Fashion challenge changed");
    if(saved.rewardGranted&&saved.reward){
      if(!same(c,saved))throw Error("Fashion challenge changed");
      // The first successful presentation observes the committed save, not
      // a later conflicting save encountered during an in-page retry.
      if(observedReturn===null)observedReturn=localStorage.getItem(HUB_SAVE_KEY);
      return saved.reward;
    }
    let prepared=saved.rewardPrepared;
    if(!prepared){
      if(staged){
        if(staged.identity!==identity(c)||staged.base!==base(data)||!same(staged.record,saved))throw Error("Fashion staged reward conflicts with newer save");
        prepared=staged;
      }else{
        if(!same(c,saved))throw Error("Fashion challenge changed");
        staged=prepared=stageMutation(c,data,()=>{const selected=clone(c);const reward=selectReward(selected);return {reward,endlessMarked:Boolean(selected.endlessMarked)};});
      }
      prepareField(prepared,"rewardPrepared");
    }
    const receipt=commitField(prepared,"rewardPrepared",{reward:prepared.reward,rewardGranted:true,...(prepared.endlessMarked?{endlessMarked:true}:{})});
    staged=null;return receipt.reward;
  }
  function finishCatch(prepared){
    const receipt=commitField(prepared,"catchPrepared",{catchAttempted:true,catchResult:prepared.resultText});
    stagedCatch=null;return receipt.catchResult;
  }
  function resolveCatch(pon,success,enemy){
    const data=disk(),c=data[KEY];
    if(!c||!c.rewardGranted||identity(c)!==identity(challenge())||c.catchAttempted)throw Error("Fashion catch no longer available");
    if(c.catchPrepared)return finishCatch(c.catchPrepared);
    if(stagedCatch){
      if(stagedCatch.identity!==identity(c)||stagedCatch.base!==base(data)||!same(stagedCatch.record,c)||stagedCatch.pon!==pon.id||stagedCatch.success!==success)throw Error("Fashion staged catch conflicts with newer save");
    }else{
      if(localStorage.getItem(HUB_SAVE_KEY)!==observedReturn)throw Error("Fashion save changed before catch");
      stagedCatch=stageMutation(c,data,()=>{
        if(!consumeHubItem(pon.id,1))throw Error("Fashion Pon unavailable");
        if(success){
          const buddy=captureBuddy(enemy);
          return {pon:pon.id,success,resultText:`Caught! ${enemy.name}${enemy.shiny?" ✨":""} became your Buddy. Owned ×${buddy.quantity}.`};
        }
        return {pon:pon.id,success,resultText:`Oh no! ${enemy.name}${enemy.shiny?" ✨":""} slipped out of the ${pon.name}.`};
      });
    }
    prepareField(stagedCatch,"catchPrepared");
    return finishCatch(stagedCatch);
  }
  function selectReward(c){
    if(c.rewardGranted&&c.reward)return c.reward;const score=Math.max(1,Math.min(3,Math.floor(Number(c.score)||1)));let coins=score===1?randInt(30,50):score===2?randInt(70,100):randInt(130,170);if(c.shiny)coins=Math.round(coins*1.5);hubSave.coins=Math.max(0,Number(hubSave.coins)||0)+coins;if(currentRun)currentRun.coinsEarned=Math.max(0,Number(currentRun.coinsEarned)||0)+coins;
    const bonus=[];if(score===2&&Math.random()<.35){addInventory("exp-candy-small",1);bonus.push("EXP Candy Small ×1");}if(score===3){if(Math.random()<.20){addInventory("exp-candy-large",1);bonus.push("EXP Candy Large ×1");}else{addInventory("exp-candy-small",1);bonus.push("EXP Candy Small ×1");}}
    const clothingDrops=window.DuckieUniversalClothingDropsV311;
    const clothingBaseChance=score===1?.10:score===2?.22:.40;
    if(clothingDrops?.ids?.length && Math.random()<Math.min(.80,clothingBaseChance+(c.shiny?.15:0))){
      const clothingId=pick(clothingDrops.ids);
      addInventory(clothingId,1);
      bonus.push(`${clothingDrops.names?.[clothingId]||"Universal Clothing"} ×1`);
    }
    let cardResult=null;const baseChance=score===1?.04:score===2?.12:.30,cardChance=Math.min(.75,baseChance+(c.shiny?.20:0));const cardId=c.source==='bownny'?'r-bownny':'r-sock-gremlin';
    if(TC?.byId?.[cardId]&&Math.random()<cardChance){cardResult=TC.grantCard(hubSave,cardId,1);if(cardResult)bonus.push(`${cardResult.isNew?"NEW ":""}${c.source==='bownny'?'Bownny':'Sock Gremlin'} Trading Card`);}
    if(currentRun?.mode==="endless"&&!c.endlessMarked){markEndlessFloorComplete();c.endlessMarked=true;}return {coins,bonus,cardNew:Boolean(cardResult?.isNew)};
  }
  function catchEnemy(c){
    const v=c.variant||'base',source=c.source==='bownny'?'bownny':'sock-gremlin';
    const family=source==='bownny'?'Bownny':'Sock Gremlin';
    return {id:source,name:v==='base'?family:v==='shiny'?`Shiny ${family} ✨`:`${v[0].toUpperCase()+v.slice(1)} ${family}`,
      idle:[sprite(v,1,source),sprite(v,2,source)],hurt:`assets/gimmicks/${source}/${v}/hurt.png`,shiny:Boolean(c.shiny),boss:false,gimmickVariant:v,maxHp:1,hpNow:1};
  }
  function clearJudgeUi(){stopReturnIdle();ui.chestLayer?.classList.add("hidden");ui.chestLayer?.classList.remove("sock-gremlin-return-v297");ui.chestSprite?.classList.remove("sock-gremlin-art-v297");ui.battlefield?.classList.remove("sock-gremlin-scene-v297");ui.battleUi?.classList.remove("sock-gremlin-ui-v297");if(ui.eventChoiceActions){ui.eventChoiceActions.innerHTML="";ui.eventChoiceActions.classList.add("hidden");ui.eventChoiceActions.classList.remove("sock-gremlin-judge-panel-v297");}}
  function showJudge(c){
    try{clearAnimations();}catch(error){}ui.enemyCombatant?.classList.add("hidden");ui.enemyCombatant2?.classList.add("hidden");ui.buddyCombatant?.classList.add("hidden");ui.commandGrid?.classList.add("hidden");ui.postFloorActions?.classList.add("hidden");ui.leaveEndlessButton?.classList.add("hidden");try{closeCommandWindow();setPostFloorLayout(false);}catch(error){}
    if(currentRun?.mode==="endless"){currentRun.rank=endlessEffectiveRank(currentRun.floor);ui.battleBg.src=currentRun.floorBackground||chooseEndlessBackground();}else if(currentRun){const cfg=currentAreaConfig();ui.battleBg.src=cfg.backgrounds[currentRun.index];}
    const encounter=currentRun?.mode==="endless"?currentRun.endlessEncounter:currentRun?.plan?.[currentRun?.index||0];updateEncounterHeader(encounter);if(ui.peepLevelCombat)ui.peepLevelCombat.textContent=`Lv. ${activeHeroProgress().level}`;try{renderPeepHp();startPeepIdle();}catch(error){}
    ui.battlefield?.classList.add("sock-gremlin-scene-v297");ui.battleUi?.classList.add("sock-gremlin-ui-v297");ui.chestLayer?.classList.remove("hidden");ui.chestLayer?.classList.add("sock-gremlin-return-v297");ui.chestSprite?.classList.add("sock-gremlin-art-v297");ui.openChest?.classList.add("hidden");startReturnIdle(c.variant||"base",c.source||"sock-gremlin");
    const score=Math.max(1,Math.min(3,Math.floor(Number(c.score)||1))),rating=score===3?"PERFECT!":score===2?"Stylish!":"Cute Try!",hearts=`${"♥".repeat(score)}${"♡".repeat(3-score)}`;
    let reward;
    try{reward=grantReward(c);if(challenge().catchPrepared)finishCatch(challenge().catchPrepared);}
    catch(error){
      console.warn("Could not save fashion reward",error);actionLocked=true;
      setMessage("Could not save fashion reward. Please retry.");
      const holder=ui.eventChoiceActions;holder.innerHTML="";holder.classList.remove("hidden");
      const retry=document.createElement("button");retry.type="button";retry.className="pixel-button primary";retry.textContent="Retry reward";
      retry.onclick=()=>showJudge(challenge());holder.append(retry);return;
    }
    c=challenge();setMessage(`${c.source==='bownny'?'Bownny':'Sock Gremlin'} judges ${heroName(c.participantId||c.activeCharacterId)}'s outfit… ${rating} ${hearts}`);
    const holder=ui.eventChoiceActions;holder.innerHTML="";holder.classList.remove("hidden");holder.classList.add("sock-gremlin-judge-panel-v297");const box=document.createElement("div");box.className="sock-gremlin-judge-v297";const title=document.createElement("strong");title.textContent=`${rating} ${hearts}`;const checks=document.createElement("div");checks.className="sock-gremlin-checks-v297";(c.criteria||[]).forEach(item=>{const row=document.createElement("span");row.className=item.matched?"matched":"missed";row.textContent=`${item.matched?"✓":"○"} ${item.label}`;checks.append(row);});const rewardLine=document.createElement("p");rewardLine.textContent=`Reward: ${reward.coins} Pink Coins${reward.bonus?.length?` · ${reward.bonus.join(" · ")}`:""}`;const note=document.createElement("small");note.textContent=score===3?"Sock Gremlin is VERY impressed!":score===2?"Sock Gremlin gives an approving little nod.":`Sock Gremlin thinks ${heroName(c.participantId||c.activeCharacterId)} has potential!`;box.append(title,checks,rewardLine,note);holder.append(box);const done=()=>{
      try{
        const data=disk();
        if(localStorage.getItem(HUB_SAVE_KEY)!==observedReturn||!same(data[KEY],challenge())||data[KEY]?.catchPrepared||stagedCatch)throw Error("Fashion completion conflicts with newer save");
        delete data[KEY];localStorage.setItem(HUB_SAVE_KEY,JSON.stringify(data));install(data);
      }catch(error){console.warn("Could not acknowledge fashion reward",error);setMessage("Could not save Continue. Please retry.");return false;}
      clearJudgeUi();actionLocked=false;nextEncounter();return true;
    };
    window.DuckieSpecialCatchV298?.offer?.({container:box,enemy:catchEnemy(c),attempted:Boolean(c.catchAttempted),resultText:c.catchResult||"",resolveAttempt:resolveCatch,onComplete:done});actionLocked=true;
  }
  function restoreReturn(){const params=new URLSearchParams(window.location.search),c=challenge();if(params.get("sock-gremlin-return")!=="1"||!c||c.status!=="judging"||!c.run)return;currentRun=JSON.parse(JSON.stringify(c.run));activeCharacterId=c.activeCharacterId||"miko";questSave.activeCharacter=activeCharacterId;if(currentRun?.area&&AREA_CONFIG[currentRun.area])selectedArea=currentRun.area;if(currentRun?.rank)selectedRank=currentRun.rank;showScreen("battle");showJudge(c);}
  window.DuckieSockGremlinV297={version:VERSION,show};window.DUCKIE_SOCK_GREMLIN_V297=VERSION;setTimeout(restoreReturn,0);
})();
