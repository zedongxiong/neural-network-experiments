"""测试 RF-DETR 单张图片推理"""
import rfdetr, cv2, numpy as np, sys
from PIL import Image
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
OUT_DIR = BASE / "results" / "test_images"
OUT_DIR.mkdir(parents=True, exist_ok=True)

print("加载模型...")
sys.stdout.flush()

m = rfdetr.RFDETRNano()
m.maybe_download_pretrain_weights()

print("读取图片...")
sys.stdout.flush()

img_path = BASE / "dataset" / "valid" / "0.png"
pil_img = Image.open(img_path).convert("RGB")
img_np = np.array(pil_img)

print("推理中...")
sys.stdout.flush()

d = m.predict(img_np, threshold=0.5)

print(f"检测到 {len(d)} 个目标")
sys.stdout.flush()

# 画框
img_bgr = cv2.cvtColor(img_np, cv2.COLOR_RGB2BGR)
for i in range(len(d)):
    x1, y1, x2, y2 = map(int, d.xyxy[i])
    cv2.rectangle(img_bgr, (x1, y1), (x2, y2), (0, 255, 0), 2)
    cv2.putText(img_bgr, f"{d.confidence[i]:.2f}", (x1, max(y1-5, 20)),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)

# 用 PIL save 代替 cv2.imwrite（支持中文路径）
out_path = OUT_DIR / "test0.jpg"
img_rgb = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)
Image.fromarray(img_rgb).save(str(out_path))
print(f"已保存: {out_path}")
print(f"文件存在: {out_path.exists()}")
