"""彻底清理旧训练结果"""
from pathlib import Path
import shutil, os

base = Path(__file__).resolve().parent.parent
for d in base.glob("runs/*"):
    if d.is_dir():
        shutil.rmtree(d)
        print(f"已删除: {d.name}")
for f in base.rglob("*.cache"):
    os.remove(f)
for f in (base / "results" / "test_images").glob("*"):
    os.remove(f)
c = base / "results" / "collage_results.jpg"
if c.exists():
    os.remove(c)
print("清理完成!")
