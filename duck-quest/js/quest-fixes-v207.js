// Duckie Days v24.207 — consolidated chest recovery with direct game-state access.
(function(){
  'use strict';

  window.DUCKIE_DAYS_V207_FIXES='24.207-direct-chest-handler';
  window.DUCKIE_DAYS_V210_CHEST_HP='24.210-normal-chest-refill';

  const CHESTS={
    regular:{
      id:'regular',label:'Regular Chest',
      closed:'assets/items/chests/treasure/closed.webp',
      open:'assets/items/chests/treasure/open.webp',
      mimicReveal:'assets/enemies/mimic/base/open-1.webp',
      mimicIdle:['assets/enemies/mimic/base/open-1.webp','assets/enemies/mimic/base/open-2.webp'],
      mimicHurt:'assets/items/chests/treasure/closed.webp',
      mimicName:'Mimic'
    },
    lucky:{
      id:'lucky',label:'Lucky Chest',
      closed:'assets/enemies/mimic/lucky/closed.webp',
      open:'assets/enemies/mimic/lucky/open.webp',
      mimicReveal:'assets/enemies/mimic/lucky/idle-1.webp',
      mimicIdle:['assets/enemies/mimic/lucky/idle-1.webp','assets/enemies/mimic/lucky/idle-2.webp'],
      mimicHurt:'assets/enemies/mimic/lucky/closed.webp',
      mimicName:'Lucky Mimic'
    },
    healthy:{
      id:'healthy',label:'Healthy Chest',
      closed:'assets/enemies/mimic/healthy/closed.webp',
      open:'assets/enemies/mimic/healthy/open.webp',
      mimicReveal:'assets/enemies/mimic/healthy/idle-1.webp',
      mimicIdle:['assets/enemies/mimic/healthy/idle-1.webp','assets/enemies/mimic/healthy/idle-2.webp'],
      mimicHurt:'assets/enemies/mimic/healthy/closed.webp',
      mimicName:'Healthy Mimic'
    },
    amethyst:{
      id:'amethyst',label:'Amethyst Chest',
      closed:'assets/shinies/amethyst-mimic-closed.webp',
      open:'assets/shinies/amethyst-mimic-open.webp',
      mimicReveal:'assets/shinies/amethyst-mimic-idle-1.webp',
      mimicIdle:['assets/shinies/amethyst-mimic-idle-1.webp','assets/shinies/amethyst-mimic-idle-2.webp'],
      mimicHurt:'assets/shinies/amethyst-mimic-closed.webp',
      mimicName:'Amethyst Mimic'
    }
  };

  function styleId(chest){
    const raw=String(chest?.mimicChestStyle || chest?.enemy?.mimicChestStyle || '').toLowerCase();
    if(raw && CHESTS[raw]) return raw;
    if(chest?.mystery) return 'amethyst';
    if(chest?.kind==='healthy') return 'healthy';
    if(chest?.kind==='rare') return 'lucky';
    return 'regular';
  }
  function visual(chest){ return CHESTS[styleId(chest)] || CHESTS.regular; }

  function patchBuddyEntry(key, v){
    try{
      const catalog=BUDDY_CATALOG_BY_KEY?.get?.(key);
      if(catalog){ catalog.idle=[...v.mimicIdle]; catalog.image=v.mimicIdle[0]; catalog.hurt=v.mimicHurt; }
      const saved=hubSave?.buddies?.collection?.[key];
      if(saved){ saved.idle=[...v.mimicIdle]; saved.image=v.mimicIdle[0]; saved.hurt=v.mimicHurt; }
    }catch(error){ /* no-op */ }
  }
  function patchMimicBuddyAssets(){
    patchBuddyEntry('mimic:lucky',CHESTS.lucky);
    patchBuddyEntry('mimic:healthy',CHESTS.healthy);
  }
  patchMimicBuddyAssets();

  const previousShowChest=showChest;
  showChest=function(data){
    previousShowChest(data);
    if(data?.eventType || !ui?.chestSprite) return;
    const v=visual(data);
    ui.chestSprite.classList.remove('opening');
    ui.chestSprite.src=v.closed;
    ui.chestSprite.alt=v.label;
    if(data?.hiddenTreasure)ui.chestCaption.textContent='Hidden Treasure! JACKPOT!';
  };

  const previousStartEnemy=startEnemy;
  startEnemy=function(enemyId,options={}){
    const result=previousStartEnemy(enemyId,options);
    // The forced Amethyst reveal already has its shiny stats/art. Retain only its exact chest identity.
    if(enemyId==='mimic' && currentEnemy?.shiny && options.forceShiny && options.mimicChestStyle==='amethyst') currentEnemy.mimicChestStyle='amethyst';
    if(enemyId==='mimic' && currentEnemy && !options.forceShiny){
      const v=CHESTS[String(options.mimicChestStyle || currentEnemy.mimicChestStyle || 'regular')] || CHESTS.regular;
      currentEnemy.name=v.mimicName;
      currentEnemy.idle=[...v.mimicIdle];
      currentEnemy.hurt=v.mimicHurt;
      currentEnemy.mimicChestStyle=v.id;
      renderEnemyCombatant(currentEnemy,currentEnemy._doubleSlot||0);
      startEnemyIdle();
      renderEnemyName(currentEnemy);
    }
    return result;
  };

  function rewardParts(rewards){
    const parts=[];
    if(rewards.coins) parts.push(`+${rewards.coins} Pink Coins`);
    if(rewards.exp) parts.push(`+${rewards.exp} EXP`);
    if(rewards.happiness) parts.push(`♡ +${rewards.happiness} Happiness`);
    else if(rewards.happinessMaxed) parts.push('♡ Happiness MAX');
    if(rewards.unlockedBackgrounds?.length) parts.push(rewards.unlockedBackgrounds.map(bg=>`${bg.label} Icon`).join(', '));
    if(rewards.iconBorderStyle) parts.push(`${rewards.iconBorderStyle.label}`);
    if(rewards.iconBorderColor) parts.push(`${rewards.iconBorderColor.label} Border Color`);
    if(rewards.items?.length) parts.push(rewards.items.map(x=>`${x.name} ×${x.qty}`).join(', '));
    if(rewards.charmTreasureBonus) parts.push('Treasure Charm bonus!');
    if(rewards.unlockedWallpapers?.length) parts.push(rewards.unlockedWallpapers.map(x=>`${x.label} Wallpaper`).join(', '));
    if(rewards.unlockedClosetRewards?.length) parts.push(rewards.unlockedClosetRewards.map(x=>x.name).join(', '));
    if(rewards.unlockedUiThemes?.length) parts.push(rewards.unlockedUiThemes.map(x=>`${x.label} Theme`).join(', '));
    return parts;
  }

  // Keep the already-working event handler for Picnic/Fountain/Merchant paths.
  const previousOpenPendingChest=openPendingChest;

  async function openPendingChestV207(){
    if(!pendingChest || ui.chestLayer.classList.contains('hidden')) return;

    if(pendingChest.opened){
      try{if(window.DuckieVictoryFinishBoss?.(pendingChest))return;window.DuckieVictoryAcknowledge?.(pendingChest);}
      catch(error){if(!error?.duckieBattleRewardRetry)throw error;setMessage("Could not save victory continuation. Please reopen Duck Quest or retry Continue.");return;}
      pendingChest=null;
      ui.openChest.disabled=true;
      ui.openChest.textContent='Open';
      actionLocked=false;
      nextEncounter();
      return;
    }

    if(pendingChest.eventType){
      return previousOpenPendingChest();
    }

    if(ui.openChest.disabled) return;
    actionLocked=true;
    ui.openChest.disabled=true;
    ui.chestSprite.classList.add('opening');
    await sleep(260);

    // Mystery chest decides whether it is really an Amethyst Mimic only when opened.
    if(pendingChest.mystery){
      const v=CHESTS.amethyst;
      const isMimic=Math.random()<AMETHYST_MIMIC_RATE;
      if(isMimic){
        ui.chestSprite.src=v.mimicReveal;
        ui.chestCaption.textContent='Oh no... it moved!';
        setMessage('The purple chest was an Amethyst Mimic ✨!');
        await sleep(520);
        ui.chestLayer.classList.add('hidden');
        pendingChest=null;
        actionLocked=false;
        if(typeof refillActiveHeroHpV210==='function') refillActiveHeroHpV210();
        startEnemy('mimic',{forceShiny:true,mimicChestStyle:'amethyst'});
        return;
      }
      ui.chestSprite.src=v.open;
      pendingChest={kind:'hidden-treasure',hiddenTreasure:true,revealMimic:false,mimicChestStyle:'amethyst'};
      ui.chestCaption.textContent='Hidden Treasure! JACKPOT!';
      setMessage('Hidden Treasure! You found a huge jackpot!');
    } else {
      const id=styleId(pendingChest);
      const v=visual(pendingChest);
      if(pendingChest.revealMimic){
        ui.chestSprite.src=v.mimicReveal;
        ui.chestCaption.textContent='Oh no... it moved!';
        setMessage('The chest was a Mimic!');
        await sleep(520);
        ui.chestLayer.classList.add('hidden');
        pendingChest=null;
        actionLocked=false;
        if(typeof refillActiveHeroHpV210==='function') refillActiveHeroHpV210();
        startEnemy('mimic',{mimicChestStyle:id});
        return;
      }
      // Definitely a normal chest: closed -> press Open -> ordinary opened chest.
      ui.chestSprite.src=v.open;
    }

    let rewards;
    try{
      // A selected non-Mimic mystery outcome is already known. Save that
      // exact choice before selecting any reward, never reroll the reveal.
      if(pendingChest.hiddenTreasure)window.DuckieVictoryCheckpointEvent?.(pendingChest);
      window.DuckieVictoryBegin?.(pendingChest);
      rewards=window.DuckieBattleRewardRetryInput?.()||generateRewards(pendingChest);
      applyRewards(rewards);
    }
    catch(error){
      if(!error?.duckieBattleRewardRetry)throw error;
      ui.openChest.disabled=false;actionLocked=false;
      setMessage("Could not save battle rewards. Please tap Open to retry.");
      return;
    }
    if(currentRun){
      if(typeof refillActiveHeroHpV210==='function') refillActiveHeroHpV210();
      else { currentRun.hp=currentRun.maxHp; renderPeepHp(); }
    }
    const parts=rewardParts(rewards);
    setMessage(parts.length ? `Rewards: ${parts.join(' · ')}` : 'The chest was empty.');
    ui.openChest.textContent='Continue';
    ui.openChest.disabled=false;
    pendingChest.opened=true;
    actionLocked=false;
    patchMimicBuddyAssets();
    // The companion transaction already committed all reward-bearing fields.
    // Do not fail (or overwrite a newer save) on a redundant second write.
    // Legacy and non-transactional chests retain their original save behavior.
    if(!window.DuckieBattleRewardCommitted?.(pendingChest))persistAll();
    else window.DuckieGiftMimicRenderReward?.(rewards);
  }

  window.DuckieVictoryRenderOpened=rewards=>{
    if(pendingChest.eventType&&window.DuckieVictoryRenderEventOpened){window.DuckieVictoryRenderEventOpened(rewards);return;}
    ui.chestSprite.src=visual(pendingChest).open;
    if(typeof refillActiveHeroHpV210==='function')refillActiveHeroHpV210();
    const parts=rewardParts(rewards);
    setMessage(parts.length ? `Rewards: ${parts.join(' · ')}` : 'The chest was empty.');
    ui.openChest.textContent='Continue';ui.openChest.disabled=false;
    pendingChest.opened=true;actionLocked=false;
    window.DuckieGiftMimicRenderReward?.(rewards);
  };

  // Replace the global handler directly — no window.* bridge and no stacked wrappers.
  openPendingChest=openPendingChestV207;

  function bindButton(){
    const old=document.querySelector('#openChest');
    if(!old) return;
    const fresh=old.cloneNode(true);
    old.replaceWith(fresh);
    ui.openChest=fresh;
    fresh.disabled=false;
    fresh.addEventListener('click',openPendingChestV207);
    if(pendingChest){
      fresh.classList.toggle('hidden',Boolean(pendingChest.eventType && !pendingChest.opened));
      fresh.textContent=pendingChest.opened?'Continue':'Open';
    }
  }

  bindButton();
  // game-v96 contains one older zero-delay button rebind. Queue ours after it,
  // so this handler is guaranteed to own the final visible button.
  setTimeout(bindButton,0);
})();
