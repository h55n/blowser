"""Deterministic loopback HTTP fixtures. Test-only; not product code."""
from http.server import BaseHTTPRequestHandler, HTTPServer
from html import escape
from time import sleep
import argparse
import json

def page(title, body):
    return ('<!doctype html><html lang="en"><meta charset="utf-8"><title>'
            + escape(title) + '</title><body>' + body + '</body></html>').encode()

article = ''.join(f'<section id="section-{i}"><h2>Section {i:02d}</h2><p>'
    'The local reading room records an imaginary garden, its paths, and its seasonal changes. '
    'Each entry uses the same fixed dataset; no live data or external resources are required.</p></section>'
    for i in range(1,41))
table = ''.join(f'<tr><td>{i:03d}</td><td>Sample {i:03d}</td><td>{i*i}</td></tr>' for i in range(1,101))
paths = {
    '/article':page('Local field notes','<main><h1 id="heading">Local field notes</h1><a id="next" href="/table">Read table</a>'+article+'</main>'),
    '/table':page('Measured samples','<h1>Measured samples</h1><table id="samples"><thead><tr><th>Index</th><th>Label</th><th>Square</th></tr></thead><tbody>'+table+'</tbody></table>'),
    '/grid':page('Nested grid','<style>#grid{display:grid;grid-template-columns:100px 100px;gap:8px}.cell{height:40px}#inner{display:grid;grid-template-columns:40px 40px;gap:4px}</style><main id="grid"><div class="cell">A</div><div class="cell" id="inner"><span>B1</span><span>B2</span></div><div class="cell">C</div></main>'),
    '/form':page('Local form','<h1>Local form</h1><form><label for="name">Name नाम الاسم</label><input id="name" autocomplete="off"><label for="note">Note टिप्पणी</label><textarea id="note"></textarea><button type="button" id="ok">Done</button></form><output id="status"></output><script>document.getElementById("ok").onclick=()=>document.getElementById("status").textContent="Saved locally";</script>'),
    '/rtl':page('RTL example','<main dir="rtl" lang="ar"><h1>ملاحظات محلية</h1><p>نص ثابت للاختبار</p><button id="rtl-focus">التالي</button></main>'),
    '/gallery':page('Local images','<h1>Local images</h1><img width="80" height="60" alt="Amber square" src="/image/amber.svg"><img width="80" height="60" alt="Blue circle" src="/image/blue.svg">'),
    '/app':page('Local counter','<button id="increment">Increment</button><output id="count">0</output><script>let n=0;document.getElementById("increment").onclick=()=>document.getElementById("count").textContent=String(++n);</script>'),
    '/frame':page('Local iframe','<iframe id="child" title="Reading fixture" src="/article"></iframe>'),
    '/svg':page('SVG fixture','<svg id="graphic" xmlns="http://www.w3.org/2000/svg" width="100" height="60"><rect width="100" height="60" fill="#e3a35f"/><circle cx="50" cy="30" r="20" fill="#234d87"/></svg>'),
}
paths['/'] = page('Fixture index','<h1>Fixture index</h1>'+''.join(f'<p><a href="{p}">{p[1:]}</a></p>' for p in paths)+'<a href="/redirect">Redirect</a> <a href="/download">Download</a> <a href="/slow">Slow stream</a>')
images = {
    '/image/amber.svg':b'<svg xmlns="http://www.w3.org/2000/svg" width="80" height="60"><rect width="80" height="60" fill="#e3a35f"/></svg>',
    '/image/blue.svg':b'<svg xmlns="http://www.w3.org/2000/svg" width="80" height="60"><circle cx="40" cy="30" r="25" fill="#234d87"/></svg>',
}
download=b'Blowser local sample\n001,amber\n002,blue\n'
chunk=b'local fixture stream\n'*128
CHUNKS=60

class Handler(BaseHTTPRequestHandler):
    protocol_version='HTTP/1.1'
    def setup(self):
        super().setup()
        self.connection.settimeout(2.0)
    def log_message(self, *args):
        pass
    def event(self, route, state):
        self.server.events.append((route,state))
        print(json.dumps({"route":route,"event":state}),flush=True)
    def reply(self, status, body, mime='text/html; charset=utf-8', headers=()):
        self.send_response(status)
        self.send_header('Content-Type',mime)
        self.send_header('Content-Length',str(len(body)))
        self.send_header('Connection','close')
        self.send_header('Cache-Control','no-store')
        for name,value in headers: self.send_header(name,value)
        self.end_headers()
        self.wfile.write(body)
        self.close_connection=True
    def do_GET(self):
        route=self.path
        try:
            if route in paths:
                self.reply(200,paths[route]); self.event(route,'complete')
            elif route in images:
                self.reply(200,images[route],'image/svg+xml'); self.event(route,'complete')
            elif route=='/redirect':
                self.reply(302,b'',headers=(('Location','/article'),)); self.event(route,'redirect')
            elif route=='/download':
                self.reply(200,download,'text/plain; charset=utf-8',(('Content-Disposition','attachment; filename="fixture.txt"'),)); self.event(route,'complete')
            elif route=='/slow':
                self.close_connection=True
                self.send_response(200)
                self.send_header('Content-Type','text/plain')
                self.send_header('Content-Length',str(len(chunk)*CHUNKS))
                self.send_header('Connection','close')
                self.end_headers()
                self.event(route,'started')
                for _ in range(CHUNKS):
                    self.wfile.write(chunk); self.wfile.flush(); sleep(.05)
                self.event(route,'complete')
            else: self.reply(404,b'Unknown fixture','text/plain')
        except (BrokenPipeError,ConnectionResetError,TimeoutError):
            self.close_connection=True
            if route in paths or route in images or route in ('/slow','/redirect','/download'):
                self.event(route,'connection_closed')
    def do_POST(self):
        self.reply(405,b'Only fixed GET fixtures','text/plain')

def make_server(port=0):
    from collections import deque
    server=HTTPServer(('127.0.0.1',port),Handler)
    server.events=deque(maxlen=256)
    return server

if __name__=='__main__':
    arg=argparse.ArgumentParser()
    arg.add_argument('--port',type=int,default=0)
    with make_server(arg.parse_args().port) as server:
        print(f'http://127.0.0.1:{server.server_port}',flush=True)
        server.serve_forever()
