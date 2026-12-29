"""Original source + disposable local TEST storage; real card Workshop, pack, reunion, original art."""
import base64,hashlib,http.server,json,os,pathlib,threading
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(__file__).resolve().parents[1]
SAVE='dd-test:duckHabitHubSave_v1'; LIVE='duckHabitHubSave_v1'
PNG=base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAACklEQVR4nGNgAAIAAAUAAQ0KLa4AAAAASUVORK5CYII=')
class Handler(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
 def __init__(self,*args,**kwargs):super().__init__(*args,directory=ROOT,**kwargs)
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),Handler)
threading.Thread(target=server.serve_forever,daemon=True).start()
URL=f'http://127.0.0.1:{server.server_port}'
EXPECTED={'u-oc-peep': ['ff8a3dd4f256f4aad5f64366146810f43729ae3ad4d59778d56b12d90b9aab9f', (42, 17, 445, 483), (500, 500)], 'u-oc-miko': ['4c02caa149f0ed2ba823b77e6955880a8b7ca18a880ec4184a9bbc27dc001542', (82, 45, 423, 455), (500, 500)], 'u-oc-io': ['9affd585c1507402e6775649fcace4486a7eefd35cf06f233915d718fe8bff89', (67, 17, 443, 496), (500, 500)], 'u-oc-miho': ['43b834129f07367286fb1659dc134a4fda7a0cad0e7d0c89f177b62e54054f5c', (86, 26, 414, 474), (500, 500)], 'u-oc-annika': ['fc35ccdf1e6ec8aac49958b0e51f68c5ee389a0fc4359be9357094fd1976e45f', (77, 35, 422, 465), (500, 500)], 'u-oc-shiyu': ['d80eee6fbfb50696166439ac4a5b743352b8bb96f2baa4e9329cf61b7f29a13e', (21, 70, 485, 486), (500, 500)], 'u-oc-angel': ['70825e3fb96d249e4ddee16be9d8cd17cc9efcb363db37ce76d7b62e1bd3e504', (50, 68, 450, 489), (500, 500)], 'u-oc-momoko': ['69e47353a55420f294c9776a54f4ee1e961fb5481cc9c08034b34689522a480d', (30, 48, 424, 479), (500, 500)], 'r-love-tamao': ['11d331c685b8b7d1cddab2b269201fa60c64eae6bd102d934b10ea18d0fcfc0d', (110, 1, 399, 497), (500, 500)], 'sr-momoko-travis': ['4df5401952cd4df5df99db49b26de713182e52993a41cb1b4ac66a59ef63187b', (22, 7, 496, 476), (501, 479)], 'sr-shiyu-yukine': ['f80d187801f4c0f9f10ce75b2637428e590f4ad278e8eed067abc6ae56a1023d', (12, 6, 439, 500), (450, 500)], 'sr-pep': ['3d932c4aeb0c94a0b526fa6b876f825fc3cae811054aaf2295c693dd2749c7ce', (18, 20, 466, 490), (500, 500)], 'sr-peepers': ['c8c7d76dde1724de7af142bc2b0fa758b5efa5ed70a2befa63567aa5140df6e8', (10, 20, 144, 149), (150, 150)], 'sr-fuwa-fuwa': ['8ddd06acb1ba20235ad05c7d914212da41490de042f4c63dbe7b1b52b5224316', (17, 14, 490, 491), (500, 500)], 'sr-mushi': ['100c2f7b75f7a2e54ea3cd0bc9cd473989da7d6761452105e601fa85f762991f', (26, 17, 475, 493), (500, 500)]}
FRAME_HASH='b2e34c0233e8b97d7ee2801c4a2c16662d7565e03ea6cdceb688a67ef9647356'
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path=os.getenv('CHROMIUM_EXECUTABLE') or None,args=['--no-sandbox'])
 ctx=browser.new_context(service_workers='block',viewport={'width':390,'height':844})
 def route(r):
  if not r.request.url.startswith(URL+'/'):r.abort()
  elif r.request.resource_type=='image':r.fulfill(status=200,content_type='image/png',body=PNG)
  else:r.continue_()
 ctx.route('**/*',route)
 page=ctx.new_page();page.set_default_timeout(10000)
 def disk():return page.evaluate('k=>JSON.parse(localStorage.getItem(k))',SAVE)
 def click(sel):page.locator(sel).evaluate('e=>e.click()')
 page.goto(URL+'/index.html',wait_until='domcontentloaded')
 page.wait_for_function("()=>!!window.DuckieCardWorkshopV265&&!!document.querySelector('#tcRarity')")
 # The same production createFace path used for album/pack/workshop, with actual data-URI image decoding.
 results=page.evaluate("""async ids=>{const T=DuckieTradingCards,rows=[];for(const id of ids){
   const card={...T.byId[id],rarity:'super-rare'},face=T.createFace(card);face.style.width='365px';document.body.append(face);
   const art=face.querySelector('.tc-art'),frame=face.querySelector('.tc-frame');await art.decode();await frame.decode();
   const r=face.getBoundingClientRect(),a=art.getBoundingClientRect();
   rows.push({id,art:art.src,frame:frame.src,artRect:[a.x-r.x,a.y-r.y,a.width,a.height],face:[r.width,r.height],dimensions:[art.naturalWidth,art.naturalHeight],titles:face.querySelectorAll('.tc-name,.tc-number').length,rarity:face.dataset.displayRarity});
   face.remove();}return rows}""",list(EXPECTED))
 for r in results:
  sha,box,dim=EXPECTED[r['id']]
  assert hashlib.sha256(base64.b64decode(r['art'].split(',')[1])).hexdigest()==sha
  assert hashlib.sha256(base64.b64decode(r['frame'].split(',')[1])).hexdigest()==FRAME_HASH
  assert r['dimensions']==list(dim) and r['titles']==0 and r['rarity']=='super-rare'
  x,y,w,h=r['artRect'];a,b,c,d=box;W,H=dim;fw,fh=r['face']
  assert abs(x+(a+c)*w/(2*W)-fw/2)<1 and abs(y+(b+d)*h/(2*H)-fh/2)<1,(r['id'],r['artRect'],box)
  assert (c-a)*w/W<=fw*.72+1 and (d-b)*h/H<=fh*.57+1
 print('PASS 15 decoded exact original SR artworks, exact template, visible art centered and contained',flush=True)
 # Seed only disposable TEST; verify exact old currencies, Holo, variant and duplicate behavior.
 page.evaluate("""([key,live])=>{const T=DuckieTradingCards;const s=T.cardCraft.ensure(save);s.powerUpDust=390;T.grantCard(save,'c-strawbunny',4);T.grantCard(save,'f-mushi',1);s.crafting.holoVariants['c-strawbunny']={default:true};s.unopenedPacks=1;save.testSuperRareSentinel='keep';save.unlockedCharacters=['peep','momoko','shiyu','miko','angel'];persist();localStorage.setItem(live,'SR-LIVE-SENTINEL');}""",[SAVE,LIVE])
 page.evaluate("()=>DuckieCardWorkshopV265.open('c-strawbunny')")
 def upgrade(text):page.get_by_role('button',name=text,exact=True).evaluate('e=>e.click()')
 upgrade('Upgrade to Uncommon · 40 Dust');upgrade('Upgrade to Rare · 100 Dust');upgrade('Upgrade to Super Rare · 250 Dust')
 d=disk()['tradingCards']
 assert d['powerUpDust']==0 and d['owned']['c-strawbunny']==4 and d['crafting']['rarity']['c-strawbunny']=='super-rare' and d['crafting']['holoVariants']['c-strawbunny']['default']
 assert page.locator('.tc-workshop-head-v264 .tc-face').get_attribute('data-display-rarity')=='super-rare'
 assert 'MAX RARITY' in page.locator('#tcWorkshopBodyV264').inner_text()
 assert page.locator('.tc-workshop-head-v264 .tc-art').get_attribute('src').endswith('idle-1.webp') or page.locator('.tc-workshop-head-v264 .tc-art').get_attribute('src').startswith('duck-quest/assets/')
 page.evaluate("()=>DuckieCardWorkshopV265.open('f-mushi')")
 assert 'cannot be crafted or upgraded' in page.locator('#tcWorkshopBodyV264').inner_text() and page.locator('.tc-workshop-head-v264 .tc-face').get_attribute('data-display-rarity')=='fabled'
 page.evaluate("()=>DuckieCardWorkshopV265.close()")
 print('PASS actual full upgrade chain 40+100+250 Dust, no extra copy lost, existing Holo and Fabled unchanged',flush=True)
 # Force the new 1% slot through actual pack opening, not a grant-only fixture.
 click('[data-duck-filter="cards"]')
 page.evaluate("""()=>{const T=DuckieTradingCards,roll=T.rollPack;T.rollPack=()=>{const original=Math.random,pool=T.cards.filter(c=>c.rarity!=='fabled'),at=pool.findIndex(c=>c.id==='u-oc-peep');let a=[0,0,.690,(at+.5)/pool.length];Math.random=()=>a.shift();try{return roll()}finally{Math.random=original;T.rollPack=roll}}}""")
 click('#tcOpenPack');click('.tc-pack-rip')
 page.locator('.tc-reveal-front[data-card-id="u-oc-peep"][data-display-rarity="super-rare"]').wait_for(state='attached')
 d=disk()['tradingCards']
 assert d['unopenedPacks']==0 and d['owned']['u-oc-peep']==1 and d['crafting']['rarity']['u-oc-peep']=='super-rare'
 assert page.locator('.tc-reveal-front[data-card-id="u-oc-peep"][data-display-rarity="super-rare"]').get_attribute('data-card-id')=='u-oc-peep'
 click('.tc-pack-close-bottom')
 page.locator('#tcRarity').evaluate("e=>{e.value='super-rare';e.dispatchEvent(new Event('change'))}")
 assert set(page.locator('#tcGrid .tc-face').evaluate_all('els=>els.map(e=>e.dataset.cardId)'))=={'c-strawbunny','u-oc-peep'}
 page.reload(wait_until='domcontentloaded')
 assert disk()['tradingCards']['crafting']['rarity']['u-oc-peep']=='super-rare'
 print('PASS real ordinary pack SR pull, album SR filter, owned rarity reload',flush=True)
 # Scene checks: ordinary parent hit and missed special intro, direct single-character hit, save failure/retry.
 def quest(hero):
  page.evaluate("""([k,id])=>{const d=JSON.parse(localStorage.getItem(k));d.duckQuest={...d.duckQuest,activeCharacter:id};d.selectedCharacter=id;localStorage.setItem(k,JSON.stringify(d))}""",[SAVE,hero])
  page.goto(URL+'/duck-quest/index.html',wait_until='domcontentloaded')
  page.wait_for_function("()=>!!window.DuckieLoveInterests")
  page.evaluate("()=>{const r=Math.random;Math.random=()=>.99;try{beginRun()}finally{Math.random=r}}")
 def trigger(id):
  assert page.evaluate("id=>DuckieLoveInterests.trigger(id)",id)
 def to_finish():
  page.evaluate("""()=>{for(let i=0;i<25;i++){const b=document.querySelector('.love-interest-dialogue-actions button');if(b.textContent==='Finish')return;b.click()}throw Error('no Finish')}""")
 def finish(roll,fail=False):
  page.evaluate("""([k,roll,fail])=>{const rng=Math.random,old=Storage.prototype.setItem;Math.random=()=>roll;if(fail)Storage.prototype.setItem=function(key,v){if(key===k)throw Error('TEST failed SR reward commit');return old.call(this,key,v)};try{document.querySelector('.love-interest-dialogue-actions button').click()}finally{Storage.prototype.setItem=old;Math.random=rng}}""",[SAVE,roll,fail])
 quest('momoko');trigger('minako-first');to_finish();before=disk()
 finish(0,True)
 assert disk()==before and page.locator('.love-interest-dialogue-actions button').is_enabled()
 finish(.99)
 d=disk()
 assert d['tradingCards']['owned']['r-love-minako']==1 and d['tradingCards']['owned']['u-oc-momoko']==1 and d['tradingCards']['crafting']['rarity']['u-oc-momoko']=='super-rare'
 assert 'Momoko Super Rare Trading Card' in page.locator('.love-interest-reward-popup-v290').inner_text()
 print('PASS parent SR selected at Finish, failed storage write rolls back, opposite-roll retry preserves original result',flush=True)
 quest('momoko');trigger('minako-intro');to_finish();before=disk()['tradingCards']['owned'];finish(0)
 assert disk()['tradingCards']['owned']==before
 print('PASS special companion introduction excluded from SR rewards',flush=True)
 quest('miko');trigger('lukio');to_finish();before=disk();finish(0,True)
 assert disk()==before
 finish(.99);d=disk()
 assert d['tradingCards']['owned']['r-love-lukio']==1 and d['tradingCards']['owned']['u-oc-miko']==1 and d['tradingCards']['crafting']['rarity']['u-oc-miko']=='super-rare'
 assert 'Miko Super Rare Trading Card' in page.locator('.love-interest-reward-popup-v290').inner_text()
 print('PASS ordinary character scene uses atomic original rewards plus SR, retry preserves choice',flush=True)
 page.reload(wait_until='domcontentloaded')
 assert disk()['tradingCards']['owned']['u-oc-miko']==1 and disk()['testSuperRareSentinel']=='keep' and page.evaluate('k=>localStorage.getItem(k)',LIVE)=='SR-LIVE-SENTINEL'
 print('PASS SR rewards survive reload, original TEST progress and dummy live save unchanged',flush=True)
 browser.close()
server.shutdown()
