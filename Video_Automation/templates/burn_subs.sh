#!/usr/bin/env bash
# حرق الترجمة + تركيب الصوت + تطبيع المستوى + ضغط خفيف  →  فيديو نهائي
#
#   bash burn_subs.sh --video work/p1/video_silent.mp4 --audio work/p1/voice.mp3 \
#        --srt work/p1/subs.srt --out work/p1/final.mp4
#
# من غير ترجمة؟ شيل --srt وهيطلع فيديو بصوت بس.
set -euo pipefail

VIDEO=""; AUDIO=""; SRT=""; OUT=""; FORCE=0; CRF="${CRF:-21}"
while [ $# -gt 0 ]; do
  case "$1" in
    --video) VIDEO="$2"; shift 2 ;;
    --audio) AUDIO="$2"; shift 2 ;;
    --srt) SRT="$2"; shift 2 ;;
    --out) OUT="$2"; shift 2 ;;
    --force) FORCE=1; shift ;;
    *) echo "خيار غير معروف: $1"; exit 1 ;;
  esac
done

[ -n "$VIDEO" ] && [ -n "$AUDIO" ] && [ -n "$OUT" ] || { echo "لازم --video و --audio و --out"; exit 1; }
if [ -f "$OUT" ] && [ "$FORCE" -eq 0 ]; then
  echo "الناتج موجود بالفعل: $OUT  (استخدم --force لو عايز تعيد)"
  exit 0
fi
command -v ffmpeg >/dev/null || { echo "محتاج FFmpeg: https://ffmpeg.org/download.html"; exit 1; }

STYLE="FontName=Noto Sans Arabic,Fontsize=20,PrimaryColour=&H00FFFFFF,OutlineColour=&H90000000,BorderStyle=1,Outline=2,Shadow=1,MarginV=70,Alignment=2"

if [ -n "$SRT" ] && [ -f "$SRT" ]; then
  VF="subtitles=${SRT}:force_style='${STYLE}'"
  echo "بحط الترجمة على الفيديو ..."
  ffmpeg -hide_banner -loglevel error -y -i "$VIDEO" -i "$AUDIO" \
    -vf "$VF" -map 0:v:0 -map 1:a:0 \
    -af "loudnorm=I=-14:TP=-1.0:LRA=11" \
    -c:v libx264 -preset medium -crf "$CRF" -pix_fmt yuv420p \
    -c:a aac -b:a 192k -ar 48000 -shortest -movflags +faststart "$OUT"
else
  echo "مفيش ترجمة، بخرج فيديو بصوت بس ..."
  ffmpeg -hide_banner -loglevel error -y -i "$VIDEO" -i "$AUDIO" \
    -map 0:v:0 -map 1:a:0 \
    -af "loudnorm=I=-14:TP=-1.0:LRA=11" \
    -c:v libx264 -preset medium -crf "$CRF" -pix_fmt yuv420p \
    -c:a aac -b:a 192k -ar 48000 -shortest -movflags +faststart "$OUT"
fi

DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT" || echo "?")
SIZE=$(du -h "$OUT" | cut -f1)
echo "تم: $OUT  (المدة ${DUR} ثانية، الحجم ${SIZE})"
echo "جاهز للرفع."
