/* Character themes: one palette and unlock catalog shared across Duckie Days. */
(function(){
  "use strict";
  const rows=[
    ["shiyu","Shiyu Lavender Ribbon","#fffafd","#c6b0eb","#d8b8c6","#82685f"],
    ["angel","Angel Amethyst Night","#f9f6ff","#b299dc","#ddd4f1","#302a3d","#7346a0"],
    ["momoko","Momoko Peach Blossom","#fff7e5","#f9bf87","#f2b4cc","#806044","#f7dc87"],
    ["lukio","Lukio Moonlit Garden","#eef1f5","#91a6b8","#a8c7a6","#34465e","#e7a7bf"],
    ["shinobu","Shinobu Woodland Hearth","#fff4dd","#c9a58a","#a9bf8d","#693e35","#b74e51"],
    ["cheryln","Cheryln Honeybee","#fff6d9","#edd277","#dac4a3","#38332c"],
    ["hibiki","Hibiki Autumn Flame","#fff8ed","#edb27d","#d99591","#765043","#fffefd"],
    ["devlin","Devlin Coastal Linen","#faf7f1","#afc1d2","#e6cdb2","#586a7d"],
    ["yuzuru","Yuzuru Icy Orchid","#f7fbff","#b0d3f2","#c2a9ee","#704575","#d480b5"],
    ["westley","Westley Vanilla Sunshine","#fffbee","#ecd386","#fff0be","#826c36"],
    ["circe","Circe Enchanted Lagoon","#f2fbf9","#97dbd5","#efb1cf","#40324d","#e6c56d"],
    ["quin","Quin Meadow Picnic","#fff6de","#acc9a2","#b0cfe3","#82604b","#edb9ce"],
    ["kiri","Kiri Violet Truffle","#fbf2fc","#c497e4","#d58ebf","#754a3b","#9254c5"],
    ["midori","Midori Mint Soda","#f0fff9","#a2e3c5","#92d9e2","#263f3d","#cc6b72"],
    ["luka","Luka Teal Nebula","#eff7f9","#82c7c6","#9eb7e1","#303a47","#77828d"],
    ["cybil","Cybil Apricot Sky","#fff8f1","#f5c39d","#b9d9ee","#65717c"],
    ["nico","Nico Cherry Cocoa","#fff7f4","#e2a2a2","#d0a594","#4a3432","#a43e4a"],
    ["nene","Nene Raspberry Cream","#fff8f4","#f0acd0","#e8cfb9","#90466d","#bf4b89"],
    ["moriko","Moriko Strawberry Grove","#fff4e5","#cdbf9e","#a7c69b","#884143","#d87579"],
    ["jenson","Jenson Starlight","#fffbe6","#e6d795","#a8b3c4","#35486b"],
    ["shin","Shin Olive Lagoon","#f6fbf3","#a5d8d7","#b9be8a","#50613b","#e3a19e"],
    ["bubble","Bubble Candy Pop","#fff3fa","#efa0c2","#a9c8fa","#473644","#d7546a"],
    ["lain","Lain Lime Circuit","#f0f7e8","#bbdc86","#a8c8ac","#29342a","#667267"],
    ["tamao","Tamao Plum Mochi","#fef8fd","#c9a9e4","#de97c7","#775349"],
    ["ranger","Ranger Golden Trail","#fff8e7","#f3b775","#f6d986","#43372e"],
    ["lovell","Lovell Periwinkle Linen","#fbf7ef","#b6bdf0","#dbcaef","#62738e"],
    ["collin","Collin Tidal Sunset","#fff6ec","#a0c6cf","#edb68d","#3d506e","#567cce"],
    ["beau","Beau Gilded Forest","#f8f4e5","#a9bd98","#dbc379","#493a31","#2d382b"],
    ["ein","Ein Honey Rose","#fffbed","#f0d68b","#edb8ca","#8b6652"],
    ["ideno","Ideno Crimson Midnight","#f8f4f6","#c88e9b","#aab4d2","#302e3d","#842f40"],
    ["hinaru","Hinaru Marigold","#fff8eb","#f2bc7a","#efd58c","#886344","#e4c6a2"],
    ["yukine","Yukine Winter Pine","#f5fbfc","#a6bbdf","#a9c9b7","#32486e"],
    ["demon","Demon Amber Sky","#fffaf2","#f2c37f","#a9d7ee","#354e75"],
    ["minako","Minako Sunrise Petals","#fff9e4","#f3bd8e","#f2b5ce","#866144","#f3d674"],
    ["osamu","Osamu Maple Tea","#fff5df","#e4bb74","#c47b45","#79513c"]
  ];
  const main=new Set(["shiyu","angel","momoko"]);
  const mix=(a,b,t)=>"#"+[1,3,5].map(i=>Math.round(parseInt(a.slice(i,i+2),16)*(1-t)+parseInt(b.slice(i,i+2),16)*t).toString(16).padStart(2,"0")).join("");
  const makeTheme=([character,name,paper,primary,secondary,border,extra],legacy=false)=>{
    const ink=mix(border,"#17151b",.67), muted=mix(border,"#17151b",.48);
    const bg=mix(primary,paper,.28), bg2=mix(secondary,paper,.4), soft=mix(primary,paper,.78), selected=mix(character==="minako"&&!legacy?extra:secondary,paper,.35), button=mix(primary,paper,.22);
    const palette={paper,primary,secondary,border,ink,muted,bg,bg2,soft,selected,button};
    return Object.freeze({id:legacy?character:"character-"+character,name,description:"A palette inspired by "+name.split(" ")[0]+".",swatches:[paper,primary,secondary,border,...(extra?[extra]:[])],themeColor:bg,requirement:main.has(character)?{stage:"meadow",level:10,character}:{npc:character,encounters:10},palette});
  };
  const themes=rows.map(r=>makeTheme(r));
  window.DuckieCharacterThemes=Object.freeze(themes);
  // Existing palettes retain their original Hub/Quest styling. For the standalone
  // modules, use readable equivalents of the same colors, rather than reverting to pink.
  const legacyRows=[
    ["classic-cream","Classic Cream","#fff7e5","#f4a7c1","#f6c6d6","#8c625d"],
    ["peep-picnic","Peep Picnic","#fff9f4","#e991b2","#9ed8cb","#805e68"],
    ["miko-moonlight","Miko Moonlight","#f8f3e3","#86b8af","#d6bd72","#20292a"],
    ["io-sweetheart","Io Sweetheart","#fff7fb","#e9619b","#f4b5c9","#84556c"],
    ["miho-tea-room","Miho Silent Space","#f7eef0","#b98592","#d7c0c7","#20191e"],
    ["annika-crimson","Annika Crimson","#fff7f4","#d98494","#f4d6dc","#843e4b"],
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
  const hubFallback=new Set(["matcha-cream","seafoam-pearl","strawberry-milk","lavender-starlight"]);
  window.DuckieHubThemeFallback=moduleThemes.filter(t=>hubFallback.has(t.id));
  function variables(p){
    return {
      "--ink":p.ink,"--paper":p.paper,"--pink":p.primary,"--pink-dark":p.muted,"--shadow":"0 6px 0 "+mix(p.border,p.paper,.65),
      "--hub-bg-a":p.bg,"--hub-bg-b":p.bg2,"--hub-stage":p.paper,"--hub-panel":p.paper,"--hub-panel-soft":p.soft,"--hub-panel-accent":p.selected,"--hub-border":p.border,"--hub-border-strong":p.border,"--hub-button":p.button,"--hub-button-secondary":p.soft,"--hub-button-text":p.ink,"--hub-button-secondary-text":p.ink,"--hub-muted":p.muted,"--hub-chip":p.selected,
      "--cream":p.paper,"--deep-pink":p.muted,"--brown":p.ink,"--brown-2":p.muted,"--panel":p.paper,"--border":p.border,"--quest-bg-a":p.bg,"--quest-bg-b":p.bg2,"--quest-surface":p.paper,"--quest-surface-2":p.soft,"--quest-soft":p.soft,"--quest-button":p.button,"--quest-selected":p.selected,"--quest-accent":p.primary,"--quest-accent-2":p.secondary,"--quest-muted":p.muted,"--quest-title-shadow":p.paper,
      "--dd-theme-paper":p.paper,"--dd-theme-ink":p.ink,"--dd-theme-muted":p.muted,"--dd-theme-border":p.border,"--dd-theme-bg":p.bg,"--dd-theme-bg2":p.bg2,"--dd-theme-soft":p.soft,"--dd-theme-button":p.button,"--dd-theme-selected":p.selected
    };
  }
  const style=document.createElement("style");
  style.id="dd-character-theme-style";
  style.textContent=moduleThemes.map(t=>`html[data-dd-character-theme="${t.id}"]${themes.includes(t)?`,body[data-quest-theme="${t.id}"]`:hubFallback.has(t.id)?`,body.dd-themed-hub[data-quest-theme="${t.id}"]`:""}{${Object.entries(variables(t.palette)).map(([k,v])=>k+":"+v).join(";")}}`).join("\n");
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
        if(!theme||theme.id==="classic-cream")return;
        const p=theme.palette,st=doc.createElement("style");st.id="dd-station-theme";
        st.textContent=`
          :is(.actionBtn,.ghostBtn,.closeMini,.selectBtn,.smallBtn,.pageBtn,.reset,#continueBtn,#newOrder){background:${p.button}!important;border-color:${p.border}!important;color:${p.ink}!important;text-shadow:none!important}
          :is(.modal,.modalCard,.menuCard,.menuPanel,.popup,.dialogCard){background:${p.paper}!important;border-color:${p.border}!important;color:${p.ink}!important}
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
    if(document.body?.classList.contains("dd-themed-module"))applyStationTheme(theme);
    if(theme && id!=="classic-cream" && document.body?.classList.contains("dd-themed-module")){
      document.querySelectorAll('meta[name="theme-color"]').forEach(m=>m.content=theme.themeColor);
    }
  };
  window.addEventListener("storage",apply);
  window.addEventListener("pageshow",apply);
  if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",apply);else apply();
  // Module chrome. Explicit UI selectors avoid recoloring semantic game controls or art.
  const chrome=document.createElement("style");
  chrome.textContent=`
html[data-dd-character-theme] body.dd-themed-module{background-color:var(--dd-theme-bg)!important;color:var(--dd-theme-ink)!important;--ink:var(--dd-theme-ink);--panel:var(--dd-theme-paper);--bg:var(--dd-theme-bg);--line:var(--dd-theme-border);--plum:var(--dd-theme-border);--pale:var(--dd-theme-soft)}
html[data-dd-character-theme] body.dd-themed-module:not(.dd-art-background){background-image:linear-gradient(var(--dd-theme-bg),var(--dd-theme-bg2))!important}
html[data-dd-character-theme] .dd-themed-module :is(.screenCard,.pickCard,.room-card,.modal,.duckdoku-card,.table-panel,.sort-topbar,.top-bar,.result-card,.settings-card,.dialog-card,.modal-card,.coin-pill,.stat-pill,.top-stat,.hud-pill,.rule-card,.bearChoice,.panel,.card,.pill,.round-button,.pill-button,.mode-button,.room-close,.close,.primary-button,.secondary-button,.buy-life,.back-button,.menu-button){background-color:var(--dd-theme-paper)!important;border-color:var(--dd-theme-border)!important;color:var(--dd-theme-ink)!important}
html[data-dd-character-theme] .dd-themed-module :is(.bearChoice.selected,.mode-button.active,.primary-button,.buy-life,.pill-button,.round-button,.room-close,.close,.screenCard>button,.pickCard>button){background:var(--dd-theme-button)!important;color:var(--dd-theme-ink)!important;border-color:var(--dd-theme-border)!important;box-shadow:none}
html[data-dd-character-theme] .dd-themed-module :is(.pickActions button,.previewActions button,.resultActions button,.controls button,.hub-return-btn,.helper-button,.level-pager-button,.modal-close,.primary-action,.soft-action,.duration-choice,.start-choice,.toast-button,.menu-tile,.menu-pixel,.small-action,.compact-gift-tab,.shop-switch,.task-actions button,.rowbuttons button,.actions button){background:var(--dd-theme-button)!important;border-color:var(--dd-theme-border)!important;color:var(--dd-theme-ink)!important;text-shadow:none!important}
html[data-dd-character-theme] .dd-themed-module :is(.resultsWindow,.stat-card,.shop-item,.task-row,.coin-window,.game-info,.stat,#rotateNotice,#winToast,#coinBox,.empty-state,.result-stats){background-color:var(--dd-theme-paper)!important;border-color:var(--dd-theme-border)!important;color:var(--dd-theme-ink)!important}
html[data-dd-character-theme] .dd-themed-module :is(.duration-choice.selected,.start-choice.selected,.compact-gift-tab.active,.shop-switch.active){background:var(--dd-theme-selected)!important}
html[data-dd-character-theme] .dd-themed-module :is(.pickIntro,.miniHint,.panel-subtitle,.title-wrap p,.mini-title small){color:var(--dd-theme-muted)!important}
html[data-dd-character-theme] .dd-themed-module :is(.topbar,.top-bar,.sort-topbar,.room-head,.modal-top,.title-wrap,.mini-title){color:var(--dd-theme-ink)!important}
`;
  document.head.appendChild(chrome);
})();
