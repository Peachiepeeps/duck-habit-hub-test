"""Disposable TEST-only new-content gifts regression, real Hub / Task Buddy iframe."""
import base64,hashlib,http.server,json,os,pathlib,threading
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(__file__).resolve().parents[1]
SAVE='dd-test:duckHabitHubSave_v1'
ROOM='dd-test:duckieTaskBuddyRoom_v7'
LIVE='duckHabitHubSave_v1'
LIVE_ROOM='duckieTaskBuddyRoom_v7'
PNG=base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAACklEQVR4nGNgAAIAAAUAAQ0KLa4AAAAASUVORK5CYII=')
class Handler(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
 def __init__(self,*args,**kwargs):super().__init__(*args,directory=ROOT,**kwargs)
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),Handler)
threading.Thread(target=server.serve_forever,daemon=True).start()
URL=f'http://127.0.0.1:{server.server_port}'
EXPECTED={'shaved-ice': '5faf9fbbe3b616979edfdd3ed8dc62d4d4374fc9095f8d53215c52a1300bb7dc', 'rainbow-brownie': 'c117bcbe35547c7fd604f329db8973c1486740bac13aaa6e8877d5f16b148acd', 'game-controller': 'a49e2ba6b0a2d4e68c5c9c3a02aa50af45337fe9c7a733ef83b42d7aea46c305', 'ribbon': 'dc0a3d6357a13cd03afb502872d1bd37294e56bc77a586cd9636c30d02b54ac2', 'paintbrush': '77a8aa32413da7d9d54a333152f1976b81ee19c08f66125c9fa8639516ce145a', 'knife': '13ae85a8a72b0ea0f6b90af94e64232a8fec7ef7e05749a00bd04a1f46d87a27', 'sleep-mask': '241d36649e0f3c0c7140b404de1296a576ba7ffae81c3ca88daac15f2cfbba10', 'love-potion': '4992f7090dd22ee3e01296d5a056ae91cf4f6cc4923e65a96fb14f7c89163a80', 'shark-plush': 'c1d36b83f9732985d3add02690d1021fa8decfacccd4bf07370c3529fd2d76b4', 'chocolate-kiss': '4cdb4165bb9718335c954bbeea915633729a9af976cebc6f5a17275f0b026c1b', 'bandage': 'e3f9a2a20fbe6036185bd9d0b2e3395b620c705c65c623cc2c8a82b88fe36224', 'hot-pepper': '92147758a25d86f7ed99bbc39523bdf51a4d346d37fa1a2d0cfe6cfdfda9b07e', 'burger': 'a8750212feb7a6cc8b3b29af055fada2b91f4838318b905fcfa647deff70d3f4', 'pizza': '12182ef1c24894f6e960c35a91c363e035f001f2586fc0e5bc2158f1f1f31d8e', 'chocolate-milk': '7b716ec681b54b0a68ada03c8196c4d4a5276e4dc732b30256cf17b1085cb801', 'milk': '6f52789ea94c2b8eccea324aeb72b4dd98783a8f7c37458b3ac622161ee9f500', 'strawberry-milk': '4918b2fabf9fa0079d360feaf6305bcc8a4d79e3e93129eb46a8b2d8f8c6117a', 'clipboard': '9e3dfefc99b213c9b361119950b82289daac2cc1184ac8a47faff763943ea38e'}
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path=os.getenv('CHROMIUM_EXECUTABLE') or None,args=['--no-sandbox'])
 ctx=browser.new_context(service_workers='block',viewport={'width':390,'height':844})
 def route(r):
  if not r.request.url.startswith(URL+'/'):r.abort()
  elif r.request.resource_type=='image':r.fulfill(status=200,content_type='image/png',body=PNG)
  else:r.continue_()
 ctx.route('**/*',route)
 page=ctx.new_page();page.set_default_timeout(10000)
 page.goto(URL+'/index.html',wait_until='domcontentloaded')
 page.wait_for_function("()=>!!window.DuckieCompanions&&!!document.querySelector('#duckieTaskBuddyBetaOpen')")
 page.evaluate("""([k,room,live,liveRoom])=>{save.taskProgression.duckBucks=100;save.unlockedCharacters=['peep','momoko'];save.selectedCharacter='momoko';DuckieCompanions.unlock(save,'parapara');save.inventory['love-letter-peep']=1;save.inventory['gummy-bear']=3;persist();localStorage.setItem(room,JSON.stringify({owner:'annika',inventory:{pudding:7,'red-string':2},buddyProgress:{annika:{happiness:0,bond:0}}}));localStorage.setItem(live,'LIVE-HUB-SENTINEL');localStorage.setItem(liveRoom,'LIVE-ROOM-SENTINEL')}""",[SAVE,ROOM,LIVE,LIVE_ROOM])
 page.reload(wait_until='domcontentloaded')
 page.wait_for_function("()=>!!document.querySelector('#duckieTaskBuddyBetaOpen')")
 page.locator('#duckieTaskBuddyBetaOpen').evaluate('e=>e.click()')
 page.wait_for_function("()=>document.querySelector('iframe.duckie-task-buddy-beta-frame')?.contentDocument?.getElementById('launch')")
 frame=next(f for f in page.frames if 'task-buddy-beta.html' in f.url)
 frame.wait_for_function("()=>typeof EXTRA_TASK_GIFTS!=='undefined'&&sharedConnected&&duckBucks===100")
 snapshot=frame.evaluate("""()=>({ids:[...extraTaskGiftIds],art:Object.fromEntries(EXTRA_TASK_GIFTS.map(([id,name,art])=>[id,{art,shop:urlFor(id),shelf:SHELF_ART[id],name,preference:preference('annika',id),qty:inventory[id]}])),old:inventory.pudding,red:inventory['red-string']})""")
 assert set(snapshot['ids'])==set(EXPECTED) and snapshot['old']==7 and snapshot['red']==2
 for id,row in snapshot['art'].items():
  assert hashlib.sha256(base64.b64decode(row['art'].split(',')[1])).hexdigest()==EXPECTED[id]
  assert row['art']==row['shop']==row['shelf'] and row['preference']=='neutral' and row['qty']==0
 print('PASS all 18 original gift bytes, neutral preferences, old save quantities and zero new stock',flush=True)
 frame.locator('#launch').evaluate('e=>e.click()');frame.evaluate("()=>shop('gifts')")
 for id,row in snapshot['art'].items():
  item=frame.locator('.shop-item').filter(has=frame.get_by_text(row['name'],exact=True))
  assert item.count()==1 and '2 Duck Bucks' in item.inner_text()
  item.get_by_role('button',name='Buy',exact=True).evaluate('e=>e.click()')
  frame.wait_for_function('id=>inventory[id]===1',arg=id)
 assert page.evaluate("()=>save.taskProgression.duckBucks")==64
 assert page.evaluate('k=>JSON.parse(localStorage.getItem(k)).inventory',ROOM)['pudding']==7
 print('PASS purchase every new gift through actual Task Shop and shared currency bridge',flush=True)
 frame.evaluate('()=>giftMenu(false)')
 frame.locator('#modal-content select').first.select_option('shaved-ice')
 frame.get_by_role('button',name='Give gift!',exact=True).evaluate('e=>e.click()')
 frame.wait_for_function("()=>inventory['shaved-ice']===0")
 assert frame.evaluate("()=>buddyProgress.annika.happiness")==2
 page.reload(wait_until='domcontentloaded')
 page.wait_for_function("()=>!!document.querySelector('#duckieTaskBuddyBetaOpen')")
 page.locator('#duckieTaskBuddyBetaOpen').evaluate('e=>e.click()')
 page.wait_for_function("()=>document.querySelector('iframe.duckie-task-buddy-beta-frame')?.contentDocument?.getElementById('launch')")
 frame=next(f for f in page.frames if 'task-buddy-beta.html' in f.url)
 frame.wait_for_function("()=>typeof extraTaskGiftIds!=='undefined'&&sharedConnected")
 assert frame.evaluate("()=>inventory['shaved-ice']===0&&inventory['rainbow-brownie']===1&&inventory.pudding===7&&buddyProgress.annika.happiness===2")
 print('PASS normal gift consumption, happiness and reload persistence',flush=True)
 page.locator('.duckie-task-buddy-beta-backdrop').evaluate('e=>e.click()')
 page.evaluate("()=>switchToProfileCharacter('momoko')")
 page.locator('#companionPaw').evaluate('e=>e.click()')
 page.locator('#cmpOverlay .cmp-tile',has_text='Para-Para').evaluate('e=>e.click()')
 page.locator('#cmpOverlay').get_by_role('button',name='Give Gift',exact=True).evaluate('e=>e.click()')
 assert page.evaluate("()=>Object.keys(ITEMS).filter(k=>ITEMS[k].loveLetterCharacterId).length")>0
 assert not page.locator('#cmpOverlay .cmp-gift').filter(has_text="Peep's Love Letter").count()
 assert not any("’s Love Letter" in s or "'s Love Letter" in s for s in page.locator('#cmpOverlay .cmp-gift').all_text_contents())
 assert page.evaluate("()=>inventoryQuantity('love-letter-peep')")==1
 page.locator('#cmpOverlay .cmp-gift').filter(has_text='Gummy Bear').evaluate('e=>e.click()')
 page.locator('#cmpOverlay').get_by_role('button',name='Give Gift',exact=True).evaluate('e=>e.click()')
 page.locator('#cmpOverlay').get_by_role('button',name='Yes!',exact=True).evaluate('e=>e.click()')
 assert page.evaluate("()=>inventoryQuantity('gummy-bear')===2&&DuckieCompanions.get(save,'parapara').affection===5&&inventoryQuantity('love-letter-peep')===1")
 assert page.evaluate("([a,b])=>localStorage.getItem(a)==='LIVE-HUB-SENTINEL'&&localStorage.getItem(b)==='LIVE-ROOM-SENTINEL'",[LIVE,LIVE_ROOM])
 print('PASS OC-specific letter exclusion, ordinary favorite still consumed, live sentinels unchanged',flush=True)
 browser.close()
server.shutdown()
