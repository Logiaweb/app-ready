#!/usr/bin/env python3
"""Apply the Logiaweb look to an HTML page so it works offline and inside claude.ai artifacts.

Usage: python3 brand.py path/to/page.html

Replaces LOGIAWEB_STYLE (put it inside the page's <style>) with the brand CSS and the Inter Tight font,
replaces each LOGIAWEB_LOGO with the inline Logiaweb logo, and adds the "Made by Logiaweb" footer
before </body> if it isn't there.
"""
import base64
import itertools
import pathlib
import re
import sys

assets = pathlib.Path(__file__).resolve().parent.parent / "assets"
FOOT = ('<footer class="lw-foot"><a href="https://logiaweb.net" target="_blank" rel="noopener" aria-label="Made by Logiaweb">'
        '<span>Made by</span>LOGIAWEB_LOGO</a></footer>')
_n = itertools.count(1)


def logo() -> str:
    """The logo as inline SVG, with ids made unique so it can appear more than once on a page."""
    svg = (assets / "logiaweb-logo.svg").read_text(encoding="utf-8")
    k = next(_n)
    svg = re.sub(r'id="([^"]+)"', lambda m: f'id="{m.group(1)}_{k}"', svg)
    svg = re.sub(r'url\(#([^)]+)\)', lambda m: f'url(#{m.group(1)}_{k})', svg)
    return re.sub(r'<svg width="\d+" height="\d+"', '<svg class="lw-logo-svg" role="img" aria-label="Logiaweb"', svg, count=1)


def brand(html: str) -> str:
    css = (assets / "logiaweb.css").read_text(encoding="utf-8")
    font = base64.b64encode((assets / "InterTight.woff2").read_bytes()).decode("ascii")
    css = css.replace("LW_FONT_SRC", "data:font/woff2;base64," + font)
    if "LOGIAWEB_STYLE" in html:
        html = html.replace("LOGIAWEB_STYLE", css)
    else:
        html = html.replace("</head>", "<style>" + css + "</style></head>", 1)
    if 'class="lw-foot"' not in html:
        html = html.replace("</body>", FOOT + "</body>", 1) if "</body>" in html else html + FOOT
    while "LOGIAWEB_LOGO" in html:
        html = html.replace("LOGIAWEB_LOGO", logo(), 1)
    return html


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    page = pathlib.Path(sys.argv[1])
    page.write_text(brand(page.read_text(encoding="utf-8")), encoding="utf-8")
    print(f"Styled {page}")
