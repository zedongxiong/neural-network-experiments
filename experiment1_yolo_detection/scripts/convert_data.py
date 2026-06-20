"""
实验1 - 数据格式转换：香蕉数据集CSV → YOLO格式
"""
import os
import pandas as pd
import shutil
from pathlib import Path
from PIL import Image

BASE_DIR = Path(r"E:\研究生\研一下\课程\神经网络\实验\experiment1_yolo_detection")
RAW_DIR = BASE_DIR / "dataset" / "raw" / "banana-detection"
DATASET_DIR = BASE_DIR / "dataset"

def convert_split(split):
    split_name = "bananas_train" if split == "train" else "bananas_val"
    csv_path = RAW_DIR / split_name / "label.csv"
    img_src = RAW_DIR / split_name / "images"
    yolo_img = DATASET_DIR / split / "images"
    yolo_lbl = DATASET_DIR / split / "labels"
    yolo_img.mkdir(parents=True, exist_ok=True)
    yolo_lbl.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(csv_path)
    print(f"[{split}] 读到 {len(df)} 条记录")

    for _, row in df.iterrows():
        img_name = row["img_name"]
        # CSV列: img_name, label, xmin, ymin, xmax, ymax
        xmin, ymin, xmax, ymax = float(row[2]), float(row[3]), float(row[4]), float(row[5])

        # 图片实际尺寸（香蕉数据集统一256x256）
        img = Image.open(img_src / img_name)
        w, h = img.size
        img.close()

        # YOLO格式：class x_center y_center width height (归一化)
        x_c = ((xmin + xmax) / 2) / w
        y_c = ((ymin + ymax) / 2) / h
        bw = (xmax - xmin) / w
        bh = (ymax - ymin) / h

        # 写标签
        lbl_path = yolo_lbl / Path(img_name).with_suffix(".txt")
        with open(lbl_path, "w") as f:
            f.write(f"0 {x_c:.6f} {y_c:.6f} {bw:.6f} {bh:.6f}\n")

        # 复制图片
        dst = yolo_img / img_name
        if not dst.exists():
            shutil.copy2(img_src / img_name, dst)

    print(f"[{split}] 完成: {len(df)} 张")

convert_split("train")
convert_split("val")

# 创建 data.yaml
yaml_path = BASE_DIR / "data.yaml"
yaml_path.write_text(f"""
path: {DATASET_DIR.as_posix()}
train: train/images
val: val/images
nc: 1
names: ['banana']
""".strip(), encoding="utf-8")
print(f"[配置] data.yaml 已创建")

# 统计
for s in ["train", "val"]:
    imgs = len(list((DATASET_DIR / s / "images").glob("*")))
    lbls = len(list((DATASET_DIR / s / "labels").glob("*")))
    print(f"[统计] {s}: {imgs} 图片, {lbls} 标注")

print("[完成] 数据准备完毕!")
