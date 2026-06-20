"""
实验1 - 深度学习目标检测
数据准备：下载香蕉检测数据集 → 转换为YOLO格式
"""
import os
import sys
import zipfile
import requests
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATASET_DIR = BASE_DIR / 'dataset'
DATA_YAML = BASE_DIR / 'data.yaml'

# d2l 香蕉数据集下载链接
DATA_URL = 'https://d2l-data.s3-accelerate.amazonaws.com/banana-detection.zip'
ZIP_PATH = DATASET_DIR / 'banana-detection.zip'
EXTRACT_DIR = DATASET_DIR / 'raw'


def download_dataset():
    """下载香蕉检测数据集"""
    if not ZIP_PATH.exists():
        print(f"[下载] 正在下载香蕉检测数据集...")
        print(f"[下载] 来源: {DATA_URL}")
        response = requests.get(DATA_URL, stream=True, timeout=300)
        response.raise_for_status()
        total_size = int(response.headers.get('content-length', 0))
        downloaded = 0
        with open(ZIP_PATH, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
                downloaded += len(chunk)
                if total_size > 0:
                    pct = downloaded / total_size * 100
                    print(f"\r[下载] 进度: {pct:.1f}% ({downloaded // 1024}KB / {total_size // 1024}KB)", end='')
        print(f"\n[下载] 下载完成!")
    else:
        print(f"[下载] 压缩包已存在，跳过下载")


def extract_dataset():
    """解压数据集"""
    if not EXTRACT_DIR.exists():
        print(f"[解压] 正在解压数据集...")
        with zipfile.ZipFile(ZIP_PATH, 'r') as zf:
            zf.extractall(EXTRACT_DIR)
        print(f"[解压] 解压完成 -> {EXTRACT_DIR}")
    else:
        print(f"[解压] 已解压，跳过")


def convert_to_yolo_format():
    """
    将香蕉数据集CSV标注转换为YOLO格式

    香蕉数据集CSV格式: img_name, label, xmin, ymin, xmax, ymax
    坐标已归一化到256
    YOLO格式: class_id x_center y_center width height (均归一化到[0,1])
    """
    import pandas as pd
    import shutil
    from PIL import Image

    for split in ['train', 'val']:
        split_name = 'bananas_train' if split == 'train' else 'bananas_val'
        csv_path = EXTRACT_DIR / split_name / 'label.csv'
        img_src_dir = EXTRACT_DIR / split_name / 'images'

        yolo_img_dir = DATASET_DIR / split / 'images'
        yolo_label_dir = DATASET_DIR / split / 'labels'

        yolo_img_dir.mkdir(parents=True, exist_ok=True)
        yolo_label_dir.mkdir(parents=True, exist_ok=True)

        # 读取CSV
        df = pd.read_csv(csv_path)
        print(f"[转换] {split}: 共 {len(df)} 张图片")

        for _, row in df.iterrows():
            img_name = row['img_name']
            # 类别索引(0), xmin, ymin, xmax, ymax (均在0~256范围)
            xmin, ymin, xmax, ymax = row[1], row[2], row[3], row[4]

            # 打开图片获取实际尺寸（香蕉数据集图片为256x256）
            img_path = img_src_dir / img_name
            with Image.open(img_path) as img:
                w, h = img.size

            # 计算YOLO格式坐标 (归一化到0~1)
            x_center = ((xmin + xmax) / 2) / w
            y_center = ((ymin + ymax) / 2) / h
            bbox_w = (xmax - xmin) / w
            bbox_h = (ymax - ymin) / h

            # 写入标签文件
            label_path = yolo_label_dir / Path(img_name).with_suffix('.txt')
            with open(label_path, 'w') as f:
                f.write(f"0 {x_center:.6f} {y_center:.6f} {bbox_w:.6f} {bbox_h:.6f}\n")

            # 复制图片
            dst_img_path = yolo_img_dir / img_name
            if not dst_img_path.exists():
                shutil.copy2(img_path, dst_img_path)

        print(f"[转换] {split}: 完成 ({len(df)} 张)")

    print("[转换] 全部转换完成!")


def create_data_yaml():
    """创建YOLO data.yaml配置文件"""
    yaml_content = f"""
# 香蕉检测数据集 - YOLO格式配置
path: {DATASET_DIR.as_posix()}
train: train/images
val: val/images

# 类别
nc: 1
names: ['banana']
"""
    with open(DATA_YAML, 'w', encoding='utf-8') as f:
        f.write(yaml_content.strip())
    print(f"[配置] data.yaml 已创建 -> {DATA_YAML}")


def show_dataset_stats():
    """显示数据集统计信息"""
    train_imgs = len(list((DATASET_DIR / 'train' / 'images').glob('*')))
    val_imgs = len(list((DATASET_DIR / 'val' / 'images').glob('*')))
    train_labels = len(list((DATASET_DIR / 'train' / 'labels').glob('*')))
    val_labels = len(list((DATASET_DIR / 'val' / 'labels').glob('*')))

    print(f"\n{'='*50}")
    print(f"数据集统计")
    print(f"{'='*50}")
    print(f"训练集: {train_imgs} 张图片, {train_labels} 个标注文件")
    print(f"验证集: {val_imgs} 张图片, {val_labels} 个标注文件")
    print(f"类别: banana (1类)")
    print(f"{'='*50}\n")


if __name__ == '__main__':
    download_dataset()
    extract_dataset()
    convert_to_yolo_format()
    create_data_yaml()
    show_dataset_stats()
    print("[完成] 数据准备全部完成!")
