# Video_Automation — المونتاج البرمجي، الترجمة، وإخراج الفيديو

المرحلة الأخيرة. الهدف: من صور + تعليق صوتي → فيديو نهائي بترجمة محروقة، بمقاس المنصات.

## الأدوات

| الأداة | وظيفتها | الترخيص | آخر تحديث | الحجم / المتطلبات | اللينك |
|---|---|---|---|---|---|
| **FFmpeg** | الأساس: قص، دمج، ترجمة محروقة، تسريع، ضغط، تطبيع صوت | LGPL-2.1+ (أو GPL-2.0+ حسب بناء النسخة) | 2026-12-13 | كود ≈524MB / نسخة جاهزة ≈80MB | https://ffmpeg.org/ |
| **MoviePy** | مونتاج بالكود: صور + صوت + انتقالات + حركة كاميرا | MIT | 2026-08-26 | كود ≈170MB، Python 3.9+ | https://github.com/Zulko/moviepy |
| **auto-editor** | يقطع السكوت ويضبط الإيقاع تلقائيًا | Unlicense | 2026-12-13 | كود ≈122MB | https://github.com/WyattBlue/auto-editor |
| **WhisperX** | توقيت كل كلمة لترجمة دقيقة | BSD-2-Clause | 2026-11-21 | كود ≈42MB + PyTorch | https://github.com/m-bain/whisperX |
| **aeneas** | مزامنة نص جاهز مع الصوت (لو الترجمة مكتوبة قبل الصوت) | AGPL-3.0 | 2026-11-16 | كود ≈29MB | https://github.com/readbeyond/aeneas |
| **OpenTimelineIO** | تبادل المونتاج بين البرامج (يتيح التسليم لأي محرر) | Apache-2.0 | 2026-12-09 | كود ≈25MB | https://github.com/AcademySoftwareFoundation/OpenTimelineIO |
| **Manim** | رسوم متحركة وإنفوجرافيك بالكود (للمشاهد التوضيحية) | MIT | 2026-09-09 | كود ≈77MB + LaTeX اختياري | https://github.com/3b1b/manim |
| **Blender** | ثري دي وأنيميشن (مرحلة متقدمة اختيارية) | GPL-3.0+ | 2026-12-12 | تحميل ≈300MB | https://www.blender.org/ |

## إزاي بنستخدمها مع بعض

```
صور + voice.mp3  →  make_video.py (MoviePy)  →  video_silent.mp4
                                                      ↓
                          subs.srt  →  burn_subs.sh (FFmpeg)  →  final.mp4
```

1. **التجميع:** `make_video.py` بيحط كل صورة لمدة محسوبة على طول الصوت، بحركة زووم خفيفة.
2. **الترجمة:** `burn_subs.sh` بيحرق الترجمة بستايل واضح وبيطبع الصوت على معيار النشر.
3. **الناتج:** ملف mp4 جاهز للرفع، بأبعاد مضبوطة (faststart عشان يشتغل فورًا على الموبايل).

## القوالب الجاهزة

| الملف | بيعمل إيه |
|---|---|
| `templates/make_video.py` | صور + صوت → فيديو صامت بحركة كاميرا ومدة محسوبة |
| `templates/make_video_ffmpeg.sh` | نفس النتيجة بسرعة FFmpeg مباشرة (zoompan) — بديل أسرع لـ MoviePy |
| `templates/burn_subs.sh` | حرق الترجمة + تطبيع الصوت + ضغط خفيف |

## بديل أسرع: `make_video_ffmpeg.sh`

MoviePy بيرندر على المعالج بسرعة حوالي ٠٫٤× من الزمن الحقيقي، يعني شورت ٤٠ ثانية ممكن ياخد ١٠٠ ثانية أو أكتر. السكربت ده بيعمل نفس الحركة (زووم هادي) بأمر `zoompan` بتاع FFmpeg، وبيخلص في حدود ثلث الوقت.

```bash
bash Video_Automation/templates/make_video_ffmpeg.sh --images work/p1/images --audio work/p1/voice.mp3 \
  --out work/p1/video_silent.mp4 --size 1080x1920 --fps 24
```

- الناتج بدون صوت زي `make_video.py` بالظبط، فـ `burn_subs.sh` بيشتغل عليه عادي.
- بيكبّر كل صورة الأول (×٢) قبل الزووم عشان الصورة متبقاش مبكسلة.
- كل صورة بتترندر لوحدها وبعدها بيتعمل دمج بدون إعادة ترميز (`-c copy`)، فمفيش فقد جودة إضافي.
- امتى تختار مين؟ عندك كارت شاشة أو عايز انتقالات وتأثيرات أكتر: `make_video.py`. بتشتغل على المعالج وعايز سرعة: `make_video_ffmpeg.sh`.

## التشغيل السريع

```bash
python Video_Automation/templates/make_video.py --images work/proj/images --audio work/proj/voice.mp3 --out work/proj/video_silent.mp4 --size 1080x1920

bash Video_Automation/templates/burn_subs.sh --video work/proj/video_silent.mp4 --audio work/proj/voice.mp3 --srt work/proj/subs.srt --out work/proj/final.mp4
```
