# The basic09-l2 video

The video is built from the slide deck, recorded clips of the program running, and narration, following `shotlist.txt`. `build.py` does the work with ffmpeg (`make video`).

## Files

| Path | What |
|---|---|
| `shotlist.txt` | The video, shot by shot. Edit it and rebuild. |
| `slides.txt` | The deck's slide ids in deck order: page *n* of the PDF is the slide on line *n*. Update it when slides are added, removed or moved, then `make deck`. |
| `build.py` | The builder. |
| `media/` | Recordings and the slides PDF. Not in git (`.gitignore`): they are large, and they belong to the recording, not the source. |
| `deck/`, `deck.py` | The slides: `deck/slides/<id>.html`, one `<section>` each with its speaker notes in `<aside>`, and the two screenshots. `make deck` builds `build/video/basic09-l2-slides.html` (one self-contained file: arrow keys or click to move, `n` for the notes, `f` for full screen) and `media/slides.pdf`. Copied from the claude.ai deck on 2026-12-21; edit them here from now on. |
| `media/slides.pdf` | The slides as a PDF, from `make deck`. Until it is there, each slide is a placeholder with its id. |
| `media/clips/` | Clips recorded with OBS. |
| `media/narration/` | Narration, one file per slide or run of slides (WAV, FLAC, MP3, ...). |

Output goes to `build/video/`: `basic09-l2.mp4`, `chapters.txt` (paste into the YouTube description), the slide images, and the segments.

## The shot list

```
chapter <title>                      a YouTube chapter starts at the next shot
slide <id> [<time>] [<audio>]        a slide, shown for <time>, or for its narration plus 0.75 s
clip <file> [<start>|-] [<end>|-] [audio=keep|mute|<file>] [crop=W:H:X:Y] [scale=int]
```

- **Times:** `5`, `5s`, `1:23`, `1:23.5`, `0:01:23`. `-` means the start or the end of the clip.
- **A slide with both a time and narration** is shown for the longer of the two.
- **`audio=`:** `keep` (the default) uses the clip's own sound; `mute` drops it; a file replaces it (narration recorded afterwards over a silent demo), cut or padded with silence to the clip's length.
- **`crop=W:H:X:Y`:** keeps only that part of the frame, before scaling: for example the machine's screen out of a full OBS canvas.
- **Scaling:** each clip fills 1920×1080 as far as its shape allows, centred on the deck's dark slate (`#13202B`). Enlarged 1.5 times or more, it keeps hard pixel edges, so the 80-column text stays sharp. `scale=int` enlarges by a whole number instead (640×480 becomes 1280×960), so every pixel is the same size, at the cost of wider borders.
- `#` starts a comment.

## Building

```sh
make video                  # or: video/build.py
video/build.py --list       # check the shot list without building
```

Each shot becomes a segment encoded the same way (H.264, 60 fps, AAC 48 kHz stereo), so the segments join without re-encoding. Segments are cached by their shot-list line and the dates and sizes of their files: changing one line rebuilds one segment. The last step evens out the loudness (EBU R128, −16 LUFS, YouTube's level).

`build.py` checks the YouTube chapter rules: the first chapter at 0:00, at least three, each at least 10 s.

## Recording

- **One clip per demo,** named in the shot list (`media/clips/editor.mkv`, ...). Short clips are easier to redo, and trimming is a start and end time in the shot list.
- **OBS:** record MKV (it survives a crash), at the capture card's native resolution. Leave scaling to `build.py`: it enlarges with hard pixel edges, and OBS's scaler blurs.
- **Narration:** live while you demo (`audio=keep`), or recorded afterwards per clip (`audio=<file>`). For slides, one file per slide.

## The promo

A 44-second teaser in the order of the chapters, cut to its own music, like the Texas Shitkickers reel. It needs no recording by hand: MAME records the footage while a script drives the editor.

| Path | What |
|---|---|
| `promo/scene/` | The emulator scenario (as for `tools/emu-wildbits.sh`). Its `lua` drives the editor on `stars.b09`: the menus, a typo and Make, the fix and Run, a breakpoint and two watches, Pack and the module run from the shell, the released `fardemo` from `/dd/BASIC09`, and the help on `FAR`. Each part is recorded to its own clip. |
| `promo/record.sh` | Runs the scenario (`make promorec`), converts the clips to lossless FFV1 in `build/promo/raw/` (MAME's AVIs are uncompressed). |
| `promo/theme.py` | The music, "Ready to Run": synth-pop in D at 120 bpm, like a 1983 home-computer advert, written as General MIDI and rendered with fluidsynth (`build/promo/theme.wav`). Original, so it can be used anywhere. A bar is 2 seconds; the sections are in its docstring. |
| `promo/cards.py` | The title and end cards and the captions, in the editor's colours (fonts from `manual/fonts`). |
| `promo/cut.py` | Cuts the parts out of the clips on bar lines, with the captions, the cards and the music: `build/promo/basic09-l2-promo.mp4` (1280×960) and `-discord.mp4` (640×480). The windows were chosen from contact sheets of the clips; check them if the footage is recorded again. |

`make promo` rebuilds the music, cards and video from the recorded clips.
