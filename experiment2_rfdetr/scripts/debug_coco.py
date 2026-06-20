"""排查 RF-DETR COCO 检测结果"""
import rfdetr, numpy as np
from PIL import Image
from pathlib import Path

BASE = Path(r"E:\研究生\研一下\课程\神经网络\实验\experiment2_rfdetr")

# 加载模型
print("加载模型...")
model = rfdetr.RFDETRNano()
model.maybe_download_pretrain_weights()

# 读 COCO 图片
img_path = BASE / "dataset" / "coco_samples" / "000000000139.jpg"
print(f"读取图片: {img_path}")
img = np.array(Image.open(img_path).convert("RGB"))
print(f"图片尺寸: {img.shape}")

# 推理
d = model.predict(img, threshold=0.3)
print(f"检测到 {len(d)} 个目标")
print(f"d 类型: {type(d)}")

# 查看前15个检测结果
for i in range(min(15, len(d))):
    cid = d.class_id[i]
    conf = d.confidence[i]
    xyxy = d.xyxy[i]
    print(f"  [{i:2d}] class_id={cid:3d}, conf={conf:.3f}, "
          f"xyxy=({xyxy[0]:.0f},{xyxy[1]:.0f},{xyxy[2]:.0f},{xyxy[3]:.0f})")

# COCO 80类名称对照（看预测的class_id是否正确）
COCO_NAMES = [
    'person','bicycle','car','motorcycle','airplane','bus','train','truck','boat','traffic light',
    'fire hydrant','stop sign','parking meter','bench','bird','cat','dog','horse','sheep','cow',
    'elephant','bear','zebra','giraffe','backpack','umbrella','handbag','tie','suitcase','frisbee',
    'skis','snowboard','sports ball','kite','baseball bat','baseball glove','skateboard','surfboard','tennis racket','bottle',
    'wine glass','cup','fork','knife','spoon','bowl','banana','apple','sandwich','orange',
    'broccoli','carrot','hot dog','pizza','donut','cake','chair','couch','potted plant','bed',
    'dining table','toilet','tv','laptop','mouse','remote','keyboard','cell phone','microwave','oven',
    'toaster','sink','refrigerator','book','clock','vase','scissors','teddy bear','hair drier','toothbrush'
]

print("\n--- 标签映射检查 ---")
for i in range(min(15, len(d))):
    cid = d.class_id[i]
    name = COCO_NAMES[cid] if 0 <= cid < 80 else f"OUT_OF_RANGE({cid})"
    print(f"  class_id={cid} -> {name}, conf={d.confidence[i]:.3f}")
