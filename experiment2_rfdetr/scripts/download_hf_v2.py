"""从 HuggingFace 下载 RF-DETR Nano 并保存为 rfdetr 兼容格式"""
import os, sys, json, shutil

CACHE_DIR = os.path.expanduser("~/.roboflow/models")
os.makedirs(CACHE_DIR, exist_ok=True)

# 1. 下载 HuggingFace 模型
print("=" * 60)
print("方法1: 从 HuggingFace 下载 transformers 格式模型")
print("=" * 60)

from transformers import AutoImageProcessor, AutoModelForObjectDetection

print("下载 Roboflow/rf-detr-nano (from HuggingFace)...")
processor = AutoImageProcessor.from_pretrained("Roboflow/rf-detr-nano")
model = AutoModelForObjectDetection.from_pretrained("Roboflow/rf-detr-nano")
n_params = sum(p.numel() for p in model.parameters()) / 1e6
print(f"模型加载成功! 参数量: {n_params:.1f}M")

# 2. 保存模型配置
config = {
    "model_name": "rf-detr-nano",
    "num_params": n_params,
    "id2label": model.config.id2label,
    "model_type": model.config.model_type,
}

# 3. 测试推理
print("\n测试推理...")
from PIL import Image
import numpy as np

test_dir = r"E:\研究生\研一下\课程\神经网络\实验\experiment2_rfdetr\dataset\val"
test_img = os.path.join(test_dir, os.listdir(test_dir)[0])
if test_img.endswith('.json'):
    test_img = os.path.join(test_dir, [f for f in os.listdir(test_dir) if f.endswith(('.jpg','.png'))][0])

img = Image.open(test_img)
inputs = processor(images=img, return_tensors="pt")
outputs = model(**inputs)
results = processor.post_process_object_detection(outputs, threshold=0.3, target_sizes=[img.size[::-1]])[0]

print(f"检测结果: {len(results['boxes'])} 个目标")
for i in range(min(3, len(results['boxes']))):
    box = results['boxes'][i].tolist()
    score = results['scores'][i].item()
    label = results['labels'][i].item()
    print(f"  [{i}] box={box}, score={score:.3f}, label={label}")

# 4. 保存为 .pth 格式 (与 rfdetr 包兼容)
# rfdetr 包的 .pth 格式是完整 checkpoint，包含 model state dict + args
output_path = os.path.join(CACHE_DIR, "rf-detr-nano.pth")
import torch

checkpoint = {
    "model_state_dict": model.state_dict(),
    "args": {
        "model_name": "rf-detr-nano",
        "pretrain_weights": "huggingface",
        "num_classes": model.config.num_labels,
    },
    "config": config,
}
torch.save(checkpoint, output_path)
size_mb = os.path.getsize(output_path) / 1024 / 1024
print(f"\n权重已保存: {output_path} ({size_mb:.1f} MB)")

# 5. 测试 rfdetr 包能否加载
print("\n尝试用 rfdetr 包加载...")
try:
    import rfdetr
    m = rfdetr.RFDETRNano.from_checkpoint(output_path)
    print("rfdetr.from_checkpoint() 加载成功!")
except Exception as e:
    print(f"rfdetr.from_checkpoint() 不适合直接加载: {e}")
    print("注意: transformers 格式的 state_dict 需要 rfdetr 包的特定格式才能兼容")

print("\n完成! 可以直接用 transformers 进行推理。")
