#!/usr/bin/env python3
"""
Hedz local server.
Run: python serve.py
Then open: http://localhost:8080
Listings are baked into index.html by update_listings.py (scheduled daily).
"""
import os
from http.server import HTTPServer, SimpleHTTPRequestHandler

PORT = 8080

class HedzHandler(SimpleHTTPRequestHandler):
    def log_message(self, fmt, *args):
        pass

if __name__ == '__main__':
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    print(f'Hedz running at http://localhost:{PORT}  (Ctrl+C to stop)')
    HTTPServer(('', PORT), HedzHandler).serve_forever()
