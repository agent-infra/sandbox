"""Watching a directory: create, let a command write, long-poll with a cursor, stop."""

from figs_common import AGENT, DAEMON, NATIVE, band, figure, heads, lifeline, msg


def watch_flow():
    xa, xd, xc, xf = 80, 300, 500, 690
    cols = [(xa, 130, "Agent", None, AGENT), (xd, 150, "aio daemon", None, DAEMON),
            (xc, 150, "command", "bash", NATIVE), (xf, 150, "/tmp/demo", None, {})]
    b = [band(24, 264, 752, 144, "long-poll with a cursor")]
    m = [msg(xa, xd, 110, "POST /v1/file/watch"), msg(xd, xf, 110, "watch", "ctrl", at=595),
         msg(xd, xa, 140, "watcher_id", "gray"),
         msg(xa, xd, 174, "/v1/bash/exec"), msg(xd, xc, 174, "start", "ctrl"),
         msg(xc, xf, 206, "report.txt · build.done"),
         msg(xf, xd, 238, "create · write", "async", at=595),
         msg(xa, xd, 298, "poll · cursor=0"),
         msg(xd, xa, 326, "events · cursor=3", "async"),
         msg(xa, xd, 362, "poll · cursor=3 · timeout=30"),
         msg(xd, xa, 394, "events after 3", "async"),
         msg(xa, xd, 438, "DELETE …/watch/{id}"), msg(xd, xf, 438, "stop", "ctrl", at=595)]
    lines = heads(20, cols) + "".join(lifeline(x, 70, 454) for x in (xa, xd, xc, xf))
    return figure("Watch a directory, let a command write into it, long-poll the events with a cursor, then stop", 464,
                  *b, lines, *m)


FIGURES = [
    ("aiod-watch-flow", watch_flow),
]
