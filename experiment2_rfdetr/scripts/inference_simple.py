"""简化版 RF-DETR 推理 - 直接用 OpenCV 画框"""
import rfdetr
import cv2, json, random, sys, numpy as np
from pathlib import Path
from PIL import Image

BASE = Path(__file__).resolve().parent.parent
VAL_DIR = BASE / "dataset" / "valid"
OUT_DIR = BASE / "results" / "test_images"
OUT_DIR.mkdir(parents=True, exist_ok=True)

print("加载模型...")
sys.stdout.flush()
model = rfdetr.RFDETRNano()
model.maybe_download_pretrain_weights()
print("加载完成")
sys.stdout.flush()

with open(VAL_DIR / "_annotations.coco.json") as f:
    coco = json.load(f)

random.seed(42)
samples = random.sample(coco["images"], min(15, len(coco["images"])))

results = []
for idx, img_info in enumerate(samples):
    print(f"处理 [{idx+1}/{len(samples)}] {img_info['file_name']}", end="")
    sys.stdout.flush()

    img_path = VAL_DIR / img_info["file_name"]
    pil_img = Image.open(img_path).convert("RGB")
    img_np = np.array(pil_img)

    try:
        detections = model.predict(img_np, threshold=0.5)
    except Exception as e:
        print(f"  ERROR: {e}")
        continue

    # 用 OpenCV 画框
    img_bgr = cv2.cvtColor(img_np, cv2.COLOR_RGB2BGR)
    h, w = img_bgr.shape[:2]
    color = (0, 255, 0)  # 绿色

    n_det = len(detections)
    for i in range(n_det):
        x1, y1, x2, y2 = map(int, detections.xyxy[i])
        conf = detections.confidence[i]
        # 确保坐标在图像内
        x1, y1 = max(0, x1), max(0, y1)
        x2, y2 = min(w, x2), min(h, y2)
        cv2.rectangle(img_bgr, (x1, y1), (x2, y2), color, 2)
        label = f"banana {conf:.2f}"
        cv2.putText(img_bgr, label, (x1, max(y1-5, 20)), cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)

    out_path = OUT_DIR / f"rfdetr_{img_info['file_name']}"
    # 用 PIL save 代替 cv2.imwrite（支持中文路径）
    img_rgb = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)
    Image.fromarray(img_rgb).save(str(out_path))
    print(f"  {n_det} detections, saved")
    sys.stdout.flush()

    results.append({"file": img_info["file_name"], "num_det": n_det})

total = sum(r["num_det"] for r in results)
print(f"\n完成! {len(results)}张图, 共{total}个检测, 平均{total/max(len(results),1):.1f}/图")
print(f"结果存于: {OUT_DIR}")
