#!/usr/bin/env python3
"""فحص تحديث الأدوات: يقرأ Workflows/tools.txt ويطلع جدول بالترخيص وآخر تحديث.

    python Workflows/tools_audit.py
    python Workflows/tools_audit.py --out Workflows/TOOLS-REPORT.md

- بيستخدم GitHub API العام (بدون مفتاح) — ٦٠ طلب في الساعة كافية للمستودع ده.
- لو عندك حد أعلى للطلبات: حط توكن في متغير البيئة GITHUB_TOKEN (مش في أي ملف).
- الأدوات اللي مش على GitHub (زي FFmpeg و ImageMagick و Blender) بتتخطى، وبنراجعها من مواقعها الرسمية.
"""
import argparse
import json
import os
import sys
import urllib.error
import urllib.request

API = "https://api.github.com/repos/"


def fetch(repo: str) -> dict:
    req = urllib.request.Request(API + repo, headers={"Accept": "application/vnd.github+json", "User-Agent": "cci-audit"})
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.loads(resp.read().decode())
    except urllib.error.HTTPError as exc:
        return {"error": f"HTTP {exc.code}"}
    except urllib.error.URLError as exc:
        return {"error": str(exc)}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--list", default=os.path.join(os.path.dirname(__file__), "tools.txt"))
    ap.add_argument("--out", default="")
    args = ap.parse_args()

    with open(args.list, encoding="utf-8") as fh:
        repos = [line.strip() for line in fh if line.strip() and not line.startswith("#")]

    rows = ["| الأداة | الترخيص | آخر تحديث | حجم الكود | متوقف؟ |", "|---|---|---|---|---|"]
    for repo in repos:
        data = fetch(repo)
        if "error" in data:
            rows.append(f"| {repo} | — | — | — | {data['error']} |")
            print(f"{repo}: {data['error']}", file=sys.stderr)
            continue
        lic = (data.get("license") or {}).get("spdx_id") or "—"
        rows.append(
            f"| [{repo}](https://github.com/{repo}) | {lic} | {data.get('pushed_at', '—')[:10]} | "
            f"{data.get('size', 0) // 1024} MB | {'نعم' if data.get('archived') else 'لا'} |"
        )

    table = "\n".join(rows)
    print(table)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as fh:
            fh.write("# تقرير فحص الأدوات\n\n" + table + "\n")
        print(f"\nتم الحفظ في {args.out}")


if __name__ == "__main__":
    main()
