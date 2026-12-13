# Workflows — قوالب التشغيل الجاهزة

هنا القوالب اللي بتربط المراحل ببعض. أي مشروع جديد = اسم مشروع جديد، ومن غير أي تأسيس من الأول.

## الفكرة في سطر واحد

```
work/<اسم المشروع>/script.txt  →  voice.mp3  →  subs.srt  →  video_silent.mp4  →  final.mp4
```

كل مرحلة بتقرأ اللي قبلها، وبتتخطى نفسها لو ناتجها موجود بالفعل.

---

## القالب ١: من موضوع لسكريبت

```bash
# ١) اجمع لينكات المراجع (كل لينك في سطر) في work/<المشروع>/urls.txt
python Scripts/templates/research_fetch.py --urls work/p1/urls.txt --out work/p1/sources.md

# ٢) بريف + سكريبت (Ollama شغال محليًا)
python Scripts/templates/idea_to_brief.py --topic "ليه الجمل بيستحمل العطش؟" --sources work/p1/sources.md --out work/p1

# ٣) راجع السكريبت بإيدك واحفظ النسخة النهائية
cp work/p1/script.md work/p1/script.txt
```

## القالب ٢: من سكريبت لصوت وترجمة

```bash
bash Audio/templates/voice_pipeline.sh --text work/p1/script.txt --out work/p1/voice.mp3 --model voices/ar_JO-kareem-medium.onnx
python Audio/templates/transcribe.py --audio work/p1/voice.mp3 --outdir work/p1 --language ar
# أو الأدق: محاذاة السكريبت المكتوب مع توقيتات Whisper
python Audio/templates/align_srt.py --audio work/p1/voice.mp3 --script work/p1/script.txt --out work/p1/subs.srt
```

## القالب ٣: من أوصاف لصور جاهزة

```bash
# اختياري: توليد الصور محليًا (ComfyUI شغال)
python Visuals/templates/sd_batch.py --workflow Visuals/templates/workflow_api.example.json --prompts work/p1/prompts.txt --out work/p1/raw

# ضبط المقاس + لوجو + (اختياري) إزالة خلفية
python Visuals/templates/visuals.py --in work/p1/raw --out work/p1/images --size 1080x1920 --logo brand/logo.png
```

## القالب ٤: من صور وصوت لملف نهائي

```bash
# كارت عنوان على أول صورة (اختياري، بيحتاج libass + خط عربي)
python Visuals/templates/title_card.py --image work/p1/images/01.png --title "العنوان" --subtitle "English title" --out work/p1/images/01.png
```

```bash
python Video_Automation/templates/make_video.py --images work/p1/images --audio work/p1/voice.mp3 --out work/p1/video_silent.mp4 --size 1080x1920
# أو الأسرع على المعالج (نفس النتيجة في ثلث الوقت):
bash Video_Automation/templates/make_video_ffmpeg.sh --images work/p1/images --audio work/p1/voice.mp3 --out work/p1/video_silent.mp4 --size 1080x1920
bash Video_Automation/templates/burn_subs.sh --video work/p1/video_silent.mp4 --audio work/p1/voice.mp3 --srt work/p1/subs.srt --out work/p1/final.mp4
```

## القالب ٥: المشغّل الكامل (الأسهل)

```bash
bash Workflows/run_pipeline.sh --project p1 --stage all --size 1080x1920 --language ar
```

| المرحلة | الملف اللي بيدخل | الملف اللي بيطلع |
|---|---|---|
| voice | `script.txt` | `voice.mp3` |
| subs | `voice.mp3` | `subs.srt` + `transcript.txt` |
| video | `images/` + `voice.mp3` | `video_silent.mp4` |
| final | `video_silent.mp4` + `voice.mp3` + `subs.srt` | `final.mp4` |

---

## القالب ٦: فحص تحديث الأدوات

```bash
python Workflows/tools_audit.py --out Workflows/TOOLS-REPORT.md
```

بيقرأ `Workflows/tools.txt` وبيطلع جدول محدّث بالترخيص وآخر تحديث لكل أداة. شغّله كل شهر أو قبل ما تبدأ مشروع كبير.

---

## إزاي تضيف مشروع جديد (٣ خطوات)

1. `bash Workflows/run_pipeline.sh --project اسم-جديد` (بينشئ مجلد العمل تلقائيًا).
2. حط `script.txt` في المجلد.
3. شغّل `--stage all`.

مفيش أي تعديل في القوالب نفسها.
