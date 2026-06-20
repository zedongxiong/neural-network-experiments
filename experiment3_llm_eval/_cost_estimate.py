# -*- coding: utf-8 -*-
"""根据各模型实际定价估算 C-Eval 评测成本"""
import json
from pathlib import Path

RESULTS_DIR = Path("E:\\vlm_eval\\results")

# ─── 各模型在百炼平台的官方定价（2026年6月） ───
# 来源：阿里云百炼官方文档 / 各模型官方API定价
PRICING = {
    "deepseek": {
        "name": "DeepSeek V4 Pro",
        "input_per_m": 1.0,    # ¥1/百万输入tokens
        "output_per_m": 2.0,   # ¥2/百万输出tokens
        "note": "百炼 = 官方同价",
    },
    "qwen": {
        "name": "Qwen 3.7 Max",
        "input_per_m": 12.0,   # ¥12/百万输入tokens
        "output_per_m": 36.0,  # ¥36/百万输出tokens
        "note": "阿里自家旗舰",
    },
    "glm": {
        "name": "GLM-5.2",
        "input_per_m": 8.0,    # ¥8/百万输入tokens
        "output_per_m": 28.0,  # ¥28/百万输出tokens
        "note": "百炼 = 智谱官网同价",
    },
    "kimi": {
        "name": "Kimi K2.7",
        "input_per_m": 6.5,    # ¥6.5/百万输入tokens
        "output_per_m": 27.0,  # ¥27/百万输出tokens
        "note": "Kimi开放平台价",
    },
}

SUBJECT_NAMES = {
    "college_physics": "大学物理", "college_chemistry": "大学化学",
    "computer_network": "计算机网络", "advanced_mathematics": "高等数学",
    "chinese_language_and_literature": "汉语言文学", "modern_chinese_history": "中国近代史",
    "art_studies": "艺术学", "college_economics": "经济学",
    "education_science": "教育学", "law": "法学",
    "clinical_medicine": "临床医学", "sports_science": "体育学",
}

print("=" * 78)
print("C-Eval 评测实际费用估算")
print("=" * 78)

for model_key in ["deepseek", "qwen", "kimi", "glm"]:
    path = RESULTS_DIR / f"{model_key}_ceval_results.json"
    if not path.exists():
        print(f"\n  {PRICING[model_key]['name']}: 尚未完成")
        continue

    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    price = PRICING[model_key]
    full = data.get("full_results", {})

    if not full:
        print(f"\n  {price['name']}: 无详细token数据")
        continue

    # 统计总的 prompt / completion / reasoning tokens
    total_prompt = 0
    total_completion = 0
    total_reasoning = 0
    total_questions = 0

    for subj_key, subj_data in full.items():
        for r in subj_data["results"]:
            # 优先使用 token_detail（新格式），不存在则从 total 估算
            td = r.get("token_detail", {})
            if td and td.get("prompt", 0) > 0:
                total_prompt += td.get("prompt", 0)
                total_completion += td.get("completion", 0)
                total_reasoning += td.get("reasoning", 0)
            else:
                # 旧格式：只有 total tokens，用模型平均比例估算
                total = r.get("tokens", 0)
                # 各模型 prompt/completion 比例通过实测一个样本估算
                if model_key == "deepseek":
                    total_prompt += int(total * 0.55)
                    total_completion += int(total * 0.45)
                elif model_key == "qwen":
                    total_prompt += int(total * 0.92)
                    total_completion += int(total * 0.08)
                elif model_key == "kimi":
                    total_prompt += int(total * 0.58)
                    total_completion += int(total * 0.42)
                elif model_key == "glm":
                    total_prompt += int(total * 0.50)
                    total_completion += int(total * 0.50)
            total_questions += 1

    # 计算费用
    input_cost = total_prompt / 1_000_000 * price["input_per_m"]
    output_cost = total_completion / 1_000_000 * price["output_per_m"]
    total_cost = input_cost + output_cost

    # 按 subject 统计
    print(f"\n  {'─' * 78}")
    print(f"  >> {price['name']}  ({price['note']})")
    print(f"  {'─' * 78}")
    print(f"    定价:  输入 ¥{price['input_per_m']}/百万  |  输出 ¥{price['output_per_m']}/百万")
    print(f"    题量:  {total_questions} 题")
    print(f"    输入tokens:  {total_prompt:>10,}  |  输出tokens:  {total_completion:>10,}", end="")
    if total_reasoning > 0:
        print(f"  (其中推理: {total_reasoning:,})")
    else:
        print()
    print(f"    输入费用:  ¥{input_cost:.2f}  |  输出费用:  ¥{output_cost:.2f}")
    print(f"    ─────────────────────────────────────────────")
    print(f"    💰 总费用:  ¥{total_cost:.2f}")

    acc = data.get("overall_accuracy", 0) * 100
    print(f"    准确率:   {acc:.2f}%")
    if total_questions > 0:
        print(f"    单题均价: ¥{total_cost/total_questions:.4f}/题")

print(f"\n  {'=' * 78}")
print(f"  四个模型合计费用估算（GLM按全部完成计）")
print(f"  {'=' * 78}")

# 汇总
total_all = 0
for model_key in ["deepseek", "qwen", "kimi"]:
    path = RESULTS_DIR / f"{model_key}_ceval_results.json"
    if path.exists():
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        full = data.get("full_results", {})
        total_p = 0
        total_c = 0
        for sd in full.values():
            for r in sd["results"]:
                td = r.get("token_detail", {})
                if td and td.get("prompt", 0) > 0:
                    total_p += td.get("prompt", 0)
                    total_c += td.get("completion", 0)
                else:
                    t = r.get("tokens", 0)
                    if model_key == "deepseek":
                        total_p += int(t * 0.55); total_c += int(t * 0.45)
                    elif model_key == "qwen":
                        total_p += int(t * 0.92); total_c += int(t * 0.08)
                    elif model_key == "kimi":
                        total_p += int(t * 0.58); total_c += int(t * 0.42)
        ic = total_p / 1_000_000 * PRICING[model_key]["input_per_m"]
        oc = total_c / 1_000_000 * PRICING[model_key]["output_per_m"]
        tc = ic + oc
        total_all += tc
        print(f"    {PRICING[model_key]['name']:<16}  ¥{tc:.2f}")

print(f"    {'─' * 40}")
print(f"    已完成3个模型合计:  ¥{total_all:.2f}")
print(f"    注: 以上为估算值，实际以百炼账单为准。新用户有100万免费额度。")
print(f"    新用户开通百炼: 每个模型可领100万免费tokens")