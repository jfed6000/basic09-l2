#!/usr/bin/env python3
"""cut.py - cut the promo out of record.sh's clips, to the music's bars
(theme.py: 120 bpm, a bar is 2 s), with the cards and captions from
cards.py -> build/promo/basic09-l2-promo.mp4 (1280x960, the screen scaled
2x with hard pixel edges) and a 640x480 copy for Discord and the like.

    python3 video/promo/cut.py

Each part is a few windows (clip, start s, end s) from build/promo/raw/
that add up to whole bars; times were chosen from contact sheets of the
clips (the scene changes: the error at 2.7 s of make, the stop at the
breakpoint at 11.7 s of debug, ...). If the footage is recorded again,
check them.
"""
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
P = ROOT / 'build' / 'promo'
RAW = P / 'raw'
OUT = P / 'basic09-l2-promo.mp4'
FPS = '60'

# (what, caption number or None, windows); a card is ('card', name, seconds)
PARTS = [
    ('card', 'title', 4.0),                                   # bars 1-2: the intro
    ('clip', 1, [('1-editor', 5.4, 9.4)]),                    # bars 3-10: A
    ('clip', 2, [('2-make', 0.6, 4.6)]),
    ('clip', 3, [('3-run', 0.8, 4.8)]),
    ('clip', 4, [('4-debug', 11.4, 13.4), ('4-debug', 26.9, 27.9), ('4-debug', 33.4, 34.4)]),
    ('clip', 5, [('5-pack', 1.0, 3.3), ('5-pack', 4.6, 5.4), ('5-pack', 47.3, 50.2)]),   # bars 11-18: B
    ('clip', 6, [('6-far', 10.5, 12.0), ('6-far', 50.6, 52.6), ('6-far', 55.0, 56.0), ('6-far', 58.6, 60.1)]),
    ('clip', 7, [('7-help', 3.2, 7.2)]),
    ('card', 'back', 4.0),                                    # bars 19-20: the build
    ('card', 'end', 4.0),                                     # bars 21-22: the end
]


def main():
    args, filt, labels = [], [], []
    k = 0
    t = 0.0
    for kind, what, spec in PARTS:
        if kind == 'card':
            args += ['-loop', '1', '-framerate', FPS, '-t', str(spec), '-i', str(P / f'card-{what}.png')]
            filt.append(f'[{k}:v]setsar=1,format=yuv420p[v{k}]')
            labels.append(f'[v{k}]')
            k += 1
            t += spec
            continue
        cap = P / f'cap-{what}.png'
        for clip, a, b in spec:
            args += ['-ss', f'{a:.3f}', '-t', f'{b - a:.3f}', '-i', str(RAW / f'promo-{clip}.mkv')]
            args += ['-loop', '1', '-framerate', FPS, '-t', f'{b - a:.3f}', '-i', str(cap)]
            filt.append(f'[{k}:v]setpts=PTS-STARTPTS,fps={FPS},scale=1280:960:flags=neighbor,setsar=1[c{k}];'
                        f'[c{k}][{k + 1}:v]overlay=0:800:shortest=1,format=yuv420p[v{k}]')
            labels.append(f'[v{k}]')
            k += 2
            t += b - a
    total = round(t, 3)
    if abs(total / 2 - round(total / 2)) > 0.01:
        print(f'warning: {total} s is not a whole number of bars')
    args += ['-i', str(P / 'theme.wav')]
    fade = total - 1.0
    filt.append(f'{"".join(labels)}concat=n={len(labels)}:v=1:a=0,fade=t=in:d=0.4,fade=t=out:st={fade}:d=1.0[v]')
    filt.append(f'[{k}:a]apad,atrim=0:{total},afade=t=out:st={total - 1.5}:d=1.5[a]')
    subprocess.run(['ffmpeg', '-y', '-v', 'error', *args, '-filter_complex', ';'.join(filt),
                    '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-preset', 'slow', '-crf', '18',
                    '-pix_fmt', 'yuv420p', '-r', FPS, '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart',
                    str(OUT)], check=True)
    small = OUT.with_name(OUT.stem + '-discord.mp4')
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', str(OUT), '-vf', 'scale=640:480:flags=area',
                    '-c:v', 'libx264', '-preset', 'slow', '-crf', '22', '-pix_fmt', 'yuv420p',
                    '-c:a', 'aac', '-b:a', '128k', '-movflags', '+faststart', str(small)], check=True)
    for f in (OUT, small):
        print(f'{f}: {f.stat().st_size // 1024} KB, {total} s')


if __name__ == '__main__':
    main()
