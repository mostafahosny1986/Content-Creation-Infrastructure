#!/usr/bin/env bash
# نص → تعليق صوتي → تنضيف وتطبيع → mp3
#
# الاستخدام:
#   bash voice_pipeline.sh --text work/p1/script.txt --out work/p1/voice.mp3 --model voices/ar_JO-kareem-medium.onnx
#
# محتاج Piper (GPL-3.0) و FFmpeg. الأصوات العربية مجانية من صفحة المشروع على Hugging Face.
set -euo pipefail

TEXT=""; OUT=""; MODEL="${PIPER_MODEL:-}"; SPEED="${PIPER_SPEED:-1.0}"; FORCE=0
while [ $# -gt 0 ]; do
  case "$1" in
    --text) TEXT="$2"; shift 2 ;;
    --out) OUT="$2"; shift 2 ;;
    --model) MODEL="$2"; shift 2 ;;
    --speed) SPEED="$2"; shift 2 ;;
    --force) FORCE=1; shift ;;
    *) echo "خيار غير معروف: $1"; exit 1 ;;
  esac
done

[ -n "$TEXT" ] && [ -n "$OUT" ] || { echo "لازم --text و --out"; exit 1; }
[ -f "$TEXT" ] || { echo "ملف النص مش موجود: $TEXT"; exit 1; }

if [ -f "$OUT" ] && [ "$FORCE" -eq 0 ]; then
  echo "الناتج موجود بالفعل: $OUT  (استخدم --force لو عايز تعيد)"
  exit 0
fi

command -v ffmpeg >/dev/null || { echo "محتاج FFmpeg: https://ffmpeg.org/download.html"; exit 1; }

TMPDIR="$(mktemp -d)"; trap 'rm -rf "$TMPDIR"' EXIT
RAW="$TMPDIR/raw.wav"

if [ -n "$MODEL" ] && [ -f "$MODEL" ]; then
  command -v piper >/dev/null || { echo "محتاج Piper: https://github.com/OHF-Voice/piper1-gpl"; exit 1; }
  echo "بستخدم Piper على المعالج ..."
  piper --model "$MODEL" --length_scale "$(python3 -c "print(1/$SPEED)")" --output_file "$RAW" < "$TEXT"
else
  echo "مفيش صوت محدد (--model). بنستخدم espeak-ng كصوت احتياطي سريع."
  command -v espeak-ng >/dev/null || { echo "نزّل صوت Piper أو ثبّت espeak-ng"; exit 1; }
  espeak-ng -v ar -s "$(python3 -c "print(int(150*$SPEED))")" -f "$TEXT" -w "$RAW"
fi

echo "تنضيف الصوت وتطبيع المستوى ..."
ffmpeg -hide_banner -loglevel error -y -i "$RAW" \
  -af "highpass=f=80,afftdn=nf=-25,loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000" \
  -ac 1 -b:a 192k "$OUT"

DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT" || echo "?")
echo "تم: $OUT  (المدة: ${DUR} ثانية)"
echo "الخطوة اللي بعدها: Audio/templates/transcribe.py --audio \"$OUT\" --outdir \"$(dirname "$OUT")\" --language ar"
