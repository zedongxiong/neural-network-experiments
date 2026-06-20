"""抽检验证标注文件 - 修复后"""
from pathlib import Path
import pandas as pd
import random

base = Path(__file__).resolve().parent.parent
raw_csv = base / "dataset" / "raw" / "banana-detection" / "bananas_val" / "label.csv"

df = pd.read_csv(raw_csv)
errors = 0
samples = 10
random.seed(42)
sample_idx = random.sample(range(len(df)), samples)

for idx in sample_idx:
    row = df.iloc[idx]
    img_name = row['img_name']
    xmin = float(row.iloc[2])
    ymin = float(row.iloc[3])
    xmax = float(row.iloc[4])
    ymax = float(row.iloc[5])

    label_file = base / "dataset" / "val" / "labels" / Path(img_name).with_suffix(".txt")
    with open(label_file) as f:
        yolo = f.read().strip()

    w, h = 256, 256
    x_c = ((xmin + xmax) / 2) / w
    y_c = ((ymin + ymax) / 2) / h
    bw = (xmax - xmin) / w
    bh = (ymax - ymin) / h
    expected = f"0 {x_c:.6f} {y_c:.6f} {bw:.6f} {bh:.6f}"

    ok = yolo == expected
    if not ok:
        errors += 1
        print(f"  ERROR {img_name}: want {expected}, got {yolo}")
    else:
        print(f"  OK {img_name}")

print(f"\n抽检 {samples} 个, 错误 {errors} 个")
if errors == 0:
    print("全部正确!")
else:
    print(f"还有 {errors} 个错误!")
