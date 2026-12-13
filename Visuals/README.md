# Visuals — توليد الصور، إزالة الخلفية، ومعالجة المرئيات

المرحلة التالتة. الهدف: صور ومشاهد بمقاس الفيديو (رأسي 1080×1920 أو أفقي 1920×1080) جاهزة للمونتاج.

## الأدوات

| الأداة | وظيفتها | الترخيص | آخر تحديث | الحجم / المتطلبات | اللينك |
|---|---|---|---|---|---|
| **ComfyUI** | تشغيل موديلات توليد الصور على جهازك بواجهة عُقد + واجهة API للتشغيل الآلي | GPL-3.0 | 2026-12-13 | كود ≈110MB + موديل SDXL ≈7GB، كارت شاشة 8GB مستحسن | https://github.com/Comfy-Org/ComfyUI |
| **Stable Diffusion WebUI (A1111)** | واجهة أسهل للمبتدئ لتوليد الصور | AGPL-3.0 | 2026-03-02 | كود ≈36MB + موديل | https://github.com/AUTOMATIC1111/stable-diffusion-webui |
| **Diffusers** | مكتبة بايثون لتوليد الصور برمجيًا جوه أي سكربت | Apache-2.0 | 2026-12-11 | كود ≈121MB + موديل | https://github.com/huggingface/diffusers |
| **rembg** | إزالة خلفية أي صورة بضغطة (أو بأمر واحد لمجلد كامل) | MIT | 2026-12-04 | كود ≈89MB + موديل ≈176MB | https://github.com/danielgatis/rembg |
| **Real-ESRGAN** | تكبير الصور الضعيفة وتحسين وضوحها | BSD-3-Clause | 2024-08-06 | كود ≈5MB + موديل ≈64MB | https://github.com/xinntao/Real-ESRGAN |
| **Segment Anything (SAM)** | تحديد أي عنصر في الصورة وعزله (ماسك دقيق) | Apache-2.0 | 2024-09-18 | كود ≈18MB + موديل 375MB–2.4GB | https://github.com/facebookresearch/segment-anything |
| **Pillow** | قص، تغيير مقاس، كتابة نص على الصور، تحويل صيغ | MIT-CMU | 2026-12-13 | كود ≈213MB | https://github.com/python-pillow/Pillow |
| **OpenCV** | معالجة صور وفيديو متقدمة (تتبع، قص ذكي، فلاتر) | Apache-2.0 | 2026-12-13 | كود ≈577MB | https://github.com/opencv/opencv |
| **ImageMagick** | أوامر سريعة لتحويل ودمج وضغط الصور من الترمنال | ImageMagick License (متوافقة مع Apache-2.0) | 2026-12-13 | كود ≈209MB | https://imagemagick.org/ |

## إزاي بنستخدمها مع بعض

```
المشهد (نص)  →  ComfyUI/diffusers (صورة)  →  rembg (إزالة خلفية)  →  Pillow (مقاس + لوجو)  →  work/<proj>/images/
```

1. **التوليد:** ComfyUI بيشتغل محليًا، وبنصدّر الـ workflow بصيغة API عشان `sd_batch.py` يستدعيه بالكود.
2. **المعالجة:** `visuals.py` بيعمل المجلد كله: إزالة خلفية + مقاس موحّد + لوجو اختياري.
3. **الناتج:** صور مرقّمة بالترتيب اللي المونتاج هيقرأه.

## القوالب الجاهزة

| الملف | بيعمل إيه |
|---|---|
| `templates/visuals.py` | مجلد صور → إزالة خلفية + مقاس موحّد + لوجو اختياري (دفعة واحدة) |
| `templates/sd_batch.py` | توليد صور دفعة واحدة من قائمة أوصاف عبر ComfyUI API المحلي |
| `templates/title_card.py` | كارت عنوان عربي على أول صورة (تدرّج + نص بـ libass) |

## كارت العنوان: `title_card.py`

`drawtext` بتاع FFmpeg مش بيشكّل الحروف العربية (الحروف بتطلع منفصلة). الحل: `title_card.py` بيحط تدرّج غامق فوق وتحت الصورة، وبعدها بيحرق النص بـ `ass=` (libass) اللي بيشكّل العربي صح.

```bash
python Visuals/templates/title_card.py --image work/p1/images/01.png \
  --title "أصحاب الفيل" --subtitle "People of the Elephant" --out work/p1/images/01.png
```

- محتاج FFmpeg مبني بـ libass (كل النسخ الجاهزة تقريبًا فيها) وخط عربي مثبّت زي **Noto Sans Arabic**.
- بيكتب على نفس الصورة، فخد نسخة من الأصل قبل ما تشغله.
- نفس القاعدة على الترجمة المحروقة في `burn_subs.sh`: libass + خط عربي، مش `drawtext`.

## التشغيل السريع

```bash
# معالجة دفعة صور
python Visuals/templates/visuals.py --in work/proj/raw --out work/proj/images --size 1080x1920 --logo brand/logo.png

# توليد صور (ComfyUI شغال على 127.0.0.1:8188)
python Visuals/templates/sd_batch.py --workflow Visuals/templates/workflow_api.example.json --prompts work/proj/prompts.txt --out work/proj/raw
```
