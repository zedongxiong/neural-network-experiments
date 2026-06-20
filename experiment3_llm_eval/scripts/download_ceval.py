# -*- coding: utf-8 -*-
"""
下载C-Eval数据集 — 通过hf-mirror + datasets库
选择12个科目（跨STEM/人文/社科/其他）
"""
import os, json
from pathlib import Path

os.environ["HF_ENDPOINT"] = "https://hf-mirror.com"
os.environ["HF_HUB_DISABLE_SYMLINKS_WARNING"] = "1"

from datasets import load_dataset

BASE = Path(__file__).resolve().parent.parent
DATA_DIR = BASE / "data" / "ceval"

SELECTED_SUBJECTS = {
    "college_physics": "大学物理",
    "college_chemistry": "大学化学",
    "computer_network": "计算机网络",
    "advanced_mathematics": "高等数学",
    "chinese_language_and_literature": "汉语言文学",
    "modern_chinese_history": "中国近代史",
    "art_studies": "艺术学",
    "college_economics": "经济学",
    "education_science": "教育学",
    "law": "法学",
    "clinical_medicine": "临床医学",
    "sports_science": "体育学",
}


def load_subject(subj_key, subj_name):
    print(f"  [{subj_name}] loading...", end="", flush=True)
    dataset = load_dataset("ceval/ceval-exam", subj_key)
    result = {"test": [], "dev": []}
    if "test" in dataset:
        for item in dataset["test"]:
            result["test"].append({
                "id": item["id"], "question": item["question"],
                "A": item["A"], "B": item["B"], "C": item["C"], "D": item["D"],
                "answer": item["answer"], "explanation": item.get("explanation", ""),
            })
    if "dev" in dataset:
        for item in dataset["dev"]:
            result["dev"].append({
                "id": item["id"], "question": item["question"],
                "A": item["A"], "B": item["B"], "C": item["C"], "D": item["D"],
                "answer": item["answer"], "explanation": item.get("explanation", ""),
            })
    print(f" test={len(result['test'])}, dev={len(result['dev'])}")
    return result


def save_subject(subj_key, data):
    d = DATA_DIR / subj_key
    d.mkdir(parents=True, exist_ok=True)
    with open(d / "test.json", "w", encoding="utf-8") as f:
        json.dump(data["test"], f, ensure_ascii=False)
    with open(d / "dev.json", "w", encoding="utf-8") as f:
        json.dump(data["dev"], f, ensure_ascii=False)


def main():
    print("C-Eval 数据集下载 (hf-mirror)")
    print(f"科目数: {len(SELECTED_SUBJECTS)}\n")
    total_test, total_dev = 0, 0
    for k, v in SELECTED_SUBJECTS.items():
        data = load_subject(k, v)
        save_subject(k, data)
        total_test += len(data["test"])
        total_dev += len(data["dev"])
    print(f"\n完成! {len(SELECTED_SUBJECTS)}科, test={total_test}, dev={total_dev}, 合计={total_test+total_dev}")
    print(f"保存至: {DATA_DIR}")


if __name__ == "__main__":
    main()