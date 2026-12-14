import pathlib,json,copy
R=pathlib.Path(__file__).resolve().parent;L=R.parent
mapping={'q5':'q5_r90','q17':'q17_ics','q21':'q21','q9':'q9'}
for tag,parent in mapping.items():
 p=R/tag;new=json.loads((p/'LATEST_BEST.json').read_text());oldfile=L/parent/'LATEST_BEST.json';old=json.loads(oldfile.read_text())
 if new['official_score']>old['official_score']:
  b=copy.deepcopy(new)
  for k,v in b['files'].items():
   path=pathlib.Path(v)
   if not path.is_absolute():path=p/path
   b['files'][k]=str(path.relative_to(L/parent)) if path.is_relative_to(L/parent) else str(path)
  b['status']='gemini_test_improved_pending_finalization';b['previous_official_score']=old['official_score'];b['experiment_directory']=str(p)
  b['local_state']='New official best saved; shared local database may be testing another query. See gemini_tests records.'
  oldfile.write_text(json.dumps(b,ensure_ascii=False,indent=2)+'\n');print(tag,old['official_score'],'->',new['official_score'])
