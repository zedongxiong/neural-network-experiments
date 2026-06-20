# -*- coding: utf-8 -*-
"""统计各模型 token 消耗"""
import json, os
from pathlib import Path

RESULTS_DIR = Path("E:\\vlm_eval\\results")

MODELS = ["deepseek", "qwen", "kimi", "glm"]
MODEL_LABELS = {
    "deepseek": "DeepSeek V4 Pro",
    "qwen": "Qwen 3.7 Max",
    "glm": "GLM-5.2",
    "kimi": "Kimi K2.7",
}

SUBJECT_NAMES = {
    "college_physics": "大学物理", "college_chemistry": "大学化学",
    "computer_network": "计算机网络", "advanced_mathematics": "高等数学",
    "chinese_language_and_literature": "汉语言文学", "modern_chinese_history": "中国近代史",
    "art_studies": "艺术学", "college_economics": "经济学",
    "education_science": "教育学", "law": "法学",
    "clinical_medicine": "临床医学", "sports_science": "体育学",
}

print("=" * 80)
print("C-Eval 评测 Token 消耗统计")
print("=" * 80)

for m in MODELS:
    path = RESULTS_DIR / f"{m}_ceval_results.json"
    if not path.exists():
        print(f"\n  {MODEL_LABELS[m]}: 尚未完成或结果不存在")
        continue

    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    full_results = data.get("full_results", {})
    if not full_results:
        print(f"\n  {MODEL_LABELS[m]}: 无详细 token 数据")
        continue

    total_tokens = 0
    total_time = 0
    total_q = 0
    subject_stats = []

    for subj_key, subj_data in full_results.items():
        subj_tokens = sum(r.get("tokens", 0) for r in subj_data["results"])
        subj_time = sum(r.get("response_time", 0) for r in subj_data["results"])
        subj_q = len(subj_data["results"])
        subj_name = SUBJECT_NAMES.get(subj_key, subj_key)

        total_tokens += subj_tokens
        total_time += subj_time
        total_q += subj_q
        subject_stats.append((subj_name, subj_q, subj_tokens, subj_time))

    print(f"\n  {MODEL_LABELS[m]} ({data.get('model_id', '?')}):")
    print(f"  {'─' * 60}")

    for name, q, tokens, secs in subject_stats:
        avg_t = tokens / q if q > 0 else 0
        avg_s = secs / q if q > 0 else 0
        print(f"    {name:<12}  {q:>3}题  tokens: {tokens:>8,}  (均 {avg_t:>7.0f}/题)  耗时: {secs:>7.1f}s (均 {avg_s:>5.1f}s/题)")

    print(f"  {'─' * 60}")
    avg_t = total_tokens / total_q if total_q > 0 else 0
    avg_s = total_time / total_q if total_q > 0 else 0
    cost = total_tokens * 0.000002  # 假设 2元/百万token
    print(f"    合计           {total_q:>3}题  tokens: {total_tokens:>8,}  (均 {avg_t:>7.0f}/题)  耗时: {total_time:>7.1f}s (均 {avg_s:>5.1f}s/题)")
    usd = total_tokens * 0.000002
print(f"    ≈ 费用估算: {usd:.2f}元（按 2元/百万token 计）")
print(f"    ≈ 其中推理模型含 reasoning_tokens（不额外收费，但占用 max_tokens）")

print("\n" + "=" * 80)
print("注：tokens 统计包含 prompt + completion + reasoning_tokens")
print("    实际费用以 DashScope 账单为准")
print("=" * 80)
