#!/usr/bin/env bash
# مشغّل خط الإنتاج كامل: سكريبت → صوت → ترجمة → فيديو → ملف نهائي
#
#   bash Workflows/run_pipeline.sh --project first-test
#   bash Workflows/run_pipeline.sh --project first-test --stage voice --voice-model voices/ar_JO-kareem-medium.onnx
#
# كل مرحلة بتتخطى لو ناتجها موجود (مفيش تشغيل مكرر ولا استهلاك زيادة).
# الملفات بتتقرأ وتتكتب في work/<اسم-المشروع>/
set -euo pipefail

PROJECT=""; STAGE="all"; SIZE="1080x1920"; LANG_CODE="ar"; VOICE_MODEL="${PIPER_MODEL:-}"; FORCE=""
while [ $# -gt 0 ]; do
  case "$1" in
    --project) PROJECT="$2"; shift 2 ;;
    --stage) STAGE="$2"; shift 2 ;;
    --size) SIZE="$2"; shift 2 ;;
    --language) LANG_CODE="$2"; shift 2 ;;
    --voice-model) VOICE_MODEL="$2"; shift 2 ;;
    --force) FORCE="--force"; shift ;;
    *) echo "خيار غير معروف: $1"; exit 1 ;;
  esac
done
[ -n "$PROJECT" ] || { echo "لازم --project اسم-المشروع"; exit 1; }

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
WORK="$ROOT/work/$PROJECT"
mkdir -p "$WORK/raw" "$WORK/images" "$WORK/logs"
cd "$ROOT"

log() { echo "[$(date +%H:%M:%S)] $*"; }

run_voice() {
  [ -f "$WORK/script.txt" ] || { log "مفيش $WORK/script.txt — حط السكريبت الأول"; return 1; }
  log "١) التعليق الصوتي"
  bash Audio/templates/voice_pipeline.sh --text "$WORK/script.txt" --out "$WORK/voice.mp3" ${VOICE_MODEL:+--model "$VOICE_MODEL"} $FORCE
}

run_subs() {
  [ -f "$WORK/voice.mp3" ] || { log "مفيش voice.mp3 — شغّل مرحلة الصوت الأول"; return 1; }
  log "٢) التفريغ والترجمة"
  python3 Audio/templates/transcribe.py --audio "$WORK/voice.mp3" --outdir "$WORK" --language "$LANG_CODE" $FORCE
}

run_video() {
  [ -f "$WORK/voice.mp3" ] || { log "مفيش voice.mp3"; return 1; }
  [ -n "$(ls -A "$WORK/images" 2>/dev/null)" ] || { log "مجلد الصور فاضي: $WORK/images"; return 1; }
  log "٣) تجميع الفيديو"
  python3 Video_Automation/templates/make_video.py --images "$WORK/images" --audio "$WORK/voice.mp3" --out "$WORK/video_silent.mp4" --size "$SIZE" $FORCE
}

run_final() {
  [ -f "$WORK/video_silent.mp4" ] || { log "مفيش video_silent.mp4 — شغّل مرحلة الفيديو الأول"; return 1; }
  log "٤) الملف النهائي"
  bash Video_Automation/templates/burn_subs.sh --video "$WORK/video_silent.mp4" --audio "$WORK/voice.mp3" \
    --srt "$WORK/subs.srt" --out "$WORK/final.mp4" $FORCE
}

case "$STAGE" in
  voice) run_voice ;;
  subs) run_subs ;;
  video) run_video ;;
  final) run_final ;;
  all) run_voice; run_subs; run_video; run_final ;;
  *) echo "stage غير معروف: $STAGE (المتاح: voice, subs, video, final, all)"; exit 1 ;;
esac

log "ملفات المشروع $PROJECT:"
ls -lh "$WORK" | sed 's/^/   /'
log "الخطوة اللي بعدها لو محتاج: عدّل script.txt وأعد بـ --force"
