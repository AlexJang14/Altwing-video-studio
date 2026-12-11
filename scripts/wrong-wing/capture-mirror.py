"""Loopback-only, GET-only mirror of unmodified public AltWing production assets.
TLS verification and inherited networking remain enabled. No APIs, writes or auth.
"""
from http.server import ThreadingHTTPServer,BaseHTTPRequestHandler
from urllib.request import Request,urlopen
from urllib.parse import urlsplit
from pathlib import Path
import hashlib,json,threading
cache=Path('work/wrong-wing/sitecache');cache.mkdir(parents=True,exist_ok=True)
lock=threading.Lock();records={}
class Handler(BaseHTTPRequestHandler):
 def do_GET(self):
  path=urlsplit(self.path).path
  if path.startswith('/api/')or '..'in path.split('/'):
   self.send_error(403);return
  if path=='/favicon.ico':self.send_error(404);return
  key=hashlib.sha256(path.encode()).hexdigest();body=cache/(key+'.bin');meta=cache/(key+'.json')
  try:
   if body.exists()and meta.exists():data=body.read_bytes();m=json.loads(meta.read_text())
   else:
    with urlopen(Request('https://altwing.org'+path,headers={'User-Agent':'AltWing-Authorized-Product-Capture','DNT':'1','Sec-GPC':'1'}),timeout=45)as r:
     data=r.read();m={'path':path,'url':'https://altwing.org'+path,'status':r.status,'contentType':r.headers.get('Content-Type','application/octet-stream'),'sha256':hashlib.sha256(data).hexdigest(),'bytes':len(data),'TLSVerification':True}
    body.write_bytes(data);meta.write_text(json.dumps(m,indent=2))
   with lock:
    records[path]=m;(cache/'asset-manifest.json').write_text(json.dumps(list(records.values()),indent=2))
   self.send_response(200);self.send_header('Content-Type',m['contentType']);self.send_header('Content-Length',str(len(data)));self.send_header('Cache-Control','no-cache');self.end_headers();self.wfile.write(data)
  except Exception as e:self.send_error(502,str(type(e).__name__))
 def log_message(self,*args):pass
ThreadingHTTPServer(('127.0.0.1',8142),Handler).serve_forever()
