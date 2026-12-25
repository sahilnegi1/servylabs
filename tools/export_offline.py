"""Create a self-contained copy for file:// viewing on a laptop."""
import base64
import json
import os
import re
from pathlib import Path
from shutil import copyfile
from urllib.parse import urlsplit, urlunsplit

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "dist"


def inline(path, mime):
    encoded = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{encoded}"


def export(destination):
    # Only transform local references, preserving service fragments and enquiry topics.
    redirects = set(json.loads((ROOT / "redirects.json").read_text(encoding="utf-8")))
    destination.mkdir(exist_ok=False, parents=True)
    for source in sorted(SITE.rglob("*")):
        if not source.is_file():
            continue
        relative = source.relative_to(SITE)
        if source.suffix == ".html" and relative.parent.as_posix() in redirects:
            continue
        target = destination / relative
        target.parent.mkdir(exist_ok=True, parents=True)
        if source.suffix == ".html":
            def local(match):
                url = urlsplit(match[2])
                resolved = SITE / url.path.lstrip("/")
                if resolved.is_dir():
                    resolved = resolved / "index.html"
                if not resolved.is_file() or SITE not in resolved.resolve().parents:
                    raise ValueError(match[2])
                path = Path(os.path.relpath(resolved, source.parent)).as_posix()
                return match[1] + urlunsplit(("", "", path, url.query, url.fragment)) + '"'
            text = re.sub(r'((?:href|src)=")(/[^"]*)"', local, source.read_text(encoding="utf-8"))
            text = text.replace('<script type="module" src=', '<script defer src=')
        elif source.name == "office.css":
            icon = inline(SITE / "art/mark.svg", "image/svg+xml")
            text = source.read_text(encoding="utf-8").replace("url(art/mark.svg)", f'url("{icon}")')
        elif source.name == "office.js":
            helpers = (SITE / "logic.js").read_text(encoding="utf-8").replace("export function", "function").replace("export async function", "async function")
            code = source.read_text(encoding="utf-8")
            if not code.splitlines()[0].endswith("from './logic.js';"):
                raise ValueError("Check the entry point imports before exporting")
            text = "'use strict';\n" + helpers + "\n" + code.split("\n",1)[1]
            text = text.replace("import('./studio.js')", "Promise.resolve(window.ServieonStellar)")
        elif source.name in {"logic.js", "three.js", "studio.js"}:
            continue
        else:
            copyfile(source, target)
            continue
        target.write_text(text, encoding="utf-8")

    # Load the 3D engine only on About. Nested imports use data URLs to work on disk.
    engine = inline(SITE / "three.js", "text/javascript")
    studio = (SITE / "studio.js").read_text(encoding="utf-8").replace("'./three.js'", f"'{engine}'")
    module = base64.b64encode(studio.encode("utf-8")).decode("ascii")
    (destination / "stellar-local.js").write_text(
        f"window.ServieonStellar = import('data:text/javascript;base64,{module}');\n", encoding="utf-8")
    about = destination / "about/index.html"
    start = '<script defer src="../office.js">'
    about.write_text(about.read_text(encoding="utf-8").replace(
        start, '<script defer src="../stellar-local.js"></script>' + start), encoding="utf-8")


if __name__ == "__main__":
    import tempfile
    import shutil
    # Regenerate this derived folder without modifying unrelated files.
    with tempfile.TemporaryDirectory() as stage:
        temp = Path(stage) / "offline"
        export(temp)
        shutil.copytree(temp, ROOT / "offline", dirs_exist_ok=True)
    print("Open offline/index.html in your browser")
