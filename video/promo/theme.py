#!/usr/bin/env python3
"""theme.py - the promo's soundtrack, "Ready to Run": bright synth-pop in D,
120 bpm, like a 1983 home-computer TV advert. Written as code, out as a
General MIDI file, rendered to audio with fluidsynth (libfluidsynth by
ctypes, as the Texas Shitkickers music is) and a GM soundfont.

    python3 video/promo/theme.py      # build/promo/theme.mid and theme.wav

At 120 bpm a bar is 2 seconds, so the video is cut on bar lines
(cut.sh). The sections, in bars:

     1- 2  intro: a boot chime, the arpeggio alone, the pad   (title card)
     3-10  A: drums, octave bass, pad, arpeggio, D A Bm G      (editor, Make, run, debug)
    11-18  B: the hook on a sawtooth lead over the same        (pack, far arrays, help)
    19-20  build: G, A in brass stabs, a snare roll
    21-23  end: D with a crash and the chime again            (end card)
"""
import ctypes
import os
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'build' / 'promo'
SF2 = os.environ.get('SF2', '/usr/share/sounds/sf2/default-GM.sf2')
TPB = 480
BPM = 120

# General MIDI programs (0-based) and drum notes
SYNTH_BASS, SQUARE, SAW, POLYSYNTH, SYNTH_BRASS, GLOCK = 38, 80, 81, 90, 62, 9
KICK, SNARE, CLAP, HAT_C, HAT_O, CRASH = 36, 38, 39, 42, 46, 49
# channels: 0 bass, 1 arpeggio, 2 pad, 3 lead, 4 brass, 5 chime, 9 drums

NOTE = {'C': 0, 'C#': 1, 'D': 2, 'D#': 3, 'E': 4, 'F': 5, 'F#': 6, 'G': 7,
        'G#': 8, 'A': 9, 'A#': 10, 'B': 11}


def n(name):
    """'D4' -> 62 (C4 = 60)"""
    return NOTE[name[:-1]] + (int(name[-1]) + 1) * 12


# the chords, as root and triad
CHORDS = {'D': ('D2', ['D4', 'F#4', 'A4']), 'A': ('A1', ['C#4', 'E4', 'A4']),
          'Bm': ('B1', ['B3', 'D4', 'F#4']), 'G': ('G1', ['B3', 'D4', 'G4'])}
PROG = ['D', 'A', 'Bm', 'G']


class Song:
    def __init__(self):
        self.ev = []

    def note(self, ch, beat, pitch, length, vel=96):
        if isinstance(pitch, str):
            pitch = n(pitch)
        on, off = int(beat * TPB), int((beat + length) * TPB) - 8
        self.ev.append((on, 1, bytes([0x90 | ch, pitch, vel])))
        self.ev.append((max(on + 1, off), 0, bytes([0x80 | ch, pitch, 0])))

    def prog(self, ch, program, vol=100, pan=64, rev=40, cho=0):
        for b in (bytes([0xC0 | ch, program]), bytes([0xB0 | ch, 7, vol]), bytes([0xB0 | ch, 10, pan]),
                  bytes([0xB0 | ch, 91, rev]), bytes([0xB0 | ch, 93, cho])):
            self.ev.append((0, 2, b))

    def drum(self, beat, note, vel=100):
        self.note(9, beat, note, 0.25, vel)

    def save(self, path):
        ev = sorted(self.ev, key=lambda e: (e[0], e[1]))
        trk = bytearray(b'\x00\xff\x51\x03' + int(60_000_000 / BPM).to_bytes(3, 'big'))
        last = 0
        for t, _, b in ev:
            trk += vlq(t - last) + b
            last = t
        trk += b'\x00\xff\x2f\x00'
        path.write_bytes(b'MThd' + struct.pack('>IHHH', 6, 0, 1, TPB)
                         + b'MTrk' + struct.pack('>I', len(trk)) + trk)


def vlq(v):
    out = [v & 0x7F]
    v >>= 7
    while v:
        out.append((v & 0x7F) | 0x80)
        v >>= 7
    return bytes(reversed(out))


def bar(b):
    """bar 1 starts at beat 0"""
    return (b - 1) * 4


def compose():
    s = Song()
    s.prog(0, SYNTH_BASS, 110, 64, 10)
    s.prog(1, SQUARE, 62, 40, 50, 30)
    s.prog(2, POLYSYNTH, 80, 88, 70, 40)
    s.prog(3, SAW, 96, 64, 60, 20)
    s.prog(4, SYNTH_BRASS, 100, 64, 50)
    s.prog(5, GLOCK, 100, 64, 80)

    def chime(at):
        """the boot chime: D A D rising on the glockenspiel"""
        for k, p in enumerate(['D6', 'A6', 'D7']):
            s.note(5, at + k * 0.25, p, 2.5 - k * 0.25, 100)

    def arp(b, chord, vel=70):
        """sixteenths up and down two octaves of the chord"""
        tri = [n(p) for p in CHORDS[chord][1]]
        notes = tri + [p + 12 for p in tri]
        pat = [0, 1, 2, 3, 4, 5, 4, 3, 2, 1, 0, 1, 2, 3, 4, 5]
        for k, i in enumerate(pat):
            s.note(1, bar(b) + k * 0.25, notes[i], 0.25, vel - (0 if k % 4 else -10))

    def pad(b, chord, length=4, vel=64):
        for p in CHORDS[chord][1]:
            s.note(2, bar(b), p, length, vel)

    def bass(b, chord):
        root = n(CHORDS[chord][0])
        for k in range(8):
            s.note(0, bar(b) + k * 0.5, root + (12 if k % 2 else 0), 0.45, 108 if k % 2 == 0 else 92)

    def beat(b, fill=False):
        for k in range(4):
            s.drum(bar(b) + k, KICK, 112 if k in (0, 2) else 90)
        s.drum(bar(b) + 1, SNARE, 108)
        s.drum(bar(b) + 3, SNARE, 108)
        for k in range(8):
            s.drum(bar(b) + k * 0.5, HAT_O if k == 7 else HAT_C, 80 if k % 2 == 0 else 60)
        if fill:
            for k in range(4):
                s.drum(bar(b) + 3 + k * 0.25, SNARE, 70 + k * 12)

    # intro: the chime, then the arpeggio and the pad on D and A
    chime(0)
    for b, c in ((1, 'D'), (2, 'A')):
        arp(b, c, 56 + (b - 1) * 10)
        pad(b, c, 4, 50)
    s.drum(bar(2) + 3, SNARE, 80)
    s.drum(bar(2) + 3.5, SNARE, 100)

    # A and B: D A Bm G four times
    for k in range(16):
        b = 3 + k
        c = PROG[k % 4]
        arp(b, c, 62)
        pad(b, c)
        bass(b, c)
        beat(b, fill=(k % 8 == 7))
        if b in (3, 11):
            s.drum(bar(b), CRASH, 110)
        if b >= 11:
            s.drum(bar(b) + 1, CLAP, 90)
            s.drum(bar(b) + 3, CLAP, 90)

    # B: the hook on the lead, twice; the second ends climbing
    hook = [
        [('F#5', 0, 1), ('A5', 1, .5), ('F#5', 1.5, .5), ('E5', 2, .5), ('D5', 2.5, 1), ('A4', 3.5, .5)],
        [('C#5', 0, 1), ('E5', 1, .5), ('C#5', 1.5, .5), ('A4', 2, 1.75)],
        [('D5', 0, .5), ('F#5', .5, .5), ('B5', 1, 1), ('A5', 2, .5), ('F#5', 2.5, .5), ('D5', 3, 1)],
        [('E5', 0, 1), ('D5', 1, .5), ('B4', 1.5, .5), ('D5', 2, .5), ('E5', 2.5, 1.5)],
    ]
    last = [('E5', 0, .5), ('F#5', .5, .5), ('G5', 1, .5), ('A5', 1.5, .5), ('B5', 2, 1), ('A5', 3, 1)]
    for rep in range(2):
        for k, phrase in enumerate(hook):
            b = 11 + rep * 4 + k
            if rep == 1 and k == 3:
                phrase = last
            for p, at, ln in phrase:
                s.note(3, bar(b) + at, p, ln, 100)

    # build: G and A in brass stabs over the bass, a snare roll into the end
    for b, c in ((19, 'G'), (20, 'A')):
        bass(b, c)
        pad(b, c)
        for at in (0, 1.5, 2.5, 3):
            for p in CHORDS[c][1]:
                s.note(4, bar(b) + at, n(p) + 12, 0.4, 110)
        for k in range(4):
            s.drum(bar(b) + k, KICK, 112)
    s.drum(bar(19), CRASH, 110)
    for k in range(16):
        s.drum(bar(20) + k * 0.25, SNARE, 60 + k * 4)

    # end: D on everything, the crash, the chime, ringing
    end = bar(21)
    s.drum(end, KICK, 120)
    s.drum(end, CRASH, 120)
    s.note(0, end, 'D2', 6, 110)
    s.note(0, end, 'D1', 6, 100)
    for p in CHORDS['D'][1]:
        s.note(2, end, p, 6, 80)
        s.note(4, end, n(p) + 12, 3, 110)
    s.note(3, end, 'D6', 5, 100)
    chime(end + 1)
    return s


FS = None


def fluid():
    global FS
    FS = ctypes.CDLL('libfluidsynth.so.3')
    for f, res, args in (
            ('new_fluid_settings', ctypes.c_void_p, []),
            ('new_fluid_synth', ctypes.c_void_p, [ctypes.c_void_p]),
            ('new_fluid_player', ctypes.c_void_p, [ctypes.c_void_p]),
            ('new_fluid_file_renderer', ctypes.c_void_p, [ctypes.c_void_p]),
            ('fluid_settings_setstr', None, [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_char_p]),
            ('fluid_settings_setnum', None, [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_double]),
            ('fluid_settings_setint', None, [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_int]),
            ('fluid_synth_sfload', ctypes.c_int, [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_int]),
            ('fluid_player_add', None, [ctypes.c_void_p, ctypes.c_char_p]),
            ('fluid_player_play', None, [ctypes.c_void_p]),
            ('fluid_player_get_status', ctypes.c_int, [ctypes.c_void_p]),
            ('fluid_file_renderer_process_block', ctypes.c_int, [ctypes.c_void_p])):
        getattr(FS, f).restype = res
        getattr(FS, f).argtypes = args


def render(mid, wav, tail=3.0):
    fluid()
    st = FS.new_fluid_settings()
    FS.fluid_settings_setstr(st, b'audio.file.name', str(wav).encode())
    FS.fluid_settings_setstr(st, b'player.timing-source', b'sample')
    FS.fluid_settings_setint(st, b'synth.lock-memory', 0)
    FS.fluid_settings_setnum(st, b'synth.gain', 0.5)
    FS.fluid_settings_setint(st, b'audio.period-size', 64)
    syn = FS.new_fluid_synth(st)
    if FS.fluid_synth_sfload(syn, SF2.encode(), 1) < 0:
        sys.exit('no soundfont: ' + SF2)
    pl = FS.new_fluid_player(syn)
    FS.fluid_player_add(pl, str(mid).encode())
    FS.fluid_player_play(pl)
    rd = FS.new_fluid_file_renderer(syn)
    while FS.fluid_player_get_status(pl) == 1:      # playing
        if FS.fluid_file_renderer_process_block(rd) != 0:
            break
    for _ in range(int(tail * 44100 / 64)):          # the last chord rings
        FS.fluid_file_renderer_process_block(rd)
    # (the renderer's file is complete when it is deleted)
    FS.delete_fluid_file_renderer.argtypes = [ctypes.c_void_p]
    FS.delete_fluid_file_renderer(rd)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    mid, raw, wav = OUT / 'theme.mid', OUT / 'theme-raw.wav', OUT / 'theme.wav'
    compose().save(mid)
    render(mid, raw)
    # loudness for the web, and the silence at the end off
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(raw), '-af',
                    'areverse,silenceremove=start_periods=1:start_threshold=-60dB,areverse,'
                    'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', '44100', str(wav)], check=True)
    raw.unlink()
    d = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(wav)],
                       capture_output=True, text=True).stdout.strip()
    print(f'{wav}: {d} s')


if __name__ == '__main__':
    main()
