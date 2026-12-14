import concurrent.futures,html.parser,json,pathlib,urllib.request,datetime
root=pathlib.Path(__file__).resolve().parent
class Text(html.parser.HTMLParser):
 def __init__(self):super().__init__();self.out=[];self.skip=0
 def handle_starttag(self,tag,attrs):
  if tag in ['script','style']:self.skip+=1
  if tag in ['p','li','h1','h2','h3','h4','dt','dd','pre']:self.out.append('\n')
 def handle_endtag(self,tag):
  if tag in ['script','style']:self.skip=max(0,self.skip-1)
  if tag in ['p','li','h1','h2','h3','h4','dt','dd','pre']:self.out.append('\n')
 def handle_data(self,s):
  if not self.skip:self.out.append(s)
names=['sql-createindex','indexes-index-only-scans','parallel-plans','runtime-config-resource','runtime-config-query','release-17']
def fetch(name):
 url=f'https://www.postgresql.org/docs/17/{name}.html'
 req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'})
 with urllib.request.urlopen(req,timeout=30) as r:raw=r.read().decode()
 p=Text();p.feed(raw)
 text='\n'.join(line.strip() for line in ''.join(p.out).splitlines() if line.strip())
 (root/(name+'.txt')).write_text(text)
 return {'url':url,'file':name+'.txt','retrieved_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'characters':len(text)}
with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:
 results=[]
 for name,result in zip(names,ex.map(fetch,names)):
  results.append(result);print(json.dumps(result),flush=True)
(root/'sources.json').write_text(json.dumps(results,indent=2)+'\n')
