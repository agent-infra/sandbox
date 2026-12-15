"""Guide figures: what the AIO Sandbox container holds, and where the agent runs relative to it."""
from archkit import edge, layer, node, region
from figs_common import AGENT, DAEMON, IMAGE, PROCESS, figure, rail


def sandbox_overview():
    actors = (node(20, 74, 130, 60, "Agent", "REST · SDK · MCP", **AGENT) + node(20, 200, 130, 60, "Person", "browser tab", **AGENT))
    box = region(190, 20, 590, 340, "zone", "AIO Sandbox", lx=226)
    tools = (region(250, 50, 510, 112, "zone2", "agent tools")
             + node(266, 82, 200, 64, "aio daemon", "shell · files · code · MCP", **DAEMON)
             + node(482, 82, 262, 64, "Chromium", "CDP gateway · browser-tools", **PROCESS))
    views = (region(250, 180, 510, 100, "zone2", "human surfaces")
             + node(266, 212, 152, 52, "VNC", "/vnc", **IMAGE) + node(428, 212, 152, 52, "code-server", "/code-server/", **IMAGE)
             + node(590, 212, 154, 52, "preview proxy", "/proxy/{port}", **IMAGE))
    disk = node(250, 298, 510, 44, "one filesystem", None)
    edges = edge([(150, 104), (250, 104)], "data") + edge([(150, 230), (250, 230)], "ctrl")
    return figure("AIO Sandbox: one container behind port 8080, with agent tools, human surfaces and one filesystem", 380,
                  box, rail(190, 190, 44, 270, ["nginx", ":8080"]), actors, tools, views, disk, edges)


def inside(stack):
    """The container both agent figures share; stack adds the sandboxes behind it."""
    back = (layer(222, 8, 560, 236, "zone", "") + layer(206, 24, 560, 236, "zone", "")) if stack else ""
    return (back + region(190, 40, 560, 236, "zone", "AIO Sandbox", lx=226)
            + rail(190, 158, 44, 150, ["nginx", ":8080"])
            + node(420, 80, 150, 64, "aio daemon", "shell · files · code", **DAEMON)
            + node(600, 80, 130, 64, "Chromium", "CDP", **PROCESS)
            + node(250, 196, 480, 44, "one filesystem", None)
            + edge([(570, 112), (600, 112)], "data")
            + edge([(495, 144), (495, 196)], "data") + edge([(665, 144), (665, 196)], "gray"))


def agent_calls_sandbox():
    agent = node(20, 82, 130, 60, "Agent", "REST · SDK · MCP", **AGENT)
    return figure("The agent runs outside and calls the sandbox through port 8080", 296,
                  inside(True), agent, edge([(150, 112), (420, 112)], "data"))


def agent_in_sandbox():
    agent = node(250, 82, 130, 60, "Agent process", "127.0.0.1:8080", **AGENT)
    body = inside(False) + agent + edge([(380, 112), (420, 112)], "data") + edge([(315, 142), (315, 196)], "data")
    # No caller outside, so shift the container left to keep the figure centred.
    return figure("The agent process runs inside the sandbox and shares its filesystem", 296,
                  f'<g transform="translate(-59,0)">{body}</g>')


FIGURES = [
    ("aio-sandbox-overview", sandbox_overview),
    ("aio-agent-calls-sandbox", agent_calls_sandbox),
    ("aio-agent-in-sandbox", agent_in_sandbox),
]
