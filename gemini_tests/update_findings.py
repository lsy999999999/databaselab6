import pathlib,json
R=pathlib.Path(__file__).resolve().parent
# Append-only findings are maintained separately; this writes the mechanical result index.
for tag in ['q5','q17','q21','q9']:
 p=R/tag;reg=json.loads((p/'candidates.json').read_text()) if (p/'candidates.json').exists() else {}
 data=[]
 for n,c in reg.items():
  f=p/f'official_result_{n}_raw.json'
  if f.exists():
   t=json.loads(f.read_text());r=t.get('result',{});data.append({'round':n,'candidate':c,'task_id':t['task_id'],'status':t['status'],'result':r})
 (p/'RESULTS.json').write_text(json.dumps(data,ensure_ascii=False,indent=2))
