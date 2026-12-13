#!/usr/bin/env python3
"""من قائمة لينكات → نص نضيف في ملف واحد (بدون إعلانات ولا قوائم).

    python research_fetch.py --urls work/p1/urls.txt --out work/p1/sources.md
    python research_fetch.py --url https://example.com/article --out work/p1/sources.md

بيستخدم trafilatura (Apache-2.0) لاستخراج نص المقال الأساسي.
"""
import argparse
import os
import sys

try:
    import trafilatura
except ImportError:
    sys.exit("محتاج مكتبة trafilatura: pip install trafilatura")


def fetch_one(url: str) -> tuple[str, str]:
    downloaded = trafilatura.fetch_url(url)
    if not downloaded:
        return url, ""
    text = trafilatura.extract(downloaded, include_comments=False, include_tables=False)
    return url, text or ""


def main() -> None:
    ap = argparse.ArgumentParser(description="استخراج نص المقالات من لينكات")
    ap.add_argument("--urls", default="", help="ملف فيه لينك في كل سطر")
    ap.add_argument("--url", action="append", default=[], help="لينك مباشر (يتكرر)")
    ap.add_argument("--out", default="work/sources.md", help="ملف الناتج")
    ap.add_argument("--force", action="store_true", help="أعد التنفيذ حتى لو الناتج موجود")
    args = ap.parse_args()

    if os.path.exists(args.out) and not args.force:
        print(f"الناتج موجود بالفعل: {args.out}  (استخدم --force لو عايز تعيد)")
        return

    urls = list(args.url)
    if args.urls and os.path.exists(args.urls):
        with open(args.urls, encoding="utf-8") as fh:
            urls += [line.strip() for line in fh if line.strip() and not line.startswith("#")]

    if not urls:
        sys.exit("مفيش لينكات. استخدم --urls ملف أو --url لينك")

    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    ok = 0
    with open(args.out, "w", encoding="utf-8") as out:
        out.write("# المصادر\n\n")
        for url in urls:
            print(f"بجيب: {url}")
            link, text = fetch_one(url)
            if not text:
                out.write(f"## {link}\n\n(تعذّر استخراج النص — افتحه يدوي أو انسخه)\n\n")
                continue
            ok += 1
            out.write(f"## {link}\n\n{text.strip()[:8000]}\n\n---\n\n")
    print(f"تم: {args.out}  (نجح {ok} من {len(urls)})")


if __name__ == "__main__":
    main()
