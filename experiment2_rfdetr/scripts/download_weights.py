"""后台下载 RF-DETR Nano 预训练权重"""
import urllib.request
import os
import sys
import time

WEIGHT_URL = "https://storage.googleapis.com/rfdetr/nano_coco/checkpoint_best_regular.pth"
CACHE_DIR = os.path.expanduser("~/.roboflow/models")
WEIGHT_PATH = os.path.join(CACHE_DIR, "rf-detr-nano.pth")

os.makedirs(CACHE_DIR, exist_ok=True)

if os.path.exists(WEIGHT_PATH):
    size_mb = os.path.getsize(WEIGHT_PATH) / 1024 / 1024
    print(f"权重已存在: {WEIGHT_PATH} ({size_mb:.1f} MB)")
    sys.exit(0)

print(f"开始下载 RF-DETR Nano 权重 (349MB)...")
print(f"保存到: {WEIGHT_PATH}")

req = urllib.request.Request(WEIGHT_URL, headers={
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'
})

with urllib.request.urlopen(req, timeout=3600) as response:
    total = int(response.headers.get('content-length', 0))
    downloaded = 0
    start_time = time.time()

    with open(WEIGHT_PATH, 'wb') as f:
        while True:
            chunk = response.read(8192)
            if not chunk:
                break
            f.write(chunk)
            downloaded += len(chunk)

            if total > 0:
                pct = downloaded / total * 100
                speed = downloaded / 1024 / 1024 / (time.time() - start_time + 0.001)
                eta = (total - downloaded) / 1024 / 1024 / (speed + 0.001)
                bar_len = 40
                filled = int(bar_len * downloaded / total)
                bar = '#' * filled + '.' * (bar_len - filled)
                sys.stdout.write(f"\r[{bar}] {pct:.1f}%  {downloaded/1024/1024:.1f}/{total/1024/1024:.1f} MB  {speed:.1f} MB/s  ETA:{eta:.0f}s")
                sys.stdout.flush()

    elapsed = time.time() - start_time
    size_mb = os.path.getsize(WEIGHT_PATH) / 1024 / 1024
    print(f"\n下载完成! {size_mb:.1f} MB, 耗时 {elapsed:.0f}s")
