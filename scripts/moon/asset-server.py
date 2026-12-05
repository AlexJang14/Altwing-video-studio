"""Loopback-only sink for actual Three.js GLB exports. No production access."""
from http.server import BaseHTTPRequestHandler,HTTPServer
from pathlib import Path
R=Path(__file__).resolve().parents[2];O=R/'public/moon/environments';O.mkdir(parents=True,exist_ok=True)
class Handler(BaseHTTPRequestHandler):
 def do_OPTIONS(self):
  self.send_response(204);self.send_header('Access-Control-Allow-Origin','*');self.send_header('Access-Control-Allow-Methods','POST');self.send_header('Access-Control-Allow-Headers','*');self.end_headers()
 def do_POST(self):
  name=self.path.lstrip('/')
  if name not in ['moon-closed.glb','moon-open.glb','moon-breached.glb']:self.send_error(400);return
  length=int(self.headers.get('Content-Length',0))
  if length<20 or length>150_000_000:self.send_error(413);return
  data=self.rfile.read(length)
  if data[:4]!=b'glTF':self.send_error(400);return
  (O/name).write_bytes(data);self.send_response(200);self.send_header('Access-Control-Allow-Origin','*');self.end_headers();self.wfile.write(b'OK')
HTTPServer(('127.0.0.1',8126),Handler).serve_forever()
