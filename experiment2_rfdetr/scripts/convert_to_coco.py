"""将香蕉检测数据集从 YOLO 格式转换为 COCO JSON 格式（用于 RF-DETR）"""
from pathlib import Path
import json, shutil

# ========== 配置 ==========
BASE = Path(r"E:\研究生\研一下\课程\神经网络\实验\experiment1_yolo_detection")
OUT = Path(r"E:\研究生\研一下\课程\神经网络\实验\experiment2_rfdetr\dataset")
IMG_W, IMG_H = 256, 256
CLASSES = ["banana"]

# ========== YOLO → COCO 转换 ==========
def yolo_to_coco(split_name):
    """转换 train/val 从 YOLO 格式到 COCO JSON"""
    src_img_dir = BASE / "dataset" / split_name / "images"
    src_label_dir = BASE / "dataset" / split_name / "labels"

    dst_img_dir = OUT / split_name
    dst_img_dir.mkdir(parents=True, exist_ok=True)

    coco_out = {
        "images": [],
        "categories": [{"id": 0, "name": "banana", "supercategory": "object"}],
        "annotations": [],
    }

    label_files = sorted(src_label_dir.glob("*.txt"))
    ann_id = 1

    for img_id, lf in enumerate(label_files, start=1):
        img_name = lf.stem + ".jpg"  # banana 数据集是 jpg
        src_img = src_img_dir / img_name
        if not src_img.exists():
            # 可能是 .png
            for ext in ['.png', '.PNG', '.jpg', '.JPG', '.jpeg']:
                alt = src_img.with_name(lf.stem + ext)
                if alt.exists():
                    src_img = alt
                    img_name = alt.name
                    break

        # 复制图片到目标目录
        dst_img = dst_img_dir / img_name
        shutil.copy2(src_img, dst_img)

        # COCO image 条目
        coco_out["images"].append({
            "id": img_id,
            "file_name": img_name,
            "width": IMG_W,
            "height": IMG_H,
        })

        # 读取 YOLO 标注
        with open(lf) as f:
            for line in f:
                parts = line.strip().split()
                if len(parts) != 5:
                    continue
                cls_id = int(parts[0])
                x_c, y_c, bw, bh = map(float, parts[1:])

                # YOLO 归一化坐标 → 像素坐标
                x_c *= IMG_W
                y_c *= IMG_H
                bw *= IMG_W
                bh *= IMG_H
                x1 = x_c - bw / 2
                y1 = y_c - bh / 2

                coco_out["annotations"].append({
                    "id": ann_id,
                    "image_id": img_id,
                    "category_id": cls_id,
                    "bbox": [round(x1, 2), round(y1, 2), round(bw, 2), round(bh, 2)],
                    "area": round(bw * bh, 2),
                    "iscrowd": 0,
                })
                ann_id += 1

    # 写入 COCO JSON
    json_path = OUT / split_name / "_annotations.coco.json"
    with open(json_path, "w") as f:
        json.dump(coco_out, f, indent=2)

    n_img = len(coco_out["images"])
    n_ann = len(coco_out["annotations"])
    print(f"  [{split_name}] {n_img} 张图片, {n_ann} 个标注 → {json_path}")
    return n_img, n_ann


# ========== 主流程 ==========
def main():
    # 清理并重建
    if OUT.exists():
        import shutil
        shutil.rmtree(OUT)
        print(f"已清理旧数据目录: {OUT}")

    print("=" * 60)
    print("香蕉数据集 YOLO → COCO 格式转换")
    print("=" * 60)

    total_img = 0
    total_ann = 0
    for split in ["train", "val"]:
        n_img, n_ann = yolo_to_coco(split)
        total_img += n_img
        total_ann += n_ann

    print("=" * 60)
    print(f"总计: {total_img} 张图片, {total_ann} 个标注")
    print(f"COCO 数据集目录: {OUT}")
    print("  格式: COCO JSON (每分目录下有 _annotations.coco.json)")

    # 验证
    print("\n验证:")
    for split in ["train", "val"]:
        json_path = OUT / split / "_annotations.coco.json"
        if json_path.exists():
            with open(json_path) as f:
                data = json.load(f)
            print(f"  ✅ {split}: {len(data['images'])} images, {len(data['annotations'])} annotations")
        else:
            print(f"  ❌ {split}: 缺失!")


if __name__ == "__main__":
    main()
