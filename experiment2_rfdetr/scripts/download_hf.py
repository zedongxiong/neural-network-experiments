"""从 HuggingFace 下载 RF-DETR Nano 权重（应该比 Google Cloud 更快）"""
import os, sys

# 尝试从 HuggingFace 的 rfdetr-nano 页面下载原始 .pth 文件
# 先用 transformers 方式加载（自动缓存）

CACHE_DIR = os.path.expanduser("~/.roboflow/models")
TARGET_PATH = os.path.join(CACHE_DIR, "rf-detr-nano.pth")
os.makedirs(CACHE_DIR, exist_ok=True)

if os.path.exists(TARGET_PATH) and os.path.getsize(TARGET_PATH) > 1e6:
    print(f"权重已存在: {TARGET_PATH} ({os.path.getsize(TARGET_PATH)/1024/1024:.1f} MB)")
    sys.exit(0)

# 方法1: 用 huggingface_hub 下载原始文件
try:
    from huggingface_hub import hf_hub_download, snapshot_download

    # 尝试从 Roboflow 官方仓库下载
    print("尝试从 Roboflow/rf-detr-nano 下载...")
    try:
        model_path = hf_hub_download(
            repo_id="Roboflow/rf-detr-nano",
            filename="pytorch_model.bin",
            local_dir=CACHE_DIR,
            local_dir_use_symlinks=False,
        )
        print(f"下载到: {model_path}")
    except Exception as e:
        print(f"Roboflow/rf-detr-nano 下载失败: {e}")
        # 尝试备用仓库
        print("尝试从 stevenbucaille/rf-detr-nano 下载...")
        model_path = hf_hub_download(
            repo_id="stevenbucaille/rf-detr-nano",
            filename="pytorch_model.bin",
            local_dir=CACHE_DIR,
            local_dir_use_symlinks=False,
        )
        print(f"下载到: {model_path}")

except ImportError:
    print("huggingface_hub 未安装，尝试安装...")
    os.system("pip install huggingface_hub -q")
    print("安装完成，请重新运行此脚本")
except Exception as e:
    print(f"所有方法失败: {e}")
    print("\n尝试用 transformers 直接加载模型（会自动缓存）...")
    try:
        from transformers import AutoModelForObjectDetection
        model = AutoModelForObjectDetection.from_pretrained("Roboflow/rf-detr-nano")
        print(f"模型加载成功! {sum(p.numel() for p in model.parameters())/1e6:.1f}M 参数")
        # 保存为 .pth
        import torch
        torch.save(model.state_dict(), TARGET_PATH)
        print(f"权重已保存到: {TARGET_PATH} ({os.path.getsize(TARGET_PATH)/1024/1024:.1f} MB)")
    except Exception as e2:
        print(f"transformers 加载失败: {e2}")
