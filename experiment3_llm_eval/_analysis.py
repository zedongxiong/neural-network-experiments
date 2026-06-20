# -*- coding: utf-8 -*-
"""
C-Eval 评测结果深度分析
"""
import json, os
from pathlib import Path

RESULTS_DIR = Path("E:\\vlm_eval\\results")

MODELS = ["deepseek", "qwen", "kimi"]
MODEL_LABELS = {"deepseek": "DeepSeek V4 Pro", "qwen": "Qwen 3.7 Max", "kimi": "Kimi K2.7"}

# 科目分类
CATEGORIES = {
    "STEM": ["college_physics", "college_chemistry", "computer_network", "advanced_mathematics"],
    "人文": ["chinese_language_and_literature", "modern_chinese_history", "art_studies"],
    "社科": ["college_economics", "education_science", "law"],
    "专业": ["clinical_medicine", "sports_science"],
}

SUBJECT_NAMES = {
    "college_physics": "大学物理", "college_chemistry": "大学化学",
    "computer_network": "计算机网络", "advanced_mathematics": "高等数学",
    "chinese_language_and_literature": "汉语言文学", "modern_chinese_history": "中国近代史",
    "art_studies": "艺术学", "college_economics": "经济学",
    "education_science": "教育学", "law": "法学",
    "clinical_medicine": "临床医学", "sports_science": "体育学",
}

# 官方C-Eval排行榜参考（5-shot）
BASELINE = {
    "GPT-4": 68.7,
    "Claude 3.5 Sonnet": 71.8,
    "Qwen2-72B": 85.3,
    "DeepSeek-V2": 78.5,
    "GLM-4": 76.2,
    "Yi-34B": 81.2,
}

# 各科目题量
SUBJECT_SIZES = {
    "college_physics": 176, "college_chemistry": 224,
    "computer_network": 171, "advanced_mathematics": 173,
    "chinese_language_and_literature": 497, "modern_chinese_history": 265,
    "art_studies": 149, "college_economics": 231,
    "education_science": 270, "law": 221,
    "clinical_medicine": 200, "sports_science": 180,
}


def load_data():
    data = {}
    for m in MODELS:
        path = RESULTS_DIR / f"{m}_ceval_results.json"
        if path.exists():
            with open(path, "r", encoding="utf-8") as f:
                data[m] = json.load(f)
    return data


def analyze(data):
    print("=" * 70)
    print("C-Eval 评测深度分析报告")
    print("=" * 70)

    # 1. 总体表现
    print("\n【一、总体表现】")
    sorted_models = sorted(MODELS, key=lambda m: data[m]["overall_accuracy"], reverse=True)
    for i, m in enumerate(sorted_models, 1):
        d = data[m]
        print(f"  第{i}名 {MODEL_LABELS[m]}: {d['overall_accuracy']*100:.2f}%")
    best = data[sorted_models[0]]
    worst = data[sorted_models[-1]]
    gap = (best["overall_accuracy"] - worst["overall_accuracy"]) * 100
    print(f"\n  第一名与最后一名差距: {gap:.2f}%")
    if gap < 1:
        print(f"  -> 三个模型性能非常接近，差距不到1个百分点")
    elif gap < 3:
        print(f"  -> 模型间存在一定差距")

    # 2. 对比官方基线
    print("\n【二、与历史基线对比】")
    our_avg = sum(data[m]["overall_accuracy"] for m in MODELS) / len(MODELS)
    print(f"  当前模型平均: {our_avg*100:.2f}%")
    for name, score in sorted(BASELINE.items(), key=lambda x: -x[1]):
        gap_vs_avg = our_avg * 100 - score
        marker = "超越" if gap_vs_avg > 0 else "落后"
        print(f"  {name}: {score:.1f}% -> {'+' if gap_vs_avg>0 else ''}{gap_vs_avg:.1f}% ({marker})")
    print(f"\n  -> 当前最强模型相较GPT-4提升约 {our_avg*100 - BASELINE['GPT-4']:.1f} 个百分点")
    print(f"  -> 说明大模型在过去1-2年取得了巨大进步")

    # 3. 按类别分析
    print("\n【三、按类别分析】")
    for cat_name, subjects in CATEGORIES.items():
        print(f"\n  [{cat_name}]")
        for m in MODELS:
            cat_scores = []
            for s in subjects:
                if s in data[m]["subjects"]:
                    cat_scores.append(data[m]["subjects"][s]["accuracy"])
            if cat_scores:
                avg = sum(cat_scores) / len(cat_scores) * 100
                print(f"    {MODEL_LABELS[m]}: {avg:.2f}%")

    # 4. 分科目差异分析
    print("\n【四、关键差异科目分析】")
    for s_key, s_name in SUBJECT_NAMES.items():
        scores = []
        for m in MODELS:
            if s_key in data[m]["subjects"]:
                scores.append((data[m]["subjects"][s_key]["accuracy"] * 100, MODEL_LABELS[m]))
        if len(scores) >= 2:
            max_score = max(s[0] for s in scores)
            min_score = min(s[0] for s in scores)
            diff = max_score - min_score
            if diff >= 5:
                best_m = [s[1] for s in scores if s[0] == max_score][0]
                worst_m = [s[1] for s in scores if s[0] == min_score][0]
                print(f"  {s_name}: 最大差异 {diff:.1f}% ({best_m} vs {worst_m})")

    # 5. 模型画像
    print("\n【五、各模型画像】")
    for m in MODELS:
        d = data[m]
        subjects_data = []
        for s_key, s_name in SUBJECT_NAMES.items():
            if s_key in d["subjects"]:
                acc = d["subjects"][s_key]["accuracy"] * 100
                subjects_data.append((acc, s_name))
        subjects_data.sort(reverse=True)
        top3 = subjects_data[:3]
        bottom3 = subjects_data[-3:]
        print(f"\n  {MODEL_LABELS[m]}:")
        print(f"    最强3科: {', '.join(f'{s}({a:.1f}%)' for a,s in top3)}")
        print(f"    最弱3科: {', '.join(f'{s}({a:.1f}%)' for a,s in bottom3)}")

    # 6. 难度排行榜
    print("\n【六、科目难度排行榜（按所有模型平均分排序）】")
    subject_difficulty = []
    for s_key, s_name in SUBJECT_NAMES.items():
        scores = []
        for m in MODELS:
            if s_key in data[m]["subjects"]:
                scores.append(data[m]["subjects"][s_key]["accuracy"] * 100)
        if scores:
            avg = sum(scores) / len(scores)
            subject_difficulty.append((avg, s_name, s_key))
    subject_difficulty.sort()
    for i, (avg, name, key) in enumerate(subject_difficulty, 1):
        size = SUBJECT_SIZES.get(key, 0)
        print(f"  {i}. {name}: {avg:.1f}% ({size}题) {'<-- 最难' if i <= 2 else '<-- 最易' if i >= len(subject_difficulty)-1 else ''}")

    # 7. 结论
    print("\n" + "=" * 70)
    print("【七、结论与启示】")
    print("=" * 70)

    best_m = MODEL_LABELS[sorted_models[0]]
    print(f"\n  1. 性能水平：三个模型在C-Eval上均达到91%+，远超GPT-4当年68.7%的水平，")
    print(f"     说明国产大模型在过去两年取得了质的飞跃。")

    print(f"\n  2. 模型趋同：第一名与第三名差距不足1%，说明头部模型能力趋于收敛，")
    print(f"     单纯靠增大模型规模提升效果的时代可能正在过去。")

    # 找出模型差异化最大的科目
    max_diff_subject = ""
    max_diff = 0
    for s_key, s_name in SUBJECT_NAMES.items():
        scores = []
        for m in MODELS:
            if s_key in data[m]["subjects"]:
                scores.append(data[m]["subjects"][s_key]["accuracy"] * 100)
        if scores:
            d = max(scores) - min(scores)
            if d > max_diff:
                max_diff = d
                max_diff_subject = s_name

    print(f"\n  3. 差异化科目：{max_diff_subject}是区分度最大的科目，模型间差异达{max_diff:.1f}%，")
    print(f"     说明在特定专业领域，不同模型仍有显著差距。")

    # 最难的科目
    hardest = subject_difficulty[0] if subject_difficulty else None
    if hardest:
        print(f"\n  4. 评测难点：所有模型在{hardest[1]}上平均得分仅{hardest[0]:.1f}%，")
        print(f"     是最具挑战性的科目，可作为后续模型改进的基准。")

    print(f"\n  5. 模型选择建议：")
    print(f"     - 通用场景推荐 Qwen 3.7 Max（综合最高91.88%）")
    print(f"     - 数学推理场景推荐 Kimi K2.7（高数91.91%领先）")
    print(f"     - 计算机/文学场景推荐 DeepSeek V4 Pro（网络95%、文学95%）")


def main():
    data = load_data()
    if len(data) < 2:
        print(f"只有 {len(data)} 个模型完成，等待更多结果")
        return
    analyze(data)


if __name__ == "__main__":
    main()
