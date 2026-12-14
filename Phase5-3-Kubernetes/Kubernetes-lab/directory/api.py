from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit,parse_qs
import json,os,socket
from pathlib import Path
version=os.getenv('RELEASE','v1')
class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        u=urlsplit(self.path)
        status=200
        mime='application/json'
        data={'version':version,'pod':socket.gethostname()}
        if u.path=='/':
            mime='text/html'
            body=Path('index.html').read_bytes()
        else:
            if u.path=='/search':
                q=parse_qs(u.query).get('q',[''])[0].lower()
                data['matches']=[x for x in ['Mira | Finance','Dev | Sales','Alex | IT'] if q in x.lower()]
                if version=='v2':
                    status=500
                    data={'version':version,'error':'Simulated search failure'}
            elif u.path!='/health':
                status=404
            body=json.dumps(data).encode()
        self.send_response(status)
        self.send_header('Content-Type',mime)
        self.send_header('Cache-Control','no-store')
        self.send_header('Content-Length',str(len(body)))
        self.end_headers()
        self.wfile.write(body)
ThreadingHTTPServer(('0.0.0.0',8080),Handler).serve_forever()
