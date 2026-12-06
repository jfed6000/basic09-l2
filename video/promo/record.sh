#!/bin/sh
# Record the promo's footage in MAME (video/promo/scene): one clip per part,
# promo-<n>-<name>, in build/promo/raw/ as lossless FFV1 (MAME's AVIs are
# uncompressed, about 37 MB a second, and are removed once converted).
set -e
top=$(cd "$(dirname "$0")/../.." && pwd)
raw=$top/build/promo/raw
snap=$top/build/promo/snap
rm -rf "$snap"; mkdir -p "$raw" "$snap"
EMU_SECONDS=${EMU_SECONDS:-520} EMU_MAMEARGS="-snapshot_directory $snap" \
    "$top/tools/emu-wildbits.sh" "$top/video/promo/scene" > "$top/build/promo/emu.out"
grep '^promo:' "$top/build/emu/scene/mame.log" || true
for f in $(find "$snap" -name 'promo-*.avi' | sort); do
    n=$(basename "$f" .avi)
    ffmpeg -y -v error -i "$f" -c:v ffv1 -an "$raw/$n.mkv"
    rm -f "$f"
    printf '%s %s s\n' "$n" "$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$raw/$n.mkv")"
done
