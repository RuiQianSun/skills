"""Build single-file, offline HTML versions of every demo in manim-demo/.

Usage: python build_standalone.py <path to d3.min.js v7> [out_dir]

Writes to out_dir (default ./dist):
  embedding-explorer.html, signal-explorer.html, assortment-sell-through.html,
  manim-videos.html, and manim-demos-all.html (all of them as tabs in one file).
Data, videos, posters and d3 are embedded. The dashboards run on dash-shim.js,
a small stand-in for the Claude dashboard runtime. Fonts load from Google Fonts
when online and fall back to system fonts offline.
"""
import base64
import gzip
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
D3 = Path(sys.argv[1]).read_text()
OUT = Path(sys.argv[2]) if len(sys.argv) > 2 else HERE / "dist"
OUT.mkdir(parents=True, exist_ok=True)
SHIM = (HERE / "dash-shim.js").read_text()

HEAD = ('<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n')


def script_json(obj):
    """JSON that is safe inside a <script> element."""
    return json.dumps(obj, separators=(",", ":")).replace("</", "<\\/")


def data_uri(path, mime):
    return f"data:{mime};base64," + base64.b64encode(path.read_bytes()).decode()


def rows(path):
    d = json.loads(path.read_text())
    return d["rows"] if isinstance(d, dict) else d


DASH_TOKENS = """
:root {
  color-scheme: light;
  --color-fg: #1c1d21; --color-fg-muted: #5f6470; --color-bg: #f5f5f3; --color-panel: #ffffff;
  --color-border-line: #e1e1dd; --color-ok: #1f8a5b; --color-warn: #b7791f; --color-bad: #c2413a;
  --font-anthropic-sans: "Inter", system-ui, -apple-system, "Segoe UI", Roboto, sans-serif;
  --font-anthropic-serif: "Source Serif 4", Georgia, "Times New Roman", serif;
  --cds-font-size-caption: 12px; --cds-font-size-body: 14px; --cds-font-size-heading: 16px; --cds-font-size-title: 28px;
  --cds-font-weight-medium: 600;
  --cds-gap-xs: 4px; --cds-gap-sm: 8px; --cds-gap-md: 12px; --cds-gap-lg: 20px; --cds-gap-xl: 32px;
  --cds-pad-xs: 4px; --cds-pad-sm: 8px; --cds-pad-md: 12px; --cds-pad-lg: 16px; --cds-pad-xl: 24px;
  --cds-radius: 8px;
  --cds-chart-muted: #c3c6cc; --cds-chart-grid: #ececea; --cds-chart-axis: #b8bbc1; --cds-chart-reference: #8b9099;
  --cds-chart-status-critical: #c2413a; --cds-text-secondary: #5f6470;
  --cds-surface-popover: #ffffff; --cds-border: #dcdcd8; --cds-shadow-popover: 0 6px 24px rgba(20, 20, 30, .12);
  --cds-dur-slow: 400ms; --cds-ease-out: cubic-bezier(.2, .7, .2, 1);
  --dash-c0: #3b6fd4; --dash-c1: #e07b39; --dash-c2: #2f9e6e; --dash-c3: #9b59c9; --dash-c4: #c49a1c; --dash-c5: #2aa1b8;
}
@media (prefers-color-scheme: dark) {
  :root {
    color-scheme: dark;
    --color-fg: #ebe9e5; --color-fg-muted: #a0a5ae; --color-bg: #16171b; --color-panel: #1f2126;
    --color-border-line: #32353d; --color-ok: #4cc38a; --color-warn: #e0a84a; --color-bad: #ef6b62;
    --cds-chart-muted: #4b4f58; --cds-chart-grid: #2a2d33; --cds-chart-axis: #4a4e57; --cds-chart-reference: #7e848e;
    --cds-chart-status-critical: #ef6b62; --cds-text-secondary: #a0a5ae;
    --cds-surface-popover: #24272d; --cds-border: #3a3e47; --cds-shadow-popover: 0 6px 24px rgba(0, 0, 0, .45);
    --dash-c0: #6f9bff; --dash-c1: #ff9a5c; --dash-c2: #46c79a; --dash-c3: #c48cf0; --dash-c4: #e9c25a; --dash-c5: #5fd0e8;
  }
}
body { margin: 0; background: var(--color-bg); color: var(--color-fg); font-family: var(--font-anthropic-sans); font-size: 14px; line-height: 1.45; }
#dash-root { max-width: 1200px; margin: 0 auto; padding-block: 24px 48px;
  padding-left: max(16px, env(safe-area-inset-left, 0px)); padding-right: max(16px, env(safe-area-inset-right, 0px)); }
.dash-select { appearance: none; -webkit-appearance: none; font: inherit; font-size: 13px; color: var(--color-fg);
  background-color: var(--color-panel); border: 1px solid var(--color-border-line); border-radius: 6px;
  padding: 6px 28px 6px 10px; max-width: 100%;
  background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='10' height='6'%3E%3Cpath d='M1 1l4 4 4-4' fill='none' stroke='%23888' stroke-width='1.5'/%3E%3C/svg%3E");
  background-repeat: no-repeat; background-position: right 10px center; }
.dash-skeleton { position: relative; color: transparent !important; }
.dash-skeleton > * { visibility: hidden; }
.dash-skeleton::after { content: ""; position: absolute; inset: 0; border-radius: 6px; background: var(--color-border-line); opacity: .5; }
.sa-foot { max-width: 1200px; margin: 0 auto 32px; padding-left: max(16px, env(safe-area-inset-left, 0px));
  padding-right: max(16px, env(safe-area-inset-right, 0px)); color: var(--color-fg-muted); font-size: 12px; }
"""

FONTS = ('<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600'
         '&family=Source+Serif+4:opsz,wght@8..60,400;8..60,600&display=swap">\n')


def dashboard(title, page, datasets, params, note):
    return (HEAD + f"<title>{title}</title>\n" + FONTS + f"<style>{DASH_TOKENS}</style>\n</head>\n<body>\n"
            + f"<script>window.__DASH_DATA={script_json(datasets)};window.__DASH_PARAMS={script_json(params)};</script>\n"
            + f"<script>{D3}</script>\n<script>{SHIM}</script>\n"
            + '<div id="dash-root">\n' + page.read_text() + "\n</div>\n"
            + f'<p class="sa-foot">{note}</p>\n<script>dash._start();</script>\n</body>\n</html>\n')


pages = {}

pages["signal-explorer.html"] = dashboard(
    "Signal Explorer",
    ROOT / "dashboard" / "index.html",
    {"daily": rows(ROOT / "dashboard" / "daily.json"), "hourly": rows(ROOT / "dashboard" / "hourly.json")},
    {"region": "", "channel": "", "from": "2026-08-26", "to": "2026-11-24"},
    "Standalone copy. All numbers are synthetic sample data from dashboard/gen_data.py.",
)

pages["assortment-sell-through.html"] = dashboard(
    "Fall Assortment Sell-Through",
    ROOT / "assortment" / "index.html",
    {"assortment": rows(ROOT / "assortment" / "assortment.json")},
    {"cluster": "", "store": "", "category": "", "sku": "", "decision": ""},
    "Standalone copy. All numbers are synthetic sample data from assortment/gen_assortment.py.",
)

# Embedding Explorer: inline the data, clips and posters.
site = ROOT / "embeddings" / "site"
html = (site / "index.html").read_text()
fetch_call = "fetch('projector.json').then((r) => r.json())"
assert fetch_call in html
html = html.replace(fetch_call, "Promise.resolve(window.__PROJECTOR)")
for clip in sorted((site / "clips").glob("*.mp4")):
    html = html.replace(f'src="clips/{clip.name}"', f'src="{data_uri(clip, "video/mp4")}"')
    poster = clip.with_suffix(".jpg")
    html = html.replace(f'poster="clips/{poster.name}"', f'poster="{data_uri(poster, "image/jpeg")}"')
assert "clips/" not in html
projector = json.loads((site / "projector.json").read_text())
pages["embedding-explorer.html"] = (HEAD + f"<script>window.__PROJECTOR={script_json(projector)};</script>\n"
                                    + html + "\n</html>\n")

# Manim Community videos.
VIDEOS = [
    ("OddSquares.mp4", "Adding odd numbers makes squares",
     "A visual proof that 1 + 3 + 5 + ... + (2n − 1) = n², built one L-shaped layer at a time."),
    ("DataStory.mp4", "A year of three series",
     "A line chart drawn month by month with a live legend, which then turns into a ranked bar chart. Sample data."),
    ("Surface3D.mp4", "A rippling surface in 3D",
     "z = 1.4 sin(1.6r − t) / (1 + r/2), with the camera circling and then looking down from above."),
]
cards = "\n".join(
    f'<figure><video src="{data_uri(ROOT / f, "video/mp4")}" controls muted playsinline preload="metadata"></video>'
    f"<figcaption><b>{t}</b><span>{d}</span></figcaption></figure>"
    for f, t, d in VIDEOS)
pages["manim-videos.html"] = HEAD + """<title>Manim Video Demos</title>
""" + FONTS + """<style>
:root { color-scheme: light; --bg: #f5f5f3; --panel: #ffffff; --fg: #1c1d21; --muted: #5f6470; --line: #e1e1dd; }
@media (prefers-color-scheme: dark) { :root { color-scheme: dark; --bg: #16171b; --panel: #1f2126; --fg: #ebe9e5; --muted: #a0a5ae; --line: #32353d; } }
body { margin: 0; background: var(--bg); color: var(--fg); font-family: "Inter", system-ui, sans-serif; line-height: 1.5; }
main { max-width: 1100px; margin: 0 auto; padding-block: 28px 48px; padding-left: max(16px, env(safe-area-inset-left, 0px)); padding-right: max(16px, env(safe-area-inset-right, 0px)); display: grid; gap: 20px; }
h1 { font-family: "Source Serif 4", Georgia, serif; font-weight: 600; margin: 0; font-size: clamp(28px, 5vw, 40px); }
p { margin: 0; color: var(--muted); max-width: 68ch; }
.grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 320px), 1fr)); gap: 18px; }
figure { margin: 0; background: var(--panel); border: 1px solid var(--line); border-radius: 10px; overflow: hidden; display: grid; }
video { width: 100%; aspect-ratio: 16 / 9; background: #000; display: block; }
figcaption { padding: 12px 14px; display: grid; gap: 4px; font-size: 14px; }
figcaption span { color: var(--muted); font-size: 13px; }
</style>
</head>
<body>
<main>
<h1>Manim video demos</h1>
<p>Rendered with Manim Community, the community edition of 3Blue1Brown's animation library. The scene scripts are odd_squares.py and data_and_3d.py.</p>
<div class="grid">
""" + cards + """
</div>
</main>
</body>
</html>
"""

for name, text in pages.items():
    (OUT / name).write_text(text)

# Everything in one file: each page is gzipped, base64-encoded and opened in its own frame on demand.
TABS = [
    ("embed", "Embedding Explorer", "embedding-explorer.html"),
    ("assort", "Assortment Sell-Through", "assortment-sell-through.html"),
    ("signal", "Signal Explorer", "signal-explorer.html"),
    ("videos", "Manim videos", "manim-videos.html"),
]
payloads = "\n".join(
    f'<script type="application/octet-stream" id="page-{key}">'
    f'{base64.b64encode(gzip.compress(pages[file].encode(), compresslevel=9)).decode()}</script>'
    for key, _, file in TABS)
buttons = "\n".join(
    f'<button type="button" role="tab" id="tab-{key}" data-page="{key}" aria-selected="{"true" if i == 0 else "false"}">{label}</button>'
    for i, (key, label, _) in enumerate(TABS))
ALL = HEAD + """<title>Manim and Data Demos</title>
<style>
:root { color-scheme: light; --bg: #f5f5f3; --panel: #ffffff; --fg: #1c1d21; --muted: #5f6470; --line: #e1e1dd; --accent: #1c1d21; --accent-ink: #ffffff; }
@media (prefers-color-scheme: dark) { :root { color-scheme: dark; --bg: #16171b; --panel: #1f2126; --fg: #ebe9e5; --muted: #a0a5ae; --line: #32353d; --accent: #f2c94c; --accent-ink: #1b1a14; } }
html, body { height: 100%; margin: 0; }
body { display: flex; flex-direction: column; background: var(--bg); color: var(--fg); font-family: system-ui, -apple-system, "Segoe UI", sans-serif; }
header { display: flex; flex-wrap: wrap; align-items: center; gap: 8px 16px; padding-block: 10px; padding-left: max(16px, env(safe-area-inset-left, 0px)); padding-right: max(16px, env(safe-area-inset-right, 0px)); border-bottom: 1px solid var(--line); background: var(--panel); }
header b { font-size: 15px; }
nav { display: flex; flex-wrap: wrap; gap: 6px; }
nav button { font: inherit; font-size: 13px; color: var(--fg); background: transparent; border: 1px solid var(--line); border-radius: 999px; padding: 5px 12px; cursor: pointer; }
nav button[aria-selected="true"] { background: var(--accent); color: var(--accent-ink); border-color: var(--accent); }
nav button:focus-visible { outline: 2px solid var(--fg); outline-offset: 2px; }
.frames { flex: 1; position: relative; min-height: 0; }
.frames iframe { position: absolute; inset: 0; width: 100%; height: 100%; border: 0; background: var(--bg); }
.status { position: absolute; inset: 0; display: grid; place-items: center; color: var(--muted); font-size: 14px; padding: 16px; text-align: center; }
</style>
</head>
<body>
<header>
<b>Manim and data demos</b>
<nav role="tablist" aria-label="Demos">
""" + buttons + """
</nav>
</header>
<div class="frames" id="frames"><p class="status" id="status">Opening…</p></div>
""" + payloads + """
<script>
(() => {
  const frames = document.getElementById('frames');
  const status = document.getElementById('status');
  const opened = {};
  async function pageUrl(key) {
    const b64 = document.getElementById('page-' + key).textContent.trim();
    const bytes = Uint8Array.from(atob(b64), (c) => c.charCodeAt(0));
    const stream = new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'));
    const html = await new Response(stream).text();
    return URL.createObjectURL(new Blob([html], { type: 'text/html' }));
  }
  async function show(key) {
    document.querySelectorAll('[data-page]').forEach((b) => b.setAttribute('aria-selected', String(b.dataset.page === key)));
    Object.entries(opened).forEach(([k, f]) => { f.hidden = k !== key; });
    if (opened[key]) return;
    status.hidden = false;
    status.textContent = 'Opening…';
    try {
      const f = document.createElement('iframe');
      f.title = document.getElementById('tab-' + key).textContent;
      f.src = await pageUrl(key);
      opened[key] = f;
      frames.append(f);
      Object.entries(opened).forEach(([k, fr]) => { fr.hidden = k !== key; });
      status.hidden = true;
    } catch (e) {
      status.textContent = 'This browser could not open the page (it needs a 2023 or later version of Chrome, Edge, Firefox or Safari).';
    }
  }
  document.querySelectorAll('[data-page]').forEach((b) => b.addEventListener('click', () => show(b.dataset.page)));
  show('embed');
})();
</script>
</body>
</html>
"""
(OUT / "manim-demos-all.html").write_text(ALL)

for f in sorted(OUT.glob("*.html")):
    print(f"{f.stat().st_size / 1e6:6.2f} MB  {f.name}")
