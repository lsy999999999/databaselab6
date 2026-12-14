import urllib.request,json,pathlib,concurrent.futures,logging
logging.getLogger('pypdf').setLevel(logging.ERROR)
out=pathlib.Path(__file__).parent
urls={'cmu_memory':'https://www.cs.cmu.edu/~213/lectures/09-memory-hierarchy.pdf','cmu_cache':'https://www.cs.cmu.edu/~213/lectures/10-cache-memories.pdf','cmu_optimization':'https://www.cs.cmu.edu/~213/lectures/15-optimization.pdf','rptplus_meta':'https://api.crossref.org/works/10.14778/3797919.3797934','vldb2026':'https://www.vldb.org/pvldb/vol19.html'}
def get(it):
 n,u=it
 try:
  with urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=35) as r:b=r.read()
  ext='.pdf' if b.startswith(b'%PDF') else '.json' if n.endswith('meta') else '.html';p=out/(n+ext);p.write_bytes(b)
  if ext=='.pdf':
   from pypdf import PdfReader
   rr=PdfReader(p);text='\n'.join(f'PAGE {i+1}\n'+x.extract_text() for i,x in enumerate(rr.pages));p.with_suffix('.txt').write_text(text)
  return {'name':n,'url':u,'file':p.name,'bytes':len(b)}
 except Exception as e:return {'name':n,'url':u,'error':str(e)}
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as e:r=list(e.map(get,urls.items()))
(out/'followup_sources.json').write_text(json.dumps(r,indent=2));print(json.dumps(r,indent=2))
