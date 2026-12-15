"""Terminal figure: what a dropped socket or a daemon restart does to a PTY session."""
from archkit import cross, edge
from figs_common import AGENT, DAEMON, NATIVE, band, figure, heads, lifeline, msg, self_msg

XA, XD, XP = 130, 400, 670
COLS = [(XA, 150, "Agent", None, AGENT), (XD, 170, "aio daemon", None, DAEMON), (XP, 150, "PTY session", "bash", NATIVE)]


def frame(top, bottom):
    return heads(20, COLS) + "".join(lifeline(x, 70, bottom) for x in (XA, XD, XP))


def terminal_reconnect():
    b = [band(30, 88, 740, 86, "attached"),
         band(30, 192, 740, 96, "socket drops", "deny"),
         band(30, 306, 740, 180, "reattach"),
         band(30, 504, 740, 58, "shell exits"),
         band(30, 580, 740, 118, "daemon restarts", "deny")]
    m = [msg(XA, XD, 122, "/v1/shell/ws?session_id=s1"),
         msg(XP, XD, 154, None, "async"), msg(XD, XA, 154, "output", "async"),
         edge([(XD - 4, 226), (XA + 4, 226)], "deny", arrow=False), cross((XA + XD) / 2, 226),
         msg(XP, XD, 256, "output", "async"), self_msg(XD, 256, "buffer", side=-1, mono=False),
         msg(XA, XD, 340, "/v1/shell/ws?session_id=s1"),
         msg(XD, XA, 372, "ready", "gray"),
         msg(XD, XA, 404, "restore_output", "async"),
         msg(XD, XA, 436, "terminal_restored", "gray"),
         msg(XP, XD, 468, None, "async"), msg(XD, XA, 468, "output", "async"),
         msg(XP, XD, 540, "exit", "gray"), msg(XD, XA, 540, "process_exit", "gray"),
         msg(XA, XD, 614, "/v1/shell/ws?session_id=s1"),
         msg(XD, XA, 646, "terminal_session_not_found", "deny"),
         msg(XA, XD, 678, "POST /v1/shell/sessions/create")]
    return figure("Reattach a PTY session after a dropped socket; recreate it after a daemon restart", 718,
                  *b, frame(20, 708), *m)


FIGURES = [
    ("aiod-terminal-reconnect", terminal_reconnect),
]
