# -*- coding: utf-8 -*-
"""本地 CORS 供卡服务：供页内 fetch 注入上传。仅绑 127.0.0.1。"""
import argparse, http.server, functools, pathlib

class H(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Cache-Control", "no-store")
        super().end_headers()
    def log_message(self, *a):
        pass

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", required=True)
    ap.add_argument("--port", type=int, default=8765)
    a = ap.parse_args()
    handler = functools.partial(H, directory=str(pathlib.Path(a.dir).resolve()))
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", a.port), handler)
    print("serving", a.dir, "on", a.port, flush=True)
    srv.serve_forever()
