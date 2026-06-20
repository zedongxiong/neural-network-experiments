"""
TNEWS 数据集准备：下载 + 分层抽样
输出：data/tnews_samples.json（评测用的500条样本）
"""
import json, random, os
from pathlib import Path
from datasets import load_dataset

BASE = Path(__file__).resolve().parent.parent
DATA_DIR = BASE / "data" / "tnews"
OUTPUT_FILE = BASE / "data" / "tnews_samples.json"

# TNEWS 15个类别的中英文映射
LABEL_MAP = {
    100: "民生故事",
    101: "文化",
    102: "娱乐",
    103: "体育",
    104: "财经",
    106: "房产",
    107: "汽车",
    108: "教育",
    109: "科技",
    110: "军事",
    112: "旅游",
    113: "国际",
    114: "证券",
    115: "农业",
    116: "游戏",
}

SAMPLE_PER_CLASS = 33  # 33*15=495 ≈ 500条
RANDOM_SEED = 42


def main():
    random.seed(RANDOM_SEED)

    print("[1/3] 下载/加载 TNEWS 数据集...")
    dataset = load_dataset("clue", "tnews", split="train", trust_remote_code=True)
    print(f"  总样本数: {len(dataset)}")

    print("[2/3] 按类别分层抽样...")
    # 按标签分组
    labeled = {}
    for item in dataset:
        lbl = item["label"]
        if lbl not in LABEL_MAP:
            continue  # 跳过不在15类中的样本（TNEWS原始数据中可能有）
        labeled.setdefault(lbl, []).append(item)

    samples = []
    for lbl in sorted(LABEL_MAP.keys()):
        pool = labeled.get(lbl, [])
        if len(pool) < SAMPLE_PER_CLASS:
            print(f"  警告: 类别 {LABEL_MAP[lbl]}({lbl}) 只有 {len(pool)} 条，不足{SAMPLE_PER_CLASS}条")
            selected = pool
        else:
            selected = random.sample(pool, SAMPLE_PER_CLASS)

        for item in selected:
            samples.append({
                "id": len(samples),
                "sentence": item["sentence"],
                "label": lbl,
                "label_name": LABEL_MAP[lbl],
            })

    print(f"  共抽取 {len(samples)} 条样本")

    print("[3/3] 保存样本...")
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(samples, f, ensure_ascii=False, indent=2)

    print(f"  保存至: {OUTPUT_FILE}")

    # 打印各类别分布
    from collections import Counter
    dist = Counter(s["label_name"] for s in samples)
    print(f"\n类别分布:")
    for label, count in sorted(dist.items(), key=lambda x: -x[1]):
        print(f"  {label}: {count}条")
    print(f"\n完成! 共 {len(samples)} 条样本，{len(dist)} 个类别")


if __name__ == "__main__":
    main()