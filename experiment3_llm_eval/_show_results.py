# -*- coding: utf-8 -*-
"""展示各模型C-Eval结果对比"""
import json, os

results_dir = "E:\\vlm_eval\\results"
models = ["deepseek", "qwen", "kimi"]
model_labels = {"deepseek": "DeepSeek V4 Pro", "qwen": "Qwen 3.7 Max", "kimi": "Kimi K2.7"}

data = {}
for m in models:
    path = os.path.join(results_dir, f"{m}_ceval_results.json")
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            data[m] = json.load(f)

subjects = [
    ("college_physics", "大学物理"),
    ("college_chemistry", "大学化学"),
    ("computer_network", "计算机网络"),
    ("advanced_mathematics", "高等数学"),
    ("chinese_language_and_literature", "汉语言文学"),
    ("modern_chinese_history", "中国近代史"),
    ("art_studies", "艺术学"),
    ("college_economics", "经济学"),
    ("education_science", "教育学"),
    ("law", "法学"),
    ("clinical_medicine", "临床医学"),
    ("sports_science", "体育学"),
]

# Header
header = f"{'科目':<12}"
for m in models:
    header += f"  {model_labels[m]:>14}"
print(header)
print("=" * len(header))

# Per subject
for key, name in subjects:
    row = f"{name:<12}"
    for m in models:
        if m in data and key in data[m]["subjects"]:
            acc = data[m]["subjects"][key]["accuracy"]
            row += f"  {acc*100:>13.2f}%"
        else:
            row += f"  {'N/A':>14}"
    print(row)

print("=" * len(header))

# Overall
row = f"{'总体':<12}"
for m in models:
    if m in data:
        acc = data[m]["overall_accuracy"]
        row += f"  {acc*100:>13.2f}%"
print(row)


# Compare
print("\n\n=== 模型结果 ===")
for m in models:
    if m in data:
        d = data[m]
        print(f"\n{model_labels[m]}:")
        print(f"  总分: {d['total_correct']}/{d['total_questions']} = {d['overall_accuracy']*100:.2f}%")
        print(f"  模型: {d.get('model_id', '?')}")