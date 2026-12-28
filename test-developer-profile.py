import threading,http.server,functools,tempfile,pathlib
root=tempfile.TemporaryDirectory()
(pathlib.Path(root.name)/'duck-habit-hub-test').symlink_to(pathlib.Path.cwd())
class Handler(http.server.SimpleHTTPRequestHandler):
 def do_GET(self):
  if self.path.split("?")[0].lower().endswith((".png",".jpg",".gif",".webp",".svg",".jpeg",".woff2",".mp3")):
   self.send_response(204);self.end_headers();return
  super().do_GET()
 def log_message(self,*a):
  if "sw.js" in str(a) or "404" in str(a):print(str(a)[:100])
class Server(http.server.ThreadingHTTPServer):
 request_queue_size=128
server=Server(('127.0.0.1',0),functools.partial(Handler,directory=root.name))
threading.Thread(target=server.serve_forever,daemon=True).start()
from playwright.sync_api import sync_playwright
import os
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.getenv('CHROME','/tmp/chromium'),args=['--no-sandbox','--no-proxy-server'])
 c=b.new_context(viewport={'width':390,'height':844})
 t=c.new_page();t.set_default_timeout(25000)
 t.on('pageerror',lambda e:print('ERROR',str(e)[:160]))
 t.on('console',lambda e:print(e.text[:180]) if e.type=='warning' and 'offline' in e.text else None)
 url=f'http://127.0.0.1:{server.server_port}/duck-habit-hub-test/'
 t.goto(url+'version.json')
 t.evaluate("""async()=>{localStorage.duckHabitHubSave_v1='{"coins":1234567}';localStorage.duckHabitHubBakery_v1='live';await caches.open('duck-habit-hub-app-v24-508');await caches.open('duck-habit-hub-media-v24-424')}""")
 t.goto(url,wait_until='domcontentloaded',timeout=30000);t.wait_for_timeout(1500)
 t.wait_for_function('navigator.serviceWorker.controller !== null',timeout=45000); t.wait_for_timeout(1000)
 print(t.evaluate('[typeof save,typeof openSaveData,developerProfile.hidden,save.coins,save.unlockedCharacters, navigator.serviceWorker.controller?.scriptURL]'))
 assert t.evaluate("async()=> (await caches.keys()).includes('duck-habit-hub-app-v24-508') && (await caches.keys()).includes('duck-habit-hub-media-v24-424')")
 t.evaluate('openSaveData()')
 t.locator('#developerProfile summary').click()
 t.wait_for_timeout(200)
 assert t.evaluate('Object.values(DuckieCompanions.ensure(save).items).every(r=>!r.unlocked)')
 def profile():
  t.evaluate('openSaveData()')
  t.locator('#developerProfile summary').click()
  t.wait_for_function("document.querySelector('[name=companion-peepers]').options.length>1")
 def change(id,action):
  t.locator(f'[name=companion-{id}]').select_option(action)
 def apply():
  with t.expect_navigation(wait_until='domcontentloaded'):
   t.locator('#developerProfile button').click()
  t.wait_for_timeout(350)
 change('parapara','placed')
 change('peepers','inventory')
 change('mushi','placed')
 apply()
 assert t.evaluate("""()=>{const r=save.companions.items;return r.parapara.placement==='placed' && r.peepers.unlocked && r.peepers.placement==='inventory' && r.mushi.placement==='placed' && !r.renji.unlocked}""")
 t.evaluate("""()=>{const r=save.companions.items;r.parapara.affection=98;r.parapara.lifetimeTaps=35;r.peepers.affection=17;save.loveInterests??={};save.loveInterests.minako={introCompleted:true,firstReunionComplete:true};localStorage['dd-test:duckieMushiScene_v425']='1';persist()}""")
 profile()
 change('parapara','lock')
 change('mushi','inventory')
 apply()
 assert t.evaluate("!save.companions.items.parapara.unlocked && save.companions.items.parapara.affection===98 && save.companions.items.parapara.lifetimeTaps===35 && save.companions.items.mushi.placement==='inventory'")
 profile()
 change('parapara','reset')
 change('mushi','reset')
 t.once('dialog',lambda d:d.dismiss())
 t.locator('#developerProfile button').click()
 assert t.evaluate("save.companions.items.parapara.affection===98 && localStorage['dd-test:duckieMushiScene_v425']==='1'")
 t.once('dialog',lambda d:d.accept())
 apply()
 assert t.evaluate("""()=>{const r=save.companions.items;return !r.parapara.unlocked && !r.parapara.affection && !r.parapara.lifetimeTaps && !r.mushi.unlocked && !localStorage['dd-test:duckieMushiScene_v425'] && !save.loveInterests.minako.introCompleted && save.loveInterests.minako.firstReunionComplete && r.peepers.affection===17 && r.peepers.unlocked}""")
 print('PASS companion edits, lock, reset, cancellation and isolation')
 profile()
 t.locator('[name=coins]').fill('777')
 t.locator('[name=bucks]').fill('333')
 t.locator('#developerProfile fieldset input').nth(1).uncheck()
 t.locator('#developerProfile select[name=item]').select_option('exp-candy-small')
 t.locator('#developerProfile [name=quantity]').fill('18')
 with t.expect_navigation(wait_until='domcontentloaded'): t.locator('#developerProfile button').click()
 t.wait_for_timeout(600)
 print(t.evaluate("[save.coins, save.taskProgression.duckBucks,save.unlockedCharacters,save.inventory['exp-candy-small']]"))
 assert t.evaluate("""save.coins===777 && save.taskProgression.duckBucks===333 && save.inventory['exp-candy-small']===18 && save.unlockedCharacters.length===7""")
 t.on('dialog',lambda d:d.accept())
 print(t.evaluate("""()=>{localStorage['dd-test:duckieTaskBuddyRoom_v7']='{"test":1}';const backup=buildSaveBackupPayload();window.setTimeout=()=>0;resetAllSaveData();if(localStorage[STORAGE_KEY]||localStorage['dd-test:duckieTaskBuddyRoom_v7'])throw Error('reset');if(!validateImportedBackup({...backup,game:'Duck Habit Hub'}))throw Error('wrong backup');restoreSaveBackup(backup);return [localStorage['dd-test:duckieTaskBuddyRoom_v7'],localStorage.duckHabitHubSave_v1,localStorage.duckHabitHubBakery_v1]}"""))
 assert t.evaluate("""localStorage['dd-test:duckieTaskBuddyRoom_v7']==='{"test":1}' && JSON.parse(localStorage.duckHabitHubSave_v1).coins===1234567 && localStorage.duckHabitHubBakery_v1==='live'""")
 assert t.evaluate("navigator.serviceWorker.controller!==null")
 c.set_offline(True);t.reload(wait_until='domcontentloaded');t.wait_for_timeout(500)
 assert t.evaluate("save.coins===777 && save.taskProgression.duckBucks===333")
 print('PASS offline and profile')
 b.close()
