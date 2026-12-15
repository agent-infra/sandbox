"""Shared parts for the illustrated figures: small windows, files, pills, a chart, and single-stroke icons.

Everything takes its colour from the theme variables (archkit.CSS), so one drawing gives both the light and the dark file.
"""
import itertools
import math

from archkit import badge, edge, esc, tag
from figs_common import edge2, mtext, note

FG, MUTED = "var(--fg)", "var(--muted)"
_ids = itertools.count(1)


def fresh_ids():
    """Number clip and gradient ids from 1 in every figure, so a file does not depend on what rendered before it."""
    global _ids
    _ids = itertools.count(1)


def code(x, y, s, size=10, color=FG, weight=500, anchor="start"):
    """Mono text that keeps its spaces (aligned output, indentation)."""
    return (f'<text class="mono" x="{x}" y="{y}" text-anchor="{anchor}" xml:space="preserve" '
            f'style="font-size:{size}px;font-weight:{weight};fill:{color};white-space:pre">{esc(s)}</text>')


def strip_card(x, y, w, h, side="left", color="--cust"):
    """A card with a 3 px colour strip on one side, clipped to its rounded corners."""
    n = next(_ids)
    sx, sy, sw, sh = (x, y, 3, h) if side == "left" else (x, y, w, 3)
    return (f'<clipPath id="sc{n}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10"/></clipPath>'
            + surface(x, y, w, h)
            + f'<rect x="{sx}" y="{sy}" width="{sw}" height="{sh}" clip-path="url(#sc{n})" style="fill:var({color})"/>')


# ---- micro interface parts --------------------------------------------------------------------------------------

def surface(x, y, w, h, rx=10, fill="var(--node)"):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" '
            f'style="fill:{fill};stroke:var(--line);stroke-width:1.2;filter:drop-shadow(0 1px 2px var(--shadow))"/>')


def window(x, y, w, h, title, dots=True, bar=24, title_color=MUTED):
    """A small app window: a title bar with three dots, a hairline border and a soft shadow."""
    s = [surface(x, y, w, h),
         f'<path d="M{x},{y + bar} V{y + 10} Q{x},{y} {x + 10},{y} H{x + w - 10} Q{x + w},{y} {x + w},{y + 10} '
         f'V{y + bar} Z" style="fill:var(--head)"/>',
         f'<line x1="{x}" y1="{y + bar}" x2="{x + w}" y2="{y + bar}" style="stroke:var(--line);stroke-width:1"/>',
         f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" style="fill:none;stroke:var(--line);stroke-width:1.2"/>']
    tx = x + 12
    if dots:
        s += [f'<circle cx="{x + 13 + i * 11}" cy="{y + bar / 2}" r="3.2" style="fill:var({c});opacity:.8"/>'
              for i, c in enumerate(("--deny", "--cust", "--data"))]
        tx = x + 50
    s.append(mtext(tx, y + bar / 2 + 4, title, "start", size=10.5, weight=600, color=title_color))
    return "".join(s)


def doc(x, y, w, h, name, lines=(), size=10.5, lh=17, name_size=10.5):
    """A file: a sheet with a folded corner, its name, then its contents."""
    f = 12
    return (f'<path d="M{x + 8},{y} H{x + w - f} L{x + w},{y + f} V{y + h - 8} Q{x + w},{y + h} {x + w - 8},{y + h} '
            f'H{x + 8} Q{x},{y + h} {x},{y + h - 8} V{y + 8} Q{x},{y} {x + 8},{y} Z" '
            f'style="fill:var(--node);stroke:var(--line);stroke-width:1.2;filter:drop-shadow(0 1px 2px var(--shadow))"/>'
            f'<path d="M{x + w - f},{y} V{y + f} H{x + w}" style="fill:var(--head);stroke:var(--line);stroke-width:1.1"/>'
            + mtext(x + 12, y + 19, name, "start", size=name_size, weight=600, color=FG)
            + f'<line x1="{x + 10}" y1="{y + 27}" x2="{x + w - 10}" y2="{y + 27}" style="stroke:var(--line);stroke-width:1"/>'
            + "".join(mtext(x + 14, y + 45 + i * lh, ln, "start", size=size, color=FG) if isinstance(ln, str)
                      else mtext(x + 14, y + 45 + i * lh, ln[0], "start", size=size, weight=ln[2] if len(ln) > 2 else 500,
                                 color=ln[1])
                      for i, ln in enumerate(lines)))


def prompt(x, y, cmd, size=10, sign="$"):
    """One shell line: a green prompt, then the command."""
    return (mtext(x, y, sign, "start", size=size, weight=700, color="var(--data)")
            + mtext(x + (len(sign) + 1) * size * 0.6, y, cmd, "start", size=size, color=FG))


def pill(x, y, label, kind="data", size=10.5, mono=True, weight=600):
    """A rounded label, tinted by kind; returns the svg (width from the text)."""
    w = len(label) * size * 0.6 + 16 if mono else len(label) * size * 0.56 + 16
    tint = {"data": "--databg", "ctrl": "--ctrlbg", "mid": "--midbg", "cust": "--custnode", "deny": "--denybg",
            "gray": "--head"}[kind]
    line = {"data": "--data", "ctrl": "--ctrl", "mid": "--async", "cust": "--cust", "deny": "--deny", "gray": "--line"}[kind]
    ink = {"gray": "--muted", "mid": "--async"}.get(kind, line)
    label_svg = (mtext(x + w / 2, y + 13.5, label, size=size, weight=weight, color=f"var({ink})") if mono
                 else note(x + w / 2, y + 13.5, label, size=size, weight=weight, color=f"var({ink})"))
    return (f'<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="19" rx="9.5" '
            f'style="fill:var({tint});stroke:var({line});stroke-width:1"/>' + label_svg)


def file_chip(x, y, name, kind="data"):
    """A file that landed on the agent's side: a tiny sheet, then its name."""
    c = {"data": "var(--data)", "ctrl": "var(--ctrl)"}[kind]
    return (f'<path d="M{x},{y} H{x + 7} L{x + 10},{y + 3} V{y + 13} H{x} Z" '
            f'style="fill:var(--node);stroke:{c};stroke-width:1.2"/>'
            + mtext(x + 16, y + 11, name, "start", size=10.5, weight=600, color=c))


def agent_bar(*extra):
    """The caller, as a bar across the top with an amber strip."""
    n = next(_ids)
    return (f'<clipPath id="ab{n}"><rect x="20" y="20" width="760" height="36" rx="10"/></clipPath>'
            + surface(20, 20, 760, 36)
            + f'<rect x="20" y="20" width="4" height="36" clip-path="url(#ab{n})" style="fill:var(--cust)"/>'
            + note(38, 43, "Agent", "start", size=13, weight=600, color=FG) + "".join(extra))


def call(x, y1, y2, n, route, kind="data", two_way=False, badge_y=70, tag_y=90, mono=True):
    """A numbered call dropping from the agent bar to a card."""
    line = edge2([(x, y1), (x, y2)], kind) if two_way else edge([(x, y1), (x, y2)], kind)
    return line + badge(x, badge_y, n, "num", r=9) + tag(x, tag_y, route, {"graydash": "gray"}.get(kind, kind), mono=mono)


def bar_chart(x, y, w, h, series, colors, labels):
    """Grouped bars on thin axes; series: [[values]] per colour. Gradient fills come from the theme colours."""
    n_groups, n_series = len(series[0]), len(series)
    top = max(max(s) for s in series) * 1.08
    gw = w / n_groups
    bw = (gw - 6) / n_series
    grads, s = [], []
    for c in colors:
        gid = f"bg{next(_ids)}"
        grads.append((gid, c))
        s.append(f'<linearGradient id="{gid}" x1="0" y1="0" x2="0" y2="1">'
                 f'<stop offset="0" style="stop-color:var({c});stop-opacity:.95"/>'
                 f'<stop offset="1" style="stop-color:var({c});stop-opacity:.55"/></linearGradient>')
    s = [f"<defs>{''.join(s)}</defs>"]
    for v in (50, 100, 150):
        gy = y + h - v / top * h
        s.append(f'<line x1="{x}" y1="{gy:.1f}" x2="{x + w}" y2="{gy:.1f}" style="stroke:var(--line);stroke-width:.8;stroke-dasharray:2 3;opacity:.7"/>')
    for gi in range(n_groups):
        for si, (gid, _) in enumerate(grads):
            v = series[si][gi]
            bh = v / top * h
            bx = x + gi * gw + 3 + si * bw
            s.append(f'<rect x="{bx:.1f}" y="{y + h - bh:.1f}" width="{bw - 1.5:.1f}" height="{bh:.1f}" rx="1.5" fill="url(#{gid})"/>')
        s.append(mtext(x + gi * gw + gw / 2, y + h + 12, labels[gi], size=8.5))
    s.append(f'<line x1="{x}" y1="{y + h}" x2="{x + w}" y2="{y + h}" style="stroke:var(--muted);stroke-width:1"/>')
    s.append(f'<line x1="{x}" y1="{y - 4}" x2="{x}" y2="{y + h}" style="stroke:var(--muted);stroke-width:1"/>')
    return "".join(s)


def swatch(x, y, color, label):
    return (f'<rect x="{x}" y="{y - 8}" width="10" height="8" rx="2" style="fill:var({color})"/>'
            + mtext(x + 14, y, label, "start", size=9.5))


def glyph(x, y, mark, kind):
    """A tool's monogram in a tinted square."""
    tint = {"data": "--databg", "ctrl": "--ctrlbg", "mid": "--midbg", "cust": "--custnode"}[kind]
    ink = {"data": "--data", "ctrl": "--ctrl", "mid": "--async", "cust": "--cust"}[kind]
    return (f'<rect x="{x}" y="{y}" width="30" height="30" rx="8" style="fill:var({tint});stroke:var({ink});stroke-width:1"/>'
            + mtext(x + 15, y + 19.5, mark, size=11.5, weight=700, color=f"var({ink})"))


# ---- icons: single strokes in the theme colours ------------------------------------------------------------------

def icon_square(x, y, kind=None, size=30):
    tint, line = {"cust": ("var(--custnode)", "var(--cust)"), "data": ("var(--databg)", "var(--data)"),
                  None: ("var(--head)", "var(--line)")}[kind]
    return f'<rect x="{x}" y="{y}" width="{size}" height="{size}" rx="8" style="fill:{tint};stroke:{line};stroke-width:1"/>'


def stroke(d, color="var(--fg)", width=1.5, fill="none"):
    return (f'<path d="{d}" style="fill:{fill};stroke:{color};stroke-width:{width};'
            f'stroke-linecap:round;stroke-linejoin:round"/>')


def sparkle(cx, cy, r, color):
    k = r * 0.28
    big = (f"M{cx},{cy - r} L{cx + k},{cy - k} L{cx + r},{cy} L{cx + k},{cy + k} L{cx},{cy + r} "
           f"L{cx - k},{cy + k} L{cx - r},{cy} L{cx - k},{cy - k} Z")
    sx, sy, sr = cx + r * 0.95, cy - r * 0.95, r * 0.38
    small = (f"M{sx},{sy - sr} L{sx + sr * .3},{sy - sr * .3} L{sx + sr},{sy} L{sx + sr * .3},{sy + sr * .3} "
             f"L{sx},{sy + sr} L{sx - sr * .3},{sy + sr * .3} L{sx - sr},{sy} L{sx - sr * .3},{sy - sr * .3} Z")
    return stroke(big, color, 1, color) + stroke(small, color, 1, color)


def core_icon(cx, cy, r, color):
    pts = " ".join(f"{cx + r * math.cos(math.radians(30 + 60 * i)):.1f},{cy + r * math.sin(math.radians(30 + 60 * i)):.1f}"
                   for i in range(6))
    return (f'<polygon points="{pts}" style="fill:none;stroke:{color};stroke-width:1.6;stroke-linejoin:round"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r * 0.32:.1f}" style="fill:{color}"/>')


def terminal_icon(cx, cy, c="var(--fg)"):
    return (f'<rect x="{cx - 8}" y="{cy - 6.5}" width="16" height="13" rx="2.5" style="fill:none;stroke:{c};stroke-width:1.5"/>'
            + stroke(f"M{cx - 4.5},{cy - 2.2} L{cx - 1.6},{cy + 0.4} L{cx - 4.5},{cy + 3}", c)
            + stroke(f"M{cx + 0.6},{cy + 3.2} H{cx + 4.6}", c))


def folder_icon(cx, cy, c="var(--fg)"):
    return stroke(f"M{cx - 8},{cy - 6} H{cx - 3} L{cx - 1},{cy - 3.8} H{cx + 8} V{cy + 6} H{cx - 8} Z", c)


def window_icon(cx, cy, c="var(--fg)"):
    return (f'<rect x="{cx - 8}" y="{cy - 6.5}" width="16" height="13" rx="2" style="fill:none;stroke:{c};stroke-width:1.5"/>'
            + stroke(f"M{cx - 8},{cy - 2.8} H{cx + 8}", c, 1.2)
            + f'<circle cx="{cx - 5.3}" cy="{cy - 4.7}" r="0.9" style="fill:{c}"/>'
            + f'<circle cx="{cx - 2.6}" cy="{cy - 4.7}" r="0.9" style="fill:{c}"/>')


def layers_icon(cx, cy, c="var(--muted)"):
    return (stroke(f"M{cx},{cy - 7} L{cx + 8},{cy - 3} L{cx},{cy + 1} L{cx - 8},{cy - 3} Z", c, 1.4)
            + stroke(f"M{cx - 8},{cy + 0.6} L{cx},{cy + 4.6} L{cx + 8},{cy + 0.6}", c, 1.4)
            + stroke(f"M{cx - 8},{cy + 4.2} L{cx},{cy + 8.2} L{cx + 8},{cy + 4.2}", c, 1.4))


def env_badge(x, y, label, which):
    """A small tab on an environment card: an icon, then the name."""
    w = len(label) * 5.9 + 30
    c, cx, cy = "var(--muted)", x + 12, y + 8
    icon = {"container": f'<rect x="{cx - 5}" y="{cy - 3.5}" width="10" height="8" rx="1.5" style="fill:none;stroke:{c};stroke-width:1.2"/>'
                         + stroke(f"M{cx - 5},{cy - 1} H{cx + 5}", c, 1.1),
            "VM": f'<rect x="{cx - 5}" y="{cy - 4.5}" width="10" height="9" rx="1.5" style="fill:none;stroke:{c};stroke-width:1.2"/>'
                  + stroke(f"M{cx - 5},{cy} H{cx + 5}", c, 1.1)
                  + f'<circle cx="{cx - 2.6}" cy="{cy - 2.2}" r="0.8" style="fill:{c}"/><circle cx="{cx - 2.6}" cy="{cy + 2.3}" r="0.8" style="fill:{c}"/>',
            "desktop": f'<rect x="{cx - 5.5}" y="{cy - 4.5}" width="11" height="7.5" rx="1.2" style="fill:none;stroke:{c};stroke-width:1.2"/>'
                       + stroke(f"M{cx},{cy + 3} V{cy + 5} M{cx - 3},{cy + 5} H{cx + 3}", c, 1.1)}[which]
    return (f'<rect x="{x}" y="{y}" width="{w:.0f}" height="16" rx="8" style="fill:var(--panel);stroke:var(--line);stroke-width:1"/>'
            + icon + mtext(x + 21, y + 11.5, label, "start", size=9.5, weight=600, color=c))


def chips(x, y, names):
    out, cx = [], x
    for n in names:
        w = len(n) * 6.0 + 14
        out.append(f'<rect x="{cx:.0f}" y="{y}" width="{w:.0f}" height="17" rx="8.5" '
                   f'style="fill:var(--zonebg);stroke:var(--line);stroke-width:1"/>'
                   + mtext(cx + w / 2, y + 12, n, size=10, color="var(--fg)"))
        cx += w + 6
    return "".join(out)


# ---- cards and labels for the overview figures (basic pages) ---------------------------------------------------

def ctag(x, y, s, kind="data", size=10, mono=True):
    """A compact label centred on a line."""
    w = len(s) * size * (0.6 if mono else 0.56) + 10
    color = {"data": "var(--data)", "ctrl": "var(--ctrl)", "async": "var(--async)", "gray": "var(--muted)",
             "deny": "var(--deny)", "cust": "var(--cust)"}[kind]
    label = mtext(x, y + 3.5, s, size=size, weight=500, color=color) if mono else note(x, y + 3.5, s, size=size, color=color)
    return f'<rect x="{x - w / 2:.1f}" y="{y - 8.5}" width="{w:.1f}" height="17" rx="4" style="fill:var(--tagbg)"/>' + label


def status(x, y, label, kind="data"):
    """A state pill with a leading dot: exit 0, running."""
    c = {"data": "var(--data)", "ctrl": "var(--ctrl)", "cust": "var(--cust)", "deny": "var(--deny)"}[kind]
    t = {"data": "var(--databg)", "ctrl": "var(--ctrlbg)", "cust": "var(--custnode)", "deny": "var(--denybg)"}[kind]
    w = len(label) * 6.0 + 26
    return (f'<rect x="{x}" y="{y}" width="{w:.0f}" height="18" rx="9" style="fill:{t};stroke:{c};stroke-width:1"/>'
            f'<circle cx="{x + 10}" cy="{y + 9}" r="3" style="fill:{c}"/>'
            + mtext(x + 18, y + 13, label, "start", size=10, weight=600, color=c))


def agent_card(x, y, w, h, sub=None, title="Agent", icon=None):
    """A caller as an avatar card: amber strip on top, an icon, the name, an optional sub-line."""
    cx = x + w / 2
    top = y + h / 2 - (36 if sub else 28)
    mark = icon(cx, top + 15) if icon else sparkle(cx, top + 15, 7.5, "var(--cust)")
    s = strip_card(x, y, w, h, side="top") + icon_square(cx - 15, top, "cust") + mark
    s += note(cx, top + 50, title, size=13, weight=600, color=FG)
    return s + (note(cx, top + 67, sub, size=10.5, color=MUTED) if sub else "")


def daemon_card(x, y, w, h, sub=None, halo=False, cy=None):
    """The aio daemon: a pale green card with the core icon and its name (centred, or around cy)."""
    cx = x + w / 2
    s = (f'<rect x="{x - 6}" y="{y - 6}" width="{w + 12}" height="{h + 12}" rx="16" '
         f'style="fill:none;stroke:var(--data);stroke-width:6;opacity:.14"/>' if halo else "")
    s += (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" style="fill:var(--databg);stroke:var(--data);'
          f'stroke-width:1.6;filter:drop-shadow(0 2px 4px var(--shadow))"/>')
    top = (cy if cy is not None else y + h / 2) - (36 if sub else 28)
    s += icon_square(cx - 15, top, "data") + core_icon(cx, top + 15, 7.5, "var(--data)")
    s += note(cx, top + 50, "aio daemon", size=13, weight=700, color=FG)
    return s + (note(cx, top + 67, sub, size=10.5, color=MUTED) if sub else "")


def search_icon(cx, cy, c="var(--fg)"):
    return (f'<circle cx="{cx - 1.5}" cy="{cy - 1.5}" r="5.2" style="fill:none;stroke:{c};stroke-width:1.5"/>'
            + stroke(f"M{cx + 2.4},{cy + 2.4} L{cx + 6.5},{cy + 6.5}", c, 1.7))


def edit_icon(cx, cy, c="var(--fg)"):
    return (stroke(f"M{cx - 7},{cy - 7} H{cx + 1} L{cx + 3},{cy - 5} V{cy - 1} M{cx + 3},{cy + 5} V{cy + 7} H{cx - 7} Z", c, 1.4)
            + stroke(f"M{cx - 4},{cy - 3} H{cx - 0.5} M{cx - 4},{cy} H{cx - 1.5}", c, 1.2)
            + stroke(f"M{cx + 0.5},{cy + 5.5} L{cx + 7},{cy - 1} L{cx + 8.6},{cy + 0.6} L{cx + 2.1},{cy + 7.1} Z", c, 1.2))


def transfer_icon(cx, cy, c="var(--fg)"):
    return (stroke(f"M{cx - 3.5},{cy + 7} V{cy - 6} M{cx - 7},{cy - 2.5} L{cx - 3.5},{cy - 6} L{cx},{cy - 2.5}", c, 1.5)
            + stroke(f"M{cx + 3.5},{cy - 7} V{cy + 6} M{cx},{cy + 2.5} L{cx + 3.5},{cy + 6} L{cx + 7},{cy + 2.5}", c, 1.5))


def watch_icon(cx, cy, c="var(--fg)"):
    return stroke(f"M{cx - 8},{cy} H{cx - 4.5} L{cx - 2},{cy - 5.5} L{cx + 1.5},{cy + 5.5} L{cx + 3.5},{cy} H{cx + 8}", c, 1.5)


def pointer_icon(x, y, c="var(--fg)", fill="var(--panel)"):
    """A mouse pointer with its tip at (x, y)."""
    return (f'<path d="M{x},{y} L{x},{y + 13} L{x + 3.4},{y + 9.8} L{x + 5.8},{y + 15} L{x + 7.9},{y + 14} '
            f'L{x + 5.6},{y + 8.9} L{x + 10},{y + 8.9} Z" style="fill:{fill};stroke:{c};stroke-width:1.2;stroke-linejoin:round"/>')


def camera_icon(cx, cy, c="var(--fg)"):
    return (f'<rect x="{cx - 7}" y="{cy - 4.5}" width="14" height="10" rx="2" style="fill:none;stroke:{c};stroke-width:1.4"/>'
            + stroke(f"M{cx - 3},{cy - 4.5} L{cx - 1.8},{cy - 6.5} H{cx + 1.8} L{cx + 3},{cy - 4.5}", c, 1.3)
            + f'<circle cx="{cx}" cy="{cy + 0.5}" r="2.4" style="fill:none;stroke:{c};stroke-width:1.3"/>')


def tree_icon(cx, cy, c="var(--fg)"):
    return (f'<rect x="{cx - 2.5}" y="{cy - 7}" width="5" height="4" rx="1" style="fill:{c}"/>'
            + stroke(f"M{cx},{cy - 3} V{cy} M{cx - 5.5},{cy + 2.5} V{cy} H{cx + 5.5} V{cy + 2.5}", c, 1.2)
            + f'<rect x="{cx - 8}" y="{cy + 2.5}" width="5" height="4" rx="1" style="fill:{c}"/>'
            + f'<rect x="{cx + 3}" y="{cy + 2.5}" width="5" height="4" rx="1" style="fill:{c}"/>')


def clock_icon(cx, cy, c="var(--fg)"):
    return (f'<circle cx="{cx}" cy="{cy}" r="6.5" style="fill:none;stroke:{c};stroke-width:1.4"/>'
            + stroke(f"M{cx},{cy - 3.5} V{cy} L{cx + 2.8},{cy + 1.8}", c, 1.3))


def film_icon(cx, cy, c="var(--fg)"):
    return (f'<rect x="{cx - 7.5}" y="{cy - 5.5}" width="15" height="11" rx="2" style="fill:none;stroke:{c};stroke-width:1.4"/>'
            + f'<path d="M{cx - 1.8},{cy - 2.8} L{cx + 3},{cy} L{cx - 1.8},{cy + 2.8} Z" style="fill:{c}"/>')


def trace_icon(cx, cy, c="var(--fg)"):
    return "".join(f'<circle cx="{cx - 5}" cy="{cy - 5 + i * 5}" r="1.3" style="fill:{c}"/>'
                   + stroke(f"M{cx - 2},{cy - 5 + i * 5} H{cx + 7 - i * 2}", c, 1.3) for i in range(3))
