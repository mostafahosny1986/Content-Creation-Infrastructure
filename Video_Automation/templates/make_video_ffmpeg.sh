#!/usr/bin/env bash
# صور + صوت → فيديو بحركة زووم، بسرعة FFmpeg مباشرة (بديل make_video.py السريع)
#
#   bash make_video_ffmpeg.sh --images work/p1/images --audio work/p1/voice.mp3 \
#        --out work/p1/video_silent.mp4 --size 1080x1920 --fps 24
#
# ليه؟ MoviePy 1.x بيرندر 1080x1920 على المعالج بسرعة ~0.4x من الزمن الحقيقي،
# يعني شورت ٤٠ ثانية ياخد ١٠٠ ثانية+. هنا نفس الحركة (زووم هادي) بتتعمل بـ zoompan
# في ثواني، والناتج بدون صوت — الصوت والترجمة بيتركبوا في burn_subs.sh.
set -euo pipefail

IMAGES=""; AUDIO=""; OUT=""; SIZE="1080x1920"; FPS=24; ZOOM="0.04"; FORCE=0
while [ $# -gt 0 ]; do
  case "$1" in
    --images) IMAGES="$2"; shift 2 ;;
    --audio) AUDIO="$2"; shift 2 ;;
    --out) OUT="$2"; shift 2 ;;
    --size) SIZE="$2"; shift 2 ;;
    --fps) FPS="$2"; shift 2 ;;
    --zoom) ZOOM="$2"; shift 2 ;;
    --force) FORCE=1; shift ;;
    *) echo "خيار غير معروف: $1"; exit 1 ;;
  esac
done
[ -n "$IMAGES" ] && [ -n "$AUDIO" ] && [ -n "$OUT" ] || { echo "لازم --images و --audio و --out"; exit 1; }
if [ -f "$OUT" ] && [ "$FORCE" -eq 0 ]; then
  echo "الناتج موجود بالفعل: $OUT  (استخدم --force لو عايز تعيد)"
  exit 0
fi
command -v ffmpeg >/dev/null || { echo "محتاج FFmpeg: https://ffmpeg.org/download.html"; exit 1; }

DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$AUDIO")
W=${SIZE%x*}; H=${SIZE#*x}
TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT

mapfile -t FILES < <(find "$IMAGES" -maxdepth 1 -type f \( -iname '*.png' -o -iname '*.jpg' -o -iname '*.jpeg' \) | sort)
[ "${#FILES[@]}" -gt 0 ] || { echo "مفيش صور في $IMAGES"; exit 1; }

read -r PER FRAMES <<<"$(python3 -c "d=$DUR; n=${#FILES[@]}; print(f'{d/n:.3f} {round(d*$FPS)}')")"
echo "الصور: ${#FILES[@]} × ${PER}s  (المدة الكلية ${DUR}s، ${FRAMES} فريم)"

LIST="$TMP/list.txt"; : > "$LIST"
i=0
for f in "${FILES[@]}"; do
  i=$((i+1))
  # نكبّر الصورة شوية الأول عشان الزووم ميبقاش مبكسل
  ffmpeg -hide_banner -loglevel error -y -loop 1 -t "$PER" -i "$f" \
    -vf "scale=$((W*2)):$((H*2)):force_original_aspect_ratio=increase,crop=$((W*2)):$((H*2)),zoompan=z='min(1+$ZOOM*on/$((FRAMES))/${#FILES[@]},1+$ZOOM)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=${W}x${H}:fps=$FPS,format=yuv420p" \
    -c:v libx264 -preset ultrafast -crf 18 -t "$PER" "$TMP/c$i.mp4"
  echo "file '$TMP/c$i.mp4'" >> "$LIST"
done

ffmpeg -hide_banner -loglevel error -y -f concat -safe 0 -i "$LIST" -c copy -movflags +faststart "$OUT"
echo "تم: $OUT"
echo "الخطوة اللي بعدها: Video_Automation/templates/burn_subs.sh"
