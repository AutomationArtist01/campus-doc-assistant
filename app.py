"""
A small browser page for the assistant. Uses only Python's standard library.

    python app.py      then open http://localhost:8000
"""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from rag import LLM_MODEL, PDF_PATH, RETRIEVAL, Index, answer

index = Index.load()

PAGE = """<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Campus Document Assistant</title>
<style>
  /* Look modelled on reducate.ai: white page, soft blue glow, navy headings, blue gradient accents, pill buttons. */
  :root { --navy:#05214a; --ink:#1f2937; --muted:#5b6b85; --sky:#369fff; --blue:#1664d8; --cyan:#34c4ff; --line:#e3e9f2;
          --grad:linear-gradient(135deg,var(--cyan) 0%,var(--blue) 50%,var(--sky) 100%); --btn:linear-gradient(90deg,var(--navy) 0%,var(--sky) 100%); }
  * { box-sizing:border-box }
  body { margin:0; font:16px/1.55 ui-sans-serif,system-ui,-apple-system,"Segoe UI",sans-serif; color:var(--ink); min-height:100vh;
         background:radial-gradient(circle at 50% 0%,rgba(54,159,255,.28),transparent 55%) no-repeat,
                    radial-gradient(rgba(22,100,216,.08) 1px,transparent 1px) 0 0/28px 28px,
                    linear-gradient(#fff,#f9fafb); }
  header { max-width:980px; margin:0 auto; padding:18px 24px; display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:10px }
  .brand { font-weight:800; letter-spacing:.06em; font-size:15px; background:var(--grad); -webkit-background-clip:text; background-clip:text; color:transparent }
  .pill { background:var(--btn); color:#fff; border-radius:999px; padding:8px 18px; font-size:13px; font-weight:600; box-shadow:0 6px 18px rgba(22,100,216,.25) }
  main { max-width:980px; margin:0 auto; padding:28px 24px 60px }
  h1 { font-size:clamp(32px,5vw,52px); line-height:1.08; letter-spacing:-.02em; font-weight:700; color:var(--navy); margin:18px 0 6px; max-width:760px }
  .kicker { font-size:clamp(18px,2.6vw,28px); font-weight:800; letter-spacing:-.02em; text-transform:uppercase; margin:0 0 12px;
            background:var(--grad); -webkit-background-clip:text; background-clip:text; color:transparent }
  p.sub { margin:0 0 20px; color:var(--muted); font-size:18px; max-width:640px }
  .stats { display:flex; flex-wrap:wrap; gap:28px; margin:0 0 26px }
  .stats b { display:block; font-size:28px; font-weight:700; background:var(--grad); -webkit-background-clip:text; background-clip:text; color:transparent }
  .stats span { font-size:13px; color:var(--muted) }
  form { display:flex; gap:10px; background:#fff; border:1px solid var(--line); border-radius:999px; padding:6px; box-shadow:0 10px 30px rgba(5,33,74,.08) }
  input { flex:1; min-width:0; padding:12px 18px; font-size:16px; border:0; outline:0; background:transparent; color:var(--ink) }
  button { padding:12px 26px; font-size:15px; font-weight:600; border:0; border-radius:999px; background:var(--btn); color:#fff; cursor:pointer }
  button:disabled { opacity:.5 }
  .tries { margin:14px 0 26px; display:flex; flex-wrap:wrap; gap:8px }
  .tries a { font-size:12px; background:rgba(255,255,255,.8); border:1px solid var(--line); border-radius:999px; padding:4px 12px; cursor:pointer; color:#3d5273 }
  .tries a:hover { border-color:var(--sky); color:var(--blue) }
  .answer { background:#fff; border:1px solid var(--line); border-left:4px solid var(--blue); padding:18px 20px; border-radius:16px; white-space:pre-wrap;
            font-size:17px; color:var(--navy); box-shadow:0 10px 30px rgba(5,33,74,.06) }
  .answer.none { border-left-color:#f2b705 }
  .meta { font-size:13px; color:var(--muted); margin:10px 2px 16px }
  .passage { background:rgba(255,255,255,.85); border:1px solid var(--line); border-radius:16px; padding:12px 16px; margin:10px 0; font-size:14px }
  .passage.cited { border-color:var(--sky); box-shadow:0 0 0 3px rgba(54,159,255,.18) }
  .passage a { font-weight:600; color:var(--blue); text-decoration:none }
  .passage pre { white-space:pre-wrap; margin:8px 0 0; font:13px/1.5 ui-monospace,Menlo,monospace; color:#3d4a5f; max-height:150px; overflow:auto }
  .tag { font-size:11px; font-weight:600; background:var(--btn); color:#fff; border-radius:999px; padding:2px 10px; margin-left:8px }
</style></head><body>
<header><span class="brand">CAMPUS DOCUMENT ASSISTANT</span><span class="pill">Running on this laptop &middot; __MODEL__ &middot; no internet needed</span></header>
<main>
  <h1>Ask the AICTE AI &amp; Data Science curriculum</h1>
  <p class="kicker">On device. Private. Cited.</p>
  <p class="sub">Every answer shows the page it came from. Nothing you type leaves this machine.</p>
  <div class="stats"><div><b>157</b><span>pages indexed</span></div><div><b>~1 s</b><span>per answer</span></div><div><b>2.9 GB</b><span>memory</span></div><div><b>0</b><span>cloud calls</span></div></div>
  <form id="f"><input id="q" placeholder="Type a question" autofocus><button id="b">Ask</button></form>
  <div class="tries" id="tries"></div>
  <div id="out"></div>
</main>
<script>
const tries = ["How many total credits is the programme?", "What is the pass mark in a theory course?",
  "Which two text books are prescribed for the Machine Learning course PC208?", "How long is the induction programme?", "What is the hostel fee?"];
const $ = id => document.getElementById(id);
tries.forEach(t => { const a = document.createElement("a"); a.textContent = t; a.onclick = () => { $("q").value = t; ask(); }; $("tries").append(a); });
$("f").onsubmit = e => { e.preventDefault(); ask(); };
async function ask() {
  const q = $("q").value.trim(); if (!q) return;
  $("b").disabled = true; $("out").textContent = "Thinking on this laptop...";
  const r = await (await fetch("/ask", {method:"POST", body: JSON.stringify({question:q})})).json();
  $("b").disabled = false; $("out").textContent = "";
  const a = document.createElement("div"); a.className = "answer" + (r.refused ? " none" : ""); a.textContent = r.answer;
  const m = document.createElement("div"); m.className = "meta";
  m.textContent = `Answered in ${r.total_seconds} s (search ${r.retrieve_seconds} s, writing ${r.generate_seconds} s). Passages the assistant read:`;
  $("out").append(a, m);
  r.passages.forEach(p => {
    const d = document.createElement("div"); const cited = r.cited_pages.some(n => n >= p.page && n <= p.page_end);
    d.className = "passage" + (cited ? " cited" : "");
    const link = document.createElement("a"); link.href = "/doc.pdf#page=" + p.page; link.target = "_blank"; link.textContent = "Page " + p.page + (p.page_end > p.page ? "-" + p.page_end : "") + " (open PDF)";
    d.append(link);
    if (cited) { const t = document.createElement("span"); t.className = "tag"; t.textContent = "cited"; d.append(t); }
    const pre = document.createElement("pre"); pre.textContent = p.text; d.append(pre); $("out").append(d);
  });
}
</script></body></html>""".replace("__MODEL__", LLM_MODEL)


class Handler(BaseHTTPRequestHandler):
    def _send(self, body, content_type):
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path.startswith("/doc.pdf"):
            self._send(PDF_PATH.read_bytes(), "application/pdf")
        else:
            self._send(PAGE.encode(), "text/html; charset=utf-8")

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        question = json.loads(self.rfile.read(length))["question"]
        self._send(json.dumps(answer(index, question)).encode(), "application/json")

    def log_message(self, *args):  # keep the terminal quiet
        pass


if __name__ == "__main__":
    print(f"Model {LLM_MODEL}, retrieval {RETRIEVAL}. Open http://localhost:8000  (Ctrl+C to stop)")
    # Bound to 127.0.0.1 so the page is reachable from this laptop only.
    ThreadingHTTPServer(("127.0.0.1", 8000), Handler).serve_forever()
