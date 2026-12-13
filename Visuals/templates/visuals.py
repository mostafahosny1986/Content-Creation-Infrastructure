#!/usr/bin/env python3
"""مجلد صور → مقاس موحّد + إزالة خلفية (اختياري) + لوجو (اختياري).

    python visuals.py --in work/p1/raw --out work/p1/images --size 1080x1920
    python visuals.py --in work/p1/raw --out work/p1/images --size 1080x1920 --bg --logo brand/logo.png

المقاس الافتراضي رأسي 1080x1920 (ريلز/شورتس). للعرضي: 1920x1080.
الصور بتترتب بالاسم، فسمّيها 01.png, 02.png ... عشان ترتيب المونتاج يبقى زي ما إنت عايز.
"""
import argparse
import os
import sys

from PIL import Image, ImageDraw

try:
    from rembg import remove
except ImportError:
    remove = None


def cover_resize(img: Image.Image, size: tuple[int, int]) -> Image.Image:
    """يغطي المقاس المطلوب من غير ما يمدد الصورة (قص من النص)."""
    target_ratio = size[0] / size[1]
    w, h = img.size
    ratio = w / h
    if ratio > target_ratio:
        new_w = int(h * target_ratio)
        img = img.crop(((w - new_w) // 2, 0, (w + new_w) // 2, h))
    else:
        new_h = int(w / target_ratio)
        img = img.crop((0, (h - new_h) // 2, w, (h + new_h) // 2))
    return img.resize(size, Image.LANCZOS)


def main() -> None:
    ap = argparse.ArgumentParser(description="معالجة دفعة صور")
    ap.add_argument("--in", dest="inp", required=True, help="مجلد الصور الأصلية")
    ap.add_argument("--out", dest="out", required=True, help="مجلد الناتج")
    ap.add_argument("--size", default="1080x1920")
    ap.add_argument("--bg", action="store_true", help="إزالة الخلفية (محتاج rembg + موديل ≈176MB أول مرة)")
    ap.add_argument("--logo", default="", help="ملف لوجو شفاف PNG (اختياري)")
    ap.add_argument("--logo-scale", type=float, default=0.15, help="عرض اللوجو كنسبة من عرض الصورة")
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()

    size = tuple(int(x) for x in args.size.lower().split("x"))
    if len(size) != 2:
        sys.exit("المقاس لازم يكون زي 1080x1920")

    os.makedirs(args.out, exist_ok=True)
    files = sorted(f for f in os.listdir(args.inp) if f.lower().endswith((".png", ".jpg", ".jpeg", ".webp")))
    if not files:
        sys.exit(f"مفيش صور في {args.inp}")

    logo = Image.open(args.logo).convert("RGBA") if args.logo else None
    done = 0
    for name in files:
        dest = os.path.join(args.out, os.path.splitext(name)[0] + ".png")
        if os.path.exists(dest) and not args.force:
            print(f"موجود، اتخطى: {dest}")
            continue
        src = os.path.join(args.inp, name)
        data = open(src, "rb").read()
        if args.bg:
            if remove is None:
                sys.exit("محتاج rembg: pip install rembg  (أو شيل --bg)")
            img = Image.open(__import__("io").BytesIO(remove(data))).convert("RGBA")
            canvas = Image.new("RGBA", size, (12, 12, 14, 255))
            img = cover_resize(img.convert("RGB"), size).convert("RGBA")
            canvas.alpha_composite(img)
            img = canvas
        else:
            img = cover_resize(Image.open(src).convert("RGB"), size).convert("RGBA")

        if logo is not None:
            lw = int(size[0] * args.logo_scale)
            lh = int(logo.height * (lw / logo.width))
            small = logo.resize((lw, lh), Image.LANCZOS)
            img.alpha_composite(small, (size[0] - lw - 40, size[1] - lh - 60))

        img.convert("RGB").save(dest, "PNG", optimize=True)
        done += 1
        print(f"تم: {dest}")
    print(f"خلصت {done} صورة من {len(files)}. الخطوة اللي بعدها: Video_Automation/templates/make_video.py")


if __name__ == "__main__":
    main()
