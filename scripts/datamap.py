#!/usr/bin/env python3
"""Turn the data map into one page to approve (Logiaweb look, works offline and as a claude.ai artifact).

Usage: python3 datamap.py .app-ready/data-map.json .app-ready/data-map.html

The page shows what becomes real, the tables with their fields, who sees what and which screens use
them, the links between tables, what people without an account see, and the decisions as picks.
"Copy the prompt" gives the approved map back to the chat. See assets/data-map-example.json.
"""
import html
import json
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from brand import brand  # noqa: E402

e = html.escape


def title_html(t):
    return re.sub(r"\*([^*]+)\*", r"<em>\1</em>", e(t))


CSS = """
*{box-sizing:border-box;min-width:0}
body{margin:0;font:17px/1.55 var(--lw-font);overflow-x:clip;padding-bottom:110px}
h1,h2,h3,p{margin:0}
h1,h2,h3{font-weight:600;letter-spacing:-.03em;line-height:1.06;text-wrap:balance}
h1{font-size:clamp(36px,5.2vw,58px);letter-spacing:-.045em}
h2{font-size:clamp(24px,2.6vw,30px);margin-bottom:8px}
.sub{color:var(--lw-mute);margin-bottom:22px;max-width:64ch}
.wrap{max-width:1120px;margin:0 auto;padding-inline:max(5vw,16px)}
.top{padding-block:clamp(44px,6vw,88px) 20px}
.lw-logo{margin-bottom:36px}
.lede{margin-top:18px;color:var(--lw-mute);font-size:19px;max-width:62ch}
section{padding-block:clamp(28px,4vw,48px)}
.card{background:linear-gradient(180deg,#fff 0%,#fcfcfc 100%);border-radius:20px;box-shadow:var(--lw-shadow)}
.rows{padding:4px 22px}
.row{display:grid;grid-template-columns:minmax(0,1.1fr) minmax(0,1fr) minmax(0,1.4fr);gap:6px 24px;padding-block:14px;border-top:1px solid var(--lw-line);align-items:baseline}
.row:first-child{border-top:0}
.row b{font-weight:600}.row .where{color:var(--lw-faint);font:13px/1.4 var(--lw-mono);overflow-wrap:anywhere}
.tag{display:inline-block;font-size:12px;font-weight:600;padding:3px 9px;border-radius:999px;margin-right:8px;vertical-align:1px}
.tag.real{background:var(--lw-ink);color:#fff}
.tag.sim{background:#e9e9e9;color:var(--lw-mute)}
.tables{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px}
.table{padding:22px;display:flex;flex-direction:column;gap:14px}
.table h3{font:600 20px/1.2 var(--lw-mono);letter-spacing:0}
.table .about{color:var(--lw-mute);margin-top:-6px}
.fields{width:100%;border-collapse:collapse;font-size:15px}
.fields td{padding:7px 0;border-top:1px solid var(--lw-line);vertical-align:top}
.fields td:first-child{font-family:var(--lw-mono);font-size:13.5px;padding-right:14px;white-space:nowrap}
.fields td:nth-child(2){font-family:var(--lw-mono);font-size:13px;color:var(--lw-faint);padding-right:14px;white-space:nowrap}
.fields td:last-child{color:var(--lw-mute)}
.who{background:var(--lw-soft);color:var(--lw-soft-ink);box-shadow:0 0 0 1px var(--lw-soft-line);border-radius:12px;padding:10px 14px;font-size:15px}
.who b{font-weight:600}
.chips{display:flex;flex-wrap:wrap;gap:6px}
.chips span{font-size:13px;padding:4px 10px;border-radius:999px;background:var(--lw-bg);box-shadow:0 0 0 1px var(--lw-line);color:var(--lw-mute)}
ul.links{margin:0;padding:0;list-style:none;display:grid;gap:8px}
ul.links li{padding-left:22px;position:relative}
ul.links li::before{content:"";position:absolute;left:4px;top:.7em;width:8px;height:2px;background:var(--lw-faint)}
.public{padding:22px}
.decide{background:var(--lw-soft);color:var(--lw-soft-ink);box-shadow:0 0 0 1px var(--lw-soft-line);border-radius:20px;padding:clamp(22px,4vw,36px)}
.decide h2{color:var(--lw-soft-ink);margin-bottom:14px}
.q{padding-block:14px;border-top:1px solid var(--lw-soft-line)}
.q:first-of-type{border-top:0}
.q b{display:block;font-weight:600;margin-bottom:10px}
.qopts{display:flex;flex-wrap:wrap;gap:8px}
.qopts button{font:inherit;font-size:15px;border:1.5px solid var(--lw-soft-line);background:#fff;color:var(--lw-soft-ink);border-radius:999px;padding:8px 14px;cursor:pointer;min-height:40px;text-align:left}
.qopts button[aria-checked=true]{background:var(--lw-ink);color:#fff;border-color:var(--lw-ink)}
.qopts button:focus-visible{outline:2px solid var(--lw-ink);outline-offset:2px}
.dock{position:fixed;left:0;right:0;bottom:0;z-index:6;padding:12px max(5vw,16px) calc(12px + env(safe-area-inset-bottom,0px));background:color-mix(in srgb,var(--lw-bg) 92%,transparent);backdrop-filter:blur(12px);border-top:1px solid var(--lw-line)}
.dock .in{max-width:1120px;margin:0 auto;display:flex;align-items:center;gap:14px;flex-wrap:wrap}
.dock p{flex:1;color:var(--lw-mute);font-size:15px;min-width:200px}
.dock p b{color:var(--lw-ink);font-weight:600}
dialog{border:0;border-radius:20px;padding:0;width:min(760px,92vw);background:#fff;color:var(--lw-ink)}
dialog::backdrop{background:rgba(0,0,0,.4)}
dialog .in{padding:22px;display:grid;gap:14px}
dialog h3{font-size:22px}
dialog textarea{width:100%;height:min(52vh,460px);font:14px/1.5 var(--lw-mono);padding:14px;border-radius:12px;border:1px solid var(--lw-line);background:var(--lw-inset);color:var(--lw-ink);resize:vertical}
dialog .row2{display:flex;gap:10px;justify-content:flex-end;flex-wrap:wrap}
@media(max-width:860px){.tables{grid-template-columns:minmax(0,1fr)}.row{grid-template-columns:minmax(0,1fr);gap:2px}}
@media(max-width:600px){.dock p{flex-basis:100%;font-size:14px}.dock .in>button{flex:1}.fields td:first-child,.fields td:nth-child(2){white-space:normal}}
"""

JS = """
const D=JSON.parse(document.getElementById('data').textContent);
const dec={};(D.decisions||[]).forEach(q=>dec[q.id]=q.default||0);
const render=()=>{document.querySelectorAll('[data-q]').forEach(b=>b.setAttribute('aria-checked',String(dec[b.dataset.q]===+b.dataset.i)));
 const changed=(D.decisions||[]).filter(q=>dec[q.id]!==(q.default||0)).length;
 document.getElementById('status').innerHTML='<b>'+D.tables.length+' tables</b> · '+(changed?changed+' decision'+(changed>1?'s':'')+' changed':'all decisions as recommended')+'. Copy the prompt and paste it back in the chat.';};
document.addEventListener('click',ev=>{const b=ev.target.closest('[data-q]');if(b){dec[b.dataset.q]=+b.dataset.i;render();}});
const prompt=()=>{const L=[D.promptIntro||'The data map is approved. Build it as planned in .app-ready/data-map.json.',''];
 L.push('Tables: '+D.tables.map(t=>t.name).join(', '));
 if((D.decisions||[]).length){L.push('','Decisions');D.decisions.forEach(q=>L.push('- '+q.question+' '+q.options[dec[q.id]]));}
 L.push('',D.promptOutro||'Continue with the app-ready passes, starting with the Supabase setup.');return L.join('\\n');};
const copy=async t=>{try{await navigator.clipboard.writeText(t);return true}catch{return false}};
document.getElementById('copy').onclick=async()=>{const t=prompt();const o=document.getElementById('out');o.value=t;const ok=await copy(t);
 document.getElementById('msg').textContent=ok?'Copied. Paste it in the chat with Claude.':'Select all and copy it, then paste it in the chat with Claude.';
 document.getElementById('dlg').showModal();if(!ok)o.select();};
document.getElementById('copy2').onclick=async()=>{const ok=await copy(document.getElementById('out').value);document.getElementById('msg').textContent=ok?'Copied.':'Select all and copy it.';};
document.getElementById('close').onclick=()=>document.getElementById('dlg').close();
render();
"""


def page(d):
    app = e(d.get("app", "Your app"))
    title = d.get("title", f"{d.get('app', 'Your app')}: make it *real*")
    o = [f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
         f'<title>{e(title.replace("*", ""))}</title><style>LOGIAWEB_STYLE{CSS}</style></head><body>',
         '<header class="wrap top"><a class="lw-logo" href="https://logiaweb.net" target="_blank" rel="noopener">LOGIAWEB_LOGO</a>',
         f'<h1>{title_html(title)}</h1>']
    if d.get("summary"):
        o.append(f'<p class="lede">{e(d["summary"])}</p>')
    o.append('</header><main class="wrap">')
    if d.get("fake"):
        o.append('<section><h2>What changes</h2><p class="sub">Everything that is fake today, and what it becomes.</p><div class="card rows">')
        for what, where, becomes in d["fake"]:
            real = becomes.lower().startswith("real")
            text = re.sub(r"^(real|stays simulated)\s*:\s*", "", becomes, flags=re.I)
            text = text[:1].upper() + text[1:]
            tag = '<span class="tag real">Real</span>' if real else '<span class="tag sim">Stays simulated</span>'
            o.append(f'<div class="row"><b>{e(what)}</b><span class="where">{e(where)}</span><span>{tag}{e(text)}</span></div>')
        o.append("</div></section>")
    o.append(f'<section><h2>The tables</h2><p class="sub">What {app} keeps in Supabase. Every table is private to its account unless it says otherwise.</p><div class="tables">')
    for t in d["tables"]:
        rows = "".join(f"<tr><td>{e(f[0])}</td><td>{e(f[1])}</td><td>{e(f[2] if len(f) > 2 else '')}</td></tr>" for f in t.get("fields", []))
        chips = "".join(f"<span>{e(s)}</span>" for s in t.get("screens", []))
        o.append(f'<article class="card table"><h3>{e(t["name"])}</h3><p class="about">{e(t.get("about", ""))}</p>'
                 f'<table class="fields">{rows}</table>'
                 + (f'<p class="who"><b>Who sees it:</b> {e(t["who"])}</p>' if t.get("who") else "")
                 + (f'<div class="chips">{chips}</div>' if chips else "") + "</article>")
    o.append("</div></section>")
    if d.get("links"):
        o.append('<section><h2>How they link</h2><ul class="links">' + "".join(f"<li>{e(x)}</li>" for x in d["links"]) + "</ul></section>")
    if d.get("public"):
        o.append(f'<section><h2>Without an account</h2><div class="card public"><p>{e(d["public"])}</p></div></section>')
    if d.get("decisions"):
        o.append('<section><div class="decide"><h2>Decisions</h2>')
        for q in d["decisions"]:
            pills = "".join(f'<button type="button" role="radio" data-q="{e(q["id"])}" data-i="{i}" aria-checked="false">{e(opt)}'
                            f'{" (recommended)" if i == q.get("default", 0) else ""}</button>' for i, opt in enumerate(q["options"]))
            o.append(f'<div class="q"><b>{e(q["question"])}</b><div class="qopts" role="radiogroup" aria-label="{e(q["question"])}">{pills}</div></div>')
        o.append("</div></section>")
    o.append("</main>")
    o.append('<div class="dock"><div class="in"><p id="status"></p><button class="lw-cta" id="copy" type="button">Copy the prompt</button></div></div>'
             '<dialog id="dlg"><div class="in"><h3>Your prompt</h3><p id="msg" style="color:var(--lw-mute);font-size:15px"></p>'
             '<textarea id="out" readonly></textarea><div class="row2"><button class="lw-ghost" id="close" type="button">Close</button>'
             '<button class="lw-cta" id="copy2" type="button">Copy</button></div></div></dialog>')
    payload = json.dumps(d, ensure_ascii=False).replace("</", "<\\/")
    o.append(f'<script id="data" type="application/json">{payload}</script><script>{JS}</script></body></html>')
    return brand("".join(o))


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    data = json.loads(pathlib.Path(sys.argv[1]).read_text(encoding="utf-8"))
    pathlib.Path(sys.argv[2]).write_text(page(data), encoding="utf-8")
    print(sys.argv[2])
