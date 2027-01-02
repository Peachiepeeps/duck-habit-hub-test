const APP_CACHE='dd-test-app-24.550';
const MEDIA_CACHE='dd-test-media-24.550';
const MAX_MEDIA_ENTRIES=400;
let mediaWrites=0;
const ESSENTIAL_MEDIA=[
  "./bao-cafe/scene-background-v24549.webp",
  "./bao-cafe/scene-counter-v24549.webp",
  "./bao-cafe/scene-request-v24549.webp",
  "./assets/companions/Fuwa-Fuwa.png",
  "./assets/companions/Fuwa-Fuwa-wink.png",
  "./assets/companions/Pep-idle-1.png",
  "./assets/companions/Pep-squish.png"
];
const ESSENTIAL_SHELL=[
  "./angel-demon-host-v409.js?v=24.526",
  "./angel-demon-trading-card-v409.js?v=24.526",
  "./app.css?v=24.550",
  "./app.js?v=24.550",
  "./character-ui-themes.js?v=24.550",
  "./bakery/index.html",
  "./bao-cafe/index.html",
  "./bao-cafe/stations.js?v=24.550",
  "./companion-abilities.js?v=24.533",
  "./companion-home.js?v=24.550",
  "./companion-state.js?v=24.533",
  "./crane-game/index.html",
  "./crane-game/play-v24-40.html",
  "./crane-game/script-v24-40.js?v=24.526",
  "./crane-game/style-v24-40.css?v=24.526-255",
  "./developer-profile.js?v=24.550",
  "./duck-quest-v11-portrait-skills.js?v=buddy-v11",
  "./duck-quest/css/bao-cafe-v299.css?v=24.526-299",
  "./duck-quest/css/character-roster-v411.css?v=24.533",
  "./duck-quest/css/companion-banners.css?v=24.533",
  "./duck-quest/css/fixes-v289.css?v=24.526-289",
  "./duck-quest/css/fixes-v290.css?v=24.526-290",
  "./duck-quest/css/fixes-v291.css?v=24.526-291",
  "./duck-quest/css/fixes-v292.css?v=24.526-292",
  "./duck-quest/css/fixes-v293.css?v=24.526-293",
  "./duck-quest/css/fixes-v294.css?v=24.526-294",
  "./duck-quest/css/fixes-v295.css?v=24.526-295",
  "./duck-quest/css/fixes-v296.css?v=24.526-296",
  "./duck-quest/css/fixes-v318.css?v=24.526",
  "./duck-quest/css/gimmick-encounters-v288.css?v=24.526-288",
  "./duck-quest/css/lil-guy-box-row-v339.css?v=24.526",
  "./duck-quest/css/love-interests-v252.css?v=24.526-262",
  "./duck-quest/css/lover-assist-v385.css?v=24.526",
  "./duck-quest/css/quest-v265.css?v=24.526-265",
  "./duck-quest/css/quest-v269.css?v=24.526-269",
  "./duck-quest/css/quest-v270.css?v=24.526-270",
  "./duck-quest/css/quest-v274.css?v=24.526-274",
  "./duck-quest/css/quest-v276.css?v=24.526-276",
  "./duck-quest/css/quest-v277.css?v=24.526-277",
  "./duck-quest/css/quest-v278.css?v=24.526-278",
  "./duck-quest/css/special-encounters-v264.css?v=24.526-264",
  "./duck-quest/css/style-v82.css?v=24.550",
  "./duck-quest/index.html",
  "./duck-quest/js/angel-demon-v409.js?v=24.550",
  "./duck-quest/js/bao-cafe-v299.js?v=24.526",
  "./duck-quest/js/boost-items-v213.js?v=24.526-346",
  "./duck-quest/js/boost-labels-v215.js?v=24.526-255",
  "./duck-quest/js/companion-banners.js?v=24.550",
  "./duck-quest/js/companion-combat.js?v=24.533",
  "./duck-quest/js/dash-background-fix-v226.js?v=24.526-255",
  "./duck-quest/js/dash-home-v180.js?v=24.526-255",
  "./duck-quest/js/dash-screen-v184.js?v=24.526-255",
  "./duck-quest/js/dash-screen-v193.js?v=24.526-255",
  "./duck-quest/js/extra-content-v359.js?v=24.526",
  "./duck-quest/js/fixes-v289.js?v=24.526-289",
  "./duck-quest/js/fixes-v311.js?v=24.526",
  "./duck-quest/js/fixes-v313.js?v=24.526",
  "./duck-quest/js/fixes-v314.js?v=24.526",
  "./duck-quest/js/fixes-v318.js?v=24.526",
  "./duck-quest/js/fixes-v341.js?v=24.526",
  "./duck-quest/js/fixes-v347.js?v=24.526",
  "./duck-quest/js/game-v96.js?v=24.550&buddy=v11",
  "./duck-quest/js/gimmick-encounters-v288.js?v=24.526",
  "./duck-quest/js/hatchery-egg-position-v192.js?v=24.526-343",
  "./duck-quest/js/hatchery-ui-v193.js?v=24.526-255",
  "./duck-quest/js/hatchery-v179.js?v=24.533",
  "./duck-quest/js/io-transformation-v317.js?v=24.526",
  "./duck-quest/js/lil-guys-capture-v336.js?v=24.526",
  "./duck-quest/js/love-interests-v326.js?v=24.550",
  "./duck-quest/js/lover-assist-v385.js?v=24.526",
  "./duck-quest/js/merchant-fix-v218.js?v=24.526-255",
  "./duck-quest/js/new-enemies-v313.js?v=24.526",
  "./duck-quest/js/peepers-combat.js?v=24.533",
  "./duck-quest/js/peepers-hunt.js?v=24.526",
  "./duck-quest/js/porcupin-v298.js?v=24.526",
  "./duck-quest/js/quest-fixes-v204.js?v=24.526-255",
  "./duck-quest/js/quest-fixes-v207.js?v=24.526",
  "./duck-quest/js/quest-fixes-v209.js?v=24.526-255",
  "./duck-quest/js/quest-v265.js?v=24.526&patch=24-283",
  "./duck-quest/js/quest-v269.js?v=24.526-269",
  "./duck-quest/js/quest-v270.js?v=24.526&buddy=v11",
  "./duck-quest/js/shared-families-v356.js?v=buddy-v11",
  "./duck-quest/js/sock-gremlin-v297.js?v=24.526",
  "./duck-quest/js/special-catch-v298.js?v=24.526",
  "./duck-quest/js/special-encounters-v326.js?v=24.526",
  "./duck-quest/js/spooky-forest-v354.js?v=24.526",
  "./duck-quest/js/sweetheart-v352.js?v=24.526",
  "./duck-quest/js/task-buddy-boost-v254.js?v=24.526-255",
  "./duck-quest/js/theme-fixes-v212.js?v=24.526-255",
  "./duck-quest/js/theme-refresh-v211.js?v=24.526-255",
  "./duck-quest/js/token-shop-card-packs-v339.js?v=24.526",
  "./duck-quest/js/token-shop-v200.js?v=24.526-255",
  "./duck-quest/js/trading-card-drops-v235.js?v=24.526-352",
  "./duck-quest/js/ufono-v298.js?v=24.526",
  "./duck-quest/js/universal-clothing-drops-v311.js?v=24.526",
  "./duckdoku/index.html",
  "./duckdoku/script.js?v=24.526",
  "./duckdoku/style.css?v=24.526",
  "./duckie-polish-v424.css?v=24.526",
  "./fixes-v313.css?v=24.526",
  "./fixes-v313.js?v=24.526",
  "./fixes-v314.css?v=24.526",
  "./fixes-v314.js?v=24.526",
  "./fixes-v315.css?v=24.526",
  "./fixes-v315.js?v=24.526",
  "./fixes-v316.js?v=24.526",
  "./fixes-v318.js?v=24.526",
  "./fixes-v319.css?v=24.526",
  "./fixes-v319.js?v=24.526",
  "./fixes-v321.js?v=24.526",
  "./fixes-v322.css?v=24.526",
  "./fixes-v322.js?v=24.526",
  "./fixes-v323.css?v=24.526",
  "./fixes-v324.css?v=24.526",
  "./fixes-v325.css?v=24.526",
  "./fixes-v326.js?v=24.526",
  "./fixes-v390.js?v=24.526",
  "./fixes-v391.css?v=24.533",
  "./fixes-v391.js?v=24.526",
  "./gimmick-hub-v288.js?v=24.526",
  "./home-makeover.css?v=24.526",
  "./home-makeover.js?v=24.526",
  "./hub-boosts.js?v=24.526",
  "./hub.css?v=24.526",
  "./hub.js?v=24.526",
  "./index.html",
  "./manifest.webmanifest?v=24.550",
  "./manifest.webmanifest?v=24.550-287",
  "./memory-game/index.html",
  "./memory-game/script-v24-44.js?v=24.526-298",
  "./memory-game/style-v24-42.css?v=24.526-255",
  "./memory-game/trading-card-memory-v235.js?v=24.550",
  "./sock-fashion-shared.js?v=24.526",
  "./sock-gremlin-fashion-fix-v312.css?v=24.526",
  "./sock-gremlin-fashion-fix-v312.js?v=24.526",
  "./sock-gremlin-fashion-v297.js?v=24.526",
  "./sock-gremlin-v297.css?v=24.526",
  "./sort-game/index.html",
  "./sort-game/script-v24-32.js?v=24.526-298",
  "./sort-game/style-v24-31.css?v=24.526-31",
  "./special-tasks-v17.css?v=24.526-edit",
  "./special-tasks-v17.js?v=24.526",
  "./task-buddy-beta.css?v=24.526",
  "./task-buddy-beta.html",
  "./task-buddy-beta.html?v=24.535",
  "./task-buddy-beta.js?v=24.535",
  "./task-buddy-dialogues-v424.js?v=24.526",
  "./task-buddy-events-v424.css?v=24.526",
  "./task-buddy-events-v424.js?v=24.535",
  "./task-buddy-mushi-v425.js?v=24.533",
  "./task-collectible-art-v393.css?v=24.526",
  "./task-collectible-art-v393.js?v=24.526",
  "./task-reminders.css?v=24.526",
  "./task-reminders.js?v=24.526",
  "./tasks.css?v=24.526",
  "./tasks.js?v=24.526",
  "./trading-cards-bao-cafe-v299.js?v=24.526",
  "./trading-cards-base.css?v=24.526",
  "./trading-cards-base.js?v=24.533",
  "./trading-cards-extra.css?v=24.526",
  "./trading-cards-extra.js?v=24.533",
  "./trading-cards-gimmicks-v288.js?v=24.526",
  "./trading-cards-lil-guys-v336.css?v=24.526",
  "./trading-cards-lil-guys-v336.js?v=24.526",
  "./trading-cards-sock-gremlin-v297.js?v=24.526",
  "./trading-cards-ui.js?v=24.550",
  "./trading-cards-universal-v298.js?v=24.526",
  "./trading-cards-v317.js?v=24.526",
  "./trading-cards-v425.js?v=24.526",
  "./universal-clothing-v311.css?v=24.526",
  "./universal-clothing-v311.js?v=24.526",
  "./universal-enemies-v298.css?v=24.526"
];
self.addEventListener('message',e=>{if(e.data?.type==='SKIP_WAITING')self.skipWaiting();});
self.addEventListener('install',event=>{
  self.skipWaiting();
  event.waitUntil(Promise.all([
    caches.open(APP_CACHE).then(cache=>cache.addAll(ESSENTIAL_SHELL.map(url=>new Request(url,{cache:'reload'})))),
    caches.open(MEDIA_CACHE).then(cache=>cache.addAll(ESSENTIAL_MEDIA.map(url=>new Request(url,{cache:'reload'}))))
  ]));
});
self.addEventListener('activate',event=>{
  event.waitUntil(caches.keys().then(keys=>Promise.all(keys.filter(key=>
    (key.startsWith('dd-test-app-')&&key!==APP_CACHE)||
    (key.startsWith('dd-test-media-')&&key!==MEDIA_CACHE)
  ).map(key=>caches.delete(key)))).then(()=>self.clients.claim()));
});
async function pruneMediaCache(){
  const cache=await caches.open(MEDIA_CACHE);
  const keys=await cache.keys();
  if(keys.length>MAX_MEDIA_ENTRIES){
    const pinned=new Set(ESSENTIAL_MEDIA.map(path=>new URL(path,self.registration.scope).href));
    const removable=keys.filter(req=>!pinned.has(req.url));
    await Promise.all(removable.slice(0,keys.length-MAX_MEDIA_ENTRIES).map(req=>cache.delete(req)));
  }
}
self.addEventListener('fetch',event=>{
  const request=event.request;
  if(request.method!=='GET')return;
  const url=new URL(request.url);
  if (!url.href.startsWith(self.registration.scope) || url.pathname.endsWith('/version.json')) return;
  const navigation=request.mode==='navigate'||request.destination==='document';
  const media=request.destination==='image'||/\.(?:png|webp|jpe?g|gif|svg)(?:$|\?)/i.test(url.pathname);
  event.respondWith((async()=>{
    const cacheName=media?MEDIA_CACHE:APP_CACHE;
    const cache=await caches.open(cacheName);
    // Navigation is network-first so new releases are visible promptly.
    if(navigation){
      try{
        const response=await fetch(request);
        if(response.ok)event.waitUntil(cache.put(request,response.clone()).catch(()=>{}));
        return response;
      }catch(error){
        return (await cache.match(request)) || (await cache.match(url.pathname, {ignoreSearch:true})) || (await cache.match('./index.html')) || Response.error();
      }
    }
    // Never ignore ?v= cache keys: different builds can be different files.
    const cached=await cache.match(request);
    if (cached) return cached;
    try{
      const response=await fetch(request);
      if(response.ok){
        event.waitUntil(cache.put(request,response.clone()).then(()=>{
          if(media && ++mediaWrites%24===0)return pruneMediaCache();
        }).catch(()=>{}));
      }
      return response;
    }catch(error){return Response.error();}
  })());
});

