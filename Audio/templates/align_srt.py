#!/usr/bin/env python3
"""سكريبت معروف + صوت → SRT مضبوط بالكلمات (faster-whisper + محاذاة).

    python align_srt.py --audio work/p1/voice.mp3 --script work/p1/script.txt --out work/p1/subs.srt

ليه؟ transcribe.py بيمسك النص اللي سمعه الموديل، وفيه أخطاء إملائية بسيطة، وبيطلع مقطع
واحد طويل. السكريبت هنا بيحاذي الكلام المكتوب (اللي إحنا متأكدين منه) مع توقيتات الكلمات
من Whisper، فالتتر يطلع صح إملائيًا ومقطّع لسطور قصيرة.

- ملف السكريبت: كل سطر = مقطع صوتي (الافتتاحية / الآيات / الخاتمة). السطر الفاضي بيتشال.
- المحاذاة بتتجاهل التشكيل والهمزات عشان تمسك الكلمات حتى لو Whisper سمعها غلط.
"""
import argparse
import difflib
import re

from faster_whisper import WhisperModel

DIACRITICS = re.compile(r"[\u0617-\u061A\u064B-\u0652\u0670\u06D6-\u06ED\u0640]")


def norm(word):
    w = DIACRITICS.sub("", word)
    w = (w.replace("أ", "ا").replace("إ", "ا").replace("آ", "ا")
          .replace("ى", "ي").replace("ة", "ه").replace("ؤ", "و").replace("ئ", "ي"))
    return re.sub(r"[^\w\u0600-\u06FF]", "", w)


def fmt(t):
    h, rem = divmod(int(t * 1000), 3600000)
    m, rem = divmod(rem, 60000)
    s, ms = divmod(rem, 1000)
    return "%02d:%02d:%02d,%03d" % (h, m, s, ms)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--audio", required=True)
    ap.add_argument("--script", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--model", default="small")
    ap.add_argument("--max-words", type=int, default=5)
    ap.add_argument("--max-seconds", type=float, default=3.6)
    args = ap.parse_args()

    lines = [ln.strip() for ln in open(args.script, encoding="utf-8") if ln.strip()]
    script_words, line_of = [], []
    for i, ln in enumerate(lines):
        ws = ln.split()
        script_words.extend(ws)
        line_of.extend([i] * len(ws))

    model = WhisperModel(args.model, device="cpu", compute_type="int8")
    segs, _ = model.transcribe(args.audio, language="ar", vad_filter=False, word_timestamps=True)
    heard = [(w.word, w.start, w.end) for s in segs for w in s.words]
    if not heard:
        raise SystemExit("Whisper مسموش كلام في الملف")

    sw = [norm(w) for w in script_words]
    hw = [norm(w[0]) for w in heard]
    times = [None] * len(sw)
    sm = difflib.SequenceMatcher(None, sw, hw, autojunk=False)
    for a, b, size in sm.get_matching_blocks():
        for k in range(size):
            times[a + k] = (heard[b + k][1], heard[b + k][2])

    known = [i for i, t in enumerate(times) if t]
    if not known:
        raise SystemExit("المحاذاة فشلت — النص مش مطابق للصوت")
    for i in range(len(times)):
        if times[i] is None:
            prev = max([k for k in known if k < i], default=None)
            nxt = min([k for k in known if k > i], default=None)
            if prev is not None and nxt is not None:
                span = (times[nxt][0] - times[prev][1]) / (nxt - prev)
                start = times[prev][1] + span * (i - prev - 1)
                times[i] = (start, start + span)
            elif prev is not None:
                times[i] = (times[prev][1], times[prev][1] + 0.3)
            else:
                times[i] = (times[nxt][0] - 0.3, times[nxt][0])

    cues, cur, cur_line = [], [], 0
    for i, (word, t) in enumerate(zip(script_words, times)):
        if cur and line_of[i] != cur_line:
            cues.append(cur)
            cur = []
        cur_line = line_of[i]
        cur.append((word, t))
        last = i == len(script_words) - 1
        ends_sentence = bool(re.search(r"[.؟!؛]$", word))
        ends_clause = word.endswith("،") and len(cur) >= 3
        too_long = (t[1] - cur[0][1][0]) >= args.max_seconds
        if last or ends_sentence or ends_clause or len(cur) >= args.max_words or too_long:
            cues.append(cur)
            cur = []
    if cur:
        cues.append(cur)

    # لمّ السطر القصير (أقل من ٣ كلمات) مع اللي قبله لو مفيش سكتة بينهم
    merged = []
    for cue in cues:
        if (merged and len(cue) < 3 and len(merged[-1]) + len(cue) <= args.max_words
                and (cue[0][1][0] - merged[-1][-1][1][1]) < 0.45
                and (cue[-1][1][1] - merged[-1][0][1][0]) <= args.max_seconds):
            merged[-1].extend(cue)
        else:
            merged.append(cue)
    cues = merged

    with open(args.out, "w", encoding="utf-8") as fh:
        for idx, cue in enumerate(cues, start=1):
            start = cue[0][1][0]
            end = max(cue[-1][1][1], start + 0.6)
            text = " ".join(w for w, _ in cue)
            fh.write("%d\n%s --> %s\n%s\n\n" % (idx, fmt(start), fmt(end), text))
    print("تم: %s  (%d سطر)" % (args.out, len(cues)))


if __name__ == "__main__":
    main()
