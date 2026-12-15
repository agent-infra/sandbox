"""Render the aio daemon and AIO Sandbox figures as standalone SVGs.

    python3 render.py                    # every figure -> ../docs/public/architecture/<name>.svg and <name>.dark.svg
    python3 render.py --only a,b         # just these figures
    python3 render.py --preview DIR      # also the arch-atlas HTML pages with the 10 px layout grid, for drawing
    python3 render.py --qa DIR           # also screenshots at docs width: light on white, dark on #121212

Figures live in the figs_*.py modules, one per group; each exports FIGURES = [(name, fn)] where fn returns
page(title, svg(w, h, body, label)). Colours come only from the theme variables in archkit.CSS, so one drawing
gives both files; the docs theme shows the one matching html.dark. Keep previews and screenshots outside the repo.
"""
import importlib
import pathlib
import sys

sys.dont_write_bytecode = True

from archkit import qa_shots, standalone  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE.parent / "docs" / "public" / "architecture"
MODULES = ["figs_core", "figs_tasks", "figs_terminal", "figs_code", "figs_browser", "figs_desktop", "figs_guide", "figs_tools", "figs_examples"]


def figures():
    found = []
    for module in MODULES:
        try:
            found += importlib.import_module(module).FIGURES
        except ModuleNotFoundError as error:
            if error.name != module:
                raise
    return found


def option(argv, flag):
    return argv[argv.index(flag) + 1] if flag in argv else None


def main(argv):
    only = option(argv, "--only")
    wanted = set(only.split(",")) if only else None
    selected = [(name, fn) for name, fn in figures() if wanted is None or name in wanted]
    missing = (wanted or set()) - {name for name, _ in selected}
    if missing:
        sys.exit(f"unknown figure(s): {', '.join(sorted(missing))}")
    preview = option(argv, "--preview")
    for name, fn in selected:
        page_html = fn()
        (OUT / f"{name}.svg").write_text(standalone(page_html), encoding="utf-8")
        (OUT / f"{name}.dark.svg").write_text(standalone(page_html, "dark"), encoding="utf-8")
        if preview:
            pathlib.Path(preview).mkdir(parents=True, exist_ok=True)
            (pathlib.Path(preview) / f"{name}.html").write_text(page_html, encoding="utf-8")
        print("wrote", f"docs/public/architecture/{name}.svg + {name}.dark.svg")
    qa = option(argv, "--qa")
    if qa:
        for shot in qa_shots([name for name, _ in selected], OUT, qa):
            print("shot", shot)


if __name__ == "__main__":
    main(sys.argv[1:])
