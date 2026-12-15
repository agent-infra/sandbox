"""Code figures: how a run picks its backend, the kernel and REPL pools, and idle memory."""
from figs_ui import (FG, MUTED, agent_card, chips, core_icon, ctag, daemon_card, fresh_ids, icon_square, status,
                     surface, window, window_icon)
from archkit import edge, node, region, text
from figs_common import AGENT, DAEMON, NATIVE, PROCESS, figure, msg, mtext, note


_heads = iter(range(1, 1000))


def lite_head(cx, y, w, title, sub=None, accent="mid", main=False, h=46):
    """A light column head: hairline card, soft shadow, a 3 px colour strip on top; the main one gets a pale fill."""
    x, n = cx - w / 2, next(_heads)
    strip = {"data": "var(--data)", "cust": "var(--cust)", "mid": "var(--async)"}[accent]
    fill, line = ("var(--databg)", "var(--data)") if main else ("var(--node)", "var(--line)")
    s = (f'<clipPath id="lh{n}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8"/></clipPath>'
         f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
         f'style="fill:{fill};filter:drop-shadow(0 1px 2px var(--shadow))"/>'
         f'<rect x="{x}" y="{y}" width="{w}" height="3" clip-path="url(#lh{n})" style="fill:{strip}"/>'
         f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" style="fill:none;stroke:{line};stroke-width:1.2"/>')
    if sub:
        return (s + note(cx, y + 22, title, size=13, weight=600, color="var(--fg)")
                + mtext(cx, y + 37, sub, size=10.5, color="var(--muted)"))
    return s + note(cx, y + 29, title, size=13, weight=600, color="var(--fg)")


def soft_lifeline(x, y1, y2):
    return (f'<line x1="{x}" y1="{y1}" x2="{x}" y2="{y2}" '
            f'style="stroke:var(--line);stroke-width:1;stroke-dasharray:2 5"/>')


def code_backends():
    xa, xd, xe, xk, xn = 64, 258, 414, 566, 716
    top, rows, bottom = 136, (165, 223, 281), 310
    heads_ = (lite_head(xa, 22, 100, "Agent", accent="cust") + lite_head(xd, 22, 132, "aio daemon", accent="data", main=True)
              + lite_head(xe, 22, 126, "Jupyter server", "endpoint") + lite_head(xk, 22, 126, "ipykernel", "kernel")
              + lite_head(xn, 22, 126, "REPL", "native"))
    lines = "".join(soft_lifeline(x, 68, 356) for x in (xa, xd, xe, xk, xn))
    alt = (f'<rect x="78" y="{top}" width="706" height="{bottom - top}" rx="10" '
           f'style="fill:none;stroke:var(--zone);stroke-width:1.1;stroke-dasharray:5 4"/>'
           + "".join(f'<line x1="78" y1="{y}" x2="784" y2="{y}" style="stroke:var(--zone);stroke-width:1;stroke-dasharray:3 4"/>'
                     for y in (194, 252))
           + f'<rect x="88" y="{top - 9}" width="168" height="18" style="fill:var(--panel)"/>'
           + note(96, top + 4, "Python: first that applies", "start", size=11.5, weight=600)
           + f'<rect x="624" y="{top - 9}" width="148" height="18" rx="9" '
           f'style="fill:var(--head);stroke:var(--zone);stroke-width:1"/>'
           + mtext(698, top + 4, "AIO_CODE_BACKEND=auto", size=10.5))
    when = (mtext(94, rows[0] - 3, "AIO_JUPYTER_ENDPOINT", "start", size=10, color="var(--fg)")
            + note(94, rows[0] + 13, "reachable", "start", size=11)
            + mtext(94, rows[1] - 3, "ipykernel", "start", size=10.5, color="var(--fg)")
            + note(94, rows[1] + 13, "importable", "start", size=11)
            + note(94, rows[2] - 3, "otherwise,", "start", size=11)
            + note(94, rows[2] + 13, "and all JavaScript", "start", size=11))
    m = [msg(xa, xd, 104, "POST /v1/code/execute"),
         msg(xd, xe, rows[0], "execute"),
         msg(xd, xk, rows[1], "execute_request", at=490),
         msg(xd, xn, rows[2], "{code, timeout_ms}", at=641),
         msg(xd, xa, 338, "status · outputs", "gray")]
    return figure("How /v1/code/execute picks the backend that runs Python", 372, lines, alt, heads_, when, *m)


def jupyter_kernel():
    fresh_ids()
    agent = agent_card(20, 96, 96, 124, sub="SDK")
    daemon = daemon_card(196, 88, 140, 140, sub="kernel client")
    server = ('<rect x="392" y="24" width="378" height="50" rx="12" style="fill:var(--node);stroke:var(--zone);'
              'stroke-width:1.2;stroke-dasharray:5 4"/>' + icon_square(404, 34, size=30) + window_icon(419, 49)
              + note(446, 46, "Jupyter server", "start", size=12.5, weight=600, color=FG)
              + mtext(446, 63, "AIO_JUPYTER_ENDPOINT", "start", size=10, color=MUTED)
              + status(650, 40, "preferred", "data"))
    cells = [("In [1]", 'title = "Report"'), ("In [2]", 'display(HTML(f"<b>{title}</b>"))')]
    notebook = (window(392, 96, 378, 180, "ipykernel · session", dots=True)
                + "".join(mtext(406, 140 + i * 22, g, "start", size=9.5, weight=600, color=MUTED)
                          + mtext(452, 140 + i * 22, c, "start", size=10.5, color=FG) for i, (g, c) in enumerate(cells))
                + '<rect x="452" y="174" width="304" height="40" rx="6" style="fill:var(--zonebg);stroke:var(--line);stroke-width:.8"/>'
                + '<rect x="452" y="174" width="3" height="40" style="fill:var(--ctrl)"/>'
                + mtext(406, 199, "Out", "start", size=9.5, weight=600, color=MUTED)
                + note(466, 199, "Report", "start", size=14, weight=700, color=FG)
                + mtext(748, 188, "display_data", "end", size=9, weight=600, color="var(--ctrl)")
                + mtext(748, 205, "text/html", "end", size=9, color=MUTED)
                + chips(406, 238, ["stream", "execute_result", "display_data"]))
    native = (surface(150, 254, 230, 48, rx=10) + icon_square(160, 263, "data", size=30) + core_icon(175, 278, 6.5, "var(--data)")
              + note(200, 275, "native REPL", "start", size=12, weight=600, color=FG)
              + mtext(200, 292, "AIO_CODE_BACKEND=native", "start", size=9.5, color=MUTED))
    lines = (edge([(116, 158), (196, 158)], "data") + edge([(336, 176), (392, 176)], "data")
             + edge([(266, 88), (266, 49), (392, 49)], "graydash") + edge([(266, 228), (266, 254)], "gray"))
    tags = ctag(156, 147, "/v1/jupyter/*", size=9) + ctag(364, 165, "ZMQ") + ctag(329, 49, "if reachable", "gray", size=9)
    return figure("The daemon runs cells in an embedded ipykernel over ZMQ, unless a reachable Jupyter server is configured", 318,
                  agent, daemon, server, notebook, native, lines, tags)


def jupyter_footprint():
    x0, scale = 210, 4.16
    rows_a = [("ipykernel", 60.7, "mid"), ("Node.js REPL, warm", 45.2, "data"), ("aio daemon", 14.6, "data")]
    rows_b = [("Python web app", 120.0, "ext"), ("Jupyter server", 102.3, "ext"), ("ipykernel", 59.8, "mid"), ("supervisord", 23.0, "ext")]
    fill = {"mid": ("var(--midbg)", "var(--async)"), "data": ("var(--databg)", "var(--data)"), "ext": ("var(--extbg)", "var(--extline)")}
    s = []
    for t in range(0, 126, 25):
        x = x0 + t * scale
        s.append(f'<line x1="{x}" y1="40" x2="{x}" y2="300" style="stroke:var(--grid);stroke-width:1"/>')
        s.append(mtext(x, 318, str(t), size=10.5))
    s.append(note(x0 + 125 * scale, 338, "per-process RSS at idle, shared pages counted in each · MB", "end", size=11))

    def group(y, title, total, rows):
        g = [text(x0 - 190, y, title, "nt", "start"), mtext(780, y, total, "end", size=12, weight=700, color="var(--fg)")]
        for i, (name, mb, kind) in enumerate(rows):
            by = y + 14 + i * 28
            bg, line = fill[kind]
            g.append(note(x0 - 10, by + 13, name, "end", size=12, color="var(--fg)"))
            g.append(f'<rect x="{x0}" y="{by}" width="{mb * scale:.1f}" height="18" rx="4" style="fill:{bg};stroke:{line};stroke-width:1.1"/>')
            g.append(mtext(x0 + mb * scale + 8, by + 13, f"{mb:.1f}", "start", size=11, color="var(--fg)"))
        return "".join(g)

    s.append(group(36, "aio daemon + embedded kernel", "69.8 MB · 8 processes", rows_a))
    s.append(group(160, "1.x image + Jupyter", "248.4 MB · 9 processes", rows_b))
    return figure("Idle memory: the aio daemon with one warm kernel against the 1.x image with Jupyter", 352, *s)


FIGURES = [
    ("aiod-code-backends", code_backends),
    ("aiod-jupyter-kernel", jupyter_kernel),
    ("aiod-jupyter-footprint", jupyter_footprint),
]
