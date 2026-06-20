"""RF-DETR Nano 推理 + 可视化（PIL版）"""
import rfdetr
import supervision as sv
import cv2, json, random, sys, numpy as np
from pathlib import Path
from PIL import Image

BASE = Path(__file__).resolve().parent.parent
VAL_DIR = BASE / "dataset" / "valid"
OUT_DIR = BASE / "results" / "test_images"
OUT_DIR.mkdir(parents=True, exist_ok=True)

print("加载 RF-DETR Nano...")
sys.stdout.flush()
model = rfdetr.RFDETRNano()
model.maybe_download_pretrain_weights()
print("加载完成!")
sys.stdout.flush()

with open(VAL_DIR / "_annotations.coco.json") as f:
    coco = json.load(f)

random.seed(42)
samples = random.sample(coco["images"], min(15, len(coco["images"])))

results = []
for img_info in samples:
    img_path = VAL_DIR / img_info["file_name"]
    # 用 PIL 读图
    pil_img = Image.open(img_path).convert("RGB")
    img_rgb = np.array(pil_img)

    detections = model.predict(img_rgb, threshold=0.3)

    annotated = sv.BoxAnnotator().annotate(
        scene=img_rgb.copy(), detections=detections
    )
    labels = [f"banana {c:.2f}" for c in detections.confidence]
    annotated = sv.LabelAnnotator().annotate(
        scene=annotated, detections=detections, labels=labels
    )
    annotated_bgr = cv2.cvtColor(annotated, cv2.COLOR_RGB2BGR)

    out_path = OUT_DIR / f"rfdetr_{img_info['file_name']}"
    # PIL save 代替 cv2.imwrite（支持中文路径）
    Image.fromarray(cv2.cvtColor(annotated_bgr, cv2.COLOR_BGR2RGB)).save(str(out_path))

    results.append({"file": img_info["file_name"], "num_det": len(detections)})
    print(f"  [{img_info['file_name']}] {len(detections)} detections: {[f'{c:.3f}' for c in detections.confidence][:3]}")
    sys.stdout.flush()

total_det = sum(r["num_det"] for r in results)
n = max(len(results), 1)
print(f"\n完成! {len(results)}张图, 共{total_det}个检测, 平均{total_det/n:.1f}/图")

summary = {"model": "RF-DETR Nano", "samples": len(results), "total_detections": total_det}
with open(BASE / "results" / "inference_summary.json", "w") as f:
    json.dump(summary, f, indent=2)
print(f"结果保存至: {OUT_DIR}")
