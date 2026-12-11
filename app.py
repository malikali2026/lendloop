from http.server import HTTPServer, BaseHTTPRequestHandler
import urllib.parse, json

tools = [
    {"id": 1, "name": "Bosch Cordless Drill", "category": "Power Tools", "owner": "Ahmed M.", "neighborhood": "Al-Mansoura", "status": "Available"},
    {"id": 2, "name": "6ft Aluminum Ladder", "category": "Ladders", "owner": "Sara K.", "neighborhood": "Shaykh Uthman", "status": "Available"},
    {"id": 3, "name": "Pressure Washer", "category": "Cleaning", "owner": "Omar H.", "neighborhood": "Khormaksar", "status": "Borrowed"}
]

HTML_PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>LendLoop - Neighborhood Tool Sharing</title>
<style>
  body { font-family: system-ui, sans-serif; background: #f4f7f6; margin: 0; padding: 20px; color: #222; }
  .container { max-width: 800px; margin: auto; }
  header { background: #10b981; color: white; padding: 20px; border-radius: 12px; margin-bottom: 20px; }
  h1 { margin: 0; font-size: 24px; }
  .card { background: white; padding: 16px; border-radius: 10px; margin-bottom: 12px; box-shadow: 0 2px 6px rgba(0,0,0,0.06); display: flex; justify-content: space-between; align-items: center; }
  .badge { padding: 4px 10px; border-radius: 20px; font-size: 12px; font-weight: bold; }
  .avail { background: #d1fae5; color: #065f46; }
  .borr { background: #fee2e2; color: #991b1b; }
  button { background: #10b981; color: white; border: none; padding: 8px 14px; border-radius: 6px; cursor: pointer; font-weight: bold; }
  button:disabled { background: #ccc; cursor: not-allowed; }
  form { background: white; padding: 16px; border-radius: 10px; margin-bottom: 20px; display: grid; gap: 10px; }
  input, select { padding: 10px; border: 1px solid #ddd; border-radius: 6px; }
</style>
</head>
<body>
<div class="container">
  <header>
    <h1>🛠️ LendLoop</h1>
    <p>Borrow and share tools with your neighbors effortlessly.</p>
  </header>

  <form method="POST" action="/add">
    <strong>+ List a Tool to Share</strong>
    <input name="name" placeholder="Tool Name (e.g., Soldering Iron)" required>
    <input name="category" placeholder="Category (e.g., Electronics, Garden)" required>
    <input name="owner" placeholder="Your Name" required>
    <input name="neighborhood" placeholder="Neighborhood" required>
    <button type="submit">Add Tool</button>
  </form>

  <div id="list">__TOOLS_HTML__</div>
</div>
</body>
</html>"""

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        cards = ""
        for t in tools:
            is_avail = t["status"] == "Available"
            badge = f'<span class="badge {"avail" if is_avail else "borr"}">{t["status"]}</span>'
            btn = f'<form style="display:inline;margin:0;padding:0" method="POST" action="/borrow?id={t["id"]}"><button {"" if is_avail else "disabled"}>Borrow</button></form>'
            cards += f'<div class="card"><div><strong>{t["name"]}</strong> <small>({t["category"]})</small><br><small>Owner: {t["owner"]} • {t["neighborhood"]}</small><br>{badge}</div><div>{btn}</div></div>'
        page = HTML_PAGE.replace("__TOOLS_HTML__", cards)
        self.send_response(200)
        self.send_header("Content-type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(page.encode("utf-8"))

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(length).decode("utf-8")
        if self.path == "/add":
            params = urllib.parse.parse_qs(body)
            tools.append({
                "id": len(tools) + 1,
                "name": params.get("name", [""])[0],
                "category": params.get("category", [""])[0],
                "owner": params.get("owner", [""])[0],
                "neighborhood": params.get("neighborhood", [""])[0],
                "status": "Available"
            })
        elif self.path.startswith("/borrow"):
            tid = int(urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query).get("id", [0])[0])
            for t in tools:
                if t["id"] == tid:
                    t["status"] = "Borrowed"
        self.send_response(303)
        self.send_header("Location", "/")
        self.end_headers()

print("Server running! Open browser at: http://localhost:8080")
HTTPServer(("0.0.0.0", 8080), Handler).serve_forever()
