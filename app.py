import json
import webbrowser
import sys
from pathlib import Path
from http.server import BaseHTTPRequestHandler, HTTPServer
from dataclasses import asdict
from engine import solve

ROOT = Path(__file__).parent


class Handler(BaseHTTPRequestHandler):
    def send(self, data, mime='application/json', status=200):
        raw = data.encode()
        self.send_response(status)
        self.send_header('Content-Type', mime+'; charset=utf-8')
        self.send_header('Content-Length', str(len(raw)))
        self.send_header('X-Frame-Options','DENY')
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        if self.path in ('/', '/example'):
            name = 'index.html' if self.path == '/' else 'example.txt'
            self.send((ROOT/name).read_text(encoding='utf8'),
                      'text/html' if name.endswith('html') else 'text/plain')
        else:
            self.send_error(404)

    def do_POST(self):
        if self.path != '/solve' or self.headers.get('Content-Type') != 'application/json':
            return self.send_error(400)
        try:
            n = int(self.headers.get('Content-Length', 0))
            if not 0 < n <= 40000:
                raise ValueError("数据长度异常")
            data = json.loads(self.rfile.read(n))
            if not isinstance(data,dict) or not isinstance(data.get('source'),str) or any(
                    type(data.get(k)) is not int for k in ('low','high','daily','penalty')):
                raise ValueError("请填写整数参数")
            self.send(json.dumps(solve(**data), default=asdict))
        except (ValueError,TypeError,RecursionError) as e:
            self.send(json.dumps({'error':str(e)}),status=400)


if __name__ == '__main__':
    with HTTPServer(('127.0.0.1', 0), Handler) as server:
        url = f'http://127.0.0.1:{server.server_port}/'
        print(url,flush=True)
        if '--quiet' not in sys.argv:
            webbrowser.open(url)
        server.serve_forever()

