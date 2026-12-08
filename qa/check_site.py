"""Exercise the actual static distribution in Chromium, serving the same files locally."""
import argparse, contextlib, functools, hashlib, json, os, threading
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from playwright.sync_api import sync_playwright
parser=argparse.ArgumentParser()
parser.add_argument('root',type=Path)
parser.add_argument('--out',type=Path,default=Path('revision-qa/results'))
parser.add_argument('--chrome',default='/tmp/chromium')
parser.add_argument('--early',action='store_true')
parser.add_argument('--record',action='store_true')
parser.add_argument('--layout-pass',action='store_true',help='Exercise desktop interactions during asset production; expected native-frame misses are recorded.')
args=parser.parse_args();root=args.root.resolve();args.out.mkdir(exist_ok=True,parents=True)
class Server(SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
handler=functools.partial(Server,directory=str(root))
server=ThreadingHTTPServer(('127.0.0.1',0),handler)
threading.Thread(target=server.serve_forever,daemon=True).start()
base='http://127.0.0.1:'+str(server.server_address[1])+'/'
def jump(page,id):
 page.locator('#'+id).evaluate("(el)=>window.scrollTo({top:scrollY+el.getBoundingClientRect().top-parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--nav')),behavior:'instant'})")
def seek(page,n):
 page.evaluate("""n=>{const el=document.querySelector('#enterprise'),stick=el.firstElementChild;
 const nav=parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--nav'));
 const start=el.getBoundingClientRect().top+scrollY-nav;
 scrollTo({top:start+(el.offsetHeight-stick.offsetHeight)*(n-15)/169,behavior:'instant'})}""",n)
 page.wait_for_function("n=>document.querySelector('#camera').dataset.frame===String(n)",arg=n,timeout=30000)
def save(page,name):page.screenshot(path=str(args.out/(name+'.jpg')),type='jpeg',quality=90,timeout=45000)
report={'layouts':[],'errors':[],'frames':{},'routes':{},'screens':[]}
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path=args.chrome,args=['--no-sandbox','--disable-dev-shm-usage','--enable-unsafe-swiftshader'],headless=True)
 for w,h,dpr in ([(1440,900,1),(390,844,2)] if args.layout_pass else [(1440,900,1),(1920,1080,1),(3840,2160,1),(390,844,2)]):
  ctx=browser.new_context(viewport={'width':w,'height':h},device_scale_factor=dpr,permissions=['clipboard-read','clipboard-write'],accept_downloads=True)
  page=ctx.new_page();page.set_default_timeout(20000)
  page.on('pageerror',lambda err:report['errors'].append(str(err)))
  failed=[];external=[]
  page.on('response',lambda res:failed.append([res.status,res.url.split(base)[-1]]) if res.status>=400 else None)
  page.on('request',lambda req:external.append(req.url) if req.url.startswith('http') and not req.url.startswith(base) else None)
  page.goto(base);page.wait_for_selector('#world[data-world-ready=true]')
  page.wait_for_selector('.loader',state='hidden')
  assert page.get_by_role('heading',level=1).count()==1
  assert not page.locator('video,input[type=range],#scene-toggle,#play,#timeline').count()
  assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+1')
  save(page,'hero-'+str(w));report['screens'].append([w,h,dpr])
  if args.early:
   jump(page,'problem');page.wait_for_timeout(1000);save(page,'problem-'+str(w));jump(page,'enterprise');seek(page,121);save(page,'monitor-'+str(w));jump(page,'discovery');page.locator('[data-route=endpoint]').click();save(page,'discovery-'+str(w));ctx.close();continue
  if w<720:page.get_by_role('button',name='Menu').click()
  page.get_by_role('navigation',name='Main navigation').get_by_text('The problem',exact=True).click()
  page.wait_for_function("location.hash==='#problem'");page.wait_for_timeout(1000)
  page.wait_for_function("document.querySelector('#unknown').textContent==='6,500'")
  page.get_by_text('Scenario assumptions and risk',exact=True).click();assert '$720,000' in page.locator('#economics').inner_text()
  jump(page,'solution');page.get_by_role('link',name='See how Okta solves it').click();page.wait_for_url('**/#enterprise');page.wait_for_timeout(850)
  framePoints=[18,45,67,88,102,120,139,153,168,182]
  identities={}
  for n in framePoints:
   seek(page,n)
   identities[n]=page.locator('#camera').evaluate('im=>[new URL(im.currentSrc).pathname,im.naturalWidth]')
  for n in reversed(framePoints):
   seek(page,n);assert identities[n]==page.locator('#camera').evaluate('im=>[new URL(im.currentSrc).pathname,im.naturalWidth]')
  report['frames'][str(w)]=identities
  seek(page,120);vis=page.locator('.projected-monitor');assert vis.is_visible()
  vis.get_by_role('button',name='Cursor',exact=True).click();assert 'Cursor'==vis.locator('h3').inner_text()
  save(page,'workstation-'+str(w))
  jump(page,'workspace')
  for name in ['Bedrock','Claude','Cursor','Copilot','Salesforce']:
   page.get_by_role('tab',name=name,exact=True).click()
   assert page.get_by_role('tab',name=name,exact=True).get_attribute('aria-selected')=='true'
  page.get_by_role('tab',name='Salesforce').press('ArrowRight');assert page.locator('#tool-1').get_attribute('aria-selected')=='true'
  jump(page,'discovery')
  ids=lambda s:page.locator(s).evaluate_all("(es)=>es.map(e=>e.getAttribute(e.hasAttribute('data-receipt-id')?'data-receipt-id':'data-record-id')).sort()")
  expected=['grant','claude','cursor','mcp','aria','copilot','bedrock']
  seen=[]
  for method,delta in [('browser',['grant']),('endpoint',['claude','cursor','mcp']),('managed',['aria','copilot']),('import',['bedrock'])]:
   page.locator('[data-route='+method+']').press('Enter');seen+=delta
   assert ids('[data-record-id]')==sorted(seen)
   page.get_by_text('How this method works',exact=True).click()
   assert page.locator('#di-evidence details[open] a[href^="https://help.okta.com"]').count()
   if method=='endpoint':save(page,'evidence-'+str(w))
  page.locator('[data-route=endpoint]').click();assert ids('[data-record-id]')==sorted(expected)
  page.get_by_text('Wider ecosystem',exact=True).click();assert page.locator('.di-ecosystem[open]').is_visible()
  page.locator('[data-act=print]').click();page.wait_for_function("document.querySelector('.di-printer-canvas').dataset.frame==='240'",timeout=90000)
  assert ids('[data-receipt-id]')==sorted(expected)
  save(page,'receipt-'+str(w))
  page.locator('[data-act=copy]').click();clip=page.evaluate("navigator.clipboard.readText()");assert 'Forecast assistant' in clip
  with page.expect_download() as dl:page.locator('[data-act=export]').click()
  assert 'Forecast assistant' in Path(dl.value.path()).read_text()
  page.locator('[data-act=review]').click();assert page.locator('.di-review').is_visible()
  report['routes'][str(w)]={'inventory':sorted(expected),'receipt':ids('[data-receipt-id]'),'printedFrame':page.locator('.di-printer-canvas').get_attribute('data-frame'),'receiptResolution':page.locator('.di-printer-canvas').get_attribute('data-source-resolution')}
  page.locator('[data-act=reset]').click();assert not ids('[data-record-id]');assert page.locator('[data-act=print]').is_disabled()
  jump(page,'governance');page.get_by_text('Preview the governance storyline',exact=True).click();assert page.locator('#governance details[open] li').count()==6
  assert not external,external
  if args.layout_pass:
   assert all(name=='media/motion.json' or name.startswith('media/motion/') for status,name in failed),failed
  else: assert not failed,failed
  assert not report['errors'],report['errors']
  assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+1')
  report['layouts'].append([w,h,dpr]);ctx.close()
 if not args.early:
  ctx=browser.new_context(reduced_motion='reduce');p=ctx.new_page();p.goto(base);p.wait_for_selector('#world[data-world-ready=true]');jump(p,'enterprise');p.wait_for_function("document.querySelector('#camera').dataset.frame==='1'");p.locator('[data-route=browser]').click();p.locator('[data-act=print]').click();p.wait_for_function("document.querySelector('.di-printer-canvas').dataset.frame==='240'");assert p.locator('[data-receipt-id]').count()==1;report['reduced_motion']=True;ctx.close()
 if args.record:
  ctx=browser.new_context(viewport={'width':1440,'height':900},record_video_dir=str(args.out/'capture'),record_video_size={'width':1440,'height':900})
  p=ctx.new_page();p.goto(base);p.wait_for_selector('#world[data-world-ready=true]');p.wait_for_timeout(1500)
  p.get_by_role('link',name='Explore the story').click();p.wait_for_timeout(1700)
  jump(p,'solution');p.wait_for_timeout(1300);p.get_by_role('link',name='See how Okta solves it').click();p.wait_for_timeout(900)
  for n in range(15,185,2):seek(p,n);p.wait_for_timeout(65)
  jump(p,'workspace');p.get_by_role('tab',name='Bedrock').click();p.wait_for_timeout(600)
  jump(p,'discovery');p.wait_for_timeout(650)
  for route in ['browser','endpoint','managed','import']:
   b=p.locator('[data-route='+route+']');b.scroll_into_view_if_needed();b.click();p.wait_for_timeout(1000)
  p.locator('[data-act=print]').click();p.locator('.di-camera').scroll_into_view_if_needed()
  p.wait_for_function("document.querySelector('.di-printer-canvas').dataset.frame==='240'",timeout=90000);p.wait_for_timeout(1100)
  p.locator('[data-act=review]').click();p.wait_for_timeout(900);v=p.video;ctx.close();report['recording']=str(v.path())
 browser.close()
server.shutdown();(args.out/'verified.json').write_text(json.dumps(report,indent=2));print(json.dumps({k:v for k,v in report.items() if k not in ['frames','routes']},indent=2))
