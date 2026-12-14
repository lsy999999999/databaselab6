import re, sys, json, urllib.request, urllib.parse, http.cookiejar, zipfile, xml.etree.ElementTree as ET
from pathlib import Path
from html import unescape
D=Path(__file__).resolve().parent
with zipfile.ZipFile(D.parents[1]/'聊天记录.docx') as z:
    x=ET.fromstring(z.read('word/document.xml'))
    s='\n'.join(''.join(p.itertext()) for p in x.findall('.//{http://schemas.openxmlformats.org/wordprocessingml/2006/main}p'))
m=re.search(r'账号[：:]\s*(2024201568)\s*密码[：:]\s*(\S+)',s)
opener=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
def read(path,body=None):
    with opener.open('https://8.136.128.239/'+path,data=body,timeout=20) as r:
        return r.read().decode()
read('login',urllib.parse.urlencode({'role':'student','username':m[1],'password':m[2]}).encode())
def clean(s):
    return ' '.join(unescape(re.sub('<[^>]+>',' ',s)).split())
page=read('benchmark')
print(clean(page)[:1500])
out={}
for q in ('q5','q17','q21','q9'):
    t=json.loads(read('api/judge/tasks/current?query_id=tpch_'+q))['task']
    out[q]=dict(task_id=t['task_id'],status=t['status'],result=t['result'])
    print(q,t['status'],t['result'].get('message'))
boards=[]
for table in re.findall('<table.*?</table>',read('leaderboard'),re.S):
    rows=[[clean(z) for z in re.findall('<td[^>]*>(.*?)</td>',r,re.S)] for r in re.findall('<tr.*?</tr>',table,re.S)]
    scores=[[float(v) for v in r[3:8]] for r in rows if len(r)==9 and all(re.fullmatch(r'\d+(\.\d+)?',v) for v in r[3:8])]
    if scores:
        boards.append(dict(rows=len(scores),maxima=list(map(max,zip(*scores))),perfect=[c.count(100) for c in list(zip(*scores))[:4]],above=sum(r[4]>384.68 for r in scores)))
print(boards)
out['visible_tables']=boards
(D/'platform.json').write_text(json.dumps(out,indent=2,ensure_ascii=False))
