"""Browser development tests (Playwright and Chromium required only for tests)."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json,csv,io,os,shutil
root=Path(__file__).resolve().parents[1]
base={'version':1,'url':'https://example.com/guide/','status':200,'captured_at':'fixture','robots_headers':[],'location':None,'html':'<html><head><title>T</title></head><body><h1>H</h1></body></html>'}
count=0
def eq(a,b,label):
 global count
 assert a==b,(label,a,b)
 count+=1
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path=os.getenv('CHROMIUM') or shutil.which('google-chrome') or shutil.which('chromium'),headless=True,args=['--no-sandbox'])
 page=browser.new_page(viewport={'width':1440,'height':1000},accept_downloads=True)
 external=[];errors=[];page.on('request',lambda r:external.append(r.url) if r.url.startswith(('http:','https:')) else None);page.on('pageerror',lambda e:errors.append(str(e)))
 page.route('http**',lambda r:r.abort())
 page.set_content((root/'index.html').read_text(),wait_until='load')
 def pair(a={},b={}):return page.evaluate('([a,b])=>SEO_DIFF.compare(a,b)',[{**base,**a},{**base,**b}])
 def row(k,a={},b={}):return next(r for r in pair(a,b) if r['id']==k)
 h=lambda extra='',body='<h1>H</h1>':f'<html><head><title>T</title>{extra}</head><body>{body}</body></html>'
 eq(row('noindex',b={'html':h('<meta name="robots" content="noindex">')})['level'],'high','meta')
 eq(row('noindex',b={'robots_headers':['Googlebot: noindex']})['after'],True,'header')
 eq(row('noindex',b={'robots_headers':['otherbot: noindex, nofollow']})['after'],False,'other bot')
 eq(row('noindex',b={'html':h('<meta name="googlebot" content="none">')})['after'],True,'none')
 eq(row('noindex',b={'robots_headers':None})['level'],'unknown','unknown header')
 eq(row('noindex',b={'robots_headers':None,'html':h('<meta name="robots" content="NOINDEX">')})['after'],True,'positive evidence despite missing header')
 eq(row('status',b={'status':301,'html':None,'location':'/new'})['level'],'high','redirect')
 eq(row('title',b={'status':404,'html':None})['level'],'unknown','not 200')
 eq(row('status',b={'status':None})['level'],'unknown','unknown status')
 eq(row('location',b={'captured_at':None})['level'],'unknown','manual location')
 eq(row('canonical',a={'html':h('<link rel="canonical" href="/guide/">')},b={'html':h('<link rel="canonical" href="/">')})['level'],'high','canonical target change')
 eq(row('canonical',b={'html':h('<link rel="canonical" href="javascript:alert(1)">')})['level'],'high','invalid canonical')
 eq(row('canonical',b={'html':h('<link rel="canonical" href="/a"><link rel="canonical" href="/b">')})['level'],'high','multiple canonical')
 eq(row('canonical',b={'html':h('<base href="javascript:alert(1)"><link rel="canonical" href="/a">')})['level'],'unknown','invalid base')
 eq(row('title',b={'html':'<html><body>nothing</body></html>'})['level'],'high','missing title')
 eq(row('h1',b={'html':h('', '<h1>New</h1><h1>Another</h1>')})['after'],['New','Another'],'duplicate h1')
 a={'html':h('', '<a href="/a">A</a><a href="/a#h">dup</a><a href="/b?q=1">B</a>')}
 b={'url':'https://new.example/guide/','html':h('', '<a href="/a">A</a><a href="https://other.example/b?q=1">external</a><a href="/new">new</a>')}
 eq(row('links_removed',a,b)['before'],['/b?q=1'],'links removed')
 eq(row('links_added',a,b)['after'],['/new'],'links added')
 eq(row('schema',b={'html':h('<script type="application/ld+json">invalid</script>')})['level'],'high','invalid JSONLD')
 eq(row('schema',b={'html':h('<script type="application/ld+json">{"@graph":[{"@type":"Article"},{"@type":["Person","Thing"]}]}</script>')})['after']['types'],['Article','Person','Thing'],'JSONLD graph')
 eq(row('schema',a={'html':h('<script type="application/ld+json">{"@type":"Article"}</script>')})['level'],'high','removed JSONLD')
 eq(page.evaluate('()=>{try{SEO_DIFF.validate({});return false}catch{return true}}'),True,'invalid snapshot')
 eq(page.evaluate('(a)=>{try{SEO_DIFF.validate({...a,html:"x".repeat(4194305)});return false}catch{return true}}',base),True,'limit')
 eq(page.evaluate('()=>SEO_DIFF.csv([{name:"=1+2",level:"review",before:"@SUM(1)",after:"x",note:""}]).includes("\'@SUM(1)")'),True,'csv formula')
 page.evaluate('(s)=>SEO_DIFF.snapshot({...s,html:"<html><head><script>window.hacked=1</script></head><body><img src=\\"https://external.invalid/img\\"><iframe src=\\"https://external.invalid/frame\\"></iframe><a href=\\"javascript:alert(1)\\">x</a></body></html>"})',base)
 page.wait_for_timeout(200);eq(page.evaluate('window.hacked===undefined'),True,'no script execution');eq(external,[],'no remote requests')
 page.locator('#sample').click();page.locator('#results').wait_for(state='visible');eq(page.locator('#context').inner_text(),'架空サンプルの実行結果','sample label')
 eq(page.locator('#stats strong').all_inner_texts(),['3','5','0'],'sample counts')
 result=page.evaluate('([a,b])=>SEO_DIFF.compare(a,b)',[json.loads((root/'samples/before.json').read_text()),json.loads((root/'samples/after.json').read_text())])
 expected=[('status','same'),('location','same'),('title','review'),('description','review'),('h1','same'),('canonical','high'),('noindex','high'),('robots','review'),('links_removed','review'),('links_added','review'),('schema','high')]
 eq([(r['id'],r['level']) for r in result],expected,'independently fixed expected sample classifications')
 if os.getenv('BUILD_EVIDENCE')=='1':
  (root/'samples/expected.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
 else: eq(result,json.loads((root/'samples/expected.json').read_text()),'fixed sample output')
 page.locator('#filter').select_option('high');eq(page.locator('#rows .row').count(),3,'filter');page.locator('#filter').select_option('all')
 with page.expect_download() as dl:page.locator('#download').click()
 data=dl.value.path().read_bytes();rows=list(csv.reader(io.StringIO(data.decode('utf-8-sig'))));eq(len(rows),len(result)+1,'CSV rows');eq(rows[1][0],'HTTPステータス','CSV fields')
 if os.getenv('BUILD_EVIDENCE')=='1':
  (root/'samples/output.csv').write_bytes(data)
  page.screenshot(path=str(root/'docs/desktop.png'),full_page=True)
  page.locator('#results').screenshot(path=str(root/'docs/result.png'))
 else: eq(data,(root/'samples/output.csv').read_bytes(),'fixed CSV bytes')
 page.set_viewport_size({'width':390,'height':844});eq(page.evaluate('document.documentElement.scrollWidth<=innerWidth'),True,'mobile no horizontal overflow')
 if os.getenv('BUILD_EVIDENCE')=='1':page.screenshot(path=str(root/'docs/mobile.png'),full_page=True)
 page.locator('#reset').click();eq(page.locator('#results').is_visible(),False,'reset')
 for side in ['before','after']:page.locator('#'+side+'-file').set_input_files(str(root/'samples'/f'{side}.json'));page.locator('#run').and_(page.locator(':enabled')).wait_for(state='visible')
 page.locator('#run').click();eq(page.locator('#stats strong').all_inner_texts(),['3','5','0'],'file read')
 page.locator('#before-file').set_input_files({'name':'bad.json','mimeType':'application/json','buffer':b'{not json'});page.locator('#run').and_(page.locator(':enabled')).wait_for(state='visible');page.locator('#run').click();eq(page.locator('#results').is_visible(),False,'failed read no stale result')
 eq(errors,[],'JS errors');eq(external,[],'external request count');browser.close()
 print(f'{count} browser assertions passed')
