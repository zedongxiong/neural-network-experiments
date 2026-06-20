"""RF-DETR Nano 微调训练"""
import rfdetr, sys
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent


def main():
    print("开始 RF-DETR 微调训练...")
    sys.stdout.flush()

    model = rfdetr.RFDETRNano()
    model.maybe_download_pretrain_weights()

    model.train(
        dataset_dir=str(BASE / "dataset"),
        epochs=30,
        batch_size=4,
        grad_accum_steps=4,
        lr=1e-4,
        output_dir=str(BASE / "output"),
        early_stopping=True,
    )

    print("训练完成!")


if __name__ == "__main__":
    main()
