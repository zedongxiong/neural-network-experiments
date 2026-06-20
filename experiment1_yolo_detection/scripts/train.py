"""
实验1 - YOLOv8n 从头训练（不加载预训练权重）

训练香蕉检测数据集
"""
import sys
from pathlib import Path

BASE_DIR = Path(r"E:\研究生\研一下\课程\神经网络\实验\experiment1_yolo_detection")
DATA_YAML = BASE_DIR / "data.yaml"
RUNS_DIR = BASE_DIR / "runs"

from ultralytics import YOLO

def main():
    # ========== 从头初始化模型 ==========
    print("=" * 60)
    print("YOLOv8n 从头训练 - 香蕉检测数据集")
    print("=" * 60)
    print(f"数据集配置: {DATA_YAML}")
    print(f"输出目录: {RUNS_DIR}")
    print()

    # 创建YOLOv8n模型结构（不加载预训练权重）
    # 使用yaml构建模型结构，从头初始化
    print("[模型] 创建 YOLOv8n 模型结构（随机初始化）...")
    model = YOLO("yolov8n.yaml")  # 从配置文件构建，不使用预训练权重

    print(f"[模型] 参数量: {model.info()}")
    print()

    # ========== 训练 ==========
    print("[训练] 开始训练...")
    print(f"[训练] 配置: imgsz=256, epochs=50, batch=16")
    print(f"[训练] 优化器: AdamW, lr0=0.001")
    print()

    results = model.train(
        data=str(DATA_YAML),
        epochs=50,
        imgsz=256,
        batch=16,
        optimizer="AdamW",
        lr0=0.001,
        device=0,          # GPU 0
        project=str(RUNS_DIR),
        name="banana_from_scratch",
        exist_ok=True,
        val=True,
        amp=True,          # 混合精度训练
        seed=42,
        workers=2,         # 数据加载线程
        patience=20,       # early stopping
        save=True,
        save_period=10,
        verbose=True,
    )

    print()
    print("=" * 60)
    print("[训练完成]")

    # ========== 验证 ==========
    print("\n[验证] 在验证集上评估...")
    val_results = model.val(
        data=str(DATA_YAML),
        device=0,
        project=str(RUNS_DIR),
        name="banana_from_scratch",
    )

    print(f"\n[验证结果]")
    print(f"  mAP@0.5:     {val_results.box.map50:.4f}")
    print(f"  mAP@0.5:0.95: {val_results.box.map:.4f}")
    print(f"  Precision:   {val_results.box.mp:.4f}")
    print(f"  Recall:      {val_results.box.mr:.4f}")

    # ========== 保存结果路径 ==========
    print(f"\n[保存] 模型权重: {RUNS_DIR / 'banana_from_scratch' / 'weights' / 'best.pt'}")
    print(f"[保存] 训练结果: {RUNS_DIR / 'banana_from_scratch'}")
    print("=" * 60)


if __name__ == "__main__":
    main()
