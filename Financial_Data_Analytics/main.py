"""Run the analysis in the terminal, or start the website locally.

    python main.py          print a summary
    python main.py serve    open the dashboard at http://localhost:8000
"""
import json
import os
import sys
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit

from src.report import build_report

ROOT = os.path.dirname(os.path.abspath(__file__))


class LocalServer(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=ROOT, **kwargs)

    def do_GET(self):
        # Accept /api/analyze with or without a trailing slash or query string.
        request_path = urlsplit(self.path).path.rstrip("/")
        print(f"GET {self.path} -> {request_path}")

        if request_path == "/api/analyze":
            try:
                payload = build_report(ROOT)
                body = json.dumps(payload).encode("utf-8")
                self.send_response(200)
            except Exception as error:
                body = json.dumps({"error": str(error)}).encode("utf-8")
                self.send_response(500)

            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)
            return

        super().do_GET()


def print_summary():
    report = build_report(ROOT)
    print(report["meta"]["data_kind"])
    print("Cleaning:", report["cleaning"], "\n")
    print(f"{'Asset':<6}{'Mean':>9}{'Total %':>10}{'Vol/day %':>11}{'Drawdown %':>12}  Risk")
    for ticker, asset in report["assets"].items():
        m = asset["metrics"]
        print(f"{ticker:<6}{asset['stats']['mean']:>9}{m['total_return']:>10}"
              f"{m['volatility_daily']:>11}{m['max_drawdown']:>12}  {m['risk']}")
    print("\nInsights:")
    for line in report["insights"]:
        print(" -", line)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "serve":
        print("Dashboard running at http://localhost:8000  (Ctrl+C to stop)")
        ThreadingHTTPServer(("", 8000), LocalServer).serve_forever()
    else:
        print_summary()
