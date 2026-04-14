"""
Live training monitor — lightweight HTTP server on port 5050.
Reads /tmp/cvnet_complex_train.log and serves a dashboard that
auto-refreshes every 5 seconds.

Run:  python training/monitor_server.py
"""
from __future__ import annotations

import re
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

LOG_FILES = {
    "complex": "/tmp/cvnet_complex_train.log",
    "real":    "/tmp/cvnet_real_train.log",
}
PORT = 5050


# ---------------------------------------------------------------------------
# Log parser
# ---------------------------------------------------------------------------

def parse_log(log_path: str) -> dict:
    p = Path(log_path)
    if not p.exists():
        return {"exists": False, "epochs": [], "current": None}

    text = p.read_text(errors="replace")
    # Normalise CR (tqdm overwrites)
    lines = text.replace("\r", "\n").splitlines()

    # Completed epoch summary lines, e.g.:
    # Epoch   3/100  lr=9.98e-04  train_loss=2.1234  train_acc=0.213  val_loss=2.0000  val_acc=0.231  [3610.2s] ✓ best
    epoch_re = re.compile(
        r"Epoch\s+(\d+)/(\d+)"
        r".*?lr=([\d.e+\-]+)"
        r".*?train_loss=([\d.]+)"
        r".*?train_acc=([\d.]+)"
        r"(?:.*?val_loss=([\d.]+))?"
        r"(?:.*?val_acc=([\d.]+))?"
        r"(?:.*?\[([\d.]+)s\])?"
        r"(.*?best)?"
    )
    epochs = []
    for ln in lines:
        m = epoch_re.search(ln)
        if m:
            epochs.append({
                "epoch":      int(m.group(1)),
                "total":      int(m.group(2)),
                "lr":         float(m.group(3)),
                "train_loss": float(m.group(4)),
                "train_acc":  float(m.group(5)),
                "val_loss":   float(m.group(6)) if m.group(6) else None,
                "val_acc":    float(m.group(7)) if m.group(7) else None,
                "elapsed_s":  float(m.group(8)) if m.group(8) else None,
                "is_best":    bool(m.group(9)),
            })

    # Current in-progress batch: last tqdm line with acc= loss=
    # tqdm format: "Epoch   1 [train]:   7%|▋  | 564/7985 [29:51<4:03:42, 1.97s/it, acc=0.165, loss=2.5992]"
    # acc= and loss= are INSIDE the trailing [...] bracket, so we match the whole bracket content.
    batch_re = re.compile(
        r"Epoch\s+(\d+)\s+\[train\].*?\|\s*(\d+)/(\d+)\s+\[([^\]]*)\]"
    )
    acc_re  = re.compile(r"acc=([\d.]+)")
    loss_re = re.compile(r"loss=([\d.]+)")

    current = None
    for ln in reversed(lines):
        m = batch_re.search(ln)
        if m:
            bracket = m.group(4)  # "29:51<4:03:42, 1.97s/it, acc=0.165, loss=2.5992"
            ma = acc_re.search(bracket)
            ml = loss_re.search(bracket)
            if not (ma and ml):
                continue  # no metrics yet — keep looking
            parts = bracket.split("<")
            current = {
                "epoch":   int(m.group(1)),
                "batch":   int(m.group(2)),
                "batches": int(m.group(3)),
                "elapsed": parts[0].strip() if parts else "",
                "eta":     parts[1].split(",")[0].strip() if len(parts) > 1 else "",
                "acc":     float(ma.group(1)),
                "loss":    float(ml.group(1)),
            }
            break

    # Header line for param count
    param_re = re.compile(r"Parameters:\s+([\d,]+)")
    n_params = None
    for ln in lines:
        m = param_re.search(ln)
        if m:
            n_params = m.group(1)
            break

    return {
        "exists":   True,
        "n_params": n_params,
        "epochs":   epochs,
        "current":  current,
    }


# ---------------------------------------------------------------------------
# HTML template
# ---------------------------------------------------------------------------

HTML = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta http-equiv="refresh" content="5">
<title>CVNet-RF Training Monitor</title>
<style>
  :root {
    --bg: #0f1117; --card: #1a1d27; --border: #2a2d3a;
    --green: #4ade80; --yellow: #fbbf24; --blue: #60a5fa;
    --red: #f87171; --muted: #6b7280; --text: #e2e8f0;
  }
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body { background: var(--bg); color: var(--text); font-family: 'SF Mono', 'Fira Code', monospace; font-size: 13px; padding: 20px; }
  h1 { font-size: 18px; font-weight: 600; color: var(--blue); margin-bottom: 4px; }
  .subtitle { color: var(--muted); font-size: 11px; margin-bottom: 20px; }
  .grid { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }
  .card { background: var(--card); border: 1px solid var(--border); border-radius: 8px; padding: 16px; }
  .card h2 { font-size: 12px; text-transform: uppercase; letter-spacing: .08em; color: var(--muted); margin-bottom: 12px; }
  .stat-row { display: flex; justify-content: space-between; padding: 4px 0; border-bottom: 1px solid var(--border); }
  .stat-row:last-child { border-bottom: none; }
  .stat-label { color: var(--muted); }
  .stat-val { font-weight: 600; }
  .green { color: var(--green); }
  .yellow { color: var(--yellow); }
  .blue { color: var(--blue); }
  .red { color: var(--red); }
  .progress-wrap { margin: 10px 0; }
  .progress-label { display: flex; justify-content: space-between; margin-bottom: 4px; font-size: 11px; color: var(--muted); }
  .progress-bg { background: var(--border); border-radius: 4px; height: 8px; overflow: hidden; }
  .progress-fill { height: 100%; border-radius: 4px; background: linear-gradient(90deg, #3b82f6, #8b5cf6); transition: width .3s; }
  table { width: 100%; border-collapse: collapse; }
  th { text-align: left; color: var(--muted); font-size: 11px; text-transform: uppercase; padding: 4px 6px; border-bottom: 1px solid var(--border); }
  td { padding: 5px 6px; border-bottom: 1px solid #1e2130; font-size: 12px; }
  tr:last-child td { border-bottom: none; }
  .best-badge { background: #166534; color: var(--green); border-radius: 4px; padding: 1px 6px; font-size: 10px; }
  .offline { color: var(--red); font-style: italic; }
  .full-width { grid-column: 1 / -1; }
  .refresh-note { color: var(--muted); font-size: 10px; text-align: right; margin-top: 12px; }
  .acc-bar-wrap { display: flex; align-items: center; gap: 6px; }
  .acc-bar-bg { flex: 1; background: var(--border); border-radius: 3px; height: 6px; overflow: hidden; }
  .acc-bar-fill { height: 100%; border-radius: 3px; background: var(--green); }
</style>
</head>
<body>
<h1>⚡ CVNet-RF Training Monitor</h1>
<div class="subtitle">Auto-refreshes every 5 s &nbsp;·&nbsp; __TS__</div>
<div class="grid">
__CARDS__
</div>
<div class="refresh-note">Page auto-refreshes · last render: __TS__</div>
</body>
</html>
"""


def pct(v):
    return f"{v*100:.2f}%" if v is not None else "—"

def fmt_loss(v):
    return f"{v:.4f}" if v is not None else "—"

def acc_bar(v, max_v=1.0):
    if v is None:
        return ""
    w = min(100, int(v / max_v * 100))
    return (f'<div class="acc-bar-wrap">'
            f'<div class="acc-bar-bg"><div class="acc-bar-fill" style="width:{w}%"></div></div>'
            f'<span>{pct(v)}</span></div>')


def build_card(model: str, data: dict) -> str:
    label = "ComplexCNN" if model == "complex" else "RealCNN (baseline)"
    color = "blue" if model == "complex" else "yellow"

    if not data["exists"]:
        return (f'<div class="card"><h2 class="{color}">{label}</h2>'
                f'<p class="offline">Log not found — training not started.</p></div>')

    cur = data["current"]
    epochs = data["epochs"]
    best = max(epochs, key=lambda e: e["val_acc"] or 0, default=None) if epochs else None

    # Progress bar
    progress_html = ""
    status_rows = ""
    if cur:
        ep = cur["epoch"]
        done = cur["batch"]
        total = cur["batches"]
        frac = done / total if total else 0
        pct_done = int(frac * 100)
        progress_html = f"""
<div class="progress-wrap">
  <div class="progress-label">
    <span>Epoch {ep} — batch {done:,}/{total:,} ({pct_done}%)</span>
    <span>ETA {cur['eta']}</span>
  </div>
  <div class="progress-bg"><div class="progress-fill" style="width:{pct_done}%"></div></div>
</div>"""
        status_rows = f"""
<div class="stat-row"><span class="stat-label">Running acc</span>
  <span class="stat-val green">{pct(cur['acc'])}</span></div>
<div class="stat-row"><span class="stat-label">Running loss</span>
  <span class="stat-val">{fmt_loss(cur['loss'])}</span></div>
<div class="stat-row"><span class="stat-label">Elapsed</span>
  <span class="stat-val">{cur['elapsed']}</span></div>"""
    elif not epochs:
        status_rows = '<div class="stat-row"><span class="offline">Initialising…</span></div>'

    params_row = ""
    if data.get("n_params"):
        params_row = f'<div class="stat-row"><span class="stat-label">Parameters</span><span class="stat-val blue">{data["n_params"]}</span></div>'

    best_row = ""
    if best and best.get("val_acc") is not None:
        best_row = f'<div class="stat-row"><span class="stat-label">Best val acc</span><span class="stat-val green">{pct(best["val_acc"])} (epoch {best["epoch"]})</span></div>'

    # Epoch table
    table_html = ""
    if epochs:
        rows = ""
        for e in epochs[-10:]:  # last 10
            badge = '<span class="best-badge">best</span>' if e["is_best"] else ""
            rows += (f"<tr>"
                     f"<td>{e['epoch']}</td>"
                     f"<td>{acc_bar(e['train_acc'])}</td>"
                     f"<td>{acc_bar(e.get('val_acc'))}</td>"
                     f"<td>{fmt_loss(e['train_loss'])}</td>"
                     f"<td>{fmt_loss(e.get('val_loss'))}</td>"
                     f"<td>{e['elapsed_s']:.0f}s</td>"
                     f"<td>{badge}</td>"
                     f"</tr>")
        table_html = f"""
<table>
<tr>
  <th>Ep</th><th>Train acc</th><th>Val acc</th>
  <th>Train loss</th><th>Val loss</th><th>Time</th><th></th>
</tr>
{rows}
</table>"""

    return f"""
<div class="card {'full-width' if epochs else ''}">
  <h2 class="{color}">{label}</h2>
  {params_row}
  {best_row}
  {progress_html}
  {status_rows}
  {table_html}
</div>"""


# ---------------------------------------------------------------------------
# HTTP handler
# ---------------------------------------------------------------------------

class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass  # silence access log

    def do_GET(self):
        if self.path == "/api/status":
            payload = {m: parse_log(p) for m, p in LOG_FILES.items()}
            body = json.dumps(payload).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return

        # Serve dashboard
        from datetime import datetime
        ts = datetime.now().strftime("%H:%M:%S")
        cards = "".join(
            build_card(m, parse_log(p)) for m, p in LOG_FILES.items()
        )
        html = HTML.replace("__CARDS__", cards).replace("__TS__", ts).encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(html)))
        self.end_headers()
        self.wfile.write(html)


if __name__ == "__main__":
    server = HTTPServer(("127.0.0.1", PORT), Handler)
    print(f"Monitor running → http://127.0.0.1:{PORT}")
    server.serve_forever()
