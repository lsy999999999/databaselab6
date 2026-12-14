"""Isolated records for testing Gemini suggestions; existing frozen histories stay intact."""
import pathlib,sys,json,datetime,re,time,urllib.error
ROOT=pathlib.Path(__file__).resolve().parent;LAB=ROOT.parent
sys.path.insert(0,str(LAB/'remaining'))
import common,official,finalize
common.LAB=ROOT;official.LAB=ROOT;finalize.LAB=ROOT
from common import prepare,set_indexes,catalog,log,request,local_action
from experiment import sql
from official import submit

_request=request
def request(path,body=None,local=False,timeout=40):
 if local or path=='/api/manifest/submit-query':
  return _request(path,body,local=local,timeout=timeout)
 for attempt in range(4):
  try:return _request(path,body,local=False,timeout=min(timeout,15))
  except (urllib.error.URLError,TimeoutError,ConnectionError) as error:
   print('Network retry',attempt+1,path,type(error).__name__,flush=True)
   if attempt==3:raise
   time.sleep(5)
common.request=request;official.request=request;finalize.request=request

_set_indexes=set_indexes
def set_indexes(qid,name,ddls):
 normalized=[]
 for ddl in ddls:
  ddl=ddl.replace(' ON public.',' ON ').replace(' USING btree','')
  if ' WHERE ' in ddl:
   head,pred=ddl.split(' WHERE ',1)
   # These experiments use only simple comparison/conjunction predicates.
   # Course parser misidentifies catalog-form parenthesized predicates as columns.
   pred=re.sub(r'::(?:bpchar|text|date)\b','',pred).replace('(','').replace(')','')
   pred=pred.replace(' ~~ ',' LIKE ')
   ddl=head+' WHERE '+pred
  normalized.append(ddl)
 return _set_indexes(qid,name,normalized)
finalize.set_indexes=set_indexes

def explain(tag,name,query,settings=None):
 text,_,_=sql('EXPLAIN (VERBOSE, SETTINGS, FORMAT JSON) '+query,settings)
 p=json.loads(text);(ROOT/tag/(name+'.plan.json')).write_text(json.dumps(p,indent=2))
 rows=[]
 def walk(n,d=0):
  r={'depth':d,**{k:n[k] for k in ['Node Type','Parallel Aware','Partial Mode','Join Type','Index Name','Alias','Plan Rows','Workers Planned','Plan Width','Total Cost','Index Cond'] if k in n}};rows.append(r)
  for c in n.get('Plans',[]):walk(c,d+1)
 walk(p[0]['Plan']);(ROOT/tag/(name+'.nodes.json')).write_text(json.dumps(rows,indent=2));print(name,json.dumps(rows),flush=True)
 return rows

def stage(tag,name,indexes,conf):
 qid='tpch_'+tag
 prepare(qid,name+'_config',ROOT/tag/conf)
 shown,_,_=sql('SHOW shared_buffers')
 expected=next(line.split('=',1)[1].strip() for line in (ROOT/tag/conf).read_text().splitlines() if line.strip().startswith('shared_buffers'))
 assert shown==expected,(shown,expected)
 (ROOT/tag/(name+'_show_buffers.json')).write_text(json.dumps({'show_shared_buffers':shown,'expected':expected},indent=2))
 set_indexes(qid,name+'_indexes',indexes)

def launch_submit(tag,n,name,query,conf):
 # Called after stage; signed live config/catalog is captured before any next query change.
 assert tag in ['q17','q21','q5'],'Q9 submissions are excluded from this sprint'
 return submit('tpch_'+tag,n,name,query,conf,apply_config=False)

if __name__=='__main__':
 if sys.argv[1]=='submit':launch_submit(sys.argv[2],int(sys.argv[3]),sys.argv[4],sys.argv[5],sys.argv[6])
 elif sys.argv[1]=='finalize':finalize.finalize('tpch_'+sys.argv[2],sys.argv[3])
