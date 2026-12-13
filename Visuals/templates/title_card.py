#!/usr/bin/env python3
"""كارت عنوان عربي على أول صورة (PIL + libass).

    python title_card.py --image work/p1/images/01.png --title "أصحاب الفيل" \
        --subtitle "People of the Elephant" --out work/p1/images/01.png

- بيحط تدرّج غامق فوق وتحت (للوضوح) وبعدها يحرق النص بـ libass عشان الحروف العربية تتوصل صح.
- محتاج FFmpeg مبني بـ libass + خط عربي مثبّت (Noto Sans Arabic).
"""
import argparse
import os
import subprocess
import tempfile

from PIL import Image

ASS_HEADER = """[Script Info]
ScriptType: v4.00+
PlayResX: {w}
PlayResY: {h}
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Title,{font},{tsize},&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,{tout},{tsh},8,60,60,{tmv},1
Style: Sub,{font},{ssize},&H0000D7FF,&H0000D7FF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,{sout},{ssh},8,60,60,{smv},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
Dialogue: 0,0:00:00.00,0:00:10.00,Title,,0,0,0,,{title}
Dialogue: 0,0:00:00.00,0:00:10.00,Sub,,0,0,0,,{subtitle}
"""


def gradient(img):
    """تدرّج غامق من فوق ومن تحت عشان النص يبان على أي صورة."""
    w, h = img.size
    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = ov.load()
    top = int(h * 0.46)
    for y in range(top):
        a = int(150 * (1 - y / top) ** 1.4)
        for x in range(w):
            px[x, y] = (0, 0, 0, a)
    bot = int(h * 0.34)
    for i, y in enumerate(range(h - bot, h)):
        a = int(160 * (i / bot) ** 1.2)
        for x in range(w):
            r, g, b, cur = px[x, y]
            px[x, y] = (0, 0, 0, max(cur, a))
    return Image.alpha_composite(img.convert("RGBA"), ov)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--image", required=True)
    ap.add_argument("--title", required=True)
    ap.add_argument("--subtitle", default="")
    ap.add_argument("--out", required=True)
    ap.add_argument("--font", default="Noto Sans Arabic")
    ap.add_argument("--title-size", type=int, default=104)
    ap.add_argument("--sub-size", type=int, default=54)
    ap.add_argument("--margin-top", type=int, default=230)
    args = ap.parse_args()

    img = Image.open(args.image)
    w, h = img.size
    tmp_img = tempfile.NamedTemporaryFile(suffix=".png", delete=False).name
    gradient(img).convert("RGB").save(tmp_img)

    ass = ASS_HEADER.format(
        w=w, h=h, font=args.font, tsize=args.title_size, ssize=args.sub_size,
        tout=max(6, args.title_size // 12), tsh=3,
        sout=max(4, args.sub_size // 12), ssh=2,
        tmv=args.margin_top, smv=args.margin_top + args.title_size + 40,
        title=args.title, subtitle=args.subtitle,
    )
    tmp_ass = tempfile.NamedTemporaryFile(suffix=".ass", delete=False).name
    with open(tmp_ass, "w", encoding="utf-8") as fh:
        fh.write(ass)

    subprocess.run(
        ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", tmp_img,
         "-vf", "ass=" + tmp_ass, "-frames:v", "1", args.out],
        check=True,
    )
    os.unlink(tmp_img)
    os.unlink(tmp_ass)
    print("تم: " + args.out)


if __name__ == "__main__":
    main()
