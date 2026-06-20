"""
实验1 - YOLOv8n 使用COCO预训练权重微调香蕉数据集
对比：从头训练 vs 迁移学习
"""
from pathlib import Path

BASE_DIR = Path(r"E:\研究生\研一下\课程\神经网络\实验\experiment1_yolo_detection")
DATA_YAML = BASE_DIR / "data.yaml"
RUNS_DIR = BASE_DIR / "runs"

from ultralytics import YOLO

def main():
    print("=" * 60)
    print("YOLOv8n COCO预训练 → 香蕉数据集微调")
    print("=" * 60)

    # 加载预训练模型（自动从网络下载yolov8n.pt）
    print("[模型] 加载 COCO 预训练 YOLOv8n 权重...")
    model = YOLO("yolov8n.pt")  # 自动下载预训练权重
    print(f"[模型] 加载成功")
    print()

    # ========== 训练 ==========
    print("[训练] 开始微调...")
    results = model.train(
        data=str(DATA_YAML),
        epochs=50,
        imgsz=256,
        batch=16,
        optimizer="AdamW",
        lr0=0.001,
        device=0,
        project=str(RUNS_DIR),
        name="banana_pretrained",
        exist_ok=True,
        val=True,
        amp=True,
        seed=42,
        workers=2,
        patience=15,
        save=True,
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
        name="banana_pretrained",
    )

    print(f"\n[验证结果 - 预训练]")
    print(f"  mAP@0.5:     {val_results.box.map50:.4f}")
    print(f"  mAP@0.5:0.95: {val_results.box.map:.4f}")
    print(f"  Precision:   {val_results.box.mp:.4f}")
    print(f"  Recall:      {val_results.box.mr:.4f}")

    print(f"\n[对比]")
    print(f"  从头训练  mAP@0.5: ~0.230")
    print(f"  预训练微调 mAP@0.5: {val_results.box.map50:.4f}")
    print(f"  {'='*40}")
    print(f"  结论: 迁移学习在少量数据下远优于从头训练")
    print(f"  {'='*40}")


if __name__ == "__main__":
    main()
