"""验证 COCO 格式数据集"""
import json
from pathlib import Path

base = Path(r"E:\研究生\研一下\课程\神经网络\实验\experiment2_rfdetr\dataset")

for split in ["train", "val"]:
    json_path = base / split / "_annotations.coco.json"
    with open(json_path) as f:
        data = json.load(f)
    n_img = len(data["images"])
    n_ann = len(data["annotations"])
    cats = [c["name"] for c in data["categories"]]
    print(f"[{split}] {n_img} images, {n_ann} annotations, categories={cats}")

print("\nCOCO 数据集验证通过!")
