"""
See Ahead — Setup Form Server
Serves the interactive setup form and writes situation files on submit.
"""

import json
import os
from pathlib import Path
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import parse_qs, urlparse

BASE_DIR = Path(__file__).parent.parent
SITUATIONS_DIR = BASE_DIR / "situations"
ENV_FILE = BASE_DIR / ".env"

class FormHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass  # Suppress noisy logs

    def do_GET(self):
        if self.path == "/" or self.path == "/index.html":
            self.serve_file(Path(__file__).parent / "index.html", "text/html")
        elif self.path == "/map" or self.path == "/map.html":
            self.serve_file(BASE_DIR / "see-ahead-map.html", "text/html")
        elif self.path == "/status":
            self.send_json({"status": "ok"})
        else:
            self.send_response(404)
            self.end_headers()

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(length).decode("utf-8")
        data = json.loads(body)

        action = data.get("action")

        if action == "save_env":
            self.handle_save_env(data)
        elif action == "save_situation":
            self.handle_save_situation(data)
        elif action == "load_existing":
            self.handle_load_existing(data)
        else:
            self.send_json({"error": "Unknown action"}, 400)

    def handle_save_env(self, data):
        lines = [
            f"TELEGRAM_BOT_TOKEN={data.get('telegram_token', '')}",
            f"ANTHROPIC_API_KEY={data.get('anthropic_key', '')}",
            f"LAURENCE_TELEGRAM_ID={data.get('telegram_id', '')}",
        ]
        ENV_FILE.write_text("\n".join(lines) + "\n", encoding="utf-8")
        self.send_json({"ok": True, "message": ".env saved"})

    def handle_save_situation(self, data):
        SITUATIONS_DIR.mkdir(parents=True, exist_ok=True)
        situation_type = data.get("type", "situation")
        filename = data.get("filename", situation_type.replace(" ", "-").lower())
        if not filename.endswith(".md"):
            filename += ".md"

        content = self.build_situation_md(data)
        path = SITUATIONS_DIR / filename
        path.write_text(content, encoding="utf-8")
        self.send_json({"ok": True, "message": f"Saved to situations/{filename}", "filename": filename})

    def handle_load_existing(self, data):
        files = []
        if SITUATIONS_DIR.exists():
            for f in sorted(SITUATIONS_DIR.glob("*.md")):
                if not f.name.startswith("example-"):
                    files.append({
                        "filename": f.name,
                        "content": f.read_text(encoding="utf-8")
                    })
        env_data = {}
        if ENV_FILE.exists():
            for line in ENV_FILE.read_text().splitlines():
                if "=" in line:
                    k, v = line.split("=", 1)
                    env_data[k.strip()] = v.strip()
        self.send_json({"files": files, "env": env_data})

    def build_situation_md(self, data):
        t = data.get("type", "Situation")
        lines = [
            f"# {t}\n",
            f"**Status:** {data.get('status', 'Active')}",
            f"**Next key date:** {data.get('next_date', 'TBC')}",
            f"**Parties involved:** {data.get('parties', 'TBC')}\n",
            "## Laurence's Position",
            f"- What he's entitled to: {data.get('entitled_to', '')}",
            f"- What's been agreed previously: {data.get('previously_agreed', '')}",
            f"- What he's asking for: {data.get('asking_for', '')}\n",
            "## Known Pressure Tactics From Other Side",
        ]
        for tactic in data.get("pressure_tactics", []):
            if tactic.strip():
                lines.append(f"- {tactic.strip()}")
        lines.append("\n## Previous Patterns (Where Laurence Got Caught Out)")
        for pattern in data.get("caught_out_patterns", []):
            if pattern.strip():
                lines.append(f"- {pattern.strip()}")
        lines.append("\n## Emergency Responses Pre-Loaded")
        for resp in data.get("emergency_responses", []):
            if resp.get("trigger", "").strip() and resp.get("response", "").strip():
                lines.append(f'- If {resp["trigger"].strip()}: "{resp["response"].strip()}"')
        lines.append("\n## Additional Notes")
        lines.append(data.get("notes", ""))
        return "\n".join(lines)

    def serve_file(self, path, content_type):
        if path.exists():
            content = path.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", len(content))
            self.end_headers()
            self.wfile.write(content)
        else:
            self.send_response(404)
            self.end_headers()

    def send_json(self, data, code=200):
        body = json.dumps(data).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", len(body))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()


if __name__ == "__main__":
    port = 7331
    server = HTTPServer(("localhost", port), FormHandler)
    print(f"See Ahead setup form running at http://localhost:{port}")
    server.serve_forever()
