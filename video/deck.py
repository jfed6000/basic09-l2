#!/usr/bin/env python3
"""deck.py - build the slide deck from video/deck/ (video/README.md):

    build/video/basic09-l2-slides.html   one self-contained file: open it in
                                         a browser
    video/media/slides.pdf               the same slides, a page each, for
                                         build.py

    python3 video/deck.py

deck/slides/<id>.html is one slide, a <section> on a 1920x1080 canvas with
its styles inline and the speaker notes in <aside>; video/slides.txt gives
the order.  The files came from the claude.ai deck, so they use its
<x-icon>, <x-shape> and <x-connector> elements, drawn here as SVG.
Needs chromium for the PDF.
"""
import base64
import re
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOP = HERE.parent
DECK = HERE / 'deck'
HTML = TOP / 'build' / 'video' / 'basic09-l2-slides.html'
PDF = HERE / 'media' / 'slides.pdf'
FONTS = [('IBM Plex Sans', 400, 'IBMPlexSans-Regular'),
         ('IBM Plex Sans', 600, 'IBMPlexSans-SemiBold'),
         ('IBM Plex Sans', 700, 'IBMPlexSans-Bold'),
         ('JetBrains Mono', 400, 'JetBrainsMono-Regular'),
         ('JetBrains Mono', 600, 'JetBrainsMono-Bold')]
ICONS = {
    'Check': '<path d="M4 12.5l5.5 5.5L20 6.5"/>',
    'Code': '<path d="M8 6l-6 6 6 6M16 6l6 6-6 6"/>',
    'Database': '<ellipse cx="12" cy="5" rx="8" ry="3"/>'
                '<path d="M4 5v14c0 1.7 3.6 3 8 3s8-1.3 8-3V5M4 12c0 1.7 3.6 3 8 3s8-1.3 8-3"/>',
    'Link': '<path d="M10 14a5 5 0 0 0 7 0l3-3a5 5 0 0 0-7-7l-1.5 1.5'
            'M14 10a5 5 0 0 0-7 0l-3 3a5 5 0 0 0 7 7l1.5-1.5"/>',
}
SHAPES = {
    'arrow-right': 'polygon(0 25%,60% 25%,60% 0,100% 50%,60% 100%,60% 75%,0 75%)',
    'arrow-down': 'polygon(25% 0,75% 0,75% 60%,100% 60%,50% 100%,0 60%,25% 60%)',
}

CSS = '''
*{margin:0;box-sizing:border-box}
section{position:relative;width:1920px;height:1080px;overflow:hidden}
h1,h2,h3{font-weight:600} p,li{line-height:1.4}
ul,ol{padding-left:1.2em} ul li,ol li{line-height:inherit}
[data-text] p{white-space:pre-wrap;line-height:inherit}
table{border-collapse:collapse;width:100%} th{text-align:left}
td,th{padding:.35em .6em;border-bottom:1px solid #C9C3B4}
x-icon,x-shape,x-connector{display:block;flex:none} x-icon svg,x-connector svg{display:block}
aside{display:none}
@media screen{
 html,body{height:100%;background:#0B1218;overflow:hidden}
 .page{position:absolute;left:0;top:0;transform-origin:0 0;visibility:hidden}
 .page.on{visibility:visible}
 #notes{position:fixed;left:0;right:0;bottom:0;height:22vh;overflow:auto;display:none;
  padding:16px 28px;background:#0B1218;color:#EEF1F3;font:20px/1.45 'IBM Plex Sans',sans-serif}
 .shownotes #notes{display:block}
 #num{position:fixed;right:12px;bottom:8px;color:#7C8C99;font:14px 'JetBrains Mono',monospace}
}
@media print{
 @page{size:1920px 1080px;margin:0}
 *{-webkit-print-color-adjust:exact;print-color-adjust:exact}
 .page{transform:none!important;width:1920px;height:1080px;break-after:page;overflow:hidden}
 .page:last-of-type{break-after:auto}
 #notes,#num{display:none}
}
'''
JS = '''
const P=[...document.querySelectorAll('.page')],N=document.getElementById('notes');
let i=Math.max(0,P.findIndex(p=>'#'+p.dataset.id===location.hash));
function show(k){i=Math.max(0,Math.min(P.length-1,k));
 P.forEach((p,n)=>p.classList.toggle('on',n===i));
 const h=innerHeight*(document.body.classList.contains('shownotes')?.78:1);
 const s=Math.min(innerWidth/1920,h/1080);
 P[i].style.transform=`translate(${(innerWidth-1920*s)/2}px,${(h-1080*s)/2}px) scale(${s})`;
 const a=P[i].querySelector('aside');N.textContent=a?a.textContent:'';
 document.getElementById('num').textContent=`${i+1}/${P.length}  ${P[i].dataset.id}`;
 history.replaceState(null,'','#'+P[i].dataset.id)}
addEventListener('resize',()=>show(i));
addEventListener('click',e=>show(i+(e.clientX<innerWidth/3?-1:1)));
addEventListener('keydown',e=>{const k=e.key;
 if(['ArrowRight','PageDown',' ','ArrowDown'].includes(k))show(i+1);
 else if(['ArrowLeft','PageUp','ArrowUp'].includes(k))show(i-1);
 else if(k==='Home')show(0);else if(k==='End')show(P.length-1);
 else if(k==='n'){document.body.classList.toggle('shownotes');show(i)}
 else if(k==='f'){document.fullscreenElement?document.exitFullscreen():document.documentElement.requestFullscreen()}
 else return;e.preventDefault()});
show(i);
'''


def data(path, mime):
    return f'data:{mime};base64,' + base64.b64encode(path.read_bytes()).decode()


def attr(tag, name, default=None):
    m = re.search(rf'\b{name}="([^"]*)"', tag)
    return m[1] if m else default


def icon(m):
    name = attr(m[0], 'name')
    if name not in ICONS:
        sys.exit(f'deck.py: no drawing for icon "{name}"')
    return (f'<x-icon style="{attr(m[0], "style", "")}"><svg viewBox="0 0 24 24" width="100%" '
            'height="100%" fill="none" stroke="currentColor" stroke-width="2.2" '
            f'stroke-linecap="round" stroke-linejoin="round">{ICONS[name]}</svg></x-icon>')


def shape(m):
    kind = attr(m[0], 'kind')
    if kind not in SHAPES:
        sys.exit(f'deck.py: no drawing for shape "{kind}"')
    return f'<x-shape style="{attr(m[0], "style", "")};clip-path:{SHAPES[kind]}"></x-shape>'


def head(x, y, dx, dy, s):
    """a filled arrow head with its point at x,y, pointing along dx,dy"""
    bx, by = x - dx * s, y - dy * s
    k = s * 0.5
    return f'<polygon points="{x},{y} {bx - dy * k},{by + dx * k} {bx + dy * k},{by - dx * k}" fill="currentColor"/>'


def connector(m):
    style = attr(m[0], 'style', '')
    colour = re.search(r'(?<![-\w])color:([^;]+)', style)[1]
    w = float(re.search(r'border-width:([\d.]+)', style)[1])
    ends, s = attr(m[0], 'head', 'end'), 6 * w
    if attr(m[0], 'x1') is None:                # in the flow: a level line
        n = float(re.search(r'(?<![-\w])width:([\d.]+)', style)[1])
        a = s * 0.8 if ends == 'both' else 0
        body = f'<path d="M{a} {s}H{n - s * 0.8}" stroke="currentColor" stroke-width="{w}"/>' + head(n, s, 1, 0, s)
        if ends == 'both':
            body += head(0, s, -1, 0, s)
        return (f'<x-connector style="width:{n}px;color:{colour}"><svg width="{n}" height="{2 * s}">'
                f'{body}</svg></x-connector>')
    if attr(m[0], 'route') != 'vh' or ends != 'end':
        sys.exit('deck.py: only route="vh" head="end" is drawn for a placed connector')
    x1, y1, x2, y2 = (float(attr(m[0], k)) for k in ('x1', 'y1', 'x2', 'y2'))
    d = 1 if x2 > x1 else -1                    # down or up, then across
    return (f'<svg width="1920" height="1080" style="position:absolute;left:0;top:0;color:{colour}">'
            f'<path d="M{x1} {y1}V{y2}H{x2 - d * s * 0.8}" fill="none" stroke="currentColor" '
            f'stroke-width="{w}"/>{head(x2, y2, d, 0, s)}</svg>')


def slide(sid):
    t = (DECK / 'slides' / f'{sid}.html').read_text()
    t = re.sub(r'<x-icon\b[^>]*></x-icon>', icon, t)
    t = re.sub(r'<x-shape\b[^>]*></x-shape>', shape, t)
    t = re.sub(r'<x-connector\b[^>]*></x-connector>', connector, t)
    t = re.sub(r'src="([^":]+\.png)"', lambda m: f'src="{data(DECK / m[1], "image/png")}"', t)
    # the page is found by data-id; an id here would make #<id> scroll
    t = t.replace(f'<section id="{sid}"', '<section', 1)
    return f'<div class="page" data-id="{sid}">\n{t}</div>\n'


def main():
    order = [l.split('#', 1)[0].strip() for l in (HERE / 'slides.txt').read_text().splitlines()]
    order = [s for s in order if s]
    extra = {f.stem for f in (DECK / 'slides').glob('*.html')} - set(order)
    if extra:
        print('note: not in slides.txt, left out:', ' '.join(sorted(extra)))
    faces = ''.join(f"@font-face{{font-family:'{fam}';font-weight:{wt};"
                    f"src:url({data(TOP / 'manual' / 'fonts' / (f + '.ttf'), 'font/ttf')})}}\n"
                    for fam, wt, f in FONTS)
    HTML.parent.mkdir(parents=True, exist_ok=True)
    PDF.parent.mkdir(parents=True, exist_ok=True)
    HTML.write_text('<!DOCTYPE html>\n<html lang="en"><head><meta charset="utf-8">'
                    f'<title>basic09-l2 Video Slides</title>\n<style>{faces}{CSS}</style></head><body>\n'
                    + ''.join(slide(s) for s in order)
                    + f'<div id="notes"></div><div id="num"></div>\n<script>{JS}</script></body></html>\n')
    with tempfile.TemporaryDirectory() as prof:
        r = subprocess.run(['chromium', '--headless', '--disable-gpu', f'--user-data-dir={prof}',
                            '--no-pdf-header-footer', f'--print-to-pdf={PDF}', HTML.as_uri()],
                           capture_output=True, text=True)
    if r.returncode:
        sys.exit('deck.py: chromium failed:\n' + r.stderr[-2000:])
    for f in (HTML, PDF):
        print(f'{f}: {f.stat().st_size // 1024} KB, {len(order)} slides')


if __name__ == '__main__':
    main()
