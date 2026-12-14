import pathlib,urllib.request,json,concurrent.futures,html.parser,urllib.parse
OUT=pathlib.Path(__file__).resolve().parent
class Text(html.parser.HTMLParser):
 def __init__(self):super().__init__();self.a=[];self.skip=0;self.links=[]
 def handle_starttag(self,t,a):
  if t in ['script','style']:self.skip+=1
  if t in ['p','div','h1','h2','h3','li','pre','br']:self.a.append('\n')
  if t=='a':
   d=dict(a)
   if 'href' in d:self.links.append(d['href'])
 def handle_endtag(self,t):
  if t in ['script','style']:self.skip=max(0,self.skip-1)
 def handle_data(self,s):
  if not self.skip:self.a.append(s)
urls={'doctor_q21':'https://database-doctor.com/posts/tpch-q21','doctor_q09':'https://database-doctor.com/posts/tpch-q09','doctor_q9':'https://database-doctor.com/posts/tpch-q9','pg_parallel':'https://www.postgresql.org/docs/17/parallel-plans.html','crossref21':'https://api.crossref.org/works?rows=5&query='+urllib.parse.quote('TPC-H query 21 correlated subquery optimization'),'crossref9':'https://api.crossref.org/works?rows=5&query='+urllib.parse.quote('TPC-H query 9 join optimization')}
def fetch(it):
 n,u=it
 try:
  with urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=35) as r:b=r.read();ctype=r.headers.get('Content-Type','')
  s=b.decode();(OUT/(n+'.raw')).write_text(s)
  if 'json' in ctype:
   d=json.loads(s);text=json.dumps([{k:x.get(k) for k in ['title','DOI','URL','abstract']} for x in d['message']['items']],ensure_ascii=False,indent=2)
  else:
   p=Text();p.feed(s);text='\n'.join(x.strip() for x in ''.join(p.a).splitlines() if x.strip());(OUT/(n+'_links.json')).write_text(json.dumps(p.links,indent=2))
  (OUT/(n+'.txt')).write_text(text);return {'name':n,'url':u,'characters':len(text),'preview':text[:3000]}
 except Exception as e:return {'name':n,'url':u,'error':str(e)}
with concurrent.futures.ThreadPoolExecutor(max_workers=5) as e:res=list(e.map(fetch,urls.items()))
(OUT/'sources.json').write_text(json.dumps(res,indent=2));print(json.dumps(res,ensure_ascii=False,indent=2))
