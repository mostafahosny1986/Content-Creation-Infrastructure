# Audio — التعليق الصوتي، تنضيف الصوت، والتفريغ

المرحلة التانية. الهدف: صوت واضح للفيديو، ونص مكتوب بتوقيت للترجمة.

## الأدوات

| الأداة | وظيفتها | الترخيص | آخر تحديث | الحجم / المتطلبات | اللينك |
|---|---|---|---|---|---|
| **faster-whisper** | تفريغ الصوت لنص بدقة Whisper بس أسرع ٤ مرات وذاكرة أقل (المفضل عندنا) | MIT | 2026-11-25 | كود ≈40MB + موديل 75MB–3GB | https://github.com/SYSTRAN/faster-whisper |
| **Whisper (OpenAI)** | الأصل: تفريغ + ترجمة لأي لغة | MIT | 2026-08-31 | كود ≈12MB + موديل 0.5–3GB | https://github.com/openai/whisper |
| **whisper.cpp** | نفس Whisper بس بـ C++ على المعالج، من غير بايثون | MIT | 2026-12-11 | كود ≈57MB + موديل | https://github.com/ggml-org/whisper.cpp |
| **WhisperX** | تفريغ + توقيت كل كلمة على حدة (مهم للترجمة والكاريوكي) | BSD-2-Clause | 2026-11-21 | كود ≈42MB + PyTorch | https://github.com/m-bain/whisperX |
| **Piper** | تعليق صوتي محلي سريع، فيه أصوات عربية، بيشتغل على المعالج | GPL-3.0 | 2026-12-12 | كود ≈25MB + صوت ≈60MB | https://github.com/OHF-Voice/piper1-gpl |
| **Kokoro** | تعليق صوتي حديث بجودة عالية وحجم صغير | Apache-2.0 | 2025-08-06 | كود ≈29MB + موديل ≈350MB | https://github.com/hexgrad/kokoro |
| **Coqui TTS** | مجموعة أصوات كبيرة ومتنوعة (المشروع متوقف من 2024، بنستخدمه للتراث فقط) | MPL-2.0 | 2024-08-16 | كود ≈170MB + موديلات | https://github.com/coqui-ai/TTS |
| **espeak-ng** | صوت احتياطي سريع جدًا (جودته أقل، بس بيشتغل في أي مكان) | GPL-3.0 | 2026-12-13 | كود ≈82MB | https://github.com/espeak-ng/espeak-ng |
| **Demucs** | فصل الكلام عن الموسيقى أو الغنا | MIT | 2024-04-24 | كود ≈78MB + موديل ≈80MB (المستودع متوقف بس شغال) | https://github.com/facebookresearch/demucs |
| **DeepFilterNet** | إزالة ضوضاء الخلفية من التسجيل (مروحة، شارع، صدى) | MIT / Apache-2.0 (مزدوج) | 2026-11-06 | كود ≈179MB + موديل | https://github.com/Rikorose/DeepFilterNet |
| **Silero VAD** | تحديد أجزاء الكلام وقطع السكوت تلقائيًا | MIT | 2026-11-26 | كود ≈125MB | https://github.com/snakers4/silero-vad |
| **pydub** | قص ودمج وتحويل صيغ الصوت بكود بسيط | MIT | 2026-12-09 | كود ≈37MB (محتاج FFmpeg) | https://github.com/jiaaro/pydub |
| **FFmpeg** | محرك الصوت الأساسي: تطبيع الصوت، ضغط، تحويل، إزالة ضوضاء | LGPL-2.1+ (أو GPL-2.0+ حسب بناء النسخة) | 2026-12-13 | كود ≈524MB / النسخة الجاهزة ≈80MB | https://ffmpeg.org/ |

## إزاي بنستخدمها مع بعض

```
السكريبت (نص)  →  Piper/Kokoro (صوت خام)  →  FFmpeg (تنضيف وتطبيع)  →  faster-whisper (ترجمة بتوقيت)
```

1. **التعليق الصوتي:** `voice_pipeline.sh` بياخد نص وبيطلع `voice.mp3` جاهز، بمستوى صوت موحّد.
2. **التنضيف:** نفس السكربت بيعمل فلتر ضوضاء وتطبيع صوت (loudnorm) على معيار النشر.
3. **التفريغ:** `transcribe.py` بيطلع `subs.srt` + `transcript.txt` من الصوت النهائي.

## القوالب الجاهزة

| الملف | بيعمل إيه |
|---|---|
| `templates/voice_pipeline.sh` | نص → تعليق صوتي (Piper) → تنضيف وتطبيع (FFmpeg) → mp3 |
| `templates/transcribe.py` | صوت → تفريغ نصي + ملف ترجمة SRT (faster-whisper) |
| `templates/align_srt.py` | سكريبت مكتوب + صوت → SRT مضبوط إملائيًا بتوقيتات الكلمات |

## تتر مضبوط إملائيًا: `align_srt.py`

`transcribe.py` بيكتب اللي الموديل سمعه، وفيه أخطاء إملائية بسيطة وبيطلع مقطع طويل. لو عندك السكريبت المكتوب (اللي إنت متأكد منه)، `align_srt.py` بياخد توقيتات الكلمات من Whisper ويلزّقها على النص المكتوب:

```bash
python Audio/templates/align_srt.py --audio work/p1/voice.mp3 --script work/p1/script.txt \
  --out work/p1/subs.srt --max-words 5
```

- كل سطر في `script.txt` = مقطع، والسطر الفاضي بيتشال.
- المحاذاة بتتجاهل التشكيل والهمزات، فبتشتغل حتى لو Whisper سمع الكلمة غلط.
- السطور بتتقطع تلقائيًا عند علامات الوقف (`. ؟ ! ؛ ،`) أو عند ٥ كلمات أو ٣٫٦ ثانية.
- مهم: المحاذاة بتحصل مع الصوت المسجّل، فلو عدّلت النص بعد التسجيل النتيجة هتبقى غلط.

## التشغيل السريع

```bash
# تعليق صوتي (نزّل صوت عربي من piper أول مرة: piper --download-dir voices)
bash Audio/templates/voice_pipeline.sh --text work/proj/script.txt --out work/proj/voice.mp3 --voice ar_JO-kareem-medium

# تفريغ وترجمة
python Audio/templates/transcribe.py --audio work/proj/voice.mp3 --outdir work/proj --language ar
```

> أصوات Piper العربية بتتنزل من صفحة المشروع الرسمية على Hugging Face، وكلها مجانية. حجم الصوت الواحد ≈60MB.
