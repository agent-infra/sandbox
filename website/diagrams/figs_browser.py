"""Browser figure: how clients reach Chromium."""
from archkit import edge, region
from figs_common import figure, mtext, note, rail
from figs_ui import (FG, MUTED, core_icon, fresh_ids, icon_square, layers_icon, status, strip_card, window,
                     window_icon)
from archkit import node, region
from archkit import edge
from figs_common import DAEMON, IMAGE, PROCESS, client, figure, rail


def caller(x, y, title, route, icon):
    """A small caller card: amber strip, an icon, the name and the route it uses."""
    return (strip_card(x, y, 136, 40) + icon_square(x + 9, y + 8, "cust", size=24) + icon(x + 21, y + 20, "var(--cust)")
            + note(x + 42, y + 17, title, "start", size=11.5, weight=600, color=FG)
            + mtext(x + 42, y + 32, route, "start", size=9.5, color=MUTED))


def path_card(x, y, title, detail, kind, icon):
    green = kind == "data"
    fill, line = ("var(--databg)", "var(--data)") if green else ("var(--extbg)", "var(--extline)")
    return (f'<rect x="{x}" y="{y}" width="264" height="40" rx="10" style="fill:{fill};stroke:{line};stroke-width:1.3"/>'
            + icon_square(x + 8, y + 8, kind if green else None, size=24) + icon(x + 20, y + 20)
            + note(x + 40, y + 25, title, "start", size=12, weight=600, color=FG)
            + note(x + 254, y + 25, detail, "end", size=10, color=MUTED))


def browser_cdp():
    fresh_ids()
    zones = (region(176, 28, 400, 132, "zone", "standalone aio daemon", lx=190, ly=48)
             + region(176, 178, 400, 152, "zone", "prebuilt image", lx=246, ly=198))
    callers = (caller(20, 52, "Agent", "/v1/browser/*", window_icon) + caller(20, 106, "Playwright", "cdp_url", window_icon)
               + caller(20, 206, "Agent", "/v1/browser/page/*", window_icon) + caller(20, 268, "Playwright", "/cdp/*", window_icon))
    middle = (path_card(286, 52, "aio daemon", "screenshot · tabs · cookies", "data", lambda cx, cy: core_icon(cx, cy, 6, "var(--data)"))
              + path_card(286, 206, "browser service", "page · tabs · network", "ext", window_icon)
              + path_card(286, 268, "CDP gateway", "launches Chromium", "ext", layers_icon))
    gate = rail(208, 258, 36, 120, ["nginx", ":8080"])
    tabs = ('<rect x="614" y="66" width="66" height="18" rx="5" style="fill:var(--node);stroke:var(--line);stroke-width:1"/>'
            + note(647, 79, "Greeter", size=9.5, weight=600, color=FG)
            + '<rect x="684" y="66" width="56" height="18" rx="5" style="fill:var(--zonebg);stroke:var(--line);stroke-width:1"/>'
            + note(712, 79, "Docs", size=9.5, color=MUTED))
    page = ('<rect x="612" y="92" width="156" height="18" rx="9" style="fill:var(--zonebg);stroke:var(--line);stroke-width:1"/>'
            + mtext(622, 104, "127.0.0.1:18780", "start", size=9, color=MUTED)
            + '<rect x="614" y="126" width="96" height="9" rx="4" style="fill:var(--fg);opacity:.75"/>'
            + "".join(f'<rect x="614" y="{146 + i * 14}" width="{150 - i * 26}" height="6" rx="3" style="fill:var(--line)"/>' for i in range(3))
            + '<rect x="614" y="196" width="152" height="70" rx="6" style="fill:var(--ctrlbg);stroke:var(--line);stroke-width:1"/>'
            + '<path d="M626,254 L656,226 L676,242 L700,216 L754,254 Z" style="fill:var(--ctrl);opacity:.45"/>'
            + '<circle cx="740" cy="214" r="7" style="fill:var(--cust);opacity:.7"/>'
            + status(614, 290, "CDP :9222", "ctrl"))
    chromium = window(600, 36, 180, 290, "Chromium", dots=True) + tabs + page
    lines = (edge([(156, 72), (286, 72)], "data") + edge([(550, 72), (600, 72)], "data")
             + edge([(156, 126), (600, 126)], "data")
             + edge([(156, 226), (286, 226)], "graydash") + edge([(550, 226), (600, 226)], "graydash")
             + edge([(156, 288), (286, 288)], "graydash") + edge([(550, 288), (600, 288)], "graydash"))
    return figure("Four ways to reach Chromium: daemon REST, direct CDP, and the image's browser service and CDP gateway", 350,
                  zones, lines, gate, callers, middle, chromium)


FIGURES = [
    ("aiod-browser-cdp", browser_cdp),
]
