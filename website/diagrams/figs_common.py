"""Shared conventions for every figure in this folder. Read this before drawing a new one.

Canvas: 800 wide (the docs column is about 780 px on a laptop, so figures show near 1:1); height fits the content,
with 20 px of margin on every side and the content centred horizontally.

Colour means the same thing in every figure (node(..., cat=)):
    cust  amber   a caller: Agent, SDK, MCP client, a person
    data  green   the aio daemon (emph=True) and what it does itself: commands, files, terminals, code
    mid   violet  a separate process the daemon talks to: Chromium, the computer-use worker, a kernel
    ext   gray    parts a prebuilt image adds: nginx :8080, the CDP gateway, browser-tools, viewers
    None  neutral the user's own things: their image, toolchain, apps, files on disk
Edges: data = request path, ctrl = start / control, async = events and streams back, gray = replies,
graydash = optional, deny = refused or gone (with cross()).

Words: label the daemon "aio daemon" (file names keep aiod). Routes, ports, fields and frames are mono.
A node has a title and at most one short sub-line; no sentences anywhere in a figure. GLOSSARY.md lists the names.
"""
from archkit import edge, esc, node, page, rounded, svg, tag, text, tw  # noqa: F401

W = 800
M = 20

AGENT = dict(cat="cust")
DAEMON = dict(cat="data", emph=True)
NATIVE = dict(cat="data")
PROCESS = dict(cat="mid")
IMAGE = dict(cat="ext")


def figure(label, h, *parts):
    """One figure: the parts drawn in order on an 800 x h canvas."""
    return page(label, svg(W, h, "".join(parts), label))


def mtext(x, y, s, anchor="middle", size=11.5, weight=500, color="var(--muted)"):
    """Muted mono text, for a route or field written beside a mark rather than on a line."""
    return (f'<text class="mono" x="{x}" y="{y}" text-anchor="{anchor}" '
            f'style="font-size:{size}px;font-weight:{weight};fill:{color}">{esc(s)}</text>')


def note(x, y, s, anchor="middle", size=11.5, color="var(--muted)", weight=500):
    """A short muted word or two beside a mark."""
    return (f'<text x="{x}" y="{y}" text-anchor="{anchor}" '
            f'style="font-size:{size}px;font-weight:{weight};fill:{color}">{esc(s)}</text>')


# ---- sequence figures -------------------------------------------------------------------------------------------

def heads(y, cols, h=50):
    """Participants across the top. cols: [(cx, w, title, sub, style)]; returns the svg."""
    return "".join(node(cx - w / 2, y, w, h, title, sub, **style) for cx, w, title, sub, style in cols)


def lifeline(x, y1, y2):
    return (f'<line x1="{x}" y1="{y1}" x2="{x}" y2="{y2}" '
            f'style="stroke:var(--line);stroke-width:1.3;stroke-dasharray:3 4"/>')


def msg(x1, x2, y, label=None, kind="data", mono=True, gap=4, at=None):
    """A message from lifeline x1 to lifeline x2 at height y, its label just above the line (centred, or at x=at)."""
    d = 1 if x2 > x1 else -1
    s = edge([(x1 + d * gap, y), (x2 - d * gap, y)], kind)
    if label:
        s += tag((x1 + x2) / 2 if at is None else at, y - 11, label, {"datadash": "data", "graydash": "gray", "ctrldash": "ctrl"}.get(kind, kind), mono=mono)
    return s


def self_msg(x, y, label, kind="ctrl", mono=True, w=26, h=18, side=1):
    """A small loop on one lifeline (something the participant does itself), label beside it."""
    x2 = x + side * w
    s = edge([(x + side * 4, y), (x2, y), (x2, y + h), (x + side * 6, y + h)], kind)
    lx = x2 + side * 8
    return s + (mtext(lx, y + h / 2 + 4, label, "start" if side > 0 else "end", color=f"var(--{kind})")
                if mono else note(lx, y + h / 2 + 4, label, "start" if side > 0 else "end", color=f"var(--{kind})"))


def span(x, y1, y2, kind="data"):
    """An activation bar on a lifeline: the participant is busy between y1 and y2."""
    return (f'<rect x="{x - 4}" y="{y1}" width="8" height="{y2 - y1}" rx="3" '
            f'style="fill:var(--{kind}bg);stroke:var(--{kind});stroke-width:1.1"/>'
            if kind in ("data", "ctrl") else
            f'<rect x="{x - 4}" y="{y1}" width="8" height="{y2 - y1}" rx="3" '
            f'style="fill:var(--midbg);stroke:var(--async);stroke-width:1.1"/>')


def band(x, y, w, h, label=None, kind="gray"):
    """A labelled band across lifelines, for a phase of the sequence (label sits on the top-left of the mark)."""
    stroke = {"gray": "var(--zone)", "deny": "var(--deny)", "data": "var(--data)", "ctrl": "var(--ctrl)"}[kind]
    fill = {"gray": "var(--zonebg)", "deny": "var(--denybg)", "data": "var(--databg)", "ctrl": "var(--ctrlbg)"}[kind]
    s = (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
         f'style="fill:{fill};stroke:{stroke};stroke-width:1.1;stroke-dasharray:4 3"/>')
    if label:
        lw = tw(label, 11.5) + 12
        s += (f'<rect x="{x + 10}" y="{y - 9}" width="{lw:.1f}" height="17" rx="4" style="fill:var(--panel)"/>'
              + text(x + 16, y + 4, label, "fl", "start")
              .replace('class="fl"', f'class="fl" style="fill:{"var(--muted)" if kind == "gray" else stroke}"'))
    return s


def client(x, y, w, h, title, route, style=AGENT):
    """A caller box whose sub-line is the route or address it uses (mono)."""
    return (node(x, y, w, h, "", None, **style) + text(x + w / 2, y + h / 2 - 3, title, "nt", "middle")
            + mtext(x + w / 2, y + h / 2 + 14, route, size=11, color="var(--fg)"))


def rail(cx, cy, w, h, lines):
    """A tall interface rail straddling a boundary, with one or two short words stacked in its middle."""
    s = f'<g class="nic"><rect x="{cx - w / 2}" y="{cy - h / 2}" width="{w}" height="{h}" rx="7"/></g>'
    top = cy - (len(lines) - 1) * 8 + 4
    return s + "".join(f'<text x="{cx}" y="{top + i * 16}" text-anchor="middle" '
                       f'style="font-size:11.5px;font-weight:600;fill:var(--fg)">{esc(t)}</text>'
                       for i, t in enumerate(lines))


def edge2(points, kind):
    """A two-way edge, for a WebSocket: arrowheads at both ends."""
    mk = kind[:-4] if kind.endswith("dash") else kind
    return (f'<path class="edge e-{kind}" d="{rounded(points)}" '
            f'marker-start="url(#a-{mk})" marker-end="url(#a-{mk})"/>')


_CARD = {"data": ("var(--data)", "var(--databg)"), "mid": ("var(--async)", "var(--midbg)"),
         "ext": ("var(--extline)", "var(--extbg)"), None: ("var(--line)", "var(--head)")}


def card(x, y, w, h, title, lines, kind=None, mono_title=True, head=26, line_h=18):
    """A window: a tinted title strip over mono lines (a terminal, a REPL, a file tree).
    lines: str, or (str, colour) for one tinted line."""
    stroke, tint = _CARD[kind]
    s = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" style="fill:var(--node)"/>',
         f'<path d="M{x},{y + head} V{y + 10} Q{x},{y} {x + 10},{y} H{x + w - 10} Q{x + w},{y} {x + w},{y + 10} '
         f'V{y + head} Z" style="fill:{tint}"/>',
         f'<line x1="{x}" y1="{y + head}" x2="{x + w}" y2="{y + head}" style="stroke:{stroke};stroke-width:1"/>',
         f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" style="fill:none;stroke:{stroke};stroke-width:1.2"/>',
         mtext(x + 12, y + 17, title, "start", size=11.5, weight=600, color="var(--fg)") if mono_title
         else note(x + 12, y + 18, title, "start", size=12.5, weight=600, color="var(--fg)")]
    for i, ln in enumerate(lines):
        t, c = (ln, "var(--fg)") if isinstance(ln, str) else ln
        s.append(mtext(x + 14, y + head + 20 + i * line_h, t, "start", size=11, color=c))
    return "".join(s)


def pill(x, y, w, h, label, parts, kind="data", lw=92):
    """A one-line window: a tinted label on the left, mono code on the right. parts: [(text, colour)]."""
    stroke, tint = _CARD[kind]
    s = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" style="fill:var(--node)"/>',
         f'<path d="M{x + lw},{y} H{x + 8} Q{x},{y} {x},{y + 8} V{y + h - 8} Q{x},{y + h} {x + 8},{y + h} H{x + lw} Z" '
         f'style="fill:{tint}"/>',
         f'<line x1="{x + lw}" y1="{y}" x2="{x + lw}" y2="{y + h}" style="stroke:{stroke};stroke-width:1"/>',
         f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" style="fill:none;stroke:{stroke};stroke-width:1.2"/>',
         note(x + lw / 2, y + h / 2 + 4, label, "middle", size=11.5, weight=600, color="var(--fg)")]
    cx = x + lw + 12
    for t, c in parts:
        s.append(mtext(cx, y + h / 2 + 4, t, "start", size=11, color=c))
        cx += len(t) * 6.6 + 8
    return "".join(s)
