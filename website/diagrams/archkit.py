"""archkit: hand-laid SVG architecture diagrams in the arch-atlas house style.

A figure is a function returning page(title, svg(w, h, body, aria_label)); build() writes <name>.html for each,
and with --png also png/<name>.png: the figure alone, light mode, 2x, via headless Chrome (set CHROME if needed).
Styles are CSS variables, so the HTML follows the reader's light or dark theme. No dependencies.
"""
import html
import itertools
import os
import pathlib
import re
import subprocess
import tempfile

__all__ = ["esc", "tw", "text", "region", "layer", "node", "box", "chip", "nic", "frame", "rounded", "edge", "tag", "cross", "dot", "badge", "cen", "cidr", "legend", "legend_width", "cell", "db_table", "svg", "page", "export_png", "build", "standalone", "qa_shots"]

CSS = """
:root{--page:#f6f8fa;--panel:#fff;--panelline:#e3e8ee;--grid:#eef1f5;
--fg:#1f2328;--muted:#59636e;--node:#fff;--line:#cdd5de;--tagbg:#fff;--zebra:#f6f8fa;--head:#eef1f4;--cen:#eef1f4;
--cust:#9a6700;--deny:#cf222e;--data:#1a7f37;--ctrl:#0969da;--async:#8250df;--gray:#6e7781;
--databg:#e8f4eb;--ctrlbg:#e9f1fc;--midbg:#f1ebfc;--custnode:#fbf2db;--extbg:#f2f4f6;--extline:#98a2ad;
--emphbg:#d5ecdc;--zone:#b6bfc8;--zonebg:#f9fafb;--denybg:#fff4f4;--denyline:#efc2c2;
--shadow:rgba(31,35,40,.07);--onaccent:#fff}
@media (prefers-color-scheme:dark){:root{--page:#121212;--panel:#17181a;--panelline:#2b2d31;--grid:#202226;
--fg:#e8e8ea;--muted:#a0a3aa;--node:#1f2024;--line:#45484f;--tagbg:#17181a;--zebra:#1c1d20;--head:#26282c;--cen:#26282c;
--cust:#d29922;--deny:#f85149;--data:#3fb950;--ctrl:#4493f8;--async:#ab7df8;--gray:#9ba0a8;
--databg:#15281b;--ctrlbg:#12233d;--midbg:#251d3b;--custnode:#2e2614;--extbg:#232529;--extline:#63676f;
--emphbg:#18351f;--zone:#4a4d55;--zonebg:#1b1c1f;--denybg:#2b1618;--denyline:#6b2b2f;
--shadow:rgba(0,0,0,.35);--onaccent:#121212}}
*{box-sizing:border-box}
body{margin:0;background:var(--page);color:var(--fg);font-family:Inter,"PingFang SC",-apple-system,"Microsoft YaHei",system-ui,sans-serif}
main{max-width:1640px;margin:0 auto;padding:16px}
figure{margin:0;background:var(--panel);border:1px solid var(--panelline);border-radius:16px;padding:8px;overflow:hidden}
svg{width:100%;height:auto;display:block}
"""

SVG_STYLE = """
text{font-family:Inter,"PingFang SC",-apple-system,"Microsoft YaHei",system-ui,sans-serif}
.mono{font-family:"JetBrains Mono",ui-monospace,SFMono-Regular,Menlo,monospace}
.region{stroke-width:1.2;stroke-dasharray:6 4}
.r-zone{fill:var(--zonebg);stroke:var(--zone)}.r-zone2{fill:var(--panel);stroke:var(--zone)}
.layer{stroke-width:1.1;stroke-dasharray:5 4}
.rl{font-size:12.5px;font-weight:600;fill:var(--muted)}
.node rect,.box{fill:var(--node);stroke:var(--line);stroke-width:1.2}
.box.strong{stroke:var(--fg);stroke-width:1.3}
.node rect{filter:drop-shadow(0 1px 1.5px var(--shadow))}
.c-data rect{fill:var(--databg);stroke:var(--data)}.c-ctrl rect{fill:var(--ctrlbg);stroke:var(--ctrl)}
.c-mid rect{fill:var(--midbg);stroke:var(--async)}.c-cust rect{fill:var(--custnode);stroke:var(--cust)}
.c-ext rect{fill:var(--extbg);stroke:var(--extline)}.c-red rect{fill:var(--denybg);stroke:var(--deny)}
.node.emph rect{fill:var(--emphbg);stroke-width:2}
.nt{font-size:13.5px;font-weight:600;fill:var(--fg)}
.ns{font-size:11.5px;fill:var(--muted)}
.cust-t{fill:var(--cust)}
.nic rect{fill:var(--head);stroke:var(--muted);stroke-width:1.2}
.nic text{font-size:12px;font-weight:600;fill:var(--fg)}
.chip rect{fill:var(--node);stroke:var(--line);stroke-width:1.1}
.chip text{font-size:12.5px;font-weight:600;fill:var(--fg)}
.frame{fill:none;stroke-width:1.4;stroke-dasharray:4 3}
.f-sg{stroke:var(--deny)}.f-csg{stroke:var(--cust)}.f-data{stroke:var(--data)}.f-ctrl{stroke:var(--ctrl)}.f-gray{stroke:var(--zone)}
.fl{font-size:11.5px;font-weight:600}.fl-sg{fill:var(--deny)}.fl-csg{fill:var(--cust)}.fl-data{fill:var(--data)}.fl-ctrl{fill:var(--ctrl)}.fl-gray{fill:var(--muted)}
.edge{fill:none;stroke-width:1.7;stroke-linejoin:round}
.e-data{stroke:var(--data)}.e-ctrl{stroke:var(--ctrl)}.e-async{stroke:var(--async);stroke-dasharray:6 4}
.e-deny{stroke:var(--deny);stroke-dasharray:5 4}.e-gray{stroke:var(--gray)}.e-graydash{stroke:var(--gray);stroke-dasharray:6 4}.e-datadash{stroke:var(--data);stroke-dasharray:6 4}.e-ctrldash{stroke:var(--ctrl);stroke-dasharray:6 4}
.tag rect{fill:var(--tagbg)}
.tag text{font-size:11.5px;font-weight:500}
.t-data{fill:var(--data)}.t-ctrl{fill:var(--ctrl)}.t-async{fill:var(--async)}.t-deny{fill:var(--deny)}.t-gray{fill:var(--muted)}
.x{stroke:var(--deny);stroke-width:2.6;stroke-linecap:round}
.d-ctrl{fill:var(--ctrl)}.d-gray{fill:var(--gray)}.d-async{fill:var(--async)}.d-data{fill:var(--data)}
.cen rect{fill:var(--cen);stroke:var(--gray);stroke-width:1.1}
.cen text{font-size:12px;font-weight:700;fill:var(--gray)}
.bdg text{font-size:11.5px;font-weight:700;fill:var(--onaccent)}
.bd-allow{fill:var(--data)}.bd-deny{fill:var(--deny)}.bd-num{fill:var(--fg)}.bd-num~text{fill:var(--panel)}
.node.new rect{stroke-dasharray:5 4}
.lg text{font-size:12px;fill:var(--muted)}
.cap{font-size:12.5px;font-weight:700;fill:var(--muted)}
.rowtxt{font-size:12px;fill:var(--fg)}
.cidr rect{fill:var(--denybg);stroke:var(--denyline);stroke-width:1}.cidr text{font-size:10.5px;fill:var(--fg)}
.lbl{font-size:11.5px;font-weight:600;fill:var(--muted)}
.tb-head{fill:var(--head)}
.tb-title{font-size:13px;font-weight:700;fill:var(--fg)}
.tb-th{font-size:11.5px;font-weight:600;fill:var(--muted)}
.tb-td{font-size:12px;fill:var(--fg)}.tb-td.sm{font-size:11px}
.tb-zebra{fill:var(--zebra)}
.tb-rule{stroke:var(--line);stroke-width:1}
.allow{fill:var(--data);font-weight:700}.deny{fill:var(--deny);font-weight:700}
"""

MARKERS = "".join(
    f'<marker id="a-{k}" viewBox="0 0 10 8" refX="9" refY="4" markerWidth="10" markerHeight="8" '
    f'markerUnits="userSpaceOnUse" orient="auto-start-reverse"><path d="M0,0 L10,4 L0,8 z" style="fill:var(--{k})"/></marker>'
    for k in ("data", "ctrl", "async", "deny", "gray"))
GRID = ('<pattern id="grid" width="40" height="40" patternUnits="userSpaceOnUse">'
        '<path d="M40 0H0V40" style="fill:none;stroke:var(--grid);stroke-width:1"/></pattern>')
_ids = itertools.count(1)


def esc(s):
    return html.escape(s, quote=True)


def tw(s, size, mono=False):
    """Rough rendered width of a string."""
    w = 0.0
    for ch in s:
        if ord(ch) > 0x2E80:
            w += size
        elif mono:
            w += size * 0.6
        elif ch in "il.,:;|!'` ()[]/":
            w += size * 0.34
        elif ch.isupper() or ch in "mwMW@#%&":
            w += size * 0.7
        else:
            w += size * 0.56
    return w


def text(x, y, s, cls, anchor="start", size=None):
    st = f' style="font-size:{size}px"' if size else ""
    return f'<text class="{cls}" x="{x}" y="{y}" text-anchor="{anchor}"{st}>{esc(s)}</text>'


def region(x, y, w, h, kind, label="", lx=None, ly=None, anchor="start"):
    lx = x + 14 if lx is None else lx
    ly = y + 22 if ly is None else ly
    s = (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" style="fill:var(--panel)"/>'
         f'<rect class="region r-{kind}" x="{x}" y="{y}" width="{w}" height="{h}" rx="14"/>')
    if label:
        s += text(lx, ly, label, "rl", anchor)
    return s


def layer(x, y, w, h, kind, label):
    """A region stacked behind another one; only its top-right strip and label show."""
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" style="fill:var(--panel)"/>'
            f'<rect class="layer r-{kind}" x="{x}" y="{y}" width="{w}" height="{h}" rx="14"/>'
            + text(x + w - 12, y + 12, label, "rl", "end", 11))


def node(x, y, w, h, title, sub=None, cat=None, emph=False):
    """cat: data / ctrl / mid (messaging, storage) / cust (customer side) / ext (external, other)."""
    cx = x + w / 2
    cls = "node" + (f" c-{cat}" if cat else "") + (" emph" if emph else "")
    if sub:
        t = text(cx, y + h / 2 - 3, title, "nt", "middle") + text(cx, y + h / 2 + 14, sub, "ns", "middle")
    else:
        t = text(cx, y + h / 2 + 5, title, "nt", "middle")
    return f'<g class="{cls}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10"/>{t}</g>'


def box(x, y, w, h, cls=""):
    return f'<rect class="box {cls}" x="{x}" y="{y}" width="{w}" height="{h}" rx="10"/>'


def chip(x, y, w, h, label):
    return (f'<g class="chip"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8"/>'
            f'<text x="{x + w / 2}" y="{y + h / 2 + 4}" text-anchor="middle">{esc(label)}</text></g>')


def nic(cx, cy, w, h, label, label_y=None):
    """A NIC straddling a box edge, centred on (cx, cy)."""
    ty = cy + 4 if label_y is None else label_y
    return (f'<g class="nic"><rect x="{cx - w / 2}" y="{cy - h / 2}" width="{w}" height="{h}" rx="7"/>'
            f'<text x="{cx}" y="{ty}" text-anchor="middle">{esc(label)}</text></g>')


def frame(x, y, w, h, kind, label=None, lx=None, ly=None, anchor="start"):
    s = f'<rect class="frame f-{kind}" x="{x}" y="{y}" width="{w}" height="{h}" rx="10"/>'
    if label:
        s += text(lx, ly, label, f"fl fl-{kind}", anchor)
    return s


def rounded(points, r=8):
    """An orthogonal polyline as a path with rounded corners."""
    d = [f"M{points[0][0]},{points[0][1]}"]
    for (x0, y0), (x1, y1), (x2, y2) in zip(points, points[1:], points[2:]):
        rr = min(r, (abs(x1 - x0) + abs(y1 - y0)) / 2, (abs(x2 - x1) + abs(y2 - y1)) / 2)

        def toward(bx, by):
            n = abs(bx - x1) + abs(by - y1)
            return (x1 + (bx - x1) * rr / n, y1 + (by - y1) * rr / n) if n else (x1, y1)

        (ax, ay), (cx, cy) = toward(x0, y0), toward(x2, y2)
        d.append(f"L{ax:g},{ay:g} Q{x1},{y1} {cx:g},{cy:g}")
    d.append(f"L{points[-1][0]},{points[-1][1]}")
    return " ".join(d)


def edge(points, kind, arrow=True):
    """kind: data / ctrl / async / deny / gray, or graydash / datadash / ctrldash for the dashed form."""
    mk = kind[:-4] if kind.endswith("dash") else kind
    m = f' marker-end="url(#a-{mk})"' if arrow else ""
    return f'<path class="edge e-{kind}" d="{rounded(points)}"{m}/>'


def tag(x, y, s, kind, anchor="middle", mono=False):
    """An edge label centred on the line at y."""
    w = tw(s, 11.5, mono) + 10
    rx = {"middle": x - w / 2, "start": x - 5, "end": x - w + 5}[anchor]
    cls = f"t-{kind} mono" if mono else f"t-{kind}"
    return (f'<g class="tag"><rect x="{rx:.1f}" y="{y - 9}" width="{w:.1f}" height="17" rx="4"/>'
            + text(x, y + 4, s, cls, anchor) + "</g>")


def cross(x, y, r=6):
    return (f'<line class="x" x1="{x - r}" y1="{y - r}" x2="{x + r}" y2="{y + r}"/>'
            f'<line class="x" x1="{x - r}" y1="{y + r}" x2="{x + r}" y2="{y - r}"/>')


def dot(x, y, kind):
    return f'<circle class="d-{kind}" cx="{x}" cy="{y}" r="3.5"/>'


def badge(x, y, n, kind, r=10):
    return (f'<g class="bdg"><circle class="bd-{kind}" cx="{x}" cy="{y}" r="{r}"/>'
            f'<text x="{x}" y="{y + 4}" text-anchor="middle">{n}</text></g>')


def cen(cx, y1, y2):
    return (f'<g class="cen"><rect x="{cx - 7}" y="{y1}" width="14" height="{y2 - y1}" rx="7"/>'
            f'<text x="{cx}" y="{y1 - 8}" text-anchor="middle">CEN</text></g>')


def cidr(x, cy, s):
    """A CIDR chip; returns (svg, width)."""
    w = tw(s, 10.5, mono=True) + 10
    return (f'<g class="cidr"><rect x="{x}" y="{cy - 9}" width="{w:.1f}" height="18" rx="5"/>'
            + text(f"{x + w / 2:.1f}", cy + 4, s, "mono", "middle") + "</g>"), w


def legend(x, y, items):
    s, cx = [], x
    for kinds, label in items:
        for k in kinds.split("|"):
            if k.startswith("s:") or k.startswith("d:"):
                new = " new" if k.startswith("d:") else ""
                s.append(f'<g class="node{new} c-{k[2:]}"><rect x="{cx}" y="{y - 9}" width="18" height="13" rx="4" style="stroke-width:1.2"/></g>')
                cx += 24
            elif k.startswith("frame-"):
                s.append(f'<rect class="frame f-{k[6:]}" x="{cx}" y="{y - 9}" width="26" height="14" rx="4"/>')
                cx += 32
            else:
                s.append(f'<line class="edge e-{k}" x1="{cx}" y1="{y - 2}" x2="{cx + 26}" y2="{y - 2}"/>')
                if k == "deny":
                    s.append(cross(cx + 13, y - 2, 4.5))
                cx += 32
        s.append(f'<text x="{cx + 2}" y="{y + 2}">{esc(label)}</text>')
        cx += 2 + tw(label, 12) + 24
    return '<g class="lg">' + "".join(s) + "</g>"


def legend_width(items):
    """The width legend(items) will take, for placing it flush right."""
    w = 0
    for kinds, label in items:
        for k in kinds.split("|"):
            w += 24 if k[:2] in ("s:", "d:") else 32
        w += 2 + tw(label, 12) + 24
    return w - 24


def cell(c, x, y, h):
    """A table cell: str, ("b", (n, kind)) badge, ("a"/"d", s) allow/deny, ("m"/"ms", s) mono / small mono."""
    ty = y + h / 2 + 4
    if isinstance(c, tuple):
        k, v = c
        if k == "b":
            return badge(x + 18, y + h / 2, v[0], v[1], r=9)
        return text(x + 8, ty, v, {"a": "tb-td allow", "d": "tb-td deny", "m": "tb-td mono", "ms": "tb-td mono sm"}[k])
    return text(x + 8, ty, c, "tb-td")


def db_table(x, y, title, headers, widths, rows, chip_kind=None, row_h=26):
    """A database-style table: title bar, header row, zebra rows. Returns (svg, height)."""
    w, h = sum(widths), 30 + 24 + row_h * len(rows)
    cid = f"tb{next(_ids)}"
    s = [f'<clipPath id="{cid}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10"/></clipPath>',
         f'<g clip-path="url(#{cid})"><rect x="{x}" y="{y}" width="{w}" height="{h}" style="fill:var(--node)"/>',
         f'<rect class="tb-head" x="{x}" y="{y}" width="{w}" height="30"/>']
    for r in range(1, len(rows), 2):
        s.append(f'<rect class="tb-zebra" x="{x}" y="{y + 54 + r * row_h}" width="{w}" height="{row_h}"/>')
    s.append("</g>")
    tx = x + 12
    if chip_kind:
        s.append(f'<rect class="frame f-{chip_kind}" x="{tx}" y="{y + 10}" width="18" height="11" rx="3"/>')
        tx += 26
    s.append(text(tx, y + 20, title, "tb-title"))
    cx = x
    for hd, cw in zip(headers, widths):
        s.append(text(cx + 8, y + 47, hd, "tb-th"))
        cx += cw
    s += [f'<line class="tb-rule" x1="{x}" y1="{y + 30}" x2="{x + w}" y2="{y + 30}"/>',
          f'<line class="tb-rule" x1="{x}" y1="{y + 54}" x2="{x + w}" y2="{y + 54}"/>']
    for r, cells in enumerate(rows):
        cx = x
        for c, cw in zip(cells, widths):
            s.append(cell(c, cx, y + 54 + r * row_h, row_h))
            cx += cw
    s.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" style="fill:none;stroke:var(--line)"/>')
    return "".join(s), h


def svg(w, h, body, label):
    return (f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="{esc(label)}" xmlns="http://www.w3.org/2000/svg">'
            f"<defs>{MARKERS}{GRID}<style>{SVG_STYLE}</style></defs>"
            f'<rect width="{w}" height="{h}" fill="url(#grid)"/>{body}</svg>')


def page(title, fig):
    return (f'<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width,initial-scale=1"><title>{esc(title)}</title>'
            f"<style>{CSS}</style></head><body><main><figure>{fig}</figure></main></body></html>")


def export_png(name, page_html, out_dir, scale=2):
    """Screenshot only the figure, in light mode, at scale times its size; returns the PNG path."""
    fig = page_html[page_html.index("<svg"):page_html.index("</svg>") + 6]
    w, h = map(int, re.search(r'viewBox="0 0 (\d+) (\d+)"', fig).groups())
    light = re.sub(r"@media \(prefers-color-scheme:dark\)\{.*?\}\}", "", CSS, flags=re.S)
    # The PNG goes into documents: white ground, no layout grid (the HTML page keeps the grid for hand layout)
    doc = (f'<!doctype html><html><head><meta charset="utf-8"><style>{light}:root{{--grid:#fff}}'
           f"body{{background:var(--panel)}}svg{{width:{w}px;height:{h}px}}</style></head><body>{fig}</body></html>")
    with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as f:
        f.write(doc)
    out = pathlib.Path(out_dir) / "png" / f"{name}.png"
    out.parent.mkdir(exist_ok=True)
    chrome = os.environ.get("CHROME", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
    try:
        subprocess.run([chrome, "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--force-device-scale-factor={scale}",
                        f"--window-size={w},{h}", f"--screenshot={out}", f"file://{f.name}"], check=True, capture_output=True)
    finally:
        os.unlink(f.name)
    return out


def build(figures, out_dir, argv=()):
    """figures: [(name, fn)]. Writes <name>.html; with "--png" in argv also png/<name>.png."""
    out_dir = pathlib.Path(out_dir)
    for name, fn in figures:
        page_html = fn()
        (out_dir / f"{name}.html").write_text(page_html, encoding="utf-8")
        print("wrote", f"{name}.html")
        if "--png" in argv:
            print("wrote", export_png(name, page_html, out_dir).relative_to(out_dir))


# ---- project additions (website-public): standalone SVG for <img>, and QA screenshots ----
_LIGHT = re.search(r":root\{(.*?)\}\s*@media", CSS, re.S).group(1)
_DARK = re.search(r"@media \(prefers-color-scheme:dark\)\{:root\{(.*?)\}\}", CSS, re.S).group(1)


def standalone(page_html, theme="light"):
    """A page() as a self-contained SVG for <img src>: one theme's variables baked in, a rounded panel, no grid.

    Docs pages load it as an image, so it cannot see the page's CSS; the site shows <name>.svg or <name>.dark.svg
    to match its own theme.
    """
    fig = page_html[page_html.index("<svg"):page_html.index("</svg>") + 6]
    w, h = map(int, re.search(r'viewBox="0 0 (\d+) (\d+)"', fig).groups())
    label = re.search(r'aria-label="([^"]*)"', fig).group(1)
    body = fig.split('fill="url(#grid)"/>', 1)[1][:-len("</svg>")]
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{label}">'
            f"<defs>{MARKERS}<style>svg{{{_DARK if theme == 'dark' else _LIGHT}}}{SVG_STYLE}</style></defs>"
            f'<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="12" style="fill:var(--panel);stroke:var(--panelline)"/>'
            f"{body}</svg>\n")


def qa_shots(names, svg_dir, out_dir, docs_width=760):
    """Screenshot each figure as readers see it at docs width: <name>.svg on a white page, <name>.dark.svg on the
    docs' dark page (#121212)."""
    chrome = os.environ.get("CHROME", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
    out_dir = pathlib.Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    shots = []
    for name in names:
        for kind, bg, suffix in (("light", "#ffffff", ""), ("dark", "#121212", ".dark")):
            src = pathlib.Path(svg_dir).resolve() / f"{name}{suffix}.svg"
            w, h = map(int, re.search(r'viewBox="0 0 (\d+) (\d+)"', src.read_text(encoding="utf-8")).groups())
            show_w = docs_width
            show_h = round(h * show_w / w)
            page_file = out_dir / f"{name}-{kind}.html"
            page_file.write_text(f'<!doctype html><html><body style="margin:0;background:{bg}">'
                                 f'<img src="{src.as_uri()}" style="display:block;width:{show_w}px;margin:20px"></body></html>',
                                 encoding="utf-8")
            png = out_dir / f"{name}-{kind}.png"
            subprocess.run([chrome, "--headless=new", "--disable-gpu", "--hide-scrollbars",
                            f"--window-size={show_w + 40},{show_h + 40}", f"--screenshot={png}", page_file.as_uri()],
                           check=True, capture_output=True)
            page_file.unlink()
            shots.append(png)
    return shots
