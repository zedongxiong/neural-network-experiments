"""检查预训练权重的实际类别数"""
import torch

ckpt_path = r"C:\Users\29255\.roboflow\models\rf-detr-nano.pth"
ckpt = torch.load(ckpt_path, map_location="cpu", weights_only=False)
model_sd = ckpt["model"]

num_classes = model_sd["class_embed.bias"].shape[0]
print(f"class_embed.bias 的类别数: {num_classes}")
print(f"class_embed.weight 形状: {model_sd['class_embed.weight'].shape}")

args = ckpt.get("args", {})
if isinstance(args, dict):
    cn = args.get("class_names", "无")
    print(f"class_names: {cn}")
    print(f"args 中的 num_classes: {args.get('num_classes', '无')}")
    print(f"args 中的 model_name: {args.get('model_name', '无')}")

# 看所有可能的 key
print(f"\nargs keys: {list(args.keys())[:20]}")
