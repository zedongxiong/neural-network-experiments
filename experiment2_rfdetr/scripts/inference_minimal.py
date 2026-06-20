"""极简版 RF-DETR 推理 - 先单张测试"""
import rfdetr, sys, cv2, numpy as np, json
from pathlib import Path
from PIL import Image

BASE = Path(__file__).resolve().parent.parent
VAL_DIR = BASE / "dataset" / "valid"
OUT_DIR = BASE / "results" / "test_images"
OUT_DIR.mkdir(parents=True, exist_ok=True)

print("步骤1: 加载模型...")
sys.stdout.flush()
model = rfdetr.RFDETRNano()
model.maybe_download_pretrain_weights()
print("步骤2: 模型加载完成，读取图片...")
sys.stdout.flush()

# 只处理3张图测试
with open(VAL_DIR / "_annotations.coco.json") as f:
    coco = json.load(f)

for idx, img_info in enumerate(coco["images"][:3]):
    img_path = VAL_DIR / img_info["file_name"]
    print(f"  图片 {idx}: {img_info['file_name']}")
    sys.stdout.flush()

    pil_img = Image.open(img_path).convert("RGB")
    img_np = np.array(pil_img)

    print(f"  推理中...")
    sys.stdout.flush()
    detections = model.predict(img_np, threshold=0.3)
    print(f"  检测到 {len(detections)} 个目标")
    sys.stdout.flush()

    # OpenCV画框
    img_bgr = cv2.cvtColor(img_np, cv2.COLOR_RGB2BGR)
    for i in range(len(detections)):
        x1, y1, x2, y2 = map(int, detections.xyxy[i])
        conf = detections.confidence[i]
        cv2.rectangle(img_bgr, (x1, y1), (x2, y2), (0,255,0), 2)
        cv2.putText(img_bgr, f"banana {conf:.2f}", (x1, max(y1-5,20)),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0,255,0), 2)

    out_path = OUT_DIR / f"rfdetr_{img_info['file_name']}"
    img_rgb = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)
    Image.fromarray(img_rgb).save(str(out_path))
    print(f"  已保存: {out_path.name}")
    sys.stdout.flush()

print(f"\n完成! 结果存于: {OUT_DIR}")
