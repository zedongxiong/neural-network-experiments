"""
实验1 - 测试可视化：YOLOv8n 对验证集图片进行推理并保存结果
"""
import random
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

BASE_DIR = Path(r"E:\研究生\研一下\课程\神经网络\实验\experiment1_yolo_detection")
VAL_IMG_DIR = BASE_DIR / "dataset" / "val" / "images"
WEIGHT_FILE = BASE_DIR / "runs" / "banana_from_scratch" / "weights" / "best.pt"
PRETRAINED_WEIGHT = BASE_DIR / "runs" / "banana_pretrained" / "weights" / "best.pt"
OUTPUT_DIR = BASE_DIR / "results" / "test_images"

from ultralytics import YOLO


def load_best_model():
    """加载训练好的模型，优先加载预训练的，没有则尝试从头训练的"""
    if PRETRAINED_WEIGHT.exists():
        print(f"[模型] 加载预训练权重: {PRETRAINED_WEIGHT}")
        return YOLO(str(PRETRAINED_WEIGHT))
    elif WEIGHT_FILE.exists():
        print(f"[模型] 加载从头训练权重: {WEIGHT_FILE}")
        return YOLO(str(WEIGHT_FILE))
    else:
        raise FileNotFoundError("未找到训练好的权重文件！")


def draw_boxes(image_path, results, output_path):
    """在图片上绘制检测框并保存"""
    img = cv2.imread(str(image_path))
    img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    h, w = img.shape[:2]

    result = results[0]
    boxes = result.boxes

    if boxes is not None and len(boxes) > 0:
        for i, box in enumerate(boxes):
            # 边界框坐标 (xyxy 格式)
            x1, y1, x2, y2 = box.xyxy[0].tolist()
            conf = box.conf[0].item()
            cls_id = int(box.cls[0].item())
            cls_name = result.names[cls_id]

            # 绘制矩形
            color = (0, 255, 0)
            thickness = max(2, min(w, h) // 150)
            cv2.rectangle(img, (int(x1), int(y1)), (int(x2), int(y2)), color, thickness)

            # 绘制标签
            label = f"{cls_name} {conf:.2f}"
            font_scale = max(0.5, min(w, h) / 500)
            (tw, th), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, font_scale, thickness)
            cv2.rectangle(img, (int(x1), int(y1) - th - 5), (int(x1) + tw + 5, int(y1) + 5), color, -1)
            cv2.putText(img, label, (int(x1) + 2, int(y1) - 2),
                        cv2.FONT_HERSHEY_SIMPLEX, font_scale, (0, 0, 0), max(1, thickness - 1))

            print(f"  检测: {cls_name} | 置信度: {conf:.4f} | 框: ({x1:.0f},{y1:.0f})-({x2:.0f},{y2:.0f})")

    # 检测数量标注
    det_count = len(boxes) if boxes is not None else 0
    print(f"  共检测到 {det_count} 个目标")

    # 保存
    img_bgr = cv2.cvtColor(img, cv2.COLOR_RGB2BGR)
    cv2.imwrite(str(output_path), img_bgr)
    return det_count


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    print("=" * 60)
    print("YOLOv8n 香蕉检测 - 测试可视化")
    print("=" * 60)

    # 加载模型
    model = load_best_model()
    print(f"[模型] 类别: {model.names}")

    # 获取验证集所有图片路径
    all_imgs = sorted(VAL_IMG_DIR.glob("*"))  # 100张验证图片
    print(f"[数据] 验证集共 {len(all_imgs)} 张图片")

    # 随机选15张
    random.seed(42)
    selected = random.sample(all_imgs, min(15, len(all_imgs)))
    print(f"[数据] 随机选取 {len(selected)} 张进行推理\n")

    # 推理
    total_detections = 0
    for i, img_path in enumerate(selected):
        print(f"[{i+1}/{len(selected)}] 推理: {img_path.name}")
        results = model(str(img_path), conf=0.1, device=0)
        out_path = OUTPUT_DIR / f"result_{i+1:02d}_{img_path.stem}.jpg"
        dets = draw_boxes(img_path, results, out_path)
        total_detections += dets

    # 统计
    print(f"\n{'='*60}")
    print(f"[汇总]")
    print(f"  - 测试图片: {len(selected)} 张")
    print(f"  - 总检测数: {total_detections}")
    print(f"  - 平均每张: {total_detections / len(selected):.1f} 个目标")
    print(f"  - 输出目录: {OUTPUT_DIR}")
    print(f"{'='*60}")

    # 生成一个拼接大图
    print("\n[拼接] 生成结果拼接图...")
    collage = collage_results(OUTPUT_DIR)
    if collage:
        print(f"[拼接] 完成 -> {collage}")

    print("\n[完成] 可视化全部完成!")


def collage_results(img_dir, cols=5):
    """将所有结果图拼接成一张大图"""
    imgs = sorted(img_dir.glob("result_*.jpg"))
    if not imgs:
        return None

    rows = (len(imgs) + cols - 1) // cols
    cell_w, cell_h = 320, 320

    canvas = Image.new("RGB", (cols * cell_w, rows * cell_h), (255, 255, 255))

    for i, img_path in enumerate(imgs):
        r, c = i // cols, i % cols
        img = Image.open(img_path)
        img.thumbnail((cell_w - 10, cell_h - 10), Image.LANCZOS)
        x, y = c * cell_w + (cell_w - img.width) // 2, r * cell_h + 5
        canvas.paste(img, (x, y))

    collage_path = BASE_DIR / "results" / "collage_results.jpg"
    canvas.save(collage_path)
    return collage_path


if __name__ == "__main__":
    main()
