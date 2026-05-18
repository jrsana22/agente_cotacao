from http.server import HTTPServer, BaseHTTPRequestHandler
from socketserver import ThreadingMixIn
import subprocess

class ThreadedHTTPServer(ThreadingMixIn, HTTPServer):
    daemon_threads = True

class Handler(BaseHTTPRequestHandler):
    def handle_request(self, method):
        auth = self.headers.get('Authorization', '')
        path = self.path
        n = int(self.headers.get('Content-Length', 0))
        body = self.rfile.read(n).decode() if n else ''

        if path == '/':
            url = 'https://apiv2.apvs.vc/api/proposals/init'
        elif path.startswith('/fipe/'):
            url = f'https://apiv2.apvs.vc/api/tscorp/fipe-for-plate/{path[6:]}'
        elif path.startswith('/step1/'):
            url = f'https://apiv2.apvs.vc/api/proposals/step1/{path[7:]}/code-fipe'
        elif path.startswith('/api/'):
            url = f'https://apiv2.apvs.vc{path}'
        else:
            self.send_response(404); self.end_headers(); return

        cmd = ['curl', '-s', '-X', method, url, '-H', f'Authorization: {auth}']
        if body:
            cmd += ['-d', body]
        r = subprocess.run(cmd, capture_output=True, text=True)
        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.end_headers()
        self.wfile.write(r.stdout.encode())

    def do_GET(self): self.handle_request('GET')
    def do_POST(self): self.handle_request('POST')
    def log_message(self, *args): pass

ThreadedHTTPServer(('0.0.0.0', 9876), Handler).serve_forever()
