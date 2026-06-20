"""从 HuggingFace 下载 RF-DETR Nano 并测试推理"""
import os, sys
from transformers import AutoImageProcessor, AutoModelForObjectDetection
from PIL import Image
import torch

# 1. 下载模型
print("=" * 60)
print("从 HuggingFace 下载 Roboflow/rf-detr-nano...")
print("=" * 60)

processor = AutoImageProcessor.from_pretrained("Roboflow/rf-detr-nano")
model = AutoModelForObjectDetection.from_pretrained("Roboflow/rf-detr-nano")
n_params = sum(p.numel() for p in model.parameters()) / 1e6
print(f"加载成功! 参数量: {n_params:.1f}M")

# 2. 保存为 .pth 格式（rfdetr 包兼容）
CACHE_DIR = os.path.expanduser("~/.roboflow/models")
os.makedirs(CACHE_DIR, exist_ok=True)
output_path = os.path.join(CACHE_DIR, "rf-detr-nano.pth")

checkpoint = {
    "model_state_dict": model.state_dict(),
    "args": {
        "model_name": "rf-detr-nano",
        "pretrain_weights": "huggingface",
        "num_classes": model.config.num_labels,
    },
}
torch.save(checkpoint, output_path)
size_mb = os.path.getsize(output_path) / 1024 / 1024
print(f"权重保存到: {output_path} ({size_mb:.1f} MB)")

# 3. 测试推理
print("\n测试推理（香蕉验证集）...")
test_dir = r"E:\研究生\研一下\课程\神经网络\实验\experiment2_rfdetr\dataset\val"
imgs = sorted([f for f in os.listdir(test_dir) if f.endswith((".jpg", ".png"))])

total_detections = 0
for i, img_name in enumerate(imgs[:5]):
    img_path = os.path.join(test_dir, img_name)
    img = Image.open(img_path)

    inputs = processor(images=img, return_tensors="pt")
    outputs = model(**inputs)
    results = processor.post_process_object_detection(
        outputs, threshold=0.3, target_sizes=[img.size[::-1]]
    )[0]

    n_det = len(results["boxes"])
    total_detections += n_det

    confs = [f"{s:.3f}" for s in results["scores"].tolist()]
    print(f"  [{img_name}] {n_det} detections, scores: {confs[:3]}...")

print(f"\n测试完成! 5张图共检测 {total_detections} 个目标")
print("HuggingFace 下载 + 推理验证成功!")
