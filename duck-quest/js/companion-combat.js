/* Duckie Days Update 1 — Momoko's companions in combat (04-Combat.md).
   Wraps the existing engine functions; every hook is inert unless the active
   hero is Momoko and the companion is unlocked and placed. The math lives in
   ../companion-abilities.js. */
(function(){
  "use strict";
  const A=window.DuckieCompanionAbilities;
  if(!A||typeof performEnemyAttack!=="function") return;

  function companion(id){
    const rec=hubSave?.companions?.items?.[id];
    const ok=!!rec&&rec.unlocked===true&&rec.placement==="placed"&&rec.owner===activeCharacterId&&activeCharacterId==="momoko";
    return {active:ok,affection:ok?rec.affection:0};
  }
  function runFx(){
    if(!currentRun) return {momentum:false,emergencyUsed:false};
    if(!currentRun.companionFx) currentRun.companionFx={momentum:false,emergencyUsed:false};
    return currentRun.companionFx;
  }
  let skillCtx=null;
  let counterKill=false;
  let emergencyMessage="";
  let emergencyTriggered=false;
  let enemyMove=null;
  let preventedDamage=null;
  function applyNemuSleep(nemu,enemy,run,positive){
    if(currentRun!==run||currentEnemy!==enemy||!(run.hp>0)||!(enemy.hpNow>0))return;
    const rolled=A.rollSleep({nemu,positiveDirectDamage:positive,alreadyAsleep:enemy.nemuSleepTurns>0},Math.random);
    if(rolled.slept){
      enemy.nemuSleepTurns=rolled.duration;
      setMessage(`Nemu-Nemu put ${enemy.name} to sleep for ${rolled.duration} ${rolled.duration===1?"move":"moves"}!`);
    }
  }
  // The engine's explicit multi-hit enemy move is one companion opportunity.
  window.DuckieMomokoEnemyMove={
    begin(){if(activeCharacterId==="momoko"||activeCharacterId==="angel")enemyMove={run:currentRun,enemy:currentEnemy,attempted:false,prevented:false,positive:false};},
    stopped(){return !!enemyMove?.prevented;},
    petalProtected(){if(enemyMove?.run===currentRun&&enemyMove?.enemy===currentEnemy)enemyMove.prevented=true;},
    emergencyTriggered(){return emergencyTriggered;},
    // Only the immediately preceding damaging action may use this result.
    // Companion prevention blocks direct damage, not accompanying statuses.
    directDamagePrevented(){return !!preventedDamage&&preventedDamage.run===currentRun&&preventedDamage.enemy===currentEnemy;},
    async dodgeStatus(label){
      const para=companion("parapara");
      if(!para.active||!A.rollDodge(0,para,Math.random).dodged)return false;
      setMessage(label);
      setMessage("Thanks to Para-Para, Momoko dodged the attack!");
      await dodgeAnimation();
      const fx=runFx();
      if(!fx.momentum){fx.momentum=true;setMessage("Para-Para's Swift Momentum is ready!");}
      return true;
    },
    end(){
      const move=enemyMove;enemyMove=null;
      if(move)applyNemuSleep(companion("nemunemu"),move.enemy,move.run,move.positive);
    }
  };

  const oldStats=peepStats;
  peepStats=function(){
    const s=oldStats.apply(this,arguments);
    if(activeCharacterId!=="momoko") return s;
    return {...s,attack:A.atkWithRenji(s.attack,companion("renji")),defense:A.defenseWithNemu(s.defense,companion("nemunemu"))};
  };

  async function dodgeAnimation(){
    const el=activeHeroVisual();
    if(!el) return;
    const prev=el.style.transition,prevT=el.style.transform;
    el.style.transition="transform 200ms ease";
    el.style.transform="translateX(-4px)";
    await sleep(200);
    el.style.transform=prevT||"";
    await sleep(200);
    el.style.transition=prev;
  }

  const oldAttack=performEnemyAttack;
  // v313 selects its normal move (including non-damaging Guard) inside an
  // earlier wrapper. Defer companion reactions until that move is selected.
  performEnemyAttack=async function(multiplier=1,label="",lifeDrainHeal=0){
    if(!label&&window.DuckieV313HasNormalMove?.()){
      emergencyTriggered=false;
      preventedDamage=null;
      return oldAttack.apply(this,arguments);
    }
    return resolveDirectAttack.call(this,oldAttack,multiplier,label,lifeDrainHeal);
  };
  window.DuckieMomokoEnemyMove.resolveDirectAttack=resolveDirectAttack;
  async function resolveDirectAttack(original,multiplier,label,lifeDrainHeal){
    emergencyTriggered=false;
    preventedDamage=null;
    const para=companion("parapara"),renji=companion("renji"),nemu=companion("nemunemu");
    if(!currentEnemy||!currentRun||(!para.active&&!renji.active&&!nemu.active&&!companion("mimori").active)) return original.call(this,multiplier,label,lifeDrainHeal);
    const firstHit=!enemyMove||!enemyMove.attempted;
    if(enemyMove)enemyMove.attempted=true;
    let dodgeFailed=true;
    if(firstHit&&para.active){
      const roll=A.rollDodge(0,para,Math.random);
      if(roll.dodged){
        preventedDamage={run:currentRun,enemy:currentEnemy};
        if(enemyMove)enemyMove.prevented=true;
        const refs=activeEnemyUi();
        setMessage(label||`${currentEnemy.name} attacks!`);
        refs.sprite?.classList.add("attack-pop");await sleep(300);refs.sprite?.classList.remove("attack-pop");
        setMessage("Thanks to Para-Para, Momoko dodged the attack!");
        await dodgeAnimation();
        const fx=runFx();
        if(A.earnsMomentum({dodged:true,para:roll.creditedToPara,actionPrevented:false,ongoingStatus:false,counterattack:false})&&!fx.momentum){
          fx.momentum=true;
          setMessage("Para-Para's Swift Momentum is ready!");
          await sleep(650);
        }
        return 0;
      }
      dodgeFailed=true;
    }
    if(firstHit&&A.rollCounterattack({renji,hp:currentRun.hp,maxHp:currentRun.maxHp,dodgeFailed,directDamaging:true},Math.random)){
      preventedDamage={run:currentRun,enemy:currentEnemy};
      if(enemyMove)enemyMove.prevented=true;
      const refs=activeEnemyUi();
      setMessage(label||`${currentEnemy.name} attacks!`);
      refs.sprite?.classList.add("attack-pop");await sleep(300);
      const crit=Math.random()<.11;
      const dmg=A.counterDamage({calculatedAtk:peepStats().attack,crit,critMultiplier:1.5,generalModifier:1});
      const name=currentEnemy.name;
      currentEnemy.hpNow=Math.max(0,currentEnemy.hpNow-dmg);
      refs.sprite?.classList.remove("attack-pop");
      refs.sprite?.classList.add("hurt-pop");
      showFloat(`-${dmg}`,"damage","enemy");renderEnemyHp();
      setMessage(`Renji rushed to Momoko's defense and struck ${name} for ${dmg} damage!`);
      await sleep(700);
      refs.sprite?.classList.remove("hurt-pop");
      if(currentEnemy.hpNow<=0) counterKill=true;
      return 0;
    }
    emergencyMessage="";
    const attackedEnemy=currentEnemy,run=currentRun,hpBefore=run.hp;
    const result=await original.call(this,multiplier,label,lifeDrainHeal);
    // Sleep is an incoming direct-damage reaction, not an offensive proc.
    // An ally taking damage, a missed/guard move, dodge or counter cannot earn it.
    const positive=Number(result)>0&&run.hp<hpBefore;
    if(enemyMove)enemyMove.positive=enemyMove.positive||positive;
    else applyNemuSleep(nemu,attackedEnemy,run,positive);
    if(emergencyMessage&&currentRun?.hp>0){
      setMessage(emergencyMessage);emergencyMessage="";
      await sleep(900);
    }
    return result;
  }

  // The engine calls this right after every enemy attack, so it is where a
  // Renji kill can end the enemy turn cleanly.
  const oldBurn=applyEnemyBurnTick;
  applyEnemyBurnTick=async function(){
    if(counterKill){
      counterKill=false;
      await enemyDefeated();
      return true;
    }
    return oldBurn.apply(this,arguments);
  };

  const oldEnemyTurn=enemyTurn;
  enemyTurn=async function(){
    if(currentEnemy&&currentEnemy.hpNow>0&&currentEnemy.nemuSleepTurns>0){
      const t=A.tickSleep(currentEnemy.nemuSleepTurns);
      currentEnemy.nemuSleepTurns=t.remaining;
      setMessage(`${currentEnemy.name} is fast asleep!`);
      await sleep(650);
      if(t.wokeUp){setMessage(`${currentEnemy.name} woke up!`);await sleep(450);}
      if(Number(currentEnemy.variantDodgeCooldown||0)>0)currentEnemy.variantDodgeCooldown--;
      if(await applyEnemyBurnTick())return;
      tickEnemyBuddyEffects();
      setMessage(`${heroDisplayName()} is ready!`);
      return;
    }
    return oldEnemyTurn.apply(this,arguments);
  };

  // Called only after the original dodge/guard/shell calculations.
  window.DuckieMomokoMomentum={
    damage(amount){
      const ctx=skillCtx,para=companion("parapara");
      if(!ctx||ctx.closed||!ctx.ready||!para.active||!(amount>0))return amount;
      const pct=A.swiftMomentumBonus(para.affection);
      if(!ctx.landed)setMessage(`Swift Momentum increased Momoko's damage by ${pct}%!`);
      ctx.landed=true;
      return A.applyMomentumDamage(amount,pct);
    }
  };
  function finishMomentumMove(ctx=skillCtx){
    if(!ctx||ctx.closed)return;
    ctx.closed=true;
    if(ctx.landed)ctx.fx.momentum=false;
  }
  function wrapSkill(name,fn){
    return async function(skill){
      if(activeCharacterId!=="momoko"||skillCtx||!heroSkillDealsDamage(skill))return fn.apply(this,arguments);
      const fx=runFx(),para=companion("parapara");
      if(fx.momentum&&!para.active)fx.momentum=false;
      const ctx=skillCtx={fx,ready:!!fx.momentum&&para.active,landed:false,closed:false};
      try{return await fn.apply(this,arguments);}
      finally{finishMomentumMove(ctx);skillCtx=null;}
    };
  }
  const oldUseSkill=useSkill;useSkill=wrapSkill("useSkill",oldUseSkill);
  if(typeof useAllEnemySkill==="function"){const o=useAllEnemySkill;useAllEnemySkill=wrapSkill("useAllEnemySkill",o);}

  const oldSequence=enemyTurnSequence;
  enemyTurnSequence=async function(){
    finishMomentumMove();
    const result=await oldSequence.apply(this,arguments);
    const mimori=companion("mimori");
    if(mimori.active&&currentRun?.hp>0&&currentEnemy&&currentEnemy.hpNow>0){
      const amount=A.regenAmount(currentRun.maxHp,currentRun.hp,mimori.affection);
      if(amount>0){
        currentRun.hp+=amount;renderPeepHp();showFloat(`+${amount}`,"heal","peep");
        setMessage(`Mimori restored ${amount} HP to ${heroDisplayName()}!`);
        await sleep(650);
      }
    }
    return result;
  };

  const oldEndRun=endRun;
  endRun=function(won){
    const mimori=companion("mimori");
    if(won===false&&mimori.active&&currentRun&&currentRun.hp<=0&&currentRun.mode!==undefined){
      const fx=runFx();
      if(!fx.emergencyUsed){
        fx.emergencyUsed=true;
        emergencyTriggered=true;
        if(enemyMove)enemyMove.prevented=true;
        const hp=Math.min(currentRun.maxHp,A.emergencyAmount(currentRun.maxHp,mimori.affection));
        currentRun.hp=hp;
        Object.assign(skillState,{heroMissTurns:0,heroMissChance:0,heroAttackDownTurns:0,heroAttackDownMultiplier:1,heroNextAttackMultiplier:1,heroStunTurns:0,heroSleepTurns:0,heroParalysisMoves:0,heroParalysisFailChance:0});
        window.DuckieV313ClearHeroArmorBreak?.();
        renderPeepHp();showFloat(`+${hp}`,"heal","peep");
        emergencyMessage=`Mimori's Emergency Regeneration saved Momoko! She recovered ${hp} HP!`;
        setMessage(emergencyMessage);
        return;
      }
    }
    return oldEndRun.apply(this,arguments);
  };

  // --- Mushi (Shiyu) --------------------------------------------------------
  function mushiState(){
    const rec=hubSave?.companions?.items?.mushi;
    const ok=!!rec&&rec.unlocked===true&&rec.placement==="placed"&&activeCharacterId==="shiyu";
    return {active:ok,affection:ok?rec.affection:0};
  }
  function expRoom(progress){
    let room=0;
    for(let l=Math.max(1,progress.level);l<MAX_LEVEL;l++) room+=expNeeded(l)-(l===progress.level?progress.exp:0);
    return room;
  }
  function addExpTo(progress,amount){
    progress.exp+=amount;
    while(progress.level<MAX_LEVEL){
      const need=expNeeded(progress.level);
      if(progress.exp<need) break;
      progress.exp-=need;progress.level++;
      if(progress.level>=MAX_LEVEL){progress.exp=0;break;}
    }
  }
  function showMushiBox(lines){window.DuckieCompanionNotes?.mushi(lines);}

  window.DuckieMushiReward={
    exp(amount){
      const mushi=mushiState();
      return mushi.active&&pendingChest?.enemy&&amount>0?A.mushiBoost(amount,mushi.affection):null;
    }
  };
  const oldApplyRewards=applyRewards;
  applyRewards=function(rewards){
    const mushi=mushiState();
    if(!mushi.active||!pendingChest?.enemy||!rewards||!(Number(rewards.exp)>0)) return oldApplyRewards.apply(this,arguments);
    const shiyuCapped=activeHeroProgress().level>=MAX_LEVEL;
    const result=oldApplyRewards.apply(this,arguments);
    const boosted=Math.max(0,Number(rewards.exp)||0);
    // The existing normal boosted EXP is independent of the fixed sharing roll.
    const record=hubSave.companions.items.mushi;
    if(!record.flags)record.flags={};
    if(!(boosted>0)||Math.random()>=0.5){
      record.flags.lastBattleReward={success:false,boostedExp:boosted,shiyuCappedBefore:shiyuCapped};
      persistAll();return result;
    }
    const lines=[];
    const unlocked=availableQuestCharacters();
    const recipients=unlocked.filter(id=>id!=="shiyu"&&questSave[id]&&typeof questSave[id]==="object").map(id=>{
      const p=questSave[id];
      return {id,room:p.level>=MAX_LEVEL?0:expRoom(p),mult:affectionRewardMultiplier(id)};
    });
    const share=A.mushiShareAmount({boostedExp:boosted,shiyuCappedBefore:shiyuCapped});
    const out=A.distributeMushiShare(share,recipients,Math.random);
    if(out.recipient){
      addExpTo(questSave[out.recipient],out.exp);
      lines.push(`${QUEST_CHARACTER_NAMES[out.recipient]||out.recipient} gained +${out.exp} EXP!`);
    }
    if(out.coins>0){
      hubSave.coins=Math.max(0,Number(hubSave.coins)||0)+out.coins;
      currentRun.coinsEarned+=out.coins;
      lines.push(`Received +${out.coins} Coins!`);
    }
    record.flags.lastBattleReward={success:true,boostedExp:boosted,shiyuCappedBefore:shiyuCapped,...out};
    persistAll();renderMeta();
    if(lines.length){
      const notify=()=>showMushiBox(lines);
      if(window.DuckieBattleRewardAfterCommit)window.DuckieBattleRewardAfterCommit(notify,{kind:"mushi",lines});else notify();
    }
    return result;
  };

  const oldDefeated=enemyDefeated;
  enemyDefeated=async function(){
    finishMomentumMove();
    const was=currentEnemy;
    const result=await oldDefeated.apply(this,arguments);
    if(was&&was.boss&&currentRun){
      const mimori=companion("mimori"),fx=runFx();
      const r=A.rechargeAfterBoss({active:mimori.active,ready:!fx.emergencyUsed});
      if(mimori.active&&fx.emergencyUsed){
        fx.emergencyUsed=!r.ready;
        if(r.notify) window.DuckieCompanionNotes?.mimoriReady();
      }
    }
    return result;
  };
})();
