"""检查两个下载进度"""
import os, subprocess

# RF-DETR
roboflow_dir = os.path.expanduser("~/.roboflow/models/")
for f in sorted(os.listdir(roboflow_dir)):
    fp = os.path.join(roboflow_dir, f)
    sz = os.path.getsize(fp)
    if sz > 0:
        print(f"RF-DETR: {f} = {sz/1024/1024:.1f}MB")

# PyTorch wheel in temp
tempdir = os.environ.get("TMP", os.environ.get("TEMP", ""))
if tempdir:
    torch_files = []
    for root, dirs, files in os.walk(tempdir):
        for f in files:
            if "torch" in f.lower() and f.endswith(".whl"):
                fp = os.path.join(root, f)
                sz = os.path.getsize(fp)
                torch_files.append((fp, sz))
    for fp, sz in torch_files:
        pct = sz / 2186e6 * 100
        print(f"PyTorch wheel: {sz/1024/1024:.1f}MB / 2186MB ({pct:.0f}%)")
    if not torch_files:
        print("PyTorch wheel: 不在临时目录（可能已安装完成）")

# Check if torch is installed in SSP venv
ssp_py = r"D:\ssp_venv\Scripts\python.exe"
if os.path.exists(ssp_py):
    r = subprocess.run(
        [ssp_py, "-c", "import torch; print(f'PyTorch {torch.__version__}')"],
        capture_output=True, text=True, timeout=10
    )
    if r.returncode == 0:
        print(f"SSP venv: {r.stdout.strip()}")
    else:
        print(f"SSP venv: PyTorch 未安装 ({r.stderr.strip()[:50]})")
else:
    print(f"SSP venv: Python 不存在 (venv 可能还未创建完成)")
