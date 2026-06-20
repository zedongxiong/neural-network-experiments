"""分析推理结果：统计置信度分布、框的数量等"""
import json
import random
import sys
import numpy as np
from pathlib import Path

BASE = Path(r'e:\研究生\研一下\课程\神经网络\实验\experiment2_rfdetr')
VAL_DIR = BASE / "dataset" / "valid"

# 加载GT
with open(VAL_DIR / "_annotations.coco.json") as f:
    coco = json.load(f)

# 找到被抽样的15张图
random.seed(42)
samples = random.sample(coco['images'], min(15, len(coco['images'])))
sample_files = {img['file_name'] for img in samples}

# GT统计
from collections import Counter
img_gt = Counter()
for ann in coco['annotations']:
    img_gt[ann['image_id']] += 1

# 图像id到filename的映射
id_to_file = {img['id']: img['file_name'] for img in coco['images']}

print("=" * 70)
print("RF-DETR 推理结果分析")
print("=" * 70)

# 用模型重新推理并统计置信度
import rfdetr
model = rfdetr.RFDETRNano()
model.maybe_download_pretrain_weights()

from PIL import Image

thresholds = [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9]
for thresh in thresholds:
    total_det = 0
    total_gt = 0
    confs = []
    for img_info in samples:
        img_path = VAL_DIR / img_info["file_name"]
        pil_img = Image.open(img_path).convert("RGB")
        img_np = np.array(pil_img)
        detections = model.predict(img_np, threshold=thresh)
        total_det += len(detections)
        total_gt += img_gt.get(img_info['id'], 0)
        confs.extend(detections.confidence.tolist())

    avg_det = total_det / len(samples)
    fp_estimate = max(0, total_det - total_gt)
    print(f'\nthreshold={thresh:.1f}:')
    print(f'  检测总数: {total_det}, GT总数: {total_gt}')
    print(f'  平均每张 {avg_det:.1f} 个检测框')
    print(f'  估计误检: {fp_estimate} ({(fp_estimate/total_det*100) if total_det>0 else 0:.0f}%)')
    if confs:
        print(f'  置信度范围: {min(confs):.3f} ~ {max(confs):.3f}, 均值: {np.mean(confs):.3f}')

# 详细列出每张图的结果 (threshold=0.3)
print("\n" + "=" * 70)
print("每张图详情 (threshold=0.3):")
print("=" * 70)
detections = model.predict(
    np.array(Image.open(VAL_DIR / samples[0]["file_name"]).convert("RGB")),
    threshold=0.3
)  # dummy call to load model

for img_info in samples:
    img_path = VAL_DIR / img_info["file_name"]
    pil_img = Image.open(img_path).convert("RGB")
    img_np = np.array(pil_img)
    dets = model.predict(img_np, threshold=0.3)
    gt_count = img_gt.get(img_info['id'], 0)
    conf_str = ', '.join([f'{c:.3f}' for c in dets.confidence])
    print(f'  {img_info["file_name"]}: {len(dets)} det, GT={gt_count}, confs=[{conf_str}]')
