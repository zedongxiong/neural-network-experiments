"""RF-DETR Nano 推理 + 可视化 + 评估"""
import rfdetr
import supervision as sv
from pathlib import Path
import json, random
import numpy as np
import cv2

BASE = Path(__file__).resolve().parent.parent
VAL_IMG_DIR = BASE / "dataset" / "val"
OUTPUT_DIR = BASE / "results" / "test_images"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# ========== 加载模型 ==========
print("正在加载 RF-DETR Nano...")
model = rfdetr.RFDETRNano()
model.maybe_download_pretrain_weights()
print("模型加载完成!")

# ========== 加载验证集 ==========
with open(VAL_IMG_DIR / "_annotations.coco.json") as f:
    coco_data = json.load(f)
img_infos = coco_data["images"]
print(f"验证集: {len(img_infos)} 张图片")

# 随机选 20 张
random.seed(42)
samples = random.sample(img_infos, min(20, len(img_infos)))
print(f"随机抽样 {len(samples)} 张进行推理")

# ========== 推理 ==========
results = []
for img_info in samples:
    img_path = VAL_IMG_DIR / img_info["file_name"]
    img = cv2.imread(str(img_path))
    if img is None:
        print(f"  [跳过] 无法读取: {img_path}")
        continue
    img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

    # RF-DETR 推理
    detections = model.predict(img_rgb, threshold=0.3)

    # 可视化
    labels = [
        f"{detections.data['class_name'][i]} {detections.confidence[i]:.2f}"
        for i in range(len(detections))
    ]
    annotated = sv.BoxAnnotator().annotate(
        scene=img_rgb.copy(),
        detections=detections,
        labels=labels
    )
    annotated_bgr = cv2.cvtColor(annotated, cv2.COLOR_RGB2BGR)

    # 保存
    out_path = OUTPUT_DIR / f"rfdetr_{img_info['file_name']}"
    cv2.imwrite(str(out_path), annotated_bgr)

    results.append({
        "file_name": img_info["file_name"],
        "num_detections": len(detections),
        "confidences": [float(c) for c in detections.confidence] if len(detections) > 0 else [],
    })
    print(f"  [{img_info['file_name']}] {len(detections)} 个检测: {results[-1]['confidences'][:3]}")

# ========== 汇总 ==========
print("\n" + "=" * 60)
print(f"推理完成! 结果保存至: {OUTPUT_DIR}")
total_det = sum(r["num_detections"] for r in results)
print(f"总检测数: {total_det}")
print(f"平均每图: {total_det / len(results):.1f} 个目标")

# 保存结果摘要
summary = {
    "model": "RF-DETR Nano (COCO pretrained)",
    "dataset": "banana detection (val, 100 images)",
    "samples": len(results),
    "total_detections": total_det,
    "avg_detections_per_image": round(total_det / len(results), 2),
}
with open(BASE / "results" / "rfdetr_inference_summary.json", "w") as f:
    json.dump(summary, f, indent=2)
print(f"摘要保存至: results/rfdetr_inference_summary.json")
