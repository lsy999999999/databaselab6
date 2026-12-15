from switch import D,L,h,bind,save,indexes
import re,urllib.request,json,shutil
from pathlib import Path
out=D/'switch_20261215_033115'
f=out/'q17'
bind(out)
assert (f/'verified.json').exists()
assert not (f/'official_submission_1.json').exists()
assert (f/'candidate.sql').read_bytes()==(D.parent/'q17_1215/local_rows.sql').read_bytes()
cat=h.catalog()
old=json.loads((f/'ready.json').read_text())
assert indexes(cat)==indexes(old)
def settings(c):return {i['name']:i['setting'] for i in c['settings']}
assert settings(cat)==settings(old)
session=Path('/private/tmp/dbqo-course-session.json')
assert not session.exists()
try:
    h.common.LAB=L
    h.common.login()
    h.common.LAB=out
    cookies=json.loads(session.read_text())
    req=urllib.request.Request('https://8.136.128.239/workspace',headers={'Cookie':'; '.join(k+'='+v for k,v in cookies.items())})
    with urllib.request.urlopen(req,timeout=25) as r:
        html=r.read().decode()
        assert '/login' not in r.url
    print([s.strip()[:95] for s in re.findall(r'>([^<>]{1,120})<',html) if '索引' in s or '同步本地' in s][:25])
    task=h.request('/api/judge/tasks/current?query_id=tpch_q17')['task']
    print(task['status'],task['result']['historical_best_score'])
    assert task['status']=='succeeded'
    assert task['task_id']==json.loads((f/'previous_task.json').read_text())['task_id']
    assert 'idx_2024201568_q5_' in task['manifest_text']
    if 'submit' not in __import__('sys').argv:raise SystemExit
    shutil.copyfile(L/'q17_ics/LATEST_BEST.json',f/'LATEST_BEST.json')
    result=h.launch_submit('q17',1,'local_rows_serial','candidate.sql','settings.conf')
    assert result['result']['ok']
    assert result['manifest_text']==(f/'local_rows_serial_manifest.yaml').read_text()
finally:
    session.unlink(missing_ok=True)
