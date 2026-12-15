"""Top-of-page figures for the tool pages: Bash, Shell, File, Node.js and CDP, in the light-card style of figs_ui."""
from archkit import cross, edge, region
from figs_common import card as card_window
from figs_common import edge2, figure, mtext, note
from figs_common import pill as code_strip
from figs_ui import (FG, MUTED, agent_card, chips, ctag, daemon_card, edit_icon, fresh_ids, icon_square, layers_icon,
                     prompt, search_icon, status, surface, transfer_icon, watch_icon, window, window_icon)


def bash_exec():
    fresh_ids()
    session = (region(420, 40, 360, 266, "zone") + mtext(434, 62, "session_id", "start", size=12, weight=700, color=FG)
               + note(766, 62, "cwd · user · output history", "end", size=11))
    sync = (window(436, 80, 328, 76, "bash -c", dots=True) + prompt(450, 124, "pwd && ls -la", size=10.5)
            + note(450, 145, "exits after the command", "start", size=10.5) + status(680, 115, "exit 0", "data"))
    background = (window(436, 196, 328, 96, "bash -c", dots=True)
                  + prompt(450, 238, "python3 -u -m http.server 3000", size=10.5)
                  + status(676, 225, "running", "ctrl") + chips(450, 258, ["output", "write", "kill"]))
    lost = (edge([(600, 156), (600, 196)], "deny", arrow=False) + cross(600, 172) + ctag(658, 172, "cd · export", "deny"))
    lines = (edge([(96, 106), (276, 106)], "data") + edge([(386, 106), (436, 106)], "ctrl")
             + edge([(436, 132), (386, 132)], "gray") + edge([(276, 132), (96, 132)], "gray")
             + edge([(96, 222), (276, 222)], "data") + edge([(386, 222), (436, 222)], "ctrl")
             + edge([(276, 248), (96, 248)], "gray")
             + edge([(96, 274), (276, 274)], "data") + edge([(386, 274), (436, 274)], "data"))
    tags = (ctag(186, 95, "POST /v1/bash/exec") + ctag(186, 121, "stdout · stderr · exit_code", "gray")
            + ctag(186, 211, "exec · async_mode: true") + ctag(186, 237, "command_id", "gray")
            + ctag(186, 263, "output · write · kill"))
    return figure("Each /v1/bash/exec call runs a new process: a sync call returns its result, "
                  "an async call returns an id for output, input and kill", 330,
                  session, agent_card(20, 60, 76, 236), daemon_card(276, 60, 110, 236), sync, background, lost, lines, tags)


def shell_pty():
    fresh_ids()
    rest = agent_card(20, 40, 110, 96, sub="REST")
    ui = agent_card(20, 166, 110, 112, sub="WebSocket", title="web terminal", icon=window_icon)
    daemon = (daemon_card(316, 40, 124, 240, cy=148)
              + surface(330, 212, 96, 56, rx=8) + mtext(378, 226, "scrollback", size=9.5, weight=600, color=MUTED)
              + "".join(f'<rect x="340" y="{232 + i * 7}" width="{76 - i * 14}" height="3" rx="1.5" style="fill:var(--line)"/>'
                        for i in range(4)))
    term = (window(480, 56, 284, 200, "PTY session", dots=True)
            + "".join(mtext(494, 100 + i * 18, a, "start", size=10.5, weight=700, color="var(--data)")
                      + mtext(494 + (len(a) + 1) * 6.3, 100 + i * 18, b, "start", size=10.5, color=FG)
                      for i, (a, b) in enumerate([("~ $", "cd /tmp"), ("/tmp $", "export NAME=Ada"), ("/tmp $", "python3"),
                                                  (">>>", "1 + 1")]))
            + mtext(494, 172, "2", "start", size=10.5, color=MUTED)
            + mtext(494, 190, ">>> ▌", "start", size=10.5, weight=700, color="var(--data)")
            + "".join(f'<line x1="{752 - i * 4}" y1="248" x2="756" y2="{244 - i * 4}" style="stroke:var(--muted);stroke-width:1"/>'
                      for i in range(3)))
    pulse = "".join(f'<circle cx="{150 + i * 12}" cy="196" r="2.2" style="fill:var(--data);opacity:{0.9 - i * 0.3:.1f}"/>'
                    for i in range(3))
    lines = (edge([(130, 88), (316, 88)], "data") + edge([(440, 88), (480, 88)], "data")
             + edge2([(130, 196), (316, 196)], "data") + edge2([(440, 196), (480, 196)], "data")
             + edge([(316, 250), (130, 250)], "async"))
    tags = (ctag(223, 77, "exec · write · view · kill") + ctag(240, 185, "input · output · resize")
            + ctag(223, 239, "restore_output", "async"))
    return figure("A PTY session that keeps its directory, variables and programs, driven over REST and a WebSocket", 300,
                  rest, ui, daemon, term, lines, pulse, tags)


def file_ops():
    fresh_ids()
    agent = agent_card(20, 62, 100, 118)
    panel = ('<rect x="150" y="26" width="630" height="178" rx="14" style="fill:var(--databg);stroke:var(--data);'
             'stroke-width:1.6;filter:drop-shadow(0 2px 4px var(--shadow))"/>'
             + note(166, 50, "aio daemon", "start", size=13, weight=700, color=FG)
             + mtext(764, 50, "/v1/file/*", "end", size=12, weight=600, color=FG))
    groups = [("read & edit", edit_icon, [["read", "write"], ["replace"], ["str_replace_editor"]]),
              ("search", search_icon, [["list", "stat", "glob"], ["find", "grep"]]),
              ("transfer", transfer_icon, [["upload", "download"], ["mkdir", "copy"], ["move", "delete"]]),
              ("watch", watch_icon, [["watch", "poll"], ["wait"], ["SSE events"]])]
    cards = ""
    for i, (title, icon, rows) in enumerate(groups):
        x = 166 + i * 152
        cards += (surface(x, 64, 142, 126, rx=10) + icon_square(x + 12, 76) + icon(x + 27, 91)
                  + note(x + 52, 96, title, "start", size=12.5, weight=600, color=FG)
                  + "".join(chips(x + 12, 118 + r * 22, row) for r, row in enumerate(rows)))
    base = ('<rect x="162" y="246" width="606" height="58" rx="12" style="fill:var(--zonebg);stroke:var(--line);'
            'stroke-width:1;opacity:.55"/>'
            '<rect x="156" y="240" width="618" height="58" rx="12" style="fill:var(--zonebg);stroke:var(--line);stroke-width:1.2;'
            'filter:drop-shadow(0 1px 3px var(--shadow))"/>'
            + icon_square(170, 254) + layers_icon(185, 268, "var(--fg)")
            + note(212, 265, "one filesystem", "start", size=12.5, weight=600, color=FG)
            + note(212, 283, "shared with commands, terminals, code and browser downloads", "start", size=10.5, color=MUTED)
            + chips(560, 260, ["~/project", "data.csv"]))
    links = (edge([(120, 121), (150, 121)], "data")
             + "".join(edge([(237 + i * 152, 190), (237 + i * 152, 240)], "data") for i in range(3))
             + edge([(693, 240), (693, 190)], "async"))
    return figure("Four groups of /v1/file/* operations on the one filesystem that commands, terminals, code and the browser share",
                  320, agent, panel, cards, base, links)


def nodejs_exec():
    fresh_ids()
    agent = agent_card(20, 40, 76, 234)
    daemon = daemon_card(262, 40, 110, 234)
    stateless = (region(400, 20, 380, 132, "zone2")
                 + mtext(414, 42, "stateful: false (default)", "start", size=11.5, weight=600, color=FG)
                 + code_strip(416, 56, 348, 32, "fresh REPL", [("globalThis.count = 1", FG), ("→ 1", MUTED)])
                 + code_strip(416, 100, 348, 32, "fresh REPL", [("globalThis.count += 1", FG), ("→ NaN", "var(--cust)")]))
    stateful = (region(400, 166, 380, 128, "zone2")
                + mtext(414, 188, "stateful: true + session_id", "start", size=11.5, weight=600, color=FG)
                + card_window(416, 202, 232, 78, "REPL · js-repl",
                              ["globalThis.count = 1", ("globalThis.count += 1  → 2", "var(--data)")], kind="data")
                + surface(660, 202, 104, 78, rx=10)
                + note(672, 222, "globals", "start", size=11, weight=600, color=MUTED)
                + mtext(672, 248, "count", "start", size=11, color=FG)
                + mtext(752, 248, "2", "end", size=13, weight=700, color="var(--data)")
                + note(672, 268, "kept in memory", "start", size=9.5, color=MUTED))
    calls = "".join(edge([(96, y), (262, y)], "data") + edge([(372, y), (416, y)], "data") for y in (72, 116, 248, 266))
    tags = ctag(179, 61, "POST /v1/nodejs/execute") + ctag(179, 236, "session_id: js-repl")
    return figure("Node.js calls are stateless by default; stateful: true with a session_id keeps one REPL and its globals", 310,
                  agent, daemon, stateless, stateful, calls, tags)


def cdp_connect():
    fresh_ids()
    client = agent_card(20, 30, 140, 228, sub="Puppeteer · DevTools", title="Playwright", icon=window_icon)
    daemon = daemon_card(330, 24, 150, 108, sub="rewrites the address")
    proxy = (surface(330, 176, 172, 70, rx=12) + icon_square(342, 196) + layers_icon(357, 211, "var(--fg)")
             + note(382, 208, "proxy", "start", size=13, weight=600, color=FG)
             + note(382, 226, "nginx :8080 in images", "start", size=9.5, color=MUTED))
    tabs = "".join(f'<rect x="{572 + i * 60}" y="152" width="54" height="16" rx="4" '
                   f'style="fill:{"var(--ctrlbg)" if i == 0 else "var(--zonebg)"};stroke:var(--line);stroke-width:1"/>'
                   + mtext(599 + i * 60, 164, t, size=9, color="var(--ctrl)" if i == 0 else MUTED)
                   for i, t in enumerate(["Elements", "Console", "Network"]))
    rows = "".join(f'<rect x="{574 + (i % 2) * 10}" y="{180 + i * 16}" width="{150 - (i * 23) % 70}" height="5" rx="2.5" '
                   f'style="fill:var(--line)"/>' for i in range(6))
    chromium = window(560, 120, 220, 170, "Chromium · CDP :9222", dots=True) + tabs + rows
    lines = (edge([(160, 52), (330, 52)], "data") + edge([(330, 84), (160, 84)], "gray")
             + edge([(480, 64), (670, 64), (670, 120)], "gray")
             + edge2([(160, 211), (330, 211)], "data") + edge2([(502, 211), (560, 211)], "data"))
    tags = (ctag(245, 41, "① GET /v1/browser/info") + ctag(245, 73, "cdp_url", "gray")
            + ctag(575, 53, "/json/version", "gray") + ctag(245, 200, "② WebSocket /cdp/devtools/*", size=9.5))
    return figure("Get cdp_url from /v1/browser/info, then open a WebSocket to Chromium through the proxy", 310,
                  client, daemon, proxy, chromium, lines, tags)


FIGURES = [
    ("aiod-bash-exec", bash_exec),
    ("aiod-shell-pty", shell_pty),
    ("aiod-file-ops", file_ops),
    ("aiod-nodejs-exec", nodejs_exec),
    ("aiod-cdp-connect", cdp_connect),
]
