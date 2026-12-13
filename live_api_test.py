#!/usr/bin/env python3
"""Non-destructive live smoke test for a running ExamPilot v3 server.
Uses synthetic study material and the configured server key; never reads .env.
"""
import json, time, sys
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
BASE='http://127.0.0.1:8000'
SOURCE='Arrays store elements in contiguous memory and support constant-time indexed access. A linked list consists of nodes connected by pointers. Binary search on a sorted array takes O(log n) time.'
def ask(path, data=None):
    req=Request(BASE+path, data=None if data is None else json.dumps(data).encode(), headers={'Content-Type':'application/json'})
    with urlopen(req, timeout=110) as r:
        return json.load(r)
def string(v): return isinstance(v,str) and bool(v.strip())
def quiz(v):
    q=v.get('quiz');return isinstance(q,list) and bool(q) and all(isinstance(x,dict) and string(x.get('question')) and isinstance(x.get('options'),list) and len(x['options'])==4 and all(string(z) for z in x['options']) and len(set(x['options']))==4 and type(x.get('answer')) is int and 0<=x['answer']<4 and string(x.get('explanation')) for x in q)
def notes(v): return string(v.get('notes')) and string(v.get('questions'))
def answer(v): return string(v.get('answer'))
def data(action,**kwargs): return dict(action=action,source=SOURCE,subject='Data Structures',language='en',count=2,**{}) | kwargs
cases=[('Gemini connection','/api/ai-check',{},lambda v:v.get('ok') is True and string(v.get('model'))),('Notes and revision questions','/api/study',data('notes'),notes),('Topic-only notes','/api/study',data('notes',source='',subject='Stack data structure'),notes),('MCQ generation','/api/study',data('quiz'),quiz),('Doubt solver','/api/study',data('chat',question='What is the time complexity of binary search?'),answer),('7-mark Exam Mode','/api/study',data('exam',marks=7,count=1),answer),('Hindi doubt solver','/api/study',data('chat',language='hi',question='सरणी क्या है?'),lambda v:answer(v) and any('\u0900'<=x<='\u097f' for x in v['answer']))]
print('ExamPilot live API smoke test (no API key is displayed).',flush=True)
try:
    status=ask('/api/status'); health=ask('/api/health')
    print('Server:',health.get('status'),'| Database:',health.get('database'),'| OCR installed:',status.get('ocr'),flush=True)
    if not status.get('configured'):
        print('STOP: Gemini API key is not configured on server.');sys.exit(1)
except (HTTPError,URLError,OSError,ValueError) as e:
    print('STOP: Cannot verify local server:', type(e).__name__);sys.exit(1)
passed=failed=0
for i,(name,path,payload,valid) in enumerate(cases):
    try:
        result=ask(path,payload)
        if valid(result):
            passed+=1;print('PASS:',name, ('| '+result['model']) if i==0 else '',flush=True)
        else:
            failed+=1;print('FAIL:',name,'- incomplete or unexpected response format',flush=True)
    except HTTPError as e:
        failed+=1
        try: detail=json.loads(e.read()).get('detail','')
        except Exception: detail=''
        print('FAIL:',name,'HTTP',e.code,str(detail)[:350],flush=True)
        if e.code in (429,503,502,401,403):
            print('Stopping to avoid wasting quota; remaining tests not run.',flush=True);break
    except (URLError,OSError,ValueError) as e:
        failed+=1;print('FAIL:',name,type(e).__name__,flush=True);break
    if i<len(cases)-1: time.sleep(8)
print(f'RESULT: {passed}/{len(cases)} passed; {failed} failed; {len(cases)-passed-failed} not run.',flush=True)
print('Checks response structure and availability, not factual accuracy or browser UI.',flush=True)
sys.exit(0 if passed==len(cases) else 1)
