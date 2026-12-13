#!/usr/bin/env python3
"""من موضوع → بريف بحث + سكريبت، باستخدام Ollama المحلي.

مفيش أي مفتاح ولا اشتراك: السكربت بيكلم Ollama اللي شغال على جهازك (127.0.0.1:11434).

أمثلة:
    python idea_to_brief.py --topic "ليه الجمل بيستحمل العطش؟" --sources work/p1/sources.md --out work/p1
    python idea_to_brief.py --topic "..." --dry-run          # يطبع البرومبت بس، من غير ما يشغل الموديل
"""
import argparse
import json
import os
import sys
import urllib.error
import urllib.request

OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://127.0.0.1:11434")
MODEL = os.environ.get("OLLAMA_MODEL", "llama3.1")

SYSTEM = (
    "إنت كاتب سكريبتات محتوى عربي. بتكتب بمصري بسيط وواضح، جمل قصيرة، "
    "وبدون مبالغات ولا وعود مالية. التزم بالحقائق اللي في المصادر، ولو المعلومة مش موجودة اكتب (محتاج مصدر)."
)

PROMPT = """الموضوع: {topic}

المصادر المتاحة (استخدمها كمرجع للحقائق فقط):
---
{sources}
---

اعمل الآتي بالترتيب:

١) بريف: الجمهور المستهدف، الزاوية، ٣ نقاط أساسية، وأي معلومة ناقصة محتاجة مصدر.
٢) سكريبت فيديو مدته ٦٠ ثانية:
   - هوك في أول ٣ ثواني (سؤال أو مفاجأة).
   - ٤ إلى ٦ جمل شرح، كل جملة فكرة واحدة.
   - خاتمة فيها دعوة واحدة واضحة للمتابعة.
٣) ٥ عناوين مقترحة، كل واحد أقل من ٦٠ حرف.
٤) قائمة ٦ أوصاف صور (بالعربي) تناسب المشاهد.

اكتب بالعربي، وخلّي السكريبت جاهز يتقرأ بصوت عالي."""


def call_ollama(prompt: str, model: str) -> str:
    body = json.dumps({"model": model, "prompt": prompt, "system": SYSTEM, "stream": False}).encode()
    req = urllib.request.Request(
        f"{OLLAMA_URL}/api/generate", data=body, headers={"Content-Type": "application/json"}
    )
    try:
        with urllib.request.urlopen(req, timeout=900) as resp:
            return json.loads(resp.read().decode())["response"]
    except urllib.error.URLError as exc:
        sys.exit(
            "مش قادر أوصل لـ Ollama على "
            f"{OLLAMA_URL} ({exc}).\n"
            "شغّله في ترمنال تاني بالأمر: ollama serve\n"
            "ونزّل موديل مرة واحدة: ollama pull llama3.1\n"
            "أو استخدم --dry-run عشان تطلع البرومبت بس."
        )


def main() -> None:
    ap = argparse.ArgumentParser(description="من موضوع لسكريبت باستخدام Ollama المحلي")
    ap.add_argument("--topic", required=True, help="موضوع الفيديو")
    ap.add_argument("--sources", default="", help="ملف فيه نصوص المصادر (من research_fetch.py)")
    ap.add_argument("--out", default="work", help="مجلد الناتج")
    ap.add_argument("--model", default=MODEL, help=f"اسم الموديل في Ollama (الافتراضي {MODEL})")
    ap.add_argument("--dry-run", action="store_true", help="اطبع البرومبت بس من غير تشغيل الموديل")
    ap.add_argument("--force", action="store_true", help="أعد التنفيذ حتى لو الناتج موجود")
    args = ap.parse_args()

    os.makedirs(args.out, exist_ok=True)
    brief_path = os.path.join(args.out, "brief.md")
    script_path = os.path.join(args.out, "script.md")

    if os.path.exists(script_path) and not args.force and not args.dry_run:
        print(f"الناتج موجود بالفعل: {script_path}  (استخدم --force لو عايز تعيد)")
        return

    sources = ""
    if args.sources and os.path.exists(args.sources):
        with open(args.sources, encoding="utf-8") as fh:
            sources = fh.read()[:12000]

    prompt = PROMPT.format(topic=args.topic, sources=sources or "(مفيش مصادر — اكتب من معلوماتك العامة وقول إنها تحتاج تأكيد)")

    if args.dry_run:
        path = os.path.join(args.out, "prompt.txt")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(prompt)
        print(prompt)
        print(f"\n[تم حفظ البرومبت في {path}]")
        return

    print(f"بشغّل الموديل {args.model} ... (أول مرة بياخد وقت)")
    answer = call_ollama(prompt, args.model)
    with open(script_path, "w", encoding="utf-8") as fh:
        fh.write(f"# {args.topic}\n\n{answer}\n")
    # البريف جزء من نفس الرد، بنحفظ نسخة منه للرجوع
    with open(brief_path, "w", encoding="utf-8") as fh:
        fh.write(f"# بريف: {args.topic}\n\n{answer}\n")
    print(f"تم: {script_path}\nتم: {brief_path}\nالخطوة اللي بعدها: راجع السكريبت، وبعدين Audio/templates/voice_pipeline.sh")


if __name__ == "__main__":
    main()
