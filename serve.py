#!/usr/bin/env python3
"""
Wiksta Landing Page Server — systemd-ready wrapper.

Runs a simple HTTP server with security headers and health check.
"""
import http.server
import json
import os
from datetime import datetime, timezone

SERVE_DIR = os.path.dirname(os.path.abspath(__file__))


class WikstaHandler(http.server.SimpleHTTPRequestHandler):
    """Custom handler with security headers and health check."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=SERVE_DIR, **kwargs)

    def end_headers(self):
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.send_header('X-Frame-Options', 'SAMEORIGIN')
        self.send_header('X-XSS-Protection', '1; mode=block')
        self.send_header('Referrer-Policy', 'strict-origin-when-cross-origin')
        super().end_headers()

    def do_GET(self):
        path = self.path.split('?')[0].split('#')[0]
        if path == '/health':
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            response = json.dumps({
                'status': 'ok',
                'service': 'wiksta-landing',
                'timestamp': datetime.now(timezone.utc).isoformat(),
            })
            self.wfile.write(response.encode())
            return
        super().do_GET()

    def do_HEAD(self):
        path = self.path.split('?')[0].split('#')[0]
        if path == '/health':
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            return
        super().do_HEAD()

    def log_message(self, format, *args):
        timestamp = datetime.now(timezone.utc).isoformat()
        print(f"[{timestamp}] {self.address_string()} - {format % args}", flush=True)


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description='Wiksta Landing Page Server')
    parser.add_argument('--port', type=int, default=8085)
    parser.add_argument('--bind', type=str, default='0.0.0.0')
    args = parser.parse_args()

    server = http.server.HTTPServer((args.bind, args.port), WikstaHandler)
    print(f"Wiksta Landing Page Server starting on {args.bind}:{args.port}", flush=True)
    print(f"Serving files from: {SERVE_DIR}", flush=True)
    print(f"Health check: http://{args.bind}:{args.port}/health", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down server...")
        server.shutdown()