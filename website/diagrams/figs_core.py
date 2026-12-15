"""Daemon overview figures: architecture, existing environment, capabilities, permissions."""
from archkit import cross, edge, frame, layer, legend, legend_width, nic, node, region, tag, text
from figs_common import AGENT, DAEMON, NATIVE, PROCESS, W, card, figure, mtext, note
from figs_ui import (chips, core_icon, env_badge, folder_icon, fresh_ids, icon_square, layers_icon, sparkle, strip_card,
                     surface, terminal_icon, window_icon)


def overview():
    zone = region(190, 20, 590, 360, "zone", "your host · container · VM")
    agent = node(20, 155, 120, 100, "Agent", "SDK · MCP client", **AGENT)
    daemon = (node(290, 50, 160, 310, "", None, **DAEMON)
              + text(370, 186, "aio daemon", "nt", "middle")
              + mtext(370, 212, "/v1/*", color="var(--fg)")
              + mtext(370, 231, "/v2/computer/*", color="var(--fg)")
              + mtext(370, 250, "/mcp", color="var(--fg)"))
    code = (region(500, 50, 260, 130, "zone2", "Code")
            + node(514, 84, 110, 36, "commands", **NATIVE) + node(636, 84, 110, 36, "files", **NATIVE)
            + node(514, 128, 110, 36, "terminal", **NATIVE) + node(636, 128, 110, 36, "interpreters", **NATIVE))
    browser = region(500, 200, 260, 70, "zone2", "Browser") + node(616, 212, 130, 46, "Chromium", "CDP", **PROCESS)
    desktop = region(500, 290, 260, 70, "zone2", "Desktop") + node(616, 302, 130, 46, "computer-use", ":18100", **PROCESS)
    edges = (edge([(140, 180), (290, 180)], "data")
             + edge([(140, 230), (290, 230)], "graydash")
             + edge([(450, 115), (500, 115)], "data")
             + edge([(450, 235), (616, 235)], "data")
             + edge([(450, 325), (616, 325)], "data"))
    ports = nic(290, 180, 64, 22, ":18091") + nic(190, 230, 92, 22, "nginx :8080") + mtext(262, 223, ":8091", size=11)
    items = [("s:data", "in the daemon"), ("s:mid", "separate process"), ("graydash", "prebuilt image")]
    key = legend((W - legend_width(items)) / 2, 408, items)
    return figure("aio daemon: one process between the agent and the machine", 424,
                  zone, agent, daemon, code, browser, desktop, edges, ports, key)


def existing_environment():
    fresh_ids()
    # the environment: three stacked cards fading towards the back, each with its own tab
    stage = (f'<rect x="322" y="40" width="458" height="284" rx="14" style="fill:var(--zonebg);stroke:var(--line);'
             f'stroke-width:1.1;opacity:.5"/>'
             f'<rect x="306" y="56" width="458" height="284" rx="14" style="fill:var(--zonebg);stroke:var(--line);'
             f'stroke-width:1.1;opacity:.78;filter:drop-shadow(0 1px 3px var(--shadow))"/>'
             f'<rect x="290" y="72" width="458" height="284" rx="14" style="fill:var(--zonebg);stroke:var(--line);'
             f'stroke-width:1.2;filter:drop-shadow(0 2px 4px var(--shadow))"/>'
             + env_badge(334, 40, "desktop", "desktop") + env_badge(318, 56, "VM", "VM")
             + env_badge(302, 80, "container", "container"))
    agent = (strip_card(20, 151, 120, 110, side="top") + icon_square(65, 166, "cust") + sparkle(80, 181, 7.5, "var(--cust)")
             + note(80, 217, "Agent", size=13, weight=600, color="var(--fg)")
             + note(80, 235, "SDK · MCP client", size=10.5, color="var(--muted)"))
    n = 1
    bridge = (f'<defs><linearGradient id="hb{n}" gradientUnits="userSpaceOnUse" x1="140" y1="0" x2="316" y2="0">'
              f'<stop offset="0" style="stop-color:var(--cust)"/><stop offset="1" style="stop-color:var(--data)"/>'
              f'</linearGradient></defs>'
              f'<path d="M140,206 H316" style="fill:none;stroke:url(#hb{n});stroke-width:1.8" marker-end="url(#a-data)"/>'
              + f'<rect x="145" y="177" width="140" height="19" rx="9.5" style="fill:var(--panel);stroke:var(--line);stroke-width:1"/>'
              + mtext(215, 190, "HTTP · WebSocket · MCP", size=9.5, weight=600, color="var(--muted)"))
    daemon = (f'<rect x="310" y="160" width="162" height="92" rx="16" style="fill:none;stroke:var(--data);stroke-width:6;opacity:.14"/>'
              + f'<rect x="316" y="166" width="150" height="80" rx="12" style="fill:var(--databg);stroke:var(--data);'
                f'stroke-width:1.6;filter:drop-shadow(0 2px 4px var(--shadow))"/>'
              + icon_square(328, 178, "data") + core_icon(343, 193, 7.5, "var(--data)")
              + note(368, 192, "aio daemon", "start", size=13.5, weight=700, color="var(--fg)")
              + f'<rect x="328" y="217" width="80" height="18" rx="9" style="fill:var(--panel);stroke:var(--data);stroke-width:1"/>'
              + mtext(368, 230, "one binary", size=10, weight=600, color="var(--data)"))
    caps = [(106, "toolchain", terminal_icon, ["bash", "python", "node"]),
            (176, "projects", folder_icon, ["src/", "data/", "README.md"]),
            (246, "apps", window_icon, ["browser", "GUI", "services"])]
    cards = "".join(surface(512, y, 222, 60) + icon_square(524, y + 10) + draw(539, y + 25)
                    + note(564, y + 24, title, "start", size=12.5, weight=600, color="var(--fg)")
                    + chips(564, y + 33, items)
                    for y, title, draw, items in caps)
    links = (edge([(466, 206), (489, 206), (489, 136), (512, 136)], "data")
             + edge([(466, 206), (512, 206)], "data")
             + edge([(466, 206), (489, 206), (489, 276), (512, 276)], "data"))
    base = (f'<rect x="306" y="318" width="428" height="28" rx="9" style="fill:var(--head);stroke:var(--zone);'
            f'stroke-width:1;stroke-dasharray:4 3"/>'
            + layers_icon(328, 331) + note(346, 336, "your image", "start", size=12, weight=600, color="var(--fg)")
            + note(416, 336, "·  OS & dependencies", "start", size=11, color="var(--muted)"))
    return figure("The aio daemon, one binary, added to the container, VM or desktop you already have; your image, toolchain, "
                  "projects and apps stay in place", 376, stage, agent, bridge, base, links, cards, daemon)


def leaf(x, y, title, route, corner=None, cat="data", missing=False):
    """A capability leaf: what the daemon looks for, the routes it enables, and a platform or port in the corner."""
    cls = "node new c-ext" if missing else f"node c-{cat}"
    s = (f'<g class="{cls}"><rect x="{x}" y="{y}" width="214" height="46" rx="10"/></g>'
         + text(x + 14, y + 19, title, "nt", "start")
         + mtext(x + 14, y + 36, route, "start", size=11, color="var(--fg)"))
    if corner:
        s += mtext(x + 202, y + 17, corner, "end", size=10.5)
    if missing:
        s += mtext(x + 202, y + 36, "503", "end", size=11, weight=700, color="var(--deny)")
    return s


def capabilities():
    root = node(290, 20, 220, 40, "", None) + mtext(400, 45, "GET /v1/capabilities", size=13, weight=600, color="var(--fg)")
    spine = (edge([(400, 60), (400, 80)], "gray", arrow=False)
             + edge([(143, 96), (143, 80), (657, 80), (657, 96)], "gray", arrow=False)
             + edge([(400, 80), (400, 96)], "gray", arrow=False))
    branches = node(20, 96, 246, 40, "Code") + node(277, 96, 246, 40, "Browser") + node(534, 96, 246, 40, "Desktop")
    ticks = (edge([(38, 136), (38, 341)], "gray", arrow=False) + edge([(295, 136), (295, 173)], "gray", arrow=False)
             + edge([(552, 136), (552, 173)], "gray", arrow=False)
             + "".join(edge([(38, y), (52, y)], "gray", arrow=False) for y in (173, 229, 285, 341))
             + edge([(295, 173), (309, 173)], "gray", arrow=False) + edge([(552, 173), (566, 173)], "gray", arrow=False))
    leaves = (leaf(52, 150, "bash · sh", "/v1/bash/* · /v1/shell/*", "Linux")
              + leaf(52, 206, "PowerShell 7", "/v1/powershell/*", "Windows")
              + leaf(52, 262, "python3 · node", "/v1/code/* · /v1/nodejs/*")
              + leaf(52, 318, "ipykernel", "/v1/jupyter/*", "Linux")
              + leaf(309, 150, "Chromium", "/v1/browser/*", "CDP :9222", cat="mid")
              + leaf(566, 150, "computer-use", "/v2/computer/*", ":18100", missing=True))
    items = [("s:data|s:mid", "found"), ("d:ext", "not found")]
    key = legend(780 - legend_width(items), 345, items)
    return figure("What GET /v1/capabilities probes, grouped as Code, Browser and Desktop, and the routes each enables", 384,
                  root, spine, branches, ticks, leaves, key)


def permission_model():
    guard = (frame(250, 44, 190, 152, "sg")
             + mtext(250, 34, "AIO_ALLOWED_ORIGINS · AIO_API_KEY", "start", size=11, weight=600, color="var(--deny)"))
    agent = node(20, 90, 140, 60, "Agent", "SDK · MCP client", **AGENT)
    daemon = node(266, 60, 158, 120, "aio daemon", "daemon account", **DAEMON)
    out = (node(580, 47, 200, 56, "commands · PTY · REPL", "run as user (native)", **NATIVE)
           + node(580, 137, 200, 56, "files", "owner: user · root with sudo"))
    edges = (edge([(160, 110), (266, 110)], "data")
             + edge([(160, 140), (238, 140)], "deny", arrow=False) + cross(244, 140)
             + edge([(424, 75), (580, 75)], "ctrl")
             + edge([(424, 165), (580, 165)], "data"))
    tags = (tag(205, 99, "API key", "data") + tag(201, 129, "403 · 401", "deny", mono=True)
            + tag(510, 64, "AIO_DEFAULT_USER", "ctrl", mono=True) + tag(510, 154, "daemon access", "data"))
    return figure("Requests pass the origin and key checks; processes run as the request user, files use the daemon's access",
                  216, guard, agent, daemon, out, edges, tags)


def gate_rail(cx, y1, y2, gap=None):
    """A gate as a tall rail; gap=(top, bottom) leaves an open slot drawn dashed."""
    style = 'style="fill:var(--head);stroke:var(--muted);stroke-width:1.2"'
    if not gap:
        return f'<rect x="{cx - 20}" y="{y1}" width="40" height="{y2 - y1}" rx="7" {style}/>'
    g1, g2 = gap
    return (f'<rect x="{cx - 20}" y="{y1}" width="40" height="{g1 - y1}" rx="7" {style}/>'
            f'<rect x="{cx - 20}" y="{g2}" width="40" height="{y2 - g2}" rx="7" {style}/>'
            f'<rect x="{cx - 20}" y="{g1 + 3}" width="40" height="{g2 - g1 - 6}" rx="5" '
            f'style="fill:none;stroke:var(--muted);stroke-width:1;stroke-dasharray:3 3"/>')


def auth_cors():
    g1, g2 = 240, 430
    lanes = {"preflight": 84, "public": 128, "key": 172, "origin": 216, "nokey": 260}
    client = node(20, 56, 90, 228, "Client", "browser · SDK", **AGENT)
    gates = (gate_rail(g1, 60, 284) + gate_rail(g2, 60, 284, gap=(110, 146))
             + text(g1, 32, "Origin", "nt", "middle", 12.5) + mtext(g1, 48, "AIO_ALLOWED_ORIGINS", size=10.5)
             + text(g2, 32, "API key", "nt", "middle", 12.5) + mtext(g2, 48, "AIO_API_KEY", size=10.5))
    daemon = (node(500, 104, 280, 92, "", None, **DAEMON) + text(640, 144, "aio daemon", "nt", "middle")
              + mtext(640, 166, "/v1/* · /v2/computer/* · /mcp", size=11, color="var(--fg)"))
    strip = card(500, 222, 130, 92, "child env",
                 [(k, "var(--deny)") for k in ("AIO_API_KEY", "SANDBOX_API_KEY", "JWT_PUBLIC_KEY")], kind=None)
    strip = strip.replace('fill:var(--deny)"', 'fill:var(--deny);text-decoration:line-through"')
    child = node(660, 240, 120, 52, "child process", "commands · code", **NATIVE)
    y = lanes
    lines = (edge([(110, y["preflight"]), (g1 - 20, y["preflight"])], "gray")
             + edge([(110, y["public"]), (500, y["public"])], "data")
             + edge([(110, y["key"]), (500, y["key"])], "data")
             + edge([(110, y["origin"]), (g1 - 26, y["origin"])], "deny", arrow=False) + cross(g1 - 20, y["origin"])
             + edge([(110, y["nokey"]), (g2 - 26, y["nokey"])], "deny", arrow=False) + cross(g2 - 20, y["nokey"])
             + edge([(570, 196), (570, 222)], "ctrl") + edge([(630, 266), (660, 266)], "data"))
    words = (tag(165, y["preflight"] - 11, "OPTIONS → 204", "gray", mono=True)
             + tag(165, y["public"] - 11, "GET /health", "data", mono=True)
             + tag(335, y["public"] - 11, "public path", "data")
             + tag(165, y["key"] - 11, "valid key", "data")
             + tag(165, y["origin"] - 11, "other Origin", "deny")
             + mtext(g1 + 30, y["origin"] + 4, "403", "start", size=12, weight=700, color="var(--deny)")
             + tag(165, y["nokey"] - 11, "no key", "deny")
             + mtext(g2 + 30, y["nokey"] + 4, "401", "start", size=12, weight=700, color="var(--deny)")
             + note(582, 214, "spawn", "start", size=11, color="var(--ctrl)"))
    return figure("Requests pass the Origin check, then the API key check unless the path is public; "
                  "child processes start without the daemon's keys", 334,
                  client, gates, daemon, strip, child, lines, words)


FIGURES = [
    ("aiod-overview", overview),
    ("aiod-existing-environment", existing_environment),
    ("aiod-capabilities", capabilities),
    ("aiod-permission-model", permission_model),
    ("aiod-auth-cors", auth_cors),
]
