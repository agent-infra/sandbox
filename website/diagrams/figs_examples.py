"""Example scenes: the figures on the examples pages, drawn as small interfaces (windows, a table, a chart, files).

Every scene shares one layout: the Agent bar on top, numbered calls dropping into a sandbox plate, results landing
back as chips in the bar. Contents (rows, code, output) are the ones the example pages actually print.
"""
from archkit import badge, edge, region, tag
from figs_common import edge2, figure, mtext, note
from figs_ui import (FG, MUTED, agent_bar, bar_chart, call, code, doc, file_chip, fresh_ids, glyph, pill, prompt,
                     strip_card, surface, swatch, window)

# ---- scenes -----------------------------------------------------------------------------------------------------

def code_execution_flow():
    """Examples › Code Execution: a CSV, two cells in one kernel, a chart file, the download."""
    fresh_ids()
    bar = agent_bar(file_chip(626, 31, "margin.png"))
    plate = region(20, 106, 760, 232, "zone", "sandbox  ·  /tmp/analysis", lx=764, ly=330, anchor="end")
    csv_rows = [("2026-01", "120", "80"), ("2026-02", "135", "82"), ("2026-03", "150", "90"),
                ("…", "…", "…"), ("2026-06", "180", "104")]
    tx, ty = 44, 166
    table = [f'<rect x="{tx - 2}" y="{ty}" width="158" height="18" rx="3" style="fill:var(--head)"/>',
             mtext(tx + 4, ty + 13, "month", "start", size=10, weight=700, color=MUTED),
             mtext(tx + 112, ty + 13, "revenue", "end", size=10, weight=700, color=MUTED),
             mtext(tx + 152, ty + 13, "cost", "end", size=10, weight=700, color=MUTED)]
    for i, (m, r, c) in enumerate(csv_rows):
        ry = ty + 18 + i * 18
        if i % 2:
            table.append(f'<rect x="{tx - 2}" y="{ry}" width="158" height="18" style="fill:var(--zebra)"/>')
        table += [mtext(tx + 4, ry + 13, m, "start", size=10, color=FG), mtext(tx + 112, ry + 13, r, "end", size=10, color=FG),
                  mtext(tx + 152, ry + 13, c, "end", size=10, color=FG)]
    csv = window(36, 136, 170, 152, "sales.csv", dots=False) + "".join(table)

    kx, ky = 254, 126
    cell = lambda n, yy: mtext(kx + 14, yy, f"[{n}]", "start", size=9.5, weight=600, color=MUTED)
    kernel = (window(kx, ky, 262, 196, "kernel · analysis", dots=False)
              + cell(1, ky + 44) + "".join(mtext(kx + 40, ky + 44 + i * 15, ln, "start", size=10, color=FG) for i, ln in enumerate(
                  ['df = pd.read_csv(".../sales.csv")', 'df["margin"] = df.revenue - df.cost', "print(df.margin.describe())"]))
              + f'<rect x="{kx + 40}" y="{ky + 86}" width="208" height="50" rx="5" style="fill:var(--zonebg);stroke:var(--line);stroke-width:.8"/>'
              + f'<rect x="{kx + 40}" y="{ky + 86}" width="3" height="50" style="fill:var(--data)"/>'
              + mtext(kx + 240, ky + 99, "stream", "end", size=9, weight=600, color="var(--data)")
              + "".join(code(kx + 52, ky + 100 + i * 14, ln)
                        for i, ln in enumerate(["count     6.000000", "mean     57.500000", "std      13.546217"]))
              + cell(2, ky + 160) + mtext(kx + 40, ky + 160, 'df.plot(x="month", kind="bar")', "start", size=10, color=FG)
              + mtext(kx + 40, ky + 175, 'plt.savefig(".../plot.png")', "start", size=10, color=FG))

    cx, cy = 564, 136
    chart = (window(cx, cy, 200, 172, "plot.png", dots=False)
             + bar_chart(cx + 18, cy + 40, 170, 86, [[120, 135, 150, 142, 168, 180], [80, 82, 90, 95, 99, 104]],
                         ["--ctrl", "--cust"], ["01", "02", "03", "04", "05", "06"])
             + swatch(cx + 44, cy + 160, "--ctrl", "revenue") + swatch(cx + 118, cy + 160, "--cust", "cost"))

    flow = (edge([(206, 170), (254, 170)], "data")
            + edge([(516, 286), (540, 286), (540, 222), (564, 222)], "data"))
    calls = (call(121, 56, 136, 1, "/v1/file/write")
             + call(340, 56, 126, 2, "/v1/jupyter/execute ×2")
             + call(482, 56, 126, 4, "DELETE session", "graydash")
             + call(664, 56, 136, 3, "/v1/file/download", two_way=True))
    return figure("Write a CSV, analyse and plot it in one Jupyter kernel, download the chart, delete the session", 356,
                  plate, csv, kernel, chart, flow, bar, calls)


def agent_task():
    """Examples › Agent Calls the Sandbox: four calls on one filesystem."""
    fresh_ids()
    bar = agent_bar(pill(650, 28, "result: 27", "data"))
    plate = region(20, 106, 760, 228, "zone", "sandbox  ·  one filesystem", lx=764, ly=326, anchor="end")
    data = doc(36, 136, 120, 116, "agent-data.txt", ["3", "7", "12", "5"], lh=15)
    term = (window(176, 136, 200, 104, "bash", dots=True)
            + prompt(188, 180, "wc -l /tmp/agent-data.txt", size=9.5)
            + mtext(188, 198, "4 /tmp/agent-data.txt", "start", size=9.5, color=FG)
            + pill(188, 208, "exit 0", "data", size=9.5))
    code = (window(396, 136, 228, 132, "python", dots=True)
            + "".join(mtext(410, 178 + i * 17, str(i + 1), "start", size=9.5, color=MUTED) for i in range(3))
            + "".join(mtext(426, 178 + i * 17, ln, "start", size=9.5, color=FG) for i, ln in enumerate(
                ["nums = [int(l) for l in open(…)]", "open(…, 'w').write(str(sum(nums)))", "print('sum written')"]))
            + f'<rect x="406" y="232" width="208" height="24" rx="5" style="fill:var(--zonebg);stroke:var(--line);stroke-width:.8"/>'
            + f'<rect x="406" y="232" width="3" height="24" style="fill:var(--data)"/>'
            + mtext(418, 248, "sum written", "start", size=9.5, color=FG)
            + mtext(606, 248, "stdout", "end", size=9, weight=600, color="var(--data)"))
    # The value sits in the middle of the body: between the rule under the name (y + 27) and the bottom edge.
    result = (doc(644, 136, 120, 116, "agent-result.txt", name_size=9.5)
              + mtext(704, 216, "27", size=24, weight=700, color="var(--data)"))
    flow = (edge([(156, 176), (176, 176)], "gray")
            + edge([(96, 252), (96, 306), (480, 306), (480, 268)], "gray")
            + edge([(624, 195), (644, 195)], "data"))
    labels = note(288, 300, "reads", size=10.5)
    calls = (call(96, 56, 136, 1, "/v1/file/write") + call(276, 56, 136, 2, "/v1/bash/exec")
             + call(510, 56, 136, 3, "/v1/code/execute") + call(704, 56, 136, 4, "/v1/file/read", two_way=True))
    return figure("One task in four calls on one filesystem: write the numbers, count them, sum them in Python, read 27 back",
                  352, plate, data, term, code, result, flow, labels, bar, calls)


def browser_use_flow():
    """Examples › Browser Use: serve a page, drive it with Playwright over CDP, save a screenshot."""
    fresh_ids()
    thumb = (f'<rect x="652" y="27" width="34" height="22" rx="3" style="fill:var(--node);stroke:var(--ctrl);stroke-width:1.1"/>'
             f'<line x1="652" y1="32" x2="686" y2="32" style="stroke:var(--ctrl);stroke-width:1"/>'
             f'<rect x="657" y="36" width="14" height="4" rx="1" style="fill:var(--line)"/>'
             f'<rect x="674" y="36" width="8" height="4" rx="1" style="fill:var(--ctrl)"/>'
             f'<rect x="657" y="43" width="16" height="2.5" rx="1" style="fill:var(--data)"/>'
             + mtext(692, 42, "greeter.jpg", "start", size=10.5, weight=600, color="var(--ctrl)"))
    bar = agent_bar(mtext(352, 42, "GET /v1/browser/info", "start", size=10, color=MUTED),
                    edge([(484, 38), (500, 38)], "gray"), pill(504, 28, "cdp_url", "gray"), thumb)
    plate = region(20, 106, 760, 250, "zone", "sandbox  ·  /tmp/webapp", lx=764, ly=348, anchor="end")
    files = doc(36, 136, 130, 92, "webapp/", ["index.html", "thanks.html"])
    server = (window(186, 136, 200, 92, "http.server", dots=True)
              + prompt(198, 178, "python3 -m http.server 18780", size=9.5)
              + mtext(198, 200, '"GET /index.html" 200', "start", size=9.5, color=MUTED))
    bx, by, bw, bh = 406, 126, 358, 204
    browser = (window(bx, by, bw, bh, "Greeter", dots=True, title_color=FG)
               + f'<rect x="{bx + 12}" y="{by + 32}" width="{bw - 24}" height="20" rx="10" style="fill:var(--zonebg);stroke:var(--line);stroke-width:1"/>'
               + mtext(bx + 26, by + 46, "127.0.0.1:18780/index.html", "start", size=10, color=MUTED)
               + f'<rect x="{bx + 24}" y="{by + 72}" width="170" height="26" rx="6" style="fill:var(--node);stroke:var(--ctrl);stroke-width:1.4"/>'
               + note(bx + 34, by + 89, "Ada", "start", size=12, weight=500, color=FG)
               + f'<line x1="{bx + 60}" y1="{by + 78}" x2="{bx + 60}" y2="{by + 93}" style="stroke:var(--ctrl);stroke-width:1.4"/>'
               + f'<rect x="{bx + 204}" y="{by + 72}" width="70" height="26" rx="6" style="fill:var(--ctrl)"/>'
               + note(bx + 239, by + 89, "Greet", size=12, weight=600, color="var(--panel)")
               + tag(bx + 109, by + 114, "fill", "ctrl", mono=True) + tag(bx + 239, by + 114, "click", "ctrl", mono=True)
               + note(bx + 24, by + 150, "hello, Ada", "start", size=14, weight=600, color="var(--data)")
               + note(bx + 24, by + 180, "Thanks", "start", size=11.5, weight=500, color="var(--ctrl)")
               + f'<line x1="{bx + 24}" y1="{by + 183}" x2="{bx + 63}" y2="{by + 183}" style="stroke:var(--ctrl);stroke-width:1"/>')
    flow = (edge([(166, 182), (186, 182)], "gray") + edge([(386, 196), (406, 196)], "gray"))
    calls = (call(101, 56, 136, 1, "/v1/file/write") + call(286, 56, 136, 2, "/v1/bash/exec")
             + call(534, 56, 126, 3, "Playwright · CDP", two_way=True, mono=False)
             + edge([(668, 126), (668, 58)], "gray") + tag(668, 90, "page.screenshot()", "gray", mono=True))
    return figure("Serve a page from the sandbox, fill and click it with Playwright over CDP, save greeter.jpg", 374,
                  plate, files, server, browser, flow, bar, calls)


def mcp_flow():
    """Examples › MCP: one endpoint, the handshake, the built-in tools, a structured result."""
    fresh_ids()
    host = (strip_card(20, 70, 150, 62, side="top")
            + note(95, 98, "MCP host", size=13, weight=600, color=FG) + note(95, 116, "agent", size=11, color=MUTED))
    channel = (edge([(170, 101), (470, 101)], "data") + mtext(316, 80, "POST /mcp", size=10.5, weight=600, color=MUTED)
               + "".join(badge(x - 30, 101, i + 1, "num", r=8) + pill(x - 18, 92, m, "data", size=10)
                         for i, (x, m) in enumerate(((206, "initialize"), (304, "tools/list"), (402, "tools/call")))))
    daemon = ('<g class="node c-data emph"><rect x="470" y="30" width="310" height="262" rx="12"/></g>'
              + note(486, 54, "aio daemon", "start", size=13, weight=600, color=FG)
              + mtext(764, 54, "/mcp", "end", size=12, weight=600, color=FG))
    tools = [("~/", "data", "files", "sandbox_file_operations"), ("$_", "data", "commands", "sandbox_execute_bash"),
             ("py", "data", "code", "sandbox_execute_code"), ("://", "mid", "browser", "browser_get_info")]
    rows = "".join(surface(486, 68 + i * 54, 278, 46, rx=8) + glyph(494, 76 + i * 54, mark, kind)
                   + note(534, 88 + i * 54, label, "start", size=12, weight=600, color=FG)
                   + mtext(534, 104 + i * 54, name, "start", size=10, color=MUTED)
                   for i, (mark, kind, label, name) in enumerate(tools))
    result = (window(20, 180, 410, 86, "result", dots=False)
              + code(34, 222, '{"content": [{"type": "text",')
              + code(34, 237, '              "text": "{\\"action\\":\\"write\\", …}"}],')
              + code(34, 252, ' "isError": false}', color="var(--data)"))
    back = edge([(470, 224), (430, 224)], "gray")
    return figure("An MCP host calls POST /mcp: initialize, tools/list, tools/call; built-in tools answer with content and isError",
                  312, host, channel, daemon, rows, result, back)


def terminal_flow():
    """Examples › Interactive Terminal: one PTY session keeps its state across REST calls and a WebSocket."""
    fresh_ids()
    agent = strip_card(20, 40, 120, 262) + note(80, 175, "Agent", size=13, weight=600, color=FG)
    plate = region(330, 22, 450, 298, "zone", "sandbox")
    wx, wy = 346, 48
    lines = [(84, "~", "cd /tmp && export GREETING=hello"), (102, "/tmp", "pwd && echo $GREETING"), (120, None, "/tmp"),
             (138, None, "hello"), (162, "/tmp", 'read -p "name: " n && echo "hi $n"'), (180, None, "name: Ada"),
             (198, None, "hi Ada"), (222, "/tmp", "uname -s"), (240, None, "Linux"), (258, "/tmp", "▌")]
    term = window(wx, wy, 418, 226, "demo-1 · bash", dots=True)
    for y, where, txt in lines:
        y += 4
        if where is None:
            term += mtext(wx + 14, y, txt, "start", size=10.5, color=MUTED)
        else:
            term += (mtext(wx + 14, y, f"{where} $", "start", size=10.5, weight=700, color="var(--data)")
                     + mtext(wx + 14 + (len(where) + 3) * 6.3, y, txt, "start", size=10.5, color=FG))
    arrows = (edge([(140, 60), (346, 60)], "data") + tag(243, 49, "sessions/create · demo-1", "data", mono=True)
              + edge([(140, 97), (346, 97)], "data") + tag(243, 86, "POST /v1/shell/exec ×2", "data", mono=True)
              + edge([(140, 175), (346, 175)], "data") + tag(243, 164, "exec · async  +  write Ada", "data", mono=True)
              + edge2([(140, 235), (346, 235)], "data") + tag(243, 224, "/v1/shell/ws", "data", mono=True)
              + edge([(330, 292), (140, 292)], "async")
              + mtext(228, 284, "restore_output → terminal_restored", size=9.5, weight=600, color="var(--async)"))
    return figure("One PTY session keeps cd and export across REST calls and a WebSocket; a reattach replays the output", 330,
                  plate, agent, term, arrows)


FIGURES = [
    ("aiod-code-execution-flow", code_execution_flow),
    ("aiod-agent-task", agent_task),
    ("aiod-browser-use-flow", browser_use_flow),
    ("aiod-mcp-flow", mcp_flow),
    ("aiod-terminal-flow", terminal_flow),
]
