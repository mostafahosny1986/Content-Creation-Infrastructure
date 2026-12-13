#!/usr/bin/env python3
"""صور + تعليق صوتي → فيديو بحركة كاميرا خفيفة (MoviePy 1.x، MIT).

    python make_video.py --images work/p1/images --audio work/p1/voice.mp3 --out work/p1/video_silent.mp4 --size 1080x1920

- مدة كل صورة بتتحسب تلقائيًا من طول الصوت.
- حركة زووم هادية (Ken Burns) عشان المشهد ميبقاش جامد.
- الناتج بدون صوت؛ الصوت بيتركب مع الترجمة في burn_subs.sh.
"""
import argparse
import os
import sys

# توافق: MoviePy 1.x بينادي Image.ANTIALIAS اللي اتشال من Pillow 10
try:
    from PIL import Image as _PILImage
    if not hasattr(_PILImage, "ANTIALIAS"):
        _PILImage.ANTIALIAS = _PILImage.LANCZOS
except ImportError:
    pass

try:
    from moviepy.editor import AudioFileClip, ImageClip, concatenate_videoclips
except ImportError:
    sys.exit("محتاج MoviePy 1.x: pip install 'moviepy>=1.0.3,<2.0'")


def main() -> None:
    ap = argparse.ArgumentParser(description="تجميع صور وصوت في فيديو")
    ap.add_argument("--images", required=True)
    ap.add_argument("--audio", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--size", default="1080x1920")
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--zoom", type=float, default=0.04, help="نسبة الزووم على طول المشهد (0 = بدون)")
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()

    if os.path.exists(args.out) and not args.force:
        print(f"الناتج موجود بالفعل: {args.out}  (استخدم --force لو عايز تعيد)")
        return

    size = tuple(int(x) for x in args.size.lower().split("x"))
    files = sorted(f for f in os.listdir(args.images) if f.lower().endswith((".png", ".jpg", ".jpeg")))
    if not files:
        sys.exit(f"مفيش صور في {args.images}")

    audio = AudioFileClip(args.audio)
    per_image = audio.duration / len(files)
    clips = []
    for name in files:
        clip = (
            ImageClip(os.path.join(args.images, name))
            .set_duration(per_image)
            .resize(size)
            .resize(lambda t: 1 + args.zoom * (t / max(per_image, 0.01)))
            .set_position("center")
        )
        clips.append(clip)

    video = concatenate_videoclips(clips, method="compose").set_duration(audio.duration)
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    video.write_videofile(
        args.out,
        fps=args.fps,
        codec="libx264",
        audio=False,
        preset="medium",
        ffmpeg_params=["-crf", "20", "-pix_fmt", "yuv420p"],
        threads=4,
    )
    print(f"تم: {args.out}  ({len(files)} صورة، {audio.duration:.1f} ثانية)")
    print("الخطوة اللي بعدها: Video_Automation/templates/burn_subs.sh")


if __name__ == "__main__":
    main()
