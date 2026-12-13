#!/usr/bin/env python3
"""صوت → تفريغ نصي + ملف ترجمة SRT، باستخدام faster-whisper (MIT).

    python transcribe.py --audio work/p1/voice.mp3 --outdir work/p1 --language ar

الموديلات: tiny (سريع) / base / small (متوازن، الافتراضي) / medium / large-v3 (أدق وأبطأ).
أول تشغيل بينزّل الموديل مرة واحدة وبعدها بيشتغل بدون إنترنت.
"""
import argparse
import os
import sys


def fmt_time(seconds: float) -> str:
    hours, rem = divmod(int(seconds), 3600)
    minutes, secs = divmod(rem, 60)
    millis = int((seconds - int(seconds)) * 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"


def main() -> None:
    ap = argparse.ArgumentParser(description="تفريغ صوت لنص + SRT")
    ap.add_argument("--audio", required=True)
    ap.add_argument("--outdir", default="work")
    ap.add_argument("--language", default="ar")
    ap.add_argument("--model", default="small")
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()

    srt_path = os.path.join(args.outdir, "subs.srt")
    txt_path = os.path.join(args.outdir, "transcript.txt")
    if os.path.exists(srt_path) and os.path.exists(txt_path) and not args.force:
        print(f"الناتج موجود بالفعل: {srt_path}  (استخدم --force لو عايز تعيد)")
        return

    try:
        from faster_whisper import WhisperModel
    except ImportError:
        sys.exit("محتاج faster-whisper: pip install faster-whisper")

    os.makedirs(args.outdir, exist_ok=True)
    print(f"بحمّل الموديل {args.model} ...")
    model = WhisperModel(args.model, device="cpu", compute_type="int8")
    segments, info = model.transcribe(args.audio, language=args.language, vad_filter=True)

    os.makedirs(args.outdir, exist_ok=True)
    with open(srt_path, "w", encoding="utf-8") as srt, open(txt_path, "w", encoding="utf-8") as txt:
        for idx, seg in enumerate(segments, start=1):
            line = seg.text.strip()
            srt.write(f"{idx}\n{fmt_time(seg.start)} --> {fmt_time(seg.end)}\n{line}\n\n")
            txt.write(line + "\n")
    print(f"تم: {srt_path}\nتم: {txt_path}")
    print("الخطوة اللي بعدها: Video_Automation/templates/make_video.py ثم burn_subs.sh")


if __name__ == "__main__":
    main()
