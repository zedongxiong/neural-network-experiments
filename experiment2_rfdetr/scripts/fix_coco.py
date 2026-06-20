"""修复COCO JSON中图片扩展名为.png"""
import json
from pathlib import Path

base = Path(r"E:\研究生\研一下\课程\神经网络\实验\experiment2_rfdetr\dataset")

for split in ["train", "val"]:
    fp = base / split / "_annotations.coco.json"
    with open(fp) as f:
        data = json.load(f)
    for img in data["images"]:
        img["file_name"] = img["file_name"].replace(".jpg", ".png")
    with open(fp, "w") as f:
        json.dump(data, f, indent=2)
    print(f"{split}: fixed {len(data['images'])} images")
print("done")
