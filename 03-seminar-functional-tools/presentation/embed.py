"""Обновить встроенные в презентацию SVG после сборки графов."""
from base64 import b64encode
from pathlib import Path
import re

base = Path(__file__).parent
page = base / "slides.html"
html = page.read_text(encoding="utf-8")
for version in ("before", "after", "callgraph-before", "callgraph-after"):
    filename = version if version.startswith("callgraph-") else f"focus-{version}"
    svg = (base.parent / "diagrams" / f"{filename}.svg").read_bytes()
    url = "data:image/svg+xml;base64," + b64encode(svg).decode()
    pattern = rf'(<img class="graph" data-graph="{version}" src=")[^"]*"'
    html, count = re.subn(pattern, rf'\g<1>{url}"', html)
    if count != 1:
        raise ValueError(version)
page.write_text(html, encoding="utf-8")
