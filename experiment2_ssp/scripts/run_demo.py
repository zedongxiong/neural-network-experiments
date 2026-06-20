"""用 Oriented R-CNN + MMRotate 在 DOTA demo 图像上运行推理"""
import os, sys, urllib.request, tempfile

# 设置环境
os.environ["PYTHONIOENCODING"] = "utf-8"

# 配置
SSP_CODE = r"E:\研究生\研一下\课程\神经网络\实验\experiment2_ssp\ssp_code"
OUT_DIR = r"E:\研究生\研一下\课程\神经网络\实验\experiment2_ssp\results"
os.makedirs(OUT_DIR, exist_ok=True)

# MM pretrained 模型 URL（Oriented R-CNN R50 FPN 1x DOTA）
CHECKPOINT_URL = "https://download.openmmlab.com/mmrotate/v0.1.0/oriented_rcnn/oriented_rcnn_r50_fpn_1x_dota_le90/oriented_rcnn_r50_fpn_1x_dota_le90-6d2b2ce0.pth"
CHECKPOINT_PATH = os.path.join(OUT_DIR, "oriented_rcnn_r50.pth")
CONFIG_PATH = os.path.join(SSP_CODE, "configs", "oriented_rcnn", "oriented_rcnn_r50_fpn_1x_dota_le90.py")
DEMO_IMG = os.path.join(SSP_CODE, "demo", "dota_demo.jpg")

# 下载权重
if not os.path.exists(CHECKPOINT_PATH) or os.path.getsize(CHECKPOINT_PATH) < 1e6:
    print(f"下载 Oriented R-CNN 权重 (~173MB)...")
    sys.stdout.flush()
    req = urllib.request.Request(CHECKPOINT_URL, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=3600) as resp:
        total = int(resp.headers.get("content-length", 0))
        downloaded = 0
        with open(CHECKPOINT_PATH, "wb") as f:
            while True:
                chunk = resp.read(8192)
                if not chunk:
                    break
                f.write(chunk)
                downloaded += len(chunk)
                if total > 0:
                    pct = downloaded / total * 100
                    sys.stdout.write(f"\r  下载中: {downloaded/1024/1024:.1f}/{total/1024/1024:.1f} MB ({pct:.0f}%)")
                    sys.stdout.flush()
    print(f"\n下载完成: {os.path.getsize(CHECKPOINT_PATH)/1024/1024:.1f} MB")
else:
    print(f"权重已存在: {os.path.getsize(CHECKPOINT_PATH)/1024/1024:.1f} MB")

# 运行推理
print("\n运行推理...")
sys.stdout.flush()

sys.path.insert(0, SSP_CODE)
from mmdet.apis import inference_detector, init_detector, show_result_pyplot
import mmrotate  # noqa

model = init_detector(CONFIG_PATH, CHECKPOINT_PATH, device="cuda:0")
result = inference_detector(model, DEMO_IMG)

out_file = os.path.join(OUT_DIR, "ssp_demo_result.jpg")
show_result_pyplot(model, DEMO_IMG, result, palette="dota", score_thr=0.3, out_file=out_file)
print(f"结果已保存: {out_file}")
print("SSP 演示完成!")
