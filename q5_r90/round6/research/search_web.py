import urllib.request,urllib.parse,concurrent.futures,pathlib,json,html.parser
out=pathlib.Path(__file__).parent
class Text(html.parser.HTMLParser):
 def __init__(self):super().__init__();self.parts=[];self.links=[];self.skip=0
 def handle_starttag(self,t,a):
  if t in ['script','style']:self.skip+=1
  if t in ['p','div','br','h1','h2','h3','li']:self.parts.append('\n')
  if t=='a':
   d=dict(a)
   if 'href' in d:self.links.append(d['href'])
 def handle_endtag(self,t):
  if t in ['script','style']:self.skip=max(0,self.skip-1)
 def handle_data(self,s):
  if not self.skip:self.parts.append(s)
qs=['Robust Predicate Transfer VLDB 2025 2024 paper','database buffer manager OS page cache LeanStore paper','CMU 15-213 cache memory hierarchy CSAPP lecture','2025 2026 PostgreSQL analytical query optimization join filter TPC H paper','MonetDB X100 hyper pipelining query compilation paper']
def one(item):
 i,q=item;url='https://www.google.com/search?q='+urllib.parse.quote(q)
 try:
  req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'})
  with urllib.request.urlopen(req,timeout=30) as r:raw=r.read().decode()
  p=Text();p.feed(raw);s='\n'.join(x.strip() for x in ''.join(p.parts).splitlines() if x.strip());(out/f'search{i}.txt').write_text(s);(out/f'search{i}_links.json').write_text(json.dumps(p.links,indent=2));return {'q':q,'text':s[:13000]}
 except Exception as e:return {'q':q,'error':str(e)}
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
 for x in pool.map(one,enumerate(qs,1)):print(json.dumps(x,ensure_ascii=False),flush=True)
