"""正确 COCO 类别映射的 RF-DETR 推理"""
import rfdetr, numpy as np, cv2, json
from PIL import Image
from pathlib import Path
from rfdetr.assets.coco_classes import COCO_CLASSES

BASE = Path(r"E:\研究生\研一下\课程\神经网络\实验\experiment2_rfdetr")
SAMP = BASE / "dataset" / "coco_samples"
OUT = BASE / "results" / "coco_demo"
OUT.mkdir(parents=True, exist_ok=True)

# 加载模型
model = rfdetr.RFDETRNano()
model.maybe_download_pretrain_weights()

for img_path in sorted(SAMP.glob("*.jpg")):
    pil_img = Image.open(img_path).convert("RGB")
    img_np = np.array(pil_img)
    d = model.predict(img_np, threshold=0.3)

    # 画图
    img_bgr = cv2.cvtColor(img_np, cv2.COLOR_RGB2BGR)
    for i in range(len(d)):
        x1, y1, x2, y2 = map(int, d.xyxy[i])
        cid = int(d.class_id[i])
        name = COCO_CLASSES.get(cid, f"ID{cid}")
        conf = d.confidence[i]
        cv2.rectangle(img_bgr, (x1, y1), (x2, y2), (0, 255, 0), 2)
        label = f"{name} {conf:.2f}"
        cv2.putText(img_bgr, label, (x1, max(y1-5, 20)),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)

    out_path = OUT / img_path.name
    img_rgb = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)
    Image.fromarray(img_rgb).save(str(out_path))

    # 打印检测统计
    names = [COCO_CLASSES.get(int(d.class_id[i]), f"ID{int(d.class_id[i])}") for i in range(min(20, len(d)))]
    print(f"{img_path.name}: {len(d)} detections: {names[:10]}")

print(f"\n完成！结果在 {OUT}")
