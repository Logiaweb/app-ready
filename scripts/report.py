#!/usr/bin/env python3
"""Turn the app-ready report into one branded page (Logiaweb look, works offline and as a claude.ai artifact).

Usage: python3 report.py .app-ready/report.json .app-ready/report.html

report.json:
{
  "app": "Seal",
  "summary": ["Sign-in, clients, projects and pictures are real, in Supabase.", "..."],
  "real": [["Data", "one line"], ["Sign-in", "one line"], ...],
  "simulated": [["What", "why"], ...],                     # empty list = nothing simulated
  "security": [["table", "what another account saw", "what a visitor saw"], ...],
  "needs_you": [["What", "Where", "What I need from you", ["Step 1", "Step 2"]], ...],   # steps optional; empty list = ready
  "costs": [["Service", "Plan now", "When to upgrade"], ...]
}
"""
import html
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from brand import brand  # noqa: E402

e = html.escape

CSS = """
*{box-sizing:border-box;min-width:0}
body{margin:0;font:17px/1.55 var(--lw-font);overflow-x:clip}
h1,h2,h3,p{margin:0}
h1,h2,h3{font-weight:600;letter-spacing:-.03em;line-height:1.06;text-wrap:balance}
h1{font-size:clamp(36px,5.2vw,58px);letter-spacing:-.045em}
h2{font-size:clamp(24px,2.6vw,30px);margin-bottom:18px}
.wrap{max-width:1080px;margin:0 auto;padding-inline:max(5vw,16px)}
.top{padding-block:clamp(44px,6vw,88px) 28px}
.lw-logo{margin-bottom:36px}
.sum{margin-top:18px;display:grid;gap:6px;color:var(--lw-mute);font-size:19px;max-width:62ch;padding:0;list-style:none}
section{padding-block:clamp(28px,4vw,48px)}
.card{background:linear-gradient(180deg,#fff 0%,#fcfcfc 100%);border-radius:20px;box-shadow:var(--lw-shadow)}
.rows{padding:4px 22px}
.row{display:grid;grid-template-columns:180px minmax(0,1fr);gap:4px 24px;padding-block:14px;border-top:1px solid var(--lw-line)}
.row:first-child{border-top:0}
.row b{font-weight:600}.row span{color:var(--lw-mute)}
.sec{width:100%;border-collapse:collapse;font-size:16px}
.sec th{text-align:left;font:13px/1.4 var(--lw-mono);color:var(--lw-faint);font-weight:400;padding:14px 0 8px}
.sec td{padding:12px 0;border-top:1px solid var(--lw-line)}
.sec td:first-child{font-family:var(--lw-mono);font-size:14px}
.sec .ok{display:inline-flex;align-items:center;gap:8px}
.sec .ok::before{content:"";width:8px;height:8px;border-radius:50%;background:var(--lw-ink)}
.sec .bad{color:#b42318;font-weight:600}
.tbl{padding:0 22px 8px;overflow-x:auto}
.needs{background:var(--lw-soft);color:var(--lw-soft-ink);box-shadow:0 0 0 1px var(--lw-soft-line);border-radius:20px;padding:clamp(22px,4vw,36px)}
.needs h2{color:var(--lw-soft-ink)}
.needs>p{opacity:.85}
.need{border-top:1px solid var(--lw-soft-line)}
.need:first-of-type{border-top:0}
.need summary{list-style:none;cursor:pointer;display:grid;grid-template-columns:28px minmax(0,1fr) 32px;gap:4px 12px;align-items:start;padding-block:16px}
.need summary::-webkit-details-marker{display:none}
.need summary .i{font:14px/1.9 var(--lw-mono);opacity:.7}
.need summary b{font-weight:600}
.need summary small{display:block;font-size:inherit;opacity:.85;margin-top:2px}
.need summary .w{opacity:.7}
.need summary .arr{width:32px;height:32px;border-radius:50%;display:grid;place-items:center;background:#fff;box-shadow:0 0 0 1px var(--lw-soft-line);transition:transform .2s}
.need summary .arr::before{content:"";width:8px;height:8px;border-right:1.6px solid currentColor;border-bottom:1.6px solid currentColor;transform:translateY(-2px) rotate(45deg)}
.need[open] summary .arr{transform:rotate(180deg)}
.need summary:focus-visible{outline:2px solid var(--lw-soft-ink);outline-offset:4px;border-radius:8px}
.need ol{margin:0 0 18px 40px;padding:16px 20px 16px 36px;background:#fff;border-radius:14px;display:grid;gap:8px;color:var(--lw-ink)}
.need ol a{color:inherit}
.need .one{cursor:default}
@media(max-width:600px){.need summary{grid-template-columns:24px minmax(0,1fr) 32px;gap:4px 10px}.need ol{margin-left:0;padding:14px 16px 14px 32px}}
.costs .row{grid-template-columns:140px 200px minmax(0,1fr)}
.next{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:16px 24px;padding:22px}
.next p{color:var(--lw-mute);max-width:52ch}
.next h2{margin-bottom:6px}
@media(max-width:800px){.row,.costs .row{grid-template-columns:minmax(0,1fr);gap:2px}}
"""


def needs_block(needs):
    """Needs you: each item is [what, where, what I need] plus an optional 4th entry, a list of steps shown in a collapsible panel."""
    if not needs:
        return '<section><div class="needs"><h2>Needs you</h2><p>Nothing: it\'s ready.</p></div></section>'
    out = ['<section><div class="needs"><h2>Needs you</h2>']
    for i, n in enumerate(needs, 1):
        steps = n[3] if len(n) > 3 and n[3] else []
        head = (f'<span class="i">{i:02d}</span><span><b>{e(n[0])}</b> <span class="w">({e(n[1])})</span>'
                f'<small>{e(n[2])}</small></span>')
        if steps:
            out.append(f'<details class="need"><summary>{head}<span class="arr" aria-hidden="true"></span></summary>'
                       '<ol>' + "".join(f"<li>{link(s)}</li>" for s in steps) + '</ol></details>')
        else:
            out.append(f'<div class="need"><div class="one" style="display:grid;grid-template-columns:28px minmax(0,1fr);gap:4px 12px;padding-block:16px">{head}</div></div>')
    out.append("</div></section>")
    return "".join(out)


def link(text):
    """Escape a step and turn any https:// address in it into a link."""
    import re
    return re.sub(r"(https://[^\s<)]+[^\s<).,;:])", r'<a href="\1" target="_blank" rel="noopener">\1</a>', e(text))


def rows(items):
    return '<div class="card rows">' + "".join(
        '<div class="row">' + "".join((f"<b>{e(c)}</b>" if i == 0 else f"<span>{e(c)}</span>") for i, c in enumerate(it)) + "</div>"
        for it in items) + "</div>"


def cell(v):
    good = v.strip().lower() in ("nothing", "nothing.", "no access", "refused", "blocked", "none")
    return f'<span class="ok">{e(v)}</span>' if good else f'<span class="bad">{e(v)}</span>'


def page(d):
    app = e(d.get("app", "Your app"))
    o = [f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
         f'<title>App ready: {app}</title><style>LOGIAWEB_STYLE{CSS}</style></head><body>',
         f'<header class="wrap top"><a class="lw-logo" href="https://logiaweb.net" target="_blank" rel="noopener">LOGIAWEB_LOGO</a>'
         f'<h1>{app} is <em>real</em> now</h1>']
    if d.get("summary"):
        o.append('<ul class="sum">' + "".join(f"<li>{e(s)}</li>" for s in d["summary"]) + "</ul>")
    o.append('</header><main class="wrap">')
    if d.get("real"):
        o.append("<section><h2>What's real now</h2>" + rows(d["real"]) + "</section>")
    if d.get("simulated"):
        o.append("<section><h2>Still simulated</h2>" + rows(d["simulated"]) + "</section>")
    if d.get("security"):
        o.append('<section><h2>Who can see what</h2><p style="color:var(--lw-mute);margin:-8px 0 18px">Tested with a second account and with no account at all.</p>'
                 '<div class="card tbl"><table class="sec"><tr><th>Table</th><th>Another account saw</th><th>A visitor saw</th></tr>'
                 + "".join(f"<tr><td>{e(t)}</td><td>{cell(b)}</td><td>{cell(v)}</td></tr>" for t, b, v in d["security"])
                 + "</table></div></section>")
    o.append(needs_block(d.get("needs_you", [])))
    if d.get("costs"):
        o.append('<section class="costs"><h2>What it costs</h2>' + rows(d["costs"]) + "</section>")
    o.append('<section><div class="card next"><div><h2>Next: put it online</h2><p>Say "let\'s go live" in the chat: a production Supabase project, '
             'Vercel, your address in Supabase Auth, then analytics.</p></div>'
             '<a class="lw-cta" href="https://vercel.com/new" target="_blank" rel="noopener">Open Vercel</a></div></section>')
    o.append("</main></body></html>")
    return brand("".join(o))


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    data = json.loads(pathlib.Path(sys.argv[1]).read_text(encoding="utf-8"))
    pathlib.Path(sys.argv[2]).write_text(page(data), encoding="utf-8")
    print(sys.argv[2])
