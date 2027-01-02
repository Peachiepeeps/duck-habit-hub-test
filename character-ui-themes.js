/* Character themes: one palette and unlock catalog shared across Duckie Days. */
(function(){
  "use strict";
  const rows=[
    ["shiyu","Shiyu's Theme","#fff7eb","#f5d9ff","#ffe5e9","#473325","#d4bfb2"],
    ["angel","Angel's Theme","#454545","#e9d9fa","#8249bf","#212121","#f5f0fa"],
    ["momoko","Momoko's Theme","#faefde","#ffc2d0","#f2c888","#423326","#ede39f"],
    ["lukio","Lukio's Theme","#5d618f","#e7a7bf","#bababa","#34465e","#a8c7a6"],
    ["shinobu","Shinobu's Theme","#faecdc","#db6366","#a9bf8d","#36230e","#c7a997"],
    ["cheryln","Cheryln's Theme","#fffae5","#e8d1ba","#fff485","#38332c","#666462"],
    ["hibiki","Hibiki's Theme","#fff3f0","#ffd287","#ffbcab","#9e1f00","#e0c3ad"],
    ["devlin","Devlin's Theme","#fcf5f6","#a9b5c2","#8e9499","#3d4145","#d9b9a0"],
    ["yuzuru","Yuzuru's Theme","#fafeff","#ceeaf5","#e6c5fa","#170a57","#ffbdf5"],
    ["westley","Westley's Theme","#474747","#fcf438","#fffbad","#40403c","#fffff2"],
    ["circe","Circe's Theme","#47454d","#b8f2e6","#ffcce6","#3e0e61","#b383d6"],
    ["quin","Quin's Theme","#f2e0d5","#c5e6ba","#c6e3f5","#4d2c1d","#ffc9de"],
    ["kiri","Kiri's Theme","#3e3842","#c270db","#ffade6","#710791","#9e6e62"],
    ["midori","Midori's Theme","#4e5251","#a2e3b0","#7ac28a","#263f3d","#f28d8d"],
    ["luka","Luka's Theme","#4b5254","#7fc8f5","#578cad","#093047","#77828d"],
    ["cybil","Cybil's Theme","#f7fafc","#4c6170","#b9d9ee","#2a2f33","#f5c39d"],
    ["nico","Nico's Theme","#471d27","#a11230","#474247","#171417","#755449"],
    ["nene","Nene's Theme","#fcf2f6","#ffe0ec","#ffa6c8","#4c021f","#f55d97"],
    ["moriko","Moriko's Theme","#f7eadf","#d87579","#bd4d52","#3b0a01","#94c27e"],
    ["jenson","Jenson's Theme","#fcfbf7","#9c9c9c","#a8b3c4","#0e1429","#f7f3da"],
    ["shin","Shin's Theme","#fcfff0","#abede3","#a7b57b","#1a2e2b","#e3a19e"],
    ["bubble","Bubble's Theme","#fffafc","#ffbad8","#c3edfa","#473644","#f7b0c1"],
    ["lain","Lain's Theme","#423c32","#9ffc7e","#5fab43","#29342a","#496136"],
    ["tamao","Tamao's Theme","#fbf5ff","#b96cf0","#bd518b","#170c06","#755948"],
    ["ranger","Ranger's Theme","#1f1f1f","#ffde70","#ff9e4a","#0a0907","#f0ede4"],
    ["lovell","Lovell's Theme","#faffff","#bdbfbf","#dbcaef","#32303d","#e3dacc"],
    ["collin","Collin's Theme","#edf7fa","#b0b0b0","#facc9d","#0e1b36","#6985c2"],
    ["beau","Beau's Theme","#292929","#4d945f","#8a6853","#331a09","#e8cc76"],
    ["ein","Ein's Theme","#fffbed","#e3dab1","#bda08e","#362b20","#edb8ca"],
    ["ideno","Ideno's Theme","#38383b","#cc6758","#7c87c2","#131424","#f5f5fc"],
    ["hinaru","Hinaru's Theme","#faf3e8","#fcbe72","#dbc4af","#452701","#f0dd89"],
    ["yukine","Yukine's Theme","#292938","#9ddff5","#a1f0b0","#0a0a3d","#f2f2f7"],
    ["demon","Demon's Theme","#f7feff","#b1ebfa","#647fe3","#453700","#ffea94"],
    ["minako","Minako's Theme","#fff9e0","#ffec9e","#ffcd99","#302511","#ffc7d1"],
    ["osamu","Osamu's Theme","#fff5df","#d47c39","#9c7959","#592a06","#ebce44"]
  ];
  const main=new Set(["shiyu","angel","momoko"]);
  const mix=(a,b,t)=>"#"+[1,3,5].map(i=>Math.round(parseInt(a.slice(i,i+2),16)*(1-t)+parseInt(b.slice(i,i+2),16)*t).toString(16).padStart(2,"0")).join("");
  const luminance=h=>{const v=[1,3,5].map(i=>parseInt(h.slice(i,i+2),16)/255).map(x=>x<=.04045?x/12.92:((x+.055)/1.055)**2.4);return .2126*v[0]+.7152*v[1]+.0722*v[2]};
  const contrast=(a,b)=>(Math.max(luminance(a),luminance(b))+.05)/(Math.min(luminance(a),luminance(b))+.05);
  const makeTheme=([character,name,paper,primary,secondary,border,extra],legacy=false)=>{
    let ink=mix(border,"#17151b",.67), muted=mix(border,"#17151b",.48);
    let bg=mix(primary,paper,.28), bg2=mix(secondary,paper,.4), soft=mix(primary,paper,.78), selected=mix(secondary,paper,.35), button=mix(primary,paper,.22);
    // Keep the five approved swatches exact. Shared text is used across the
    // Hub, Quest and standalone menus; derive accessible surfaces when needed.
    {
      const light=contrast("#ffffff",paper)>contrast("#000000",paper);
      const target=light?"#ffffff":"#000000";
      // Allow headroom for the Hub's translucent stripe overlay.
      const threshold=Math.min(5.2,contrast(target,paper));
      const readable=fg=>{for(let i=0;i<101;i++){const c=mix(fg,target,i/100);if(contrast(c,paper)>=threshold)return c;}return target;};
      ink=readable(light?mix(border,target,.9):ink);
      muted=readable(light?mix(border,target,.8):muted);
      const surface=c=>{for(let i=0;i<101;i++){const v=mix(c,paper,i/100);if(Math.min(contrast(ink,v),contrast(muted,v))>=threshold)return v;}return paper;};
      [bg,bg2,soft,selected,button]=[bg,bg2,soft,selected,button].map(surface);
    }
    const inventory=extra||soft;
    const accentInk=c=>contrast(ink,c)>=4.5?ink:contrast("#ffffff",c)>=contrast("#000000",c)?"#ffffff":"#000000";
    const inventoryInk=accentInk(inventory);
    const abilityInk=contrast("#17151b",inventory)>=4.5?"#17151b":accentInk(inventory);
    const palette={paper,primary,secondary,border,ink,muted,bg,bg2,soft,selected,button,inventory,inventoryInk,abilityInk,dark:contrast("#ffffff",paper)>contrast("#000000",paper),primaryInk:accentInk(primary),secondaryInk:accentInk(secondary)};
    return Object.freeze({id:legacy?character:"character-"+character,name,swatches:[paper,primary,secondary,border,...(extra?[extra]:[])],themeColor:bg,requirement:main.has(character)?{stage:"meadow",level:10,character}:{npc:character,encounters:10},palette});
  };
  const themes=rows.map(r=>makeTheme(r));
  window.DuckieCharacterThemes=Object.freeze(themes);
  // Existing palettes retain their original Hub/Quest styling. For the standalone
  // modules, use readable equivalents of the same colors, rather than reverting to pink.
  const legacyRows=[
    ["classic-cream","Classic Cream","#fff7e5","#f4a7c1","#f6c6d6","#8c625d"],
    ["peep-picnic","Peep's Theme","#fff9f4","#e991b2","#9ed8cb","#805e68"],
    ["miko-moonlight","Miko's Theme","#f8f3e3","#86b8af","#d6bd72","#20292a"],
    ["io-sweetheart","Io's Theme","#fff7fb","#e9619b","#f4b5c9","#84556c"],
    ["miho-tea-room","Miho's Theme","#f7eef0","#b98592","#d7c0c7","#20191e"],
    ["annika-crimson","Annika's Theme","#fff7f4","#d98494","#f4d6dc","#843e4b"],
    ["meadow-bloom","Meadow Bloom","#f8f5d9","#a7c99e","#e6a9be","#536f4e"],
    ["ocean-breeze","Ocean Breeze","#f3fbff","#83bfd9","#e8a9af","#4a7284"],
    ["candy-pop","Candy Pop","#fff7fc","#ed8fbc","#c9a9ec","#865b8a"],
    ["cloud-dream","Cloud Dream","#f7fbff","#a9c9ee","#c6b4e8","#627594"],
    ["matcha-cream","Matcha Cream","#fbf7e8","#88aa78","#c9dbae","#465044"],
    ["seafoam-pearl","Seafoam Pearl","#f8fffc","#61b5ad","#eadbb1","#385653"],
    ["strawberry-milk","Strawberry Milk","#fff8f4","#df788d","#f3c2ca","#99465c"],
    ["lavender-starlight","Lavender Starlight","#fbf9ff","#a38bd3","#ead7a9","#504862"],
    ["rose-arcade","Rose Arcade","#fff6fa","#d95f91","#eaa2bd","#7d5266"],
    ["mint-circuit","Mint Circuit","#f5fffb","#4faaa0","#a8ded2","#344e4a"],
    ["midnight-pixel","Midnight Pixel","#f2f2ff","#a7abe3","#bfc4ec","#262b52"],
    ["peach-sunset","Peach Sunset","#fff8f3","#df826f","#efb6ad","#9a6259"],
    ["rose-gold-royale","Rose-Gold Royale","#fff8f2","#b96e77","#e2b7aa","#7e5355"]
  ];
  const moduleThemes=[...themes,...legacyRows.map(r=>makeTheme(r,true))];
  window.DuckieUiThemeIds=Object.freeze(moduleThemes.map(t=>t.id));
  const hubFallback=new Set(["matcha-cream","seafoam-pearl","strawberry-milk","lavender-starlight"]);
  window.DuckieHubThemeFallback=moduleThemes.filter(t=>hubFallback.has(t.id));
  function variables(p){
    return {
      "--ink":p.ink,"--paper":p.paper,"--pink":p.primary,"--pink-dark":p.muted,"--shadow":"0 6px 0 "+mix(p.border,p.paper,.65),
      "--hub-bg-a":p.bg,"--hub-bg-b":p.bg2,"--hub-stage":p.paper,"--hub-panel":p.paper,"--hub-panel-soft":p.soft,"--hub-panel-accent":p.selected,"--hub-border":p.border,"--hub-border-strong":p.border,"--hub-button":p.button,"--hub-button-secondary":p.soft,"--hub-button-text":p.ink,"--hub-button-secondary-text":p.ink,"--hub-muted":p.muted,"--hub-chip":p.selected,
      "--cream":p.paper,"--deep-pink":p.muted,"--brown":p.ink,"--brown-2":p.muted,"--panel":p.paper,"--border":p.border,"--quest-bg-a":p.bg,"--quest-bg-b":p.bg2,"--quest-surface":p.paper,"--quest-surface-2":p.soft,"--quest-soft":p.soft,"--quest-button":p.button,"--quest-selected":p.selected,"--quest-accent":p.primary,"--quest-accent-2":p.secondary,"--quest-muted":p.muted,"--quest-title-shadow":p.paper,
      "--dd-theme-primary":p.primary,"--dd-theme-secondary":p.secondary,"--dd-theme-ability-ink":p.abilityInk,"--dd-theme-primary-ink":p.primaryInk,"--dd-theme-secondary-ink":p.secondaryInk,"--dd-theme-inventory":p.inventory,"--dd-theme-inventory-ink":p.inventoryInk,"--dd-theme-paper":p.paper,"--dd-theme-ink":p.ink,"--dd-theme-muted":p.muted,"--dd-theme-border":p.border,"--dd-theme-bg":p.bg,"--dd-theme-bg2":p.bg2,"--dd-theme-soft":p.soft,"--dd-theme-button":p.button,"--dd-theme-selected":p.selected
    };
  }
  const style=document.createElement("style");
  style.id="dd-character-theme-style";
  style.textContent=moduleThemes.map(t=>`html[data-dd-character-theme="${t.id}"]${themes.includes(t)?`,body[data-quest-theme="${t.id}"]`:hubFallback.has(t.id)?`,body.dd-themed-hub[data-quest-theme="${t.id}"]`:""}{${Object.entries(variables(t.palette)).map(([k,v])=>k+":"+v).join(";")}}`).join("\n");

  // Shiny collection tiles use the final displayed swatch, not a universal gold.
  const legacyShiny={"classic-cream":"#8c625d","peep-picnic":"#9ed8cb","miko-moonlight":"#d6bd72","io-sweetheart":"#f4b5c9","miho-tea-room":"#d7c0c7","annika-crimson":"#f4d6dc","meadow-bloom":"#e6a9be","ocean-breeze":"#e8a9af","candy-pop":"#c9a9ec","cloud-dream":"#c6b4e8","matcha-cream":"#c9dbae","seafoam-pearl":"#eadbb1","strawberry-milk":"#f3c2ca","lavender-starlight":"#ead7a9","rose-arcade":"#7d5266","mint-circuit":"#344e4a","midnight-pixel":"#f2f2ff","peach-sunset":"#efb6ad","rose-gold-royale":"#e2b7aa"};
  style.textContent+="\n"+moduleThemes.map(t=>{
    const color=legacyShiny[t.id]||t.swatches.at(-1);
    const ink=contrast("#ffffff",color)>contrast("#000000",color)?"#ffffff":"#000000";
    return `body[data-quest-theme="${t.id}"]{--dd-shiny-surface:${color};--dd-shiny-ink:${ink}}`;
  }).join("\n");
  // Dedicated action roles for all Hub themes, including legacy themes whose
  // original CSS variables intentionally stay unchanged.
  style.textContent+="\n"+moduleThemes.map(t=>`body.dd-themed-hub[data-quest-theme="${t.id}"]{--dd-polish-action:${t.palette.primary};--dd-polish-action-ink:${t.palette.primaryInk}}`).join("\n");
  document.head.appendChild(style);
  // Separate mini-game documents use the same saved selection without writing a save.
  // Apply only to UI chrome, never to sprite artwork, gameplay tiles or drink controls.
  // The actual Bao stations are same-origin srcdoc documents. Reapply on each
  // station navigation; don't touch result mirrors, drink ingredients or swatches.
  function applyStationTheme(theme){
    const frame=document.getElementById("stationFrame");
    if(!frame)return;
    const install=()=>{
      try{
        const doc=frame.contentDocument;if(!doc?.head)return;
        doc.getElementById("dd-station-theme")?.remove();
        if(!theme)return;
        const p=theme.palette,st=doc.createElement("style");st.id="dd-station-theme";
        // Only theme station chrome; the dispensers, drinks, ingredient swatches,
        // favorite markers, controls drawn as artwork, and stab target stay intact.
        st.textContent=`
          html,body{background:${p.bg}!important;color:${p.ink}!important}
          body{background:linear-gradient(${p.bg},${p.bg2})!important}
          :is(.app,.overlay,.machineCard,.playArea,.stationCard,.flavorCard,.menuPanel,.menu,.overlayFooter,.optionPanel,.orderCard,.showcase,.stabFooter,.stabTop,#gwOrderChip,#gwUnifiedStationHeader,.orderChip,.readout,.status,.result,.amountPill,.selectedInfo){background:${p.paper}!important;border-color:${p.border}!important;color:${p.ink}!important}
          :is(.top h1,.eyebrow,.helper,.targetText,.flavorHelper,.iceHelper,.pumpHint,.sideLabel,.menuTitle,.pageLabel,.optionTitle,.showtext,.colorHint,.emptyHint,.stabSubtitle,.stabMessage,.stabZoneLabel,#gwOrderLabel,#gwUnifiedStationHeader,.orderChip,.orderCard,.amountLabel,.bottleName,.status,.result,.previewText,#selectedInfo){color:${p.ink}!important;text-shadow:none!important;opacity:1!important}
          :is(.actionBtn,.ghostBtn,.closeMini,.selectBtn,.smallBtn,.pageBtn,.reset,.ctrl,.miniBtn,.stabSmallBtn,.action,.primary,#continueBtn,#newOrder,#resetBtn,#serveBtn,#save,#reset,#closeShelf,#stabBack,#stabRestartTop,#closeMenuBtn,.menuButtons button,.targetButtons button,.seg button){background:${p.button}!important;border-color:${p.border}!important;color:${p.ink}!important;text-shadow:none!important}
          :is(.actionBtn.primary,.primary,#continueBtn,#serveBtn,#save,#newOrder){background:${p.primary}!important;color:${p.primaryInk}!important}
          :is(.actionBtn,.ctrl,.miniBtn,.stabSmallBtn,.seg button).active{background:${p.secondary}!important;color:${p.secondaryInk}!important}
          :is(.modal,.modalCard,.menuCard,.menuPanel,.popup,.dialogCard,.overlayFooter){background:${p.paper}!important;border-color:${p.border}!important;color:${p.ink}!important}
          :is(.menuTitle,.shelfHeader,.optionTitle,.stabCount,.countBadge){color:${p.ink}!important}
          html #cafeQuickNav button{background:${p.button}!important;color:${p.ink}!important;border-color:${p.border}!important}
          html #cafeStationPlainTitle{color:${p.ink}!important;text-shadow:none!important}
          html:not(.resultPreviewMode) .showcase::before{background:${p.paper}!important}
          /* Flavor shelf: theme the chooser, not the pale bottle tiles or artwork. */
          html body #flavorOverlay.open{background:${p.paper}!important;color:${p.ink}!important}
          html body #flavorOverlay .flavorCard:not(.blank){background:#fff!important;color:#35262c!important}
          html body #flavorOverlay .rowName{color:${p.ink}!important;text-shadow:none!important}
          html body #flavorOverlay .rowName.cafeFavoritePick{color:${p.dark?'#ffc2df':'#a11158'}!important}
          html body #flavorOverlay .shelfHeader :is(h2,p){color:${p.ink}!important}
          /* The labels are printed on fixed pale bin artwork, not theme surfaces. */
          html body .binHit.cafeFavoritePick span{color:#a11158!important;font-weight:1000!important;text-shadow:none!important}
          /* Bright pink fill and a thin white edge stand out from the existing pink outline. */
          html body .swatch.cafeFavoritePick::before{color:#ff1681!important;font-size:13px!important;text-shadow:0 1px #fff,1px 0 #fff,-1px 0 #fff,0 -1px #fff!important}
          /* Toppings preview: one coherent surface; labels sit on painted cream bins. */
          .previewRow{background:${p.paper}!important;border-color:${p.border}!important;color:${p.ink}!important}
          html body .previewRow .previewText{background:transparent!important;color:${p.ink}!important}
          .previewRow .counter,.previewRow .emptyHint{color:${p.ink}!important}
          .previewRow .chip{background:${p.button}!important;color:${p.ink}!important;border-color:${p.border}!important}
          .previewRow .cupStage{transform:none!important}
          @media(max-height:650px){.previewRow .cupStage{transform:scale(.82)!important}}
          .binHit span{color:#4a3036!important;text-shadow:none!important;opacity:1!important}
          /* Straw station chrome, not the cup, straw, ingredient or hit target. */
          #stabScreen,#stabArena{background:${p.paper}!important;border-color:${p.border}!important;color:${p.ink}!important}
          #stabScreen .stabTop,#stabScreen .stabFooter{background:transparent!important}
          #stabScreen :is(.stabSubtitle,.stabCount,.stabZoneLabel,.stabMessage){color:${p.ink}!important;text-shadow:none!important}
          #stabScreen :is(.stabZoneLabel,.stabMessage){background:${p.soft}!important;border-color:${p.border}!important}
          #stabRetry{background:${p.button}!important;color:${p.ink}!important;border-color:${p.border}!important}
          #stabDone{background:${p.primary}!important;color:${p.primaryInk}!important;border-color:${p.border}!important}

        `;
        doc.head.appendChild(st);
      }catch(_){}
    };
    if(frame._ddThemeLoad)frame.removeEventListener("load",frame._ddThemeLoad);
    frame._ddThemeLoad=install;frame.addEventListener("load",install);install();
  }
  const apply=()=>{
    let id;
    try{id=JSON.parse(localStorage.getItem("dd-test:duckHabitHubSave_v1")||"{}").duckQuest?.uiTheme}catch(_){}
    const theme=(document.body?.classList.contains("dd-themed-module")?moduleThemes:themes).find(t=>t.id===id);
    if(theme && id!=="classic-cream")document.documentElement.dataset.ddCharacterTheme=id;
    else delete document.documentElement.dataset.ddCharacterTheme;
    if(document.body?.classList.contains("dd-themed-module"))applyStationTheme(theme||moduleThemes.find(t=>t.id==="classic-cream"));
    if(theme && id!=="classic-cream" && document.body?.classList.contains("dd-themed-module")){
      document.querySelectorAll('meta[name="theme-color"]').forEach(m=>m.content=theme.themeColor);
    }
  };
  window.addEventListener("storage",apply);
  window.addEventListener("pageshow",apply);
  if(document.readyState==="loading"){if(document.body?.classList.contains("dd-themed-module"))apply();document.addEventListener("DOMContentLoaded",apply)}else apply();
  // Module chrome. Explicit UI selectors avoid recoloring semantic game controls or art.
  const darkIds=[...themes.filter(t=>t.palette.dark).map(t=>t.id),"miho-tea-room","midnight-pixel"];
  const dark=`body:is(${darkIds.map(id=>`[data-quest-theme="${id}"]`).join(",")})`;
  const character='body[data-quest-theme^="character-"]';
  const chrome=document.createElement("style");
  chrome.textContent=`
body[data-quest-theme^="character-"] :is(.pixel-button.primary,.area-option.selected,.buddy-filter.selected){color:var(--dd-theme-primary-ink)!important}
body[data-quest-theme^="character-"] :is(.level-badge,.buddy-count-pill){color:var(--dd-theme-secondary-ink)!important}

/* Hub cards and navigation: pair the actual surface with its text. Do not
   recolor trophy tiers, duck art, item art, companion palettes or progress fills. */
body.dd-themed-hub:is([data-quest-theme^="character-"],[data-quest-theme="miho-tea-room"],[data-quest-theme="midnight-pixel"]) :is(.inventory-tab,.shop-tab,.duckipedia-tab,.crafter-tab,.task-tab,.achievement-tab){
  background:var(--hub-button)!important;color:var(--hub-button-text)!important;border-color:var(--hub-border)!important;text-shadow:none!important;
}
body.dd-themed-hub:is([data-quest-theme^="character-"],[data-quest-theme="miho-tea-room"],[data-quest-theme="midnight-pixel"]) :is(.shop-tab,.duckipedia-tab,.crafter-tab,.task-tab,.achievement-tab).active{
  background:var(--hub-panel-accent)!important;color:var(--ink)!important;border-color:var(--hub-border-strong)!important;
}
body.dd-themed-hub:is([data-quest-theme^="character-"],[data-quest-theme="miho-tea-room"],[data-quest-theme="midnight-pixel"]) :is(.inventory-item-card,.inventory-sheet-card,.shop-intro,.shop-item-card,.shop-sheet-card,.status-profile-card,.status-stat-card,.status-extra-card,.task-card,.saved-task-card,.daily-card,.duckipedia-progress-card,.duckipedia-card,.duckipedia-bottom-counter,.profile-card,.profile-detail-card,.profile-info-list,.profile-description-card,.achievement-summary,.achievement-card,.achievement-detail-card,.gacha-pity-card>div,.save-data-intro,.save-data-action,.save-data-note){
  background:var(--hub-panel-soft)!important;color:var(--ink)!important;border-color:var(--hub-border)!important;
}
body.dd-themed-hub:is([data-quest-theme^="character-"],[data-quest-theme="miho-tea-room"],[data-quest-theme="midnight-pixel"]) :is(.profile-card.current,.duckipedia-card.unlocked,.task-card.ready){
  background:var(--hub-panel-accent)!important;border-color:var(--hub-border-strong)!important;
}
body.dd-themed-hub:is([data-quest-theme^="character-"],[data-quest-theme="miho-tea-room"],[data-quest-theme="midnight-pixel"]) :is(.inventory-category-heading strong,.inventory-category-heading div>span,.inventory-item-card strong,.inventory-item-quantity,.inventory-sheet-card h2,.inventory-sheet-category,.inventory-sheet-quantity,.shop-intro strong,.shop-intro p,.shop-item-copy>strong,.shop-item-price,.shop-item-owned,.shop-sheet-card h2,.shop-sheet-category,.status-name,.status-progress-copy,.status-stat-card>span,.status-stat-card>strong,.status-extra-card span,.status-extra-card strong,.status-rank-row span,.status-rank-row strong,.status-rank-row b,.task-card-text>strong,.task-card-meta,.task-coin-reward,.task-empty strong,.task-empty p,.daily-card-title span,.daily-card-title h2,.duckipedia-progress-top strong,.duckipedia-progress-top span:not(.duckipedia-percent),.duckipedia-card>strong,.duckipedia-card-state,.duckipedia-bottom-counter span,.duckipedia-bottom-counter strong,.profile-copy strong,.profile-copy small,.profile-detail-heading h2,.profile-info-row span,.profile-info-row strong,.profile-description-card>span,.profile-description-card p,.achievement-summary strong,.achievement-summary span,.achievement-card-copy strong,.achievement-card-copy small,.gacha-pity-card span,.gacha-pity-card strong,.gacha-rates,.gacha-note,.save-data-intro strong,.save-data-intro p,.save-data-action strong,.save-data-action small,.save-data-note strong,.save-data-note p,.crafter-filter-empty strong,.crafter-filter-empty span){
  color:var(--ink)!important;text-shadow:none!important;
}
body.dd-themed-hub:is([data-quest-theme^="character-"],[data-quest-theme="miho-tea-room"],[data-quest-theme="midnight-pixel"]) :is(.status-level-badge,.status-happiness-label,.duckipedia-percent,.shop-stock-count,.gacha-coin-pill,.status-header-coin){
  background:var(--hub-chip)!important;color:var(--ink)!important;border-color:var(--hub-border)!important;
}
body.dd-themed-hub:is([data-quest-theme^="character-"],[data-quest-theme="miho-tea-room"],[data-quest-theme="midnight-pixel"]) :is(.gacha-pull-button,.gacha-pull-button.ten){
  background:var(--hub-button)!important;color:var(--hub-button-text)!important;border-color:var(--hub-border)!important;
}
body.dd-themed-hub:is([data-quest-theme^="character-"],[data-quest-theme="miho-tea-room"],[data-quest-theme="midnight-pixel"]) .gacha-pull-button :is(strong,span,small){color:var(--hub-button-text)!important}
body.dd-themed-hub:is([data-quest-theme^="character-"],[data-quest-theme="miho-tea-room"],[data-quest-theme="midnight-pixel"]) :is(.task-card.upcoming,.gacha-pull-button:disabled){opacity:1!important;border-style:dashed!important}

body.dd-themed-hub[data-quest-theme^="character-"] .book-grid button[data-book-page],
body.dd-themed-hub[data-quest-theme^="character-"] #inventoryPanel .inventory-tab.active{
  background:var(--dd-theme-inventory)!important;color:var(--dd-theme-inventory-ink)!important;border-color:var(--hub-border)!important;
}
body.dd-themed-hub[data-quest-theme^="character-"] .book-grid button[data-book-page] span{color:inherit!important}

/* Fifth accent for ability information, independent of the surrounding panel ink.
   Keep exact swatches; if the fifth is dark, use a readable light foreground. */
${character} #skillBookModal .skill-summary,
${character} .attack-mastery-card-v318{
  background:var(--dd-theme-inventory)!important;color:var(--dd-theme-ability-ink)!important;border-color:var(--border)!important;
}
${character} :is(#skillBookModal .skill-summary,.attack-mastery-copy-v318) :is(strong,small,span){
  color:var(--dd-theme-ability-ink)!important;text-shadow:none!important;
}
${character} :is(#skillBookModal .skill-summary,.attack-mastery-card-v318).locked{
  opacity:1!important;filter:none!important;border-style:dashed;
}


${character} #battlefield:not(.lover-assist-battle-v385) :is(.nameplate,.peep-status-stack>small,.enemy-status-stack>small){
  background:var(--quest-surface)!important;color:var(--brown)!important;
}
${character} #battlefield:not(.lover-assist-battle-v385) .nameplate :is(strong,span){
  color:var(--brown)!important;text-shadow:none!important;
}

/* Pair special encounter surfaces with readable text; preserve meter colors and art. */
body[data-quest-theme] #battlefield.lover-assist-battle-v385 :is(.peep-status-stack,.enemy-status-stack,#loverAssistHpV385){
  background:var(--quest-surface,var(--panel))!important;color:var(--brown)!important;
}
body[data-quest-theme] #battlefield.lover-assist-battle-v385 :is(.nameplate strong,.nameplate span,.peep-status-stack small,.enemy-status-stack small,#loverAssistHpV385 small){
  color:var(--brown)!important;text-shadow:none!important;
}
${character} #battleScreen #eventChoiceActions :is(.event-choice-button,.merchant-choice-v218,.gimmick-item-v288,.gimmick-recolor-row-v288),
${dark} #battleScreen #eventChoiceActions :is(.event-choice-button,.merchant-choice-v218,.gimmick-item-v288,.gimmick-recolor-row-v288){
  background:var(--quest-button)!important;border-color:var(--border)!important;color:var(--brown)!important;text-shadow:none!important;
}
${character} #battleScreen #eventChoiceActions :is(.event-choice-button,.merchant-choice-v218,.gimmick-item-v288,.gimmick-recolor-row-v288) :is(strong,span,small),
${dark} #battleScreen #eventChoiceActions :is(.event-choice-button,.merchant-choice-v218,.gimmick-item-v288,.gimmick-recolor-row-v288) :is(strong,span,small){
  color:var(--brown)!important;text-shadow:none!important;
}
${character} #battleScreen #eventChoiceActions .gimmick-menu-v288 > :is(strong,p),
${dark} #battleScreen #eventChoiceActions .gimmick-menu-v288 > :is(strong,p),
${character} #battleScreen #eventChoiceActions .gimmick-empty-v288,
${dark} #battleScreen #eventChoiceActions .gimmick-empty-v288{
  color:var(--brown)!important;text-shadow:none!important;
}

/* Dark theme Option A: normal controls and panels are dark, accents are
   deliberate. Never apply these rules to art, swatches, HP or companion icons. */
${character}.dd-themed-hub .game-card,
${dark}.dd-themed-hub .game-card{
  background:var(--hub-button)!important;border-color:var(--hub-border)!important;color:var(--hub-button-text)!important;
}
${character}.dd-themed-hub .game-card-copy strong,
${dark}.dd-themed-hub .game-card-copy strong{color:var(--hub-button-text)!important}
${character}.dd-themed-hub .game-card-copy :is(.game-card-kicker,span:last-child),
${dark}.dd-themed-hub .game-card-copy :is(.game-card-kicker,span:last-child){color:var(--hub-muted)!important}
${dark} :is(#battleScreen,#homeScreen,#skillBookModal,#questCharacterModal,#resultScreen) :is(.pixel-button:not(.primary),.skill-button,.battle-item-button,.command-button,.quest-oc-choice){
  background:var(--quest-button)!important;color:var(--brown)!important;border-color:var(--border)!important;text-shadow:none!important;
}
${dark} :is(#battleScreen,#homeScreen,#questCharacterModal) :is(.skill-button,.command-button,.battle-item-button,.quest-oc-choice) :is(strong,span,small){
  color:var(--brown)!important;text-shadow:none!important;
}
${dark} :is(.command-overlay,.attack-mastery-note-v318,.attack-point-pill-v318,#questCharacterModal .quest-character-dialog){
  background:var(--quest-surface-2)!important;color:var(--brown)!important;border-color:var(--border)!important;
}
${dark} :is(.skill-book-note,.result-stats span,.quest-character-dialog-subtitle,.dash-home-cost,.area-option-copy strong,.skill-summary-title small){
  color:var(--brown)!important;text-shadow:none!important;
}
${dark} :is(.quest-character-dialog-heading h2,.attack-mastery-heading-v318){color:var(--brown)!important}
${dark} :is(.skill-button,.command-button,.battle-item-button,.pixel-button,.quest-oc-choice):disabled{
  opacity:1!important;filter:none!important;border-style:dashed!important;
}
${dark} :is(.skill-button,.command-button,.battle-item-button,.pixel-button,.quest-oc-choice):disabled :is(strong,span,small){color:var(--quest-muted)!important}
${dark} :is(.level-up-notice,.result-item.wallpaper-reward){
  background:var(--quest-surface-2)!important;color:var(--brown)!important;border-color:var(--quest-accent)!important;
}
${dark} :is(.level-up-notice,.result-item.wallpaper-reward) :is(strong,span,small){color:var(--brown)!important}
${dark} :is(.area-option.selected,.buddy-filter.selected,.ui-theme-card.selected){
  background:var(--quest-selected)!important;color:var(--brown)!important;border-color:var(--quest-accent)!important;text-shadow:none!important;
}
${dark} .area-option.selected :is(strong,small){color:var(--brown)!important}
${character} :is(#battleScreen,#homeScreen,#resultScreen) .pixel-button.primary:not(.command-button):not(.skill-button):not(.battle-item-button){
  background:var(--quest-accent)!important;color:var(--dd-theme-primary-ink)!important;text-shadow:none!important;
}
${character} :is(#battleScreen,#homeScreen,#resultScreen) .pixel-button.primary:not(.command-button):not(.skill-button):not(.battle-item-button) :is(strong,span,small){
  color:inherit!important;text-shadow:none!important;
}
/* Dark legacy mastery cards do not have a fifth color. */
body:is([data-quest-theme="miho-tea-room"],[data-quest-theme="midnight-pixel"]) :is(.attack-mastery-card-v318,.skill-summary){
  background:var(--quest-surface)!important;color:var(--brown)!important;border-color:var(--border)!important;opacity:1!important;filter:none!important;
}
body:is([data-quest-theme="miho-tea-room"],[data-quest-theme="midnight-pixel"]) :is(.attack-mastery-copy-v318,.skill-summary) :is(strong,small,span){color:var(--brown)!important}
html[data-dd-character-theme] body.dd-themed-module{background-color:var(--dd-theme-bg)!important;color:var(--dd-theme-ink)!important;--ink:var(--dd-theme-ink);--panel:var(--dd-theme-paper);--bg:var(--dd-theme-bg);--line:var(--dd-theme-border);--plum:var(--dd-theme-border);--pale:var(--dd-theme-soft)}
html[data-dd-character-theme] body.dd-themed-module:not(.dd-art-background){background-image:linear-gradient(var(--dd-theme-bg),var(--dd-theme-bg2))!important}
html[data-dd-character-theme] .dd-themed-module :is(.screenCard,.pickCard,.room-card,.modal,.duckdoku-card,.table-panel,.sort-topbar,.top-bar,.result-card,.settings-card,.dialog-card,.modal-card,.coin-pill,.stat-pill,.top-stat,.hud-pill,.rule-card,.bearChoice,.panel,.card,.pill,.round-button,.pill-button,.mode-button,.room-close,.close,.primary-button,.secondary-button,.buy-life,.back-button,.menu-button){background-color:var(--dd-theme-paper)!important;border-color:var(--dd-theme-border)!important;color:var(--dd-theme-ink)!important}
html[data-dd-character-theme] .dd-themed-module :is(.bearChoice.selected,.mode-button.active,.primary-button,.buy-life,.pill-button,.round-button,.room-close,.close,.screenCard>button,.pickCard>button){background:var(--dd-theme-button)!important;color:var(--dd-theme-ink)!important;border-color:var(--dd-theme-border)!important;box-shadow:none}
html[data-dd-character-theme] .dd-themed-module :is(.pickActions button,.previewActions button,.resultActions button,.controls button,.hub-return-btn,.helper-button,.level-pager-button,.modal-close,.primary-action,.soft-action,.duration-choice,.start-choice,.toast-button,.menu-tile,.menu-pixel,.small-action,.compact-gift-tab,.shop-switch,.task-actions button,.rowbuttons button,.actions button){background:var(--dd-theme-button)!important;border-color:var(--dd-theme-border)!important;color:var(--dd-theme-ink)!important;text-shadow:none!important}
html[data-dd-character-theme] .dd-themed-module :is(.resultsWindow,.stat-card,.shop-item,.task-row,.coin-window,.game-info,.stat,#rotateNotice,#winToast,#coinBox,.empty-state,.result-stats){background-color:var(--dd-theme-paper)!important;border-color:var(--dd-theme-border)!important;color:var(--dd-theme-ink)!important}
html[data-dd-character-theme] .dd-themed-module :is(.duration-choice.selected,.start-choice.selected,.compact-gift-tab.active,.shop-switch.active){background:var(--dd-theme-selected)!important}
html[data-dd-character-theme] .dd-themed-module :is(.pickIntro,.miniHint,.panel-subtitle,.title-wrap p,.mini-title small){color:var(--dd-theme-muted)!important}
html[data-dd-character-theme] .dd-themed-module :is(.topbar,.top-bar,.sort-topbar,.room-head,.modal-top,.title-wrap,.mini-title){color:var(--dd-theme-ink)!important}
html[data-dd-character-theme] .dd-themed-module :is(.screenCard,.pickCard,.result-card,.modal-card,.dialog-card,.panel,.rule-card) :is(.pickIntro,.miniHint,.panel-subtitle,.subtitle,.hint,.note,.description){
  color:var(--dd-theme-muted)!important;text-shadow:none!important;
}
`;
  document.head.appendChild(chrome);

  // v24.543: fix actual nested surfaces (not global inherited ink). Painted
  // sprites, game boards, card face/rarity colors, and progress fills are untouched.
  const details=document.createElement("style");
  details.id="dd-nested-theme-style";
  const H='body.dd-themed-hub[data-quest-theme]';
  const Q='body[data-quest-theme]';
  const M='html:is([data-dd-character-theme],:not([data-dd-character-theme])) body.dd-themed-module';
  const classicRoles=Object.entries(variables(moduleThemes.find(t=>t.id==='classic-cream').palette)).filter(([k])=>k.startsWith('--dd-theme-')).map(([k,v])=>k+':'+v).join(';');
  details.textContent=`
html:not([data-dd-character-theme]) body.dd-themed-module{${classicRoles}}
/* Bao Café: consistent UI roles on the picker, order preview and result. */
${M}:has(#stationFrame) :is(.pickCard,.screenCard,.resultsWindow,.resultStats,.resultMiniTag){background:var(--dd-theme-paper)!important;color:var(--dd-theme-ink)!important;border-color:var(--dd-theme-border)!important}
${M}:has(#stationFrame) :is(.bearChoice,.pickActions button,.previewActions button,.resultActions button,#duckieDaysCafeResultHome){background:var(--dd-theme-button)!important;color:var(--dd-theme-ink)!important;border-color:var(--dd-theme-border)!important;text-shadow:none!important;box-shadow:none!important}
${M}:has(#stationFrame) :is(#startDrink,#beginOrder,#again){background:var(--dd-theme-primary)!important;color:var(--dd-theme-primary-ink)!important}
${M}:has(#stationFrame) :is(#duckieDaysCafeBackHome,#duckieDaysCafeResultHome){background:var(--dd-theme-secondary)!important;color:var(--dd-theme-secondary-ink)!important;border:2px solid var(--dd-theme-border)!important;text-shadow:none!important}
${M}:has(#stationFrame) #bearGrid .bearChoice.selected{background:var(--dd-theme-primary)!important;color:var(--dd-theme-primary-ink)!important;box-shadow:inset 0 0 0 3px var(--dd-theme-primary-ink)!important}
${M}:has(#stationFrame) .bearChoice.selected strong::after{content:" ✓";font-weight:1000}
${M}:has(#stationFrame) :is(.pickIntro,.lookLabel,.resultsWindowTitle,.statLabel,.statValue,#resultServedText,#resultFinishInfo,#resultPerfectOrders,.cafeFavoriteBonus){color:var(--dd-theme-ink)!important;text-shadow:none!important;opacity:1!important}
${M}:has(#stationFrame) :is(#resultFinishInfo,#resultPerfectOrders,.cafeFavoriteBonus){background:var(--dd-theme-paper)!important;border-color:var(--dd-theme-border)!important}

/* Quest: modal surfaces and disabled controls share the equipped palette. */
/* Focused Quest polish: labels, final-swatch shiny tiles, and Charm book. */
${Q} :is(#tokenShopModalV200 button,#startCurrentRoute,.egg-inventory-card button,.charm-tier-action){text-shadow:none!important}
${Q} #buddyScreen .buddy-book-heading{grid-template-columns:minmax(0,1fr) auto!important}
${Q} #buddyScreen .buddy-book-heading>div{grid-column:1!important;grid-row:1!important;text-align:left}
${Q} #buddyScreen .buddy-count-pill{grid-column:2!important;grid-row:1!important}
${Q} #buddyScreen .buddy-family-tile.shiny{background:var(--dd-shiny-surface,var(--quest-accent-2))!important;color:var(--dd-shiny-ink,var(--brown))!important;border-color:var(--border)!important;box-shadow:none!important}
${Q} #buddyScreen .buddy-family-tile.shiny :is(strong,small){color:inherit!important;text-shadow:none!important;opacity:1!important}
${Q} #charmScreen :is(.charm-book-card,.charm-family-card,.charm-tier-row,.charm-equip-slot){background:var(--quest-surface)!important;color:var(--brown)!important;border-color:var(--border)!important}
${Q} #charmScreen :is(.charm-family-heading,.charm-equipped-panel,.charm-equip-slot.filled,.charm-tier-row.equipped,.charm-tier-row.special){background:var(--quest-surface-2)!important;color:var(--brown)!important;border-color:var(--border)!important}
${Q} #charmScreen :is(.charm-book-heading,.charm-equipped-panel,.charm-family-heading,.charm-tier-copy,.charm-equip-slot) :is(h2,h3,strong,p,small,span:not(.charm-art)){color:var(--brown)!important;text-shadow:none!important;opacity:1!important}
${Q} #charmScreen :is(.charm-message,.mini-label,.charm-tier-row.locked){color:var(--brown)!important;opacity:1!important;text-shadow:none!important}
${Q} #charmScreen .charm-tier-action{background:var(--quest-button)!important;color:var(--brown)!important;border-color:var(--border)!important}
${Q} #charmScreen .charm-tier-row.owned .charm-tier-copy strong::after{color:inherit!important}

${Q} #escapeConfirm .escape-confirm-card{
  background:var(--quest-surface)!important;color:var(--brown)!important;border-color:var(--border)!important;
}
${Q} #escapeConfirm .escape-confirm-card :is(.mini-label,h2,p){color:var(--brown)!important;text-shadow:none!important}
${Q} #escapeConfirm .pixel-button:not(.primary){background:var(--quest-button)!important;color:var(--brown)!important;border-color:var(--border)!important}
${character} #escapeConfirm .pixel-button.primary{background:var(--quest-accent)!important;color:var(--dd-theme-primary-ink)!important;text-shadow:none!important}
${Q} :is(.skill-button,.command-button,.battle-item-button,.pixel-button,.quest-oc-choice,.ui-theme-card):disabled{
  border-style:solid!important;opacity:1!important;filter:none!important;box-shadow:none!important;cursor:not-allowed;
  background:var(--quest-surface)!important;border-color:var(--quest-muted)!important;color:var(--brown)!important;
}
${Q} :is(.skill-button,.command-button,.battle-item-button,.pixel-button,.quest-oc-choice,.ui-theme-card):disabled :is(strong,span,small,em){color:var(--brown)!important;text-shadow:none!important}
${Q} .ui-theme-card.unlocked:not(.selected){min-height:0;padding-block:7px}
${Q} #tokenShopModalV200 :is(.token-shop-card-v200,.token-shop-item-v200,.token-shop-balance-v200){background:var(--quest-surface)!important;color:var(--brown)!important;border-color:var(--border)!important}
${Q} #tokenShopModalV200 :is(.token-shop-item-copy-v200,.token-shop-balance-v200) :is(strong,span,small),${Q} #tokenShopModalV200 :is(.token-shop-message-v200,.token-shop-heading-v200){color:var(--brown)!important;text-shadow:none!important}
${Q} #tokenShopModalV200 button:not(.token-shop-backdrop-v200){border-style:solid!important}
${Q} .ui-theme-card-copy em{color:inherit!important}
${Q} .ui-theme-card:not(.selected){background:var(--quest-surface)!important;color:var(--brown)!important}
${Q} .ui-theme-card.selected{background:var(--quest-selected)!important;color:var(--brown)!important}

/* Quest's embedded Duckie Dash has independent legacy surfaces. Pair the
   setup, HUD and completion labels without tinting the course or sprites. */
${Q} #dashScreen :is(.dq-feature-shell,.dash-config-v269,.dash-v184-stat,.dash-selector-card,.dash-oc-picker,.dash-cart-card,.dash-stage-button,.dash-cost-below-preview,.dash-overlay-card){
  background:var(--quest-surface)!important;color:var(--brown)!important;border-color:var(--border)!important;
}
${Q} #dashScreen.dash-run-stage-v193,${Q} #dashScreen.dash-run-stage-v193 :is(.dq-feature-shell,.dash-overlay-card,.dash-hud>span){
  background:var(--quest-surface)!important;color:var(--brown)!important;border-color:var(--border)!important;
}
${Q} #dashScreen :is(.dash-config-v269 select,.dash-balances-v269 span,.dash-oc-choice,.dash-stage-button.selected,.dash-oc-choice.selected){
  background:var(--quest-surface-2)!important;color:var(--brown)!important;border-color:var(--border)!important;
}
${Q} #dashScreen :is(.dash-config-v269 label,.dash-help-v269,.dash-balances-v269 strong,.dash-v184-stat span,.dash-v184-stat strong,.dash-selector-card span,.dash-selector-card strong,.dash-oc-choice small,.dash-overlay-card strong,.dash-overlay-card small,.dash-hud strong,.dash-v184-start-note,.dash-stage-button strong,.dash-stage-button small),
${Q} #duckieDashHomeCard .dash-home-start-v180{color:var(--brown)!important;text-shadow:none!important;opacity:1!important}
${Q} #dashScreen .pixel-button{background:var(--quest-button)!important;color:var(--brown)!important;border-color:var(--border)!important;text-shadow:none!important}
${Q} #dashScreen .pixel-button:disabled{background:var(--quest-surface)!important;border-color:var(--quest-muted)!important;opacity:1!important}

/* Legacy Hub menus retain their palette, but use an opaque paper role for
   actual label-bearing cards rather than inheriting the scene through translucent fills. */
${H}:not([data-quest-theme^="character-"]) :is(.task-tab,.inventory-tab,.shop-tab,.crafter-tab,.duckipedia-tab,.achievement-tab){
  background:var(--paper)!important;color:var(--ink)!important;border-color:var(--hub-border)!important;text-shadow:none!important;
}
${H}:not([data-quest-theme^="character-"]) :is(.task-tab,.inventory-tab,.shop-tab,.crafter-tab,.duckipedia-tab,.achievement-tab).active{
  background:var(--paper)!important;color:var(--ink)!important;border-color:var(--hub-border-strong)!important;box-shadow:inset 0 -3px 0 var(--pink)!important;
}
${H}:not([data-quest-theme^="character-"]) :is(.task-empty,.daily-card,.inventory-category-heading,.inventory-item-card,.shop-intro,.shop-item-card,.duckipedia-progress-card,.duckipedia-card,.game-card,.gacha-pity-card>div,.gacha-pull-button,.achievement-card,.status-profile-card,.status-stat-card,.status-rank-card,.profile-card,.save-data-intro,.save-data-action,.save-data-note){
  background:var(--paper)!important;color:var(--ink)!important;border-color:var(--hub-border)!important;
}
${H}:not([data-quest-theme^="character-"]) :is(.task-empty strong,.task-empty p,.daily-card-title span,.daily-card-title h2,.inventory-category-heading strong,.inventory-category-heading div>span,.inventory-item-card strong,.inventory-item-quantity,.shop-intro strong,.shop-intro p,.shop-item-copy>strong,.shop-item-price,.shop-item-owned,.duckipedia-progress-top strong,.duckipedia-card>strong,.duckipedia-card-state,.game-card-copy strong,.game-card-copy span,.gacha-pity-card span,.gacha-pity-card strong,.gacha-rates,.gacha-note,.gacha-pull-button span,.gacha-pull-button small,.achievement-card-copy strong,.achievement-card-copy small,.status-name,.status-progress-copy,.status-stat-card>span,.status-stat-card>strong,.status-rank-row span,.status-rank-row strong,.profile-copy strong,.profile-copy small,.save-data-intro strong,.save-data-intro p,.save-data-action strong,.save-data-action small,.save-data-note strong,.save-data-note p){
  color:var(--ink)!important;text-shadow:none!important;opacity:1!important;
}
${H}:not([data-quest-theme^="character-"]) :is(.gacha-rates,.gacha-note){background:var(--paper)!important}
${Q} #battlefield :is(.nameplate,.peep-status-stack small,.enemy-status-stack small,#loverAssistHpV385 small){
  background:var(--quest-surface)!important;color:var(--brown)!important;
}
${Q} #battlefield .nameplate :is(strong,span){color:var(--brown)!important;text-shadow:none!important}
${Q} #eventChoiceActions.gimmick-choice-panel-v294 #gimmickMenuV288{
  background:var(--quest-surface)!important;color:var(--brown)!important;
}
${Q} #eventChoiceActions.gimmick-choice-panel-v294 #gimmickMenuV288 > :is(strong,p){color:var(--brown)!important;text-shadow:none!important}

/* v24.546 phone polish: actual Tasks header, Task Shop purchase controls
   and three Dailies state/action rows. Preserve the original icons and palettes. */
${H} #tasksPanel .tasks-header-v257 h1{color:var(--ink)!important;text-shadow:none!important;opacity:1!important}
${H} #dailiesPanel .shopping-state{margin-top:10px;background:var(--paper)!important;color:var(--ink)!important;border:1px solid var(--hub-border)!important}
${H} #dailiesPanel .shopping-state :is(strong,p),${H} #dailiesPanel .daily-small-note{color:var(--ink)!important;text-shadow:none!important;opacity:1!important}
${H} :is(#taskShopPanel .task-shop-item-foot-v254 button:not(.task-dresser-button-v260):not(.task-customize-btn-v393),#dailiesPanel .daily-card .daily-main-button){background:var(--dd-polish-action)!important;color:var(--dd-polish-action-ink)!important;border:2px solid var(--hub-border-strong)!important;text-shadow:none!important;opacity:1!important}
${H} :is(#taskShopPanel .task-shop-item-foot-v254 button:disabled,#dailiesPanel .daily-card .daily-main-button:disabled){background:var(--paper)!important;color:var(--ink)!important;border:2px dashed var(--hub-border)!important;opacity:1!important}
/* Hub: cards which previously kept a light legacy fill while inheriting dark ink. */
${H} :is(#statusPanel .status-rank-card,#statusPanel .status-coin-earned-card,#taskFormPanel .task-form-card,#wingDuckPicker .wing-duck-picker-card,#crafterPanel .crafter-intro,#crafterPanel .crafter-item-card,#achievementsPanel .achievement-tabs,#duckipediaPanel .tc-pack-bar,#duckipediaPanel .tc-toolbar,#duckipediaPanel .tc-craft-panel-v262,#duckipediaPanel .tc-lilguys-dustbar){
  background:var(--paper)!important;color:var(--ink)!important;border-color:var(--hub-border)!important;
}
/* The coin summary's two cells have their own legacy opaque fill. */
${H} #statusPanel .status-coin-earned-card > div{background:var(--hub-panel-soft)!important;color:var(--ink)!important;border-color:var(--hub-border)!important}
${H} #wingDuckPicker .wing-duck-choice{background:var(--hub-panel-soft)!important;color:var(--ink)!important;border-color:var(--hub-border)!important}
${H} #wingDuckPicker .wing-duck-choice :is(span,small){color:var(--ink)!important;opacity:1!important}
${H} :is(#statusPanel .status-coin-earned-card,#statusPanel .status-rank-card) :is(span,strong,b),
${H} #taskFormPanel .panel-header :is(h1,.eyebrow),
${H} #wingDuckPicker .wing-duck-picker-card :is(h1,h2,.eyebrow,.wing-duck-picker-note),
${H} #crafterPanel :is(.crafter-intro strong,.crafter-intro p,.crafter-item-card>strong,.crafter-item-state,.crafter-item-owned),
${H} #duckipediaPanel :is(.tc-pack-bar>div,.tc-pack-bar>div>strong,.tc-pack-bar>div>div,.tc-dust-line-v262 strong,.tc-pack-chances,.tc-toolbar>strong,.tc-toolbar>label:not(.tc-toggle),.tc-entry-label,.tc-owned,.tc-empty,.tc-craft-status-v262,.tc-craft-heading-v262){
  color:var(--ink)!important;text-shadow:none!important;opacity:1!important;
}
/* v24.550: Gacha presentation follows the equipped palette, not rarity tints. */
${H} #gachaPanel,
${H} #gachaPanel :is(.gacha-result-card,.gacha-summary-card,.gacha-summary-item,.gacha-trophy-upgrade,.gacha-coin-pill){
 background:var(--paper)!important;color:var(--ink)!important;border-color:var(--hub-border)!important;
}
${H} #gachaPanel :is(.gacha-result-rarity,.gacha-result-counter,.gacha-result-card h2,#gachaResultOwned,.gacha-result-progress,.gacha-trophy-upgrade strong,.gacha-summary-card h2,.gacha-summary-card .eyebrow,.gacha-summary-item strong,.gacha-summary-item span,.gacha-summary-item small,#gachaSequenceProgress,.gacha-coin-pill strong){
 color:var(--ink)!important;text-shadow:none!important;opacity:1!important;
}
${H} #gachaPanel :is(#gachaResultClose,#gachaSummaryClose,#gachaSkip,#gachaResultSkip){
 background:var(--dd-polish-action,var(--hub-button))!important;color:var(--dd-polish-action-ink,var(--hub-button-text))!important;border-color:var(--hub-border-strong)!important;text-shadow:none!important;
}
${H} #gachaPanel :is(.gacha-summary-item.rarity-rare,.gacha-summary-item.rarity-super,.gacha-result-card[data-rarity="rare"],.gacha-result-card[data-rarity="super"]){border-color:var(--hub-border-strong)!important}
/* v24.549: every Crafter tab, nested ingredient sheet and clothing paint dialog.
   Pair opaque theme surfaces with their own ink; leave artwork/swatch colors intact. */
${H} #crafterPanel :is(.recipe-guide-card,.crafter-filter-empty,.uc-crafter-intro-v314,.uc-crafter-card-v314,.uc-crafter-empty-v314,.craft-sheet-card,.craft-requirement-row){
  background:var(--paper)!important;color:var(--ink)!important;border-color:var(--hub-border)!important;
}
${H} #crafterPanel :is(.recipe-mini-chip,.crafter-intro>span,.craft-ready-badge,.craft-requirement-marker,.craft-sheet-close){
  background:var(--hub-panel-soft)!important;color:var(--ink)!important;border-color:var(--hub-border)!important;
}
${H} #crafterPanel :is(.recipe-section-heading strong,.recipe-section-heading span,.recipe-guide-copy strong,.recipe-guide-copy span,.recipe-mini-chip>span,.recipe-special-note,.crafter-filter-empty strong,.crafter-filter-empty span,.uc-crafter-intro-v314 strong,.uc-crafter-intro-v314 p,.uc-crafter-family-head-v314 strong,.uc-crafter-family-head-v314 span,.uc-crafter-card-v314 strong,.uc-crafter-card-v314 small,.craft-sheet-eyebrow,.craft-sheet-card h2,.craft-sheet-note,.craft-requirements-heading>strong,.craft-requirement-copy strong,.craft-requirement-copy span){
  color:var(--ink)!important;text-shadow:none!important;opacity:1!important;
}
${H} #crafterPanel :is(.craft-action-button.ready,.uc-crafter-card-v314 button:not(:disabled)){
  background:var(--dd-polish-action)!important;color:var(--dd-polish-action-ink)!important;border:2px solid var(--hub-border-strong)!important;text-shadow:none!important;
}
${H} #crafterPanel :is(.craft-action-button:disabled,.uc-crafter-card-v314 button:disabled){
  background:var(--paper)!important;color:var(--ink)!important;border:2px dashed var(--hub-border-strong)!important;opacity:1!important;text-shadow:none!important;
}
${H} #crafterPanel .craft-requirement-row.short{border-style:dashed!important}
${H} #universalClothingPaintV311 :is(.uc-paint-card-v311,.uc-color-button-v311,.uc-region-button-v311,.uc-paint-close-v311){
  background:var(--paper)!important;color:var(--ink)!important;border-color:var(--hub-border)!important;
}
${H} #universalClothingPaintV311 :is(.uc-region-button-v311.active,.uc-color-button-v311.active){
  background:var(--dd-polish-action)!important;color:var(--dd-polish-action-ink)!important;border-color:var(--hub-border-strong)!important;
}
${H} #universalClothingPaintV311 :is(h2,.uc-paint-copy-v311,.uc-paint-note-v311,.uc-color-button-v311 strong,.uc-color-button-v311 small){color:inherit!important;opacity:1!important;text-shadow:none!important}
${H} #universalClothingPaintV311 .uc-color-button-v311:disabled{opacity:1!important;border-style:dashed!important}
/* Populated Crafter badges and a card's nested details have their own surfaces. */
${H} #crafterPanel .crafter-discovered-count{background:#fff0bc!important;color:#624716!important}
${H} #crafterPanel .crafter-missing-toggle{background:var(--hub-panel-soft)!important;color:var(--ink)!important;border-color:var(--hub-border)!important}
${H} #crafterPanel .crafter-missing-toggle.active{background:var(--hub-panel-accent)!important;color:var(--ink)!important}
${H} .tc-detail-layer .tc-detail-card{background:var(--paper)!important;color:var(--ink)!important;border-color:var(--hub-border)!important}
${H} .tc-detail-layer :is(#tcDetailBody>h2,#tcDetailBody>p,#tcDetailBody>p strong,.tc-lilguys-variants>strong){color:var(--ink)!important;text-shadow:none!important;opacity:1!important}
${H} .tc-detail-layer :is(.tc-detail-close,.tc-detail-fav,.tc-detail-workshop-v264,.tc-lilguys-variant-chip){background:var(--hub-panel-soft)!important;color:var(--ink)!important;border-color:var(--hub-border)!important}
${H} .tc-detail-layer .tc-lilguys-variant-chip :is(span,small){color:var(--ink)!important}
${H} .tc-detail-layer .tc-lilguys-variant-chip:disabled{opacity:1!important;box-shadow:none!important;border-color:var(--hub-muted)!important}
${H} #duckipediaPanel #tcPackCount{color:var(--ink)!important}
${H} #shopPanel .shop-item-copy>strong{white-space:normal!important;overflow-wrap:anywhere;display:block}
${H} #wingDuckPicker .wing-duck-clear{background:var(--hub-panel-soft)!important;color:var(--ink)!important;border-color:var(--hub-border)!important;border-style:solid!important}
${H} #duckipediaPanel :is(.tc-open-pack,.tc-craft-button-v262){background:var(--hub-panel-soft)!important;color:var(--ink)!important;border-color:var(--hub-border)!important;border-style:solid!important}
${H} :is(#wingDuckPicker .wing-duck-clear,#duckipediaPanel .tc-open-pack):disabled{opacity:1!important;box-shadow:none!important;border-color:var(--hub-muted)!important;background:var(--hub-panel)!important;color:var(--ink)!important}
${H} #duckipediaPanel :is(.tc-toolbar select,.tc-toggle){background:var(--hub-panel)!important;color:var(--ink)!important;border-color:var(--hub-border)!important}
${H} #taskFormPanel :is(input:not([type=checkbox]):not([type=radio]),select,textarea){background:var(--hub-panel)!important;color:var(--ink)!important;border-color:var(--hub-border)!important}
${H} #taskFormPanel :is(input,textarea)::placeholder{color:var(--ink)!important;opacity:1}
${H} #taskFormPanel :is(.form-field>span,.repeat-extra small,.reward-fieldset legend,.repeat-label){color:var(--ink)!important}
${H} #taskFormPanel :is(.repeat-extra,.reward-grid label>span,.weekday-grid label>span){background:var(--hub-panel-soft)!important;color:var(--ink)!important;border-color:var(--hub-border)!important}
${H} #taskFormPanel :is(.reward-grid,.weekday-grid) input:checked+span{background:var(--hub-panel-accent)!important;border-color:var(--hub-border-strong)!important}
${H} #taskFormPanel .reward-grid b{color:var(--ink)!important}

/* Module chrome: start/result overlays and nested result chips are separate
   surfaces; replace gradients as well as base colors to avoid pale remnants. */
${M} :is(#startOverlay,#resultOverlay,#endOverlay) .overlay-card,
${M} :is(.game .stat,.coin-pill,.stat-pill,.top-stat,.hud-pill),
${M} :is(#rotateNotice,#winToast,#emptyState,#settingsModal,#levelModal,#lifeModal,#resultModal,#gameOverModal,.play-goals,.game-info){
  background:var(--dd-theme-paper)!important;color:var(--dd-theme-ink)!important;border-color:var(--dd-theme-border)!important;
}
${M} :is(#startOverlay,#resultOverlay,#endOverlay) .overlay-card :is(h1,h2,p,b:not(button b),.eyebrow,.overlay-kicker,.overlay-text,.tip),
${M} :is(#rotateNotice,#winToast,#emptyState) :is(strong,span,p),
${M} :is(#settingsModal,#levelModal,#lifeModal,#resultModal,#gameOverModal) :is(h2,p,.eyebrow),
${M} :is(.game-info,.play-goals,.hud-pill,.stat-pill,.top-stat,.table-panel,.duckdoku-card,.stat) :is(.merge-title,.chain-label,.merge-step,.merge-arrow,.game-info-text,.play-goals-label,.energy-label,.goal-total,.free-bakes,.table-note,.board-message,.status-text),
${M} :is(.hud-pill,.stat-pill,.top-stat) :is(small,span,b,strong),
${M} :is(#coinText,.energy-label,.game-info p,.table-note strong,.board-message,.status-text){
  color:var(--dd-theme-ink)!important;text-shadow:none!important;
}
${M} #rotateNotice span{opacity:1!important}
${M} :is(#resultOverlay,#endOverlay) :is(.result-grid>div,.reward-line),
${M} #resultModal .result-stats>div,
${M} #settingsModal .howto{
  background:var(--dd-theme-soft)!important;color:var(--dd-theme-ink)!important;border-color:var(--dd-theme-border)!important;
}
${M} :is(#resultOverlay,#endOverlay,#resultModal,#settingsModal) :is(.result-grid,.result-stats,.reward-line,.howto) :is(b,strong,small,span,p){
  color:var(--dd-theme-ink)!important;text-shadow:none!important;
}
/* Completion and order cards: explicitly pair inner surfaces and ink. */
${M} #winModal .modal-card,${M} #result .resultStats,${M} #result .resultMiniTag{
  background:var(--dd-theme-paper)!important;color:var(--dd-theme-ink)!important;border-color:var(--dd-theme-border)!important;
}
${M} #bakeryRewardBox{background:var(--dd-theme-soft)!important;color:var(--dd-theme-ink)!important}
${M} #winModal :is(h2,p,strong,#bakeryRewardBox>div),
${M} #result :is(#resultTitle,#resultServedText,.statLabel,.statValue,#resultFinishInfo,#resultPerfectOrders){
  color:var(--dd-theme-ink)!important;text-shadow:none!important;opacity:1!important;
}
/* Buddy submenus: input and option colors belong to the field, not the modal. */
${M} #modal-content :is(.compact-stat-head,.compact-stat-section,.stat-relationship,.stat-gift,.game-card,.inventory-quantity-card,.v424-request-section,.v424-request-card,.v424-actor,.v424-scene-line){
  background:var(--dd-theme-soft)!important;color:var(--dd-theme-ink)!important;border-color:var(--dd-theme-border)!important;
}
${M} #modal-content :is(.note,.battle-status,.compact-role,.compact-provisional,.compact-empty,.compact-duck-line,.compact-demo-note,.compact-section-label,.compact-stat-head strong,.stat-relationship strong,.stat-gift,.game-card h3,.game-card p,.inventory-quantity-card>span,.v424-request-card strong,.v424-request-card small,.v424-scene-line strong,.v424-actor strong){
  color:var(--dd-theme-ink)!important;text-shadow:none!important;
}
${M} #modal-content select,${M} #modal-content select option{
  background:var(--dd-theme-paper)!important;color:var(--dd-theme-ink)!important;border-color:var(--dd-theme-border)!important;
}
${M} #modal-content :is(.v424-menu-option,.v424-section-toggle,.shop-primary,.fields .pill,.compact-gift-tab){
  background:var(--dd-theme-button)!important;color:var(--dd-theme-ink)!important;border:2px solid var(--dd-theme-border)!important;border-radius:10px;text-shadow:none!important;
}
${M} #modal-content .compact-gift-tab.active{background:var(--dd-theme-selected)!important}
${M} #modal-content :is(.inventory-count,.v424-section-toggle){background:var(--dd-theme-selected)!important;color:var(--dd-theme-ink)!important}
${H} :is(.gacha-pull-button,.shop-tab,.inventory-tab,.crafter-tab,.achievement-tab,.duckipedia-tab):disabled{border-style:solid!important;opacity:1!important;box-shadow:none!important}
${M} #modal-content .v424-menu-option{width:100%;min-height:40px;padding:8px 12px;font-weight:800}
`;
  details.textContent+=`
/* v24.545 follow-up: use palette roles for actual nested Quest screens. */
${Q} #homeScreen :is(.icon-background-picker,.quest-border-style-picker){background:var(--quest-surface)!important;color:var(--brown)!important;border-color:var(--border)!important}
${Q} #homeScreen .icon-background-choice[aria-current="true"]{outline-color:var(--quest-accent)!important}
${Q} #buddyScreen .buddy-family-tile:is(.boss,.shiny){background:var(--dd-shiny-surface,var(--quest-accent-2))!important;color:var(--dd-shiny-ink,var(--brown))!important;border-color:var(--border)!important}
${Q} #buddyScreen .buddy-family-tile:is(.boss,.shiny) :is(strong,small){color:inherit!important;opacity:1!important;text-shadow:none!important}
${Q} #buddyScreen .buddy-tile-badge{background:var(--quest-button)!important;color:var(--brown)!important;border-color:var(--border)!important;text-shadow:none!important}
${Q} #buddyBoxLayerV265 :is(.buddy-box-card-v265,.buddy-box-detail-v265,.buddy-box-level-card-v276){background:var(--quest-surface)!important;color:var(--brown)!important;border-color:var(--border)!important}
${Q} #buddyBoxLayerV265 :is(.buddy-box-head-v265 h2,.mini-label,.buddy-box-empty-v265,.buddy-box-tools-v265 label){color:var(--brown)!important;opacity:1!important;text-shadow:none!important}
${Q} #buddyBoxLayerV265 :is(.buddy-box-filters-v265 button,.buddy-box-tools-v265 select,.buddy-box-tile-v265,.buddy-box-dust-v265,.buddy-box-detail-close-v265){background:var(--quest-button)!important;color:var(--brown)!important;border-color:var(--border)!important}
${Q} #buddyBoxLayerV265 .buddy-box-filters-v265 button.selected{background:var(--quest-selected)!important;color:var(--brown)!important;border-color:var(--quest-accent)!important}
${Q} #buddyBoxLayerV265 .buddy-box-tile-v265.shiny{background:var(--dd-shiny-surface,var(--quest-accent-2))!important;color:var(--dd-shiny-ink,var(--brown))!important}
${Q} #buddyBoxLayerV265 :is(.buddy-box-tile-v265,.buddy-box-dust-v265) :is(strong,span,small){color:inherit!important;opacity:1!important;text-shadow:none!important}
${Q} #hatcheryScreenV179 :is(.hatchery-v179-title,.hatch-world-ready,.hatch-slot-status,.hatch-inventory-button,.hatch-empty-plus,#warmComfortPep,#hatchAllButtonV343){background:var(--quest-button)!important;color:var(--brown)!important;border-color:var(--border)!important;text-shadow:none!important}
${Q} #hatcheryScreenV179 #hatchAllResultsV343 .bulk-card{background:var(--quest-surface)!important;color:var(--brown)!important;border-color:var(--border)!important}
${Q} #hatcheryScreenV179 #hatchAllResultsV343 .bulk-close{background:var(--quest-button)!important;color:var(--brown)!important;border-color:var(--border)!important}
${Q} #hatcheryScreenV179 .hatch-inventory-button .count{background:var(--quest-selected)!important;color:var(--brown)!important}
${Q} :is(#eggInventoryModal,#hatchDetailModal) :is(.hatch-modal-card,.egg-inventory-card,.hatch-detail-status,.hatch-result,.hatch-window){background:var(--quest-surface)!important;color:var(--brown)!important;border-color:var(--border)!important}
${Q} :is(#eggInventoryModal,#hatchDetailModal) :is(.hatch-modal-heading,.egg-inventory-card,.hatch-result) :is(h2,strong,small,.mini-label,.egg-count),${Q} #eggInventoryModal .egg-inventory-note{color:var(--brown)!important;opacity:1!important;text-shadow:none!important}
${Q} :is(#eggInventoryModal,#hatchDetailModal) .hatch-modal-close{background:var(--quest-button)!important;color:var(--brown)!important;border-color:var(--border)!important}
${Q} #battleScreen #commandWindow[data-kind="attack"]{background:var(--quest-surface)!important;color:var(--brown)!important;border-color:var(--border)!important}
${Q} #battleScreen #commandWindow[data-kind="attack"]::before{background:var(--quest-surface)!important;border-color:var(--border)!important}
${Q} #battleScreen #commandWindow[data-kind="attack"] #closeCommandWindow{background:var(--quest-button)!important;color:var(--brown)!important;border-color:var(--border)!important;text-shadow:none!important}
${Q} #battleScreen #commandWindow[data-kind="attack"] .skill-button{background:var(--quest-button)!important;color:var(--brown)!important;border-color:var(--border)!important;text-shadow:none!important}
${Q} #battleScreen #commandWindow[data-kind="attack"] .skill-button:disabled{background:var(--quest-surface-2)!important;border-color:var(--quest-muted)!important}
${Q} #battleScreen #commandWindow[data-kind="attack"] .skill-button :is(strong,small,span){color:inherit!important;text-shadow:none!important;opacity:1!important}
/* Compact results preserve the scene artwork and all rewards/controls. */
${M}:has(#stationFrame) #result .resultCard{padding:8px 10px!important;box-sizing:border-box}
${M}:has(#stationFrame) #result .resultMiniTag{margin-bottom:3px!important;padding:3px 8px!important}
${M}:has(#stationFrame) #result .resultScene{margin:3px auto 5px!important;zoom:.82}
${M}:has(#stationFrame) #result .resultsWindow{padding:5px 8px!important}
${M}:has(#stationFrame) #result .resultsWindowTitle{margin-bottom:3px!important}
${M}:has(#stationFrame) #result .resultStats{margin-top:0!important;padding:3px 6px!important;gap:1px!important}
${M}:has(#stationFrame) #result .statRow{min-height:20px!important}
${M}:has(#stationFrame) #result :is(.resultPerfectOrders,.resultFinishInfo,.cafeFavoriteBonus){margin-top:3px!important}
${M}:has(#stationFrame) #result .cafe-bear-rewards{margin:3px auto 0!important;padding:4px 6px!important;background:var(--dd-theme-paper)!important;color:var(--dd-theme-ink)!important;border-color:var(--dd-theme-border)!important}
${M}:has(#stationFrame) #result .cafe-bear-rewards strong{color:var(--dd-theme-ink)!important}
${M}:has(#stationFrame) #result .cafe-bear-rewards .cafe-bear-reward-items span{background:var(--dd-theme-button)!important;color:var(--dd-theme-ink)!important;border-color:var(--dd-theme-border)!important}
${M}:has(#stationFrame) #result .resultActions{margin-top:4px!important}
${M}:has(#stationFrame) #duckieDaysCafeResultHome{margin-top:5px!important;min-height:34px!important}
@media(max-height:700px){${M}:has(#stationFrame) #result .resultScene{zoom:.60}}
@media(max-height:650px){${M}:has(#stationFrame) #result .resultScene{zoom:.43}}
@media(max-height:600px){${M}:has(#stationFrame) #result .resultScene{zoom:.36}}
`;

  details.textContent+=`
/* v24.548: nested Hub chrome only; leave illustrations, gift preference
   colors, room preview masks and palette swatches unchanged. */
${H} #cmpOverlay .cmp-card,
${H} #shopPanel .tc-shop-card{
  background:var(--hub-panel)!important;color:var(--ink)!important;border-color:var(--hub-border)!important;
}
/* Legacy Hub panels can be translucent; a modal needs an opaque theme paper. */
${H} .home-makeover-dialog{background:var(--paper)!important;color:var(--ink)!important;border-color:var(--hub-border)!important}
${H} #cmpOverlay :is(.cmp-title,.cmp-name-h,.cmp-name,.cmp-ab-item,.cmp-jack,.cmp-bar){
  background:var(--hub-panel-soft)!important;color:var(--ink)!important;border-color:var(--hub-border)!important;box-shadow:none!important;
}
${H} #cmpOverlay :is(.cmp-ab-item b,.cmp-ab-item span,.cmp-aff,.cmp-prof h3,.cmp-pop),
${H} #inventoryPanel .inventory-group-heading-v265 :is(strong,small),
${H} .home-makeover-dialog :is(.home-makeover-title,.home-makeover-balance,.home-makeover-note,label,p),
${H} #shopPanel .tc-shop-card :is(strong,.tc-shop-price,.tc-pack-shop-copy-v268 small),
${H} #shopPanel .tc-pack-recovery-v350{
  color:var(--ink)!important;text-shadow:none!important;opacity:1!important;
}
${H} #cmpOverlay :is(.cmp-x,.cmp-link,.cmp-btn,.cmp-qty button),
${H} .home-makeover-dialog :is(.home-makeover-close,.home-makeover-color-tab,.home-makeover-bottom button,select),
${H} #shopPanel .tc-shop-buy{
  background:var(--hub-button)!important;color:var(--hub-button-text)!important;border:2px solid var(--hub-border)!important;text-shadow:none!important;box-shadow:none!important;
}
${H} #cmpOverlay .cmp-bar i{background:var(--dd-polish-action,var(--pink))!important}
/* Use the existing contrast-paired action tokens, including legacy themes. */
${H} .home-makeover-dialog :is(.home-makeover-color-tab,.home-makeover-bottom button,select){
  background:var(--paper)!important;color:var(--ink)!important;
}
${H} #cmpOverlay .cmp-link:not(:disabled),
${H} .home-makeover-dialog :is(.home-makeover-color-tab.active,.home-makeover-bottom button.primary),
${H} #shopPanel .tc-shop-buy:not(:disabled){
  background:var(--dd-polish-action,var(--hub-button))!important;color:var(--dd-polish-action-ink,var(--hub-button-text))!important;
}
${H} #shopPanel .tc-shop-buy:disabled{opacity:1!important;border-style:dashed!important;filter:none!important}
${H} #shopPanel .tc-shop-card.sold{opacity:1!important}
${H} #roomPickerButton{justify-content:center!important;padding-inline:10px!important;gap:0!important}
${H} #roomPickerButton .room-picker-text{color:var(--hub-button-text,var(--ink))!important;text-align:center;line-height:1.2;font-size:.72rem;text-shadow:none!important}
${H} .home-makeover-featured-label{color:#694750!important}
${H} #cmpOverlay .cmp-portrait{border-color:var(--hub-border)!important}
${H} #shopPanel .shop-grid > .tc-shop-grid .tc-pack-shop-v268{
  grid-template-columns: minmax(42px,58px) minmax(0,1fr)!important;
  min-width:0;box-sizing:border-box;
}
${H} #shopPanel .tc-pack-shop-copy-v268{min-width:0;overflow-wrap:anywhere}
${H} #shopPanel .tc-pack-shop-actions-v350{grid-column:1/-1;min-width:0;width:100%;box-sizing:border-box}
${H} #shopPanel .tc-pack-shop-actions-v350 .tc-shop-buy{width:100%!important;min-width:0!important;white-space:normal;overflow-wrap:anywhere}
${H} #shopPanel .tc-shop-card:not(.tc-pack-shop-v268){min-width:0;overflow-wrap:anywhere}
${H} #shopPanel .tc-shop-card:not(.tc-pack-shop-v268) .tc-shop-buy{min-width:0!important;white-space:normal}
`;
  document.head.appendChild(details);
})();
