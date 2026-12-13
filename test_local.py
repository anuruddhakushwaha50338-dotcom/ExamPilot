"""Offline smoke tests. Gemini is simulated; OCR and DB are real local operations."""
import os, tempfile, json, unittest
from unittest.mock import patch
from pathlib import Path
from fastapi.testclient import TestClient
import fitz
from PIL import Image,ImageDraw,ImageFont
with tempfile.TemporaryDirectory() as tmp:
    os.environ.update(SQLITE_PATH=str(Path(tmp)/'test.sqlite3'),DATABASE_URL='',GEMINI_API_KEY='mock-only',GEMINI_MODEL='mock-flash',COOKIE_SECURE='0')
    import app as a
    c=TestClient(a.app)
    def body(text,reason='STOP'):
        return {'candidates':[{'finishReason':reason,'content':{'parts':[{'text':text}]}}]}
    class R:
        headers={}
        def __init__(self,status,data):self.status_code=status;self.ok=status==200;self.data=data
        def json(self):return self.data
    def test(name, fn):
        try: fn(); print('PASS:',name)
        except Exception as e: print('FAIL:',name,repr(e)); failures.append(name)
    def ok(v): assert v
    failures=[]
    test('Health / SQLite',lambda:ok(c.get('/api/health').json()['status']=='ok'))
    test('Home and formatting assets',lambda:ok(c.get('/').status_code==200 and c.get('/notes-assets/format.js').status_code==200))
    test('Signup',lambda:ok(c.post('/api/auth/signup',json={'email':'test@example.com','password':'example-test-123'}).status_code==200))
    test('Save/load state',lambda:ok(c.put('/api/state',json={'score':50}).status_code==200 and c.get('/api/state').json()=={'score':50}))
    test('Logout and login',lambda:ok(c.post('/api/logout').status_code==200 and c.get('/api/state').status_code==401 and c.post('/api/auth/login',json={'email':'test@example.com','password':'example-test-123'}).status_code==200))
    d=fitz.open(); page=d.new_page();page.insert_text((50,60),'Binary search halves a sorted array search interval.'); raw=d.tobytes();d.close()
    test('PDF extraction',lambda:ok('Binary search' in c.post('/api/extract',files={'file':('test.pdf',raw,'application/pdf')}).json()['text']))
    import shutil,io
    if shutil.which('tesseract'):
        im=Image.new('RGB',(1000,200),'white');ImageDraw.Draw(im).text((30,55),'Binary search in a sorted array',font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',38),fill='black');b=io.BytesIO();im.save(b,format='PNG')
        test('Image OCR',lambda:ok('binary search' in c.post('/api/extract',files={'file':('test.png',b.getvalue(),'image/png')}).json()['text'].lower()))
    def study(action,txt,**kw):
        with patch.object(a,'models',return_value=['mock-flash']),patch.object(a.requests,'post',return_value=R(200,body(txt))):
            return c.post('/api/study',json={'action':action,'subject':'Binary search','source':'Binary search works on sorted data.','count':1,**kw})
    notes=json.dumps({'notes':'# Binary search\nHalve the range.','questions':'Explain the algorithm.'})
    test('Notes',lambda:ok(study('notes',notes).json()['notes']))
    test('Topic-only notes',lambda:ok(study('notes',notes,source='').status_code==200))
    test('Markdown-wrapped JSON',lambda:ok(study('notes','```json\n'+notes+'\n```').status_code==200))
    test('MCQ',lambda:ok(study('quiz',json.dumps({'quiz':[{'question':'Complexity?','options':['O(log n)','O(n)','O(n²)','O(1)'],'answer':0,'explanation':'Halving.'}]})).status_code==200))
    test('Exam Markdown',lambda:ok(study('exam','## Question\nBinary search',marks=7).json()['answer']))
    test('Hindi chat',lambda:ok(study('chat','सरणी',language='hi',question='सरणी क्या है?').json()['answer']=='सरणी'))
    def generate(responses):
        a._ep_cooldown=0
        with patch.object(a,'models',return_value=['mock-flash','mock-other']),patch.object(a.requests,'post',side_effect=responses),patch.object(a.time,'sleep'):
            return a._ep_generate({},'notes',1)
    test('503 model fallback',lambda:ok(generate([R(503,{}),R(200,body(notes))])[1]=='mock-other'))
    def rejected(action,text):
        try:a._ep_parse(body(text),action,1)
        except ValueError:return
        raise AssertionError('accepted invalid response')
    test('Reject incomplete notes',lambda:rejected('notes','{"notes":"hello"}'))
    test('Reject invalid MCQ',lambda:rejected('quiz','{"quiz":[]}'))
    def status(code):
        try:generate([R(code,{}) for _ in range(3)])
        except a.HTTPException as e:assert e.status_code==code;return
        raise AssertionError('expected error')
    test('503 handling',lambda:status(503));test('429 handling',lambda:status(429))
    print('Failures:',failures); raise SystemExit(bool(failures))
