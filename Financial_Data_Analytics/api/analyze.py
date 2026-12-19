"""Vercel serverless function: GET /api/analyze returns the analysis as JSON."""
import json
import os
import sys
from http.server import BaseHTTPRequestHandler

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from src.report import build_report  # noqa: E402


class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        try:
            body, status = json.dumps(build_report(ROOT)), 200
        except Exception as error:
            body, status = json.dumps({"error": str(error)}), 500
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Cache-Control", "s-maxage=3600")
        self.end_headers()
        self.wfile.write(body.encode())
