#!/usr/bin/env python3
"""cards.py - the promo's stills, 1280x960 like the footage scaled 2x, in
the editor's own colours (dark blue, its yellow, the grey menu bar):

    build/promo/card-title.png    Basic09, back on the Wildbits
    build/promo/card-back.png     the first end card
    build/promo/card-end.png      the last: where to get it
    build/promo/cap-<n>.png       a caption for each clip (transparent),
                                  laid over its bottom by cut.sh

Fonts: manual/fonts (IBM Plex Sans, JetBrains Mono; OFL).
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'build' / 'promo'
FONTS = ROOT / 'manual' / 'fonts'
W, H = 1280, 960
BLUE, YELLOW, WHITE, GREY, BLACK, GREEN = '#000050', '#E6D67A', '#FFFFFF', '#AAAAAA', '#000000', '#55CC55'
MENU = 'File  Edit  Search  Run  Compile  Debug  Options  Help'

# the captions, in the clips' order (cut.sh)
CAPTIONS = [
    'A full-screen editor: colours, menus, mouse',
    'Make (^B) finds the typo',
    'Fix it, Run (^R)',
    'Breakpoints, watches, continue',
    'Pack a module, run it from the shell',
    'FAR arrays: data past 64K',
    'Help on every keyword (F1)',
]


def font(name, size):
    return ImageFont.truetype(str(FONTS / name), size)


def frame(menu=True):
    im = Image.new('RGB', (W, H), BLUE)
    d = ImageDraw.Draw(im)
    if menu:
        d.rectangle([0, 0, W, 31], fill=GREY)
        d.text((16, 4), MENU, font=font('JetBrainsMono-Regular.ttf', 20), fill=BLACK)
        d.rectangle([0, H - 32, W, H], fill=GREY)
    return im, d


def centre(d, y, text, f, fill):
    w = d.textlength(text, font=f)
    d.text(((W - w) / 2, y), text, font=f, fill=fill)


def title():
    im, d = frame()
    centre(d, 300, 'Basic09', font('JetBrainsMono-Bold.ttf', 170), YELLOW)
    centre(d, 520, 'is back', font('IBMPlexSans-SemiBold.ttf', 64), WHITE)
    centre(d, 640, 'basic09-l2 for NitrOS-9 Level 2', font('JetBrainsMono-Regular.ttf', 36), GREEN)
    centre(d, 700, 'on the Wildbits K2 and Jr2', font('JetBrainsMono-Regular.ttf', 36), GREEN)
    im.save(OUT / 'card-title.png')


def back():
    im, d = frame()
    f = font('IBMPlexSans-SemiBold.ttf', 58)
    for k, line in enumerate(['Edit. Make. Run. Debug.', 'Pack. Past 64K.']):
        centre(d, 330 + k * 100, line, f, YELLOW)
    centre(d, 580, 'From the original Microware source', font('IBMPlexSans-Regular.ttf', 40), WHITE)
    im.save(OUT / 'card-back.png')


def end():
    im, d = frame()
    centre(d, 230, 'basic09-l2', font('JetBrainsMono-Bold.ttf', 120), YELLOW)
    centre(d, 400, 'In NitrOS-9 now', font('IBMPlexSans-SemiBold.ttf', 64), WHITE)
    f = font('JetBrainsMono-Regular.ttf', 34)
    centre(d, 560, 'github.com/jfed6000/basic09-l2', f, GREEN)
    centre(d, 615, 'github.com/nitros9project', f, GREEN)
    im.save(OUT / 'card-end.png')


def captions():
    f = font('IBMPlexSans-SemiBold.ttf', 40)
    for k, text in enumerate(CAPTIONS, 1):
        im = Image.new('RGBA', (W, 96), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        w = d.textlength(text, font=f)
        x = (W - w) / 2
        d.rounded_rectangle([x - 28, 14, x + w + 28, 82], radius=12, fill=(0, 0, 0, 200))
        d.text((x, 20), text, font=f, fill=YELLOW)
        im.save(OUT / f'cap-{k}.png')


if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    title()
    back()
    end()
    captions()
    print('cards in', OUT)
