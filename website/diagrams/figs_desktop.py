"""Desktop figures: the computer-use worker behind the daemon, and a person on the same terminal, browser and desktop."""
from figs_ui import (FG, MUTED, agent_card, camera_icon, clock_icon, ctag, daemon_card, film_icon, fresh_ids, icon_square,
                     pointer_icon, surface, tree_icon, window_icon)
from figs_common import note
from archkit import edge, nic, node, tag, text
from figs_common import AGENT, DAEMON, IMAGE, NATIVE, PROCESS, figure, mtext, rail


def monitor(x, y, w, h, title, sub):
    """A desktop drawn as a screen on a stand."""
    cx = x + w / 2
    return (node(x, y, w, h, title, sub)
            + f'<path d="M{cx - 10},{y + h} L{cx - 14},{y + h + 12} L{cx + 14},{y + h + 12} L{cx + 10},{y + h} Z" '
            f'style="fill:var(--node);stroke:var(--line);stroke-width:1.2"/>'
            + f'<line x1="{cx - 26}" y1="{y + h + 12}" x2="{cx + 26}" y2="{y + h + 12}" '
            f'style="stroke:var(--line);stroke-width:1.6;stroke-linecap:round"/>')


def route(x, y, name):
    w = len(name) * 6.3 + 18
    return (f'<g class="chip"><rect x="{x}" y="{y}" width="150" height="26" rx="6"/></g>'
            + mtext(x + 75, y + 17, name, size=10.5, color="var(--fg)")) if w <= 150 else ""


def mini_window(x, y, w, h, lines=3, accent=None):
    """A small desktop window: title bar with dots, a few content bars."""
    s = (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="5" style="fill:var(--node);stroke:var(--line);stroke-width:1;'
         f'filter:drop-shadow(0 1px 2px var(--shadow))"/>'
         f'<path d="M{x},{y + 12} V{y + 5} Q{x},{y} {x + 5},{y} H{x + w - 5} Q{x + w},{y} {x + w},{y + 5} V{y + 12} Z" style="fill:var(--head)"/>'
         + "".join(f'<circle cx="{x + 7 + i * 6}" cy="{y + 6}" r="1.8" style="fill:var({c});opacity:.8"/>'
                   for i, c in enumerate(("--deny", "--cust", "--data"))))
    s += "".join(f'<rect x="{x + 8}" y="{y + 20 + i * 9}" width="{w - 16 - i * 14}" height="4" rx="2" style="fill:var(--line)"/>'
                 for i in range(lines))
    if accent:
        s += f'<rect x="{x + 8}" y="{y + h - 18}" width="{w - 16}" height="11" rx="3" style="fill:var({accent});opacity:.8"/>'
    return s


def computer_action():
    fresh_ids()
    agent = agent_card(20, 24, 130, 100)
    daemon = daemon_card(20, 186, 130, 104, sub="proxy")
    rows = [(pointer_icon, "actions", "29 types"), (camera_icon, "observation", "screenshot"),
            (tree_icon, "accessibility", "nodes"), (window_icon, "apps · windows", ""), (clock_icon, "wait_for · trace", ""),
            (film_icon, "recordings", "")]
    panel = ('<rect x="200" y="24" width="214" height="282" rx="14" style="fill:var(--midbg);stroke:var(--async);stroke-width:1.5;'
             'filter:drop-shadow(0 2px 4px var(--shadow))"/>'
             + note(216, 48, "computer-use", "start", size=13, weight=700, color=FG)
             + mtext(402, 48, ":18100", "end", size=11, weight=600, color=MUTED))
    for i, (icon, name, detail) in enumerate(rows):
        y = 62 + i * 39
        mark = icon(219, y + 9) if icon is pointer_icon else icon(225, y + 17)
        panel += (surface(212, y, 190, 32, rx=8) + icon_square(216, y + 4, size=24) + mark
                  + mtext(248, y + 20, name, "start", size=10.5, weight=600, color=FG)
                  + note(394, y + 20, detail, "end", size=9.5, color=MUTED))
    screen = ('<rect x="476" y="28" width="304" height="196" rx="12" style="fill:var(--node);stroke:var(--line);stroke-width:1.3;'
              'filter:drop-shadow(0 2px 4px var(--shadow))"/>'
              '<rect x="486" y="38" width="284" height="176" rx="6" style="fill:var(--zonebg)"/>'
              '<rect x="486" y="38" width="284" height="12" rx="3" style="fill:var(--head)"/>'
              '<path d="M612,224 L606,238 H650 L644,224 Z" style="fill:var(--node);stroke:var(--line);stroke-width:1.2"/>'
              '<line x1="592" y1="238" x2="664" y2="238" style="stroke:var(--line);stroke-width:2;stroke-linecap:round"/>'
              + mini_window(500, 62, 136, 96) + mini_window(600, 104, 156, 100, lines=2, accent="--ctrl")
              + '<rect x="604" y="181" width="148" height="19" rx="4" style="fill:none;stroke:var(--data);stroke-width:1.3;stroke-dasharray:3 2"/>'
              + '<circle cx="676" cy="190" r="12" style="fill:none;stroke:var(--ctrl);stroke-width:1.3;opacity:.45"/>'
              + '<circle cx="676" cy="190" r="6" style="fill:var(--ctrl);opacity:.3"/>'
              + pointer_icon(676, 190, "var(--fg)", "var(--panel)"))
    frames = (film_icon(492, 275, "var(--muted)")
              + "".join(f'<rect x="{510 + i * 66}" y="256" width="58" height="38" rx="4" style="fill:var(--zonebg);stroke:var(--line);stroke-width:1"/>'
                        f'<rect x="{516 + i * 66}" y="{262 + (i % 2) * 4}" width="26" height="16" rx="2" style="fill:var(--node);stroke:var(--line);stroke-width:.8"/>'
                        for i in range(4))
              + mtext(780, 308, "recordings", "end", size=9.5, weight=600, color=MUTED))
    lines = (edge([(85, 124), (85, 186)], "data") + edge([(150, 238), (200, 238)], "data")
             + edge([(414, 110), (476, 110)], "data") + edge([(476, 150), (414, 150)], "async")
             + edge([(402, 275), (484, 275)], "gray"))
    tags = (ctag(85, 155, "/v2/computer/*") + ctag(445, 99, "input") + ctag(445, 139, "screen", "async")
            + ctag(445, 264, "mp4", "gray", size=9))
    return figure("The daemon proxies /v2/computer/* to the computer-use worker, which drives and watches the desktop", 324,
                  agent, daemon, panel, screen, frames, lines, tags)


def human_in_loop():
    actors = (node(20, 40, 110, 56, "Agent", "tool calls", **AGENT) + node(20, 244, 110, 56, "Person", "browser tab", **AGENT))
    middle = node(240, 44, 120, 48, "aio daemon", None, **DAEMON) + node(240, 248, 120, 48, "viewers", None, **IMAGE)
    shared = (node(370, 144, 120, 52, "PTY session", None, **NATIVE) + node(505, 144, 120, 52, "Chromium", None, **PROCESS)
              + node(640, 144, 120, 52, "desktop", "X display"))
    agent_bus = (edge([(130, 68), (240, 68)], "data") + edge([(360, 68), (700, 68), (700, 144)], "data")
                 + edge([(430, 68), (430, 144)], "data") + edge([(565, 68), (565, 144)], "data"))
    person_bus = (edge([(130, 272), (240, 272)], "ctrl") + edge([(360, 272), (700, 272), (700, 196)], "ctrl")
                  + edge([(430, 272), (430, 196)], "ctrl") + edge([(565, 272), (565, 196)], "ctrl"))
    tags = "".join(tag(x, 108, r, "data", mono=True) for x, r in ((430, "/v1/shell/*"), (565, "/v1/browser/*"), (700, "/v2/computer/*")))
    tags += "".join(tag(x, 234, r, "ctrl", mono=True) for x, r in ((430, "/terminal"), (565, "/browser-ui"), (700, "/vnc")))
    return figure("An agent and a person on the same terminal, browser and desktop, both through port 8080", 320,
                  rail(190, 170, 44, 280, ["nginx", ":8080"]), actors, middle, shared, agent_bus, person_bus, tags)


FIGURES = [
    ("aiod-computer-action", computer_action),
    ("aiod-human-in-loop", human_in_loop),
]
