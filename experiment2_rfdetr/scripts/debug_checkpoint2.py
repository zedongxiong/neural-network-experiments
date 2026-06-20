"""排查 RF-DETR 类别映射"""
import rfdetr, torch, numpy as np
from PIL import Image
from pathlib import Path

BASE = Path(r"E:\研究生\研一下\课程\神经网络\实验\experiment2_rfdetr")

# 方法1: 直接从模型config看类别数
model = rfdetr.RFDETRNano()
mc = model.get_model_config()
print(f"模型配置的 num_classes: {mc.num_classes}")

# 方法2: 从 checkpoint 获取 class_names
ckpt_path = r"C:\Users\29255\.roboflow\models\rf-detr-nano.pth"
ckpt = torch.load(ckpt_path, map_location="cpu", weights_only=False)
args = ckpt.get("args", {})
if hasattr(args, 'class_names'):
    cn = args.class_names
    print(f"checkpoint class_names 数量: {len(cn)}")
    print(f"前10个: {cn[:10]}")
if hasattr(args, 'num_classes'):
    print(f"checkpoint num_classes: {args.num_classes}")
if hasattr(args, 'model_name'):
    print(f"checkpoint model_name: {args.model_name}")

# 方法3: 实际推理，看最大 class_id
model.maybe_download_pretrain_weights()
img_path = BASE / "dataset" / "coco_samples" / "000000000139.jpg"
img = np.array(Image.open(img_path).convert("RGB"))
d = model.predict(img, threshold=0.3)
max_cid = max(d.class_id) if len(d) > 0 else -1
min_cid = min(d.class_id) if len(d) > 0 else -1
print(f"\n实际推理 class_id 范围: {min_cid} ~ {max_cid}")
unique_cids = sorted(set(d.class_id.tolist()))
print(f"出现的 class_id: {unique_cids}")
print(f"共 {len(unique_cids)} 种不同类别")
