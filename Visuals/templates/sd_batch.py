#!/usr/bin/env python3
"""توليد صور دفعة واحدة عبر ComfyUI المحلي (GPL-3.0) — بدون أي مفتاح أو اشتراك.

خطوات مرة واحدة بس:
  ١. شغّل ComfyUI على جهازك (بيفتح على http://127.0.0.1:8188).
  ٢. حمّل موديل (checkpoint) وحطّه في ComfyUI/models/checkpoints.
  ٣. من ComfyUI نفسه: Workflow → Export (API) واحفظ الملف، وحط في الوصف والنفي المكان اللي عايزه.
  ٤. عدّل الـ JSON وحط مكان القيم: {{PROMPT}} و {{NEGATIVE}} و {{SEED}} و {{WIDTH}} و {{HEIGHT}}.

الاستخدام:
    python sd_batch.py --workflow Visuals/templates/workflow_api.example.json \
        --prompts work/p1/prompts.txt --out work/p1/raw --width 1080 --height 1920
"""
import argparse
import json
import os
import sys
import time
import uuid

import requests

SERVER = os.environ.get("COMFYUI_URL", "http://127.0.0.1:8188")


def fill(node, values):
    if isinstance(node, dict):
        return {k: fill(v, values) for k, v in node.items()}
    if isinstance(node, list):
        return [fill(v, values) for v in node]
    if isinstance(node, str):
        for key, val in values.items():
            node = node.replace("{{" + key + "}}", str(val))
        return node
    return node


def generate(prompt, negative, seed, width, height, workflow, out_dir, prefix):
    graph = fill(workflow, {"PROMPT": prompt, "NEGATIVE": negative, "SEED": seed, "WIDTH": width, "HEIGHT": height})
    payload = {"prompt": graph, "client_id": str(uuid.uuid4())}
    resp = requests.post(f"{SERVER}/prompt", json=payload, timeout=60)
    if resp.status_code != 200:
        sys.exit(f"ComfyUI رفض الطلب: {resp.status_code} {resp.text[:300]}")
    prompt_id = resp.json()["prompt_id"]

    for _ in range(600):
        history = requests.get(f"{SERVER}/history/{prompt_id}", timeout=30).json()
        if prompt_id in history:
            images = []
            for node_out in history[prompt_id].get("outputs", {}).values():
                images += node_out.get("images", [])
            saved = []
            for img in images:
                q = {"filename": img["filename"], "subfolder": img.get("subfolder", ""), "type": img.get("type", "output")}
                data = requests.get(f"{SERVER}/view", params=q, timeout=120).content
                path = os.path.join(out_dir, f"{prefix}_{len(os.listdir(out_dir)) + 1:02d}.png")
                with open(path, "wb") as fh:
                    fh.write(data)
                saved.append(path)
            return saved
        time.sleep(2)
    sys.exit("ComfyUI ما خلصش في الوقت المتوقع. شوف نافذة ComfyUI لو فيه خطأ.")


def main() -> None:
    ap = argparse.ArgumentParser(description="توليد صور دفعة واحدة من ComfyUI")
    ap.add_argument("--workflow", required=True, help="ملف workflow بصيغة API")
    ap.add_argument("--prompts", required=True, help="ملف فيه وصف في كل سطر")
    ap.add_argument("--out", required=True)
    ap.add_argument("--negative", default="نص مكتوب، علامة مائية، وجوه مشوهة، جودة منخفضة")
    ap.add_argument("--width", type=int, default=1080)
    ap.add_argument("--height", type=int, default=1920)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()

    os.makedirs(args.out, exist_ok=True)
    with open(args.workflow, encoding="utf-8") as fh:
        workflow = json.load(fh)
    with open(args.prompts, encoding="utf-8") as fh:
        prompts = [line.strip() for line in fh if line.strip() and not line.startswith("#")]

    for idx, prompt in enumerate(prompts, start=1):
        prefix = f"scene{idx:02d}"
        if any(f.startswith(prefix) for f in os.listdir(args.out)) and not args.force:
            print(f"اتخطى (موجود): {prefix}")
            continue
        print(f"[{idx}/{len(prompts)}] {prompt[:70]} ...")
        for path in generate(prompt, args.negative, args.seed + idx, args.width, args.height, workflow, args.out, prefix):
            print(f"  تم: {path}")
    print("الخطوة اللي بعدها: Visuals/templates/visuals.py لضبط المقاس واللوجو")


if __name__ == "__main__":
    main()
