# Recipes: disk images from the NitrOS-9 main repos

The Wildbits core changed with Longview (rc22 and later): the device pages
moved from `$C0` to `$FC`-`$FF`, and NitrOS-9 was updated to match. The
clones in `~/projects/wild/main` (`nitros9`, `nitros9-languages`,
`nitros9-apps`, `nitros9-games`, from nitros9project) track that work and
are kept **pristine**: nothing here builds in them or writes to them.

```sh
make main                       # both images below
make k2main                     # build/main/l2_wildbitsk2.dsk
make jr2main                    # build/main/l2_wildbitsjr2.dsk
make main MAINDIR=/other/main   # clones somewhere else
```

`l2_wildbits{k2,jr2}.dsk` is the stock Wildbits Level 2 image, from the
tree's own `recipes/wildbits/l2`. It is the emulator tests' default
`BASEIMG`, and it is also the image for real hardware: since nitros9
a9338073 (nitros9project/nitros9#477, merged 2026-11-01) `wildbits.mak`
adds basic09-l2 to every Level 2 image, from nitros9-languages
`wildbits/basic09-l2`:
- the pipe modules (`pipeman piper pipe`) in OS9Boot;
- `basic09-l2`, `l2b09run`, `l2b09cc`, `l2b09ovl`, `l2b09help` and `farmem`
  in CMDS, and `runb-l2` as CMDS/runb;
- `basic09-l2.hlp` in SYS, and the examples in `/dd/BASIC09`, beside the
  stock samples.

Until then this directory held a recipe of our own, `wildbits/basic09-l2`,
that added these to the stock image; it retired with that merge (it is in
the git history). To try this tree's build rather than the released one,
`make k2img` / `make jr2img` copy it onto the stock image
(`build/l2b09_{k2,jr2}.dsk`, with `examples/`, `centipede2.b09` included).

Because the stock image's `runb` is now runb-l2, p1 and p4 install stock
RunB themselves: `build/runb-stock` is `runb_6809`, built in the languages
copy and checked against the hash that Level 1 images pin.

## How it works

1. `export-main.sh` writes each clone's committed `HEAD` into
   `build/main/src/<repo>` with `git archive`, which only reads the clone.
   A copy is replaced only when that `HEAD` changes (the commit is kept in
   `build/main/src/<repo>.head`), so later builds are incremental. If a
   clone has uncommitted changes, it warns and exports `HEAD` anyway.
2. The stock `l2` recipe is built there, with `NITROS9DIR`, `LANGUAGES`,
   `NITROS9_APPS_DIR` and `COCO_SHELF` pointing at the copy and the
   toolchain, and the image is copied to `build/main/`.

Notes:
- The upstream build writes generated files (fonts, backgrounds, the
  `basic09_wildbits` it builds in `nitros9-languages`); here they all land
  in the copy.
- `make clean` removes `build/`, the copy included; the next `make main`
  exports and builds everything again (about three minutes).
- The top-level Makefile runs `export-main.sh` whenever it is read (except
  for `make clean`), and its default `NITROS9DIR` is the copy, so `defs`,
  the pipe modules and the stock image all come from it.
- The stock Level 2 images already have the pipe modules, so a test's
  `bootmods` adds only what is missing (`tools/bootfile-add.py`). The K2
  OS9Boot is 32,000 bytes; the tree's limit is 40,448.
- The stock images are 262,134 blocks. The emulated SD card accepts only
  sizes it can express, so `tools/emu-wildbits.sh` pads its copy to a power
  of two.

## Emulator

Since 2026-10-12 the Wildbits MAME (`~/projects/wild/mame`) emulates the
Longview core, and since 2026-10-13 the tests run on
`build/main/l2_wildbitsjr2.dsk` (built on demand). The old-core joust tree
still builds with `NITROS9DIR=~/projects/wild/joust/nitros9_complete/nitros9
BASEIMG=<its l2_wildbitsjr2.dsk>`, but MAME no longer shows its screen.
