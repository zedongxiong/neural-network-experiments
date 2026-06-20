# -*- coding: utf-8 -*-
"""入口脚本：从项目根目录运行，避免中文路径问题"""
import sys, os
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE / "scripts"))

# 加载 .env
env_path = BASE / ".env"
if env_path.exists():
    with open(env_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                k, v = k.strip(), v.strip().strip("\"'")
                if k and v and not os.environ.get(k):
                    os.environ[k] = v

print(f"DEEPSEEK_API_KEY 已设置: {'是' if os.environ.get('DEEPSEEK_API_KEY') else '否'}")
print(f"当前目录: {BASE}")
print(f"脚本目录: {BASE / 'scripts'}")

# 设置 BASE 环境变量，让测试脚本能找到根目录
os.environ["VLM_EVAL_BASE"] = str(BASE)

# 导入并运行
import json, yaml, time
from llm_client import LLMClient

# ===== 加载测试样本 =====
SAMPLES_PATH = BASE / "data" / "test_samples.json"
with open(SAMPLES_PATH, "r", encoding="utf-8") as f:
    SAMPLES = json.load(f)

# ===== Prompt模板 =====
with open(BASE / "config" / "prompts.yaml", "r", encoding="utf-8") as f:
    PROMPTS = yaml.safe_load(f)

# ===== 类别列表 =====
VALID_LABELS = ["民生故事", "文化", "娱乐", "体育", "财经", "房产", "汽车",
                "教育", "科技", "军事", "旅游", "国际", "证券", "农业", "游戏"]


def parse_label(raw_text):
    text = raw_text.strip()
    if text in VALID_LABELS:
        return text
    for label in VALID_LABELS:
        if label in text:
            return label
    for prefix in ["类别：", "类别:", "分类：", "分类:", "label：", "label:"]:
        if text.startswith(prefix):
            candidate = text[len(prefix):].strip()
            if candidate in VALID_LABELS:
                return candidate
    try:
        parsed = json.loads(text)
        for key in ["label", "category", "类别", "分类"]:
            if key in parsed and parsed[key] in VALID_LABELS:
                return parsed[key]
    except:
        pass
    lines = text.strip().split("\n")
    for line in reversed(lines):
        line = line.strip()
        for prefix in ["类别：", "类别:", "分类：", "分类:"]:
            if prefix in line:
                candidate = line.split(prefix)[-1].strip()
                if candidate in VALID_LABELS:
                    return candidate
        if line in VALID_LABELS:
            return line
    return "PARSE_FAILED"


def run_test(client, strategy, samples):
    prompt_template = PROMPTS[strategy]
    results = []
    correct = 0
    total = len(samples)
    print(f"\n{'='*60}")
    print(f"策略: {strategy}")
    print(f"{'='*60}")

    for i, sample in enumerate(samples):
        print(f"  [{i+1}/{total}] {sample['sentence'][:30]}...", end="", flush=True)
        result = client.classify(sample["sentence"], prompt_template)
        predicted = parse_label(result.get("text", ""))
        true_label = sample["label_name"]
        is_correct = predicted == true_label
        if is_correct:
            correct += 1
        emoji = "✅" if is_correct else "❌"
        time_str = f"{result.get('response_time', 0):.2f}s"
        print(f" {emoji} 预测={predicted} 真实={true_label} ({time_str})")
        time.sleep(0.2)

    accuracy = correct / total if total > 0 else 0
    print(f"\n  策略 {strategy} 准确率: {accuracy:.1%} ({correct}/{total})")
    return {"strategy": strategy, "accuracy": accuracy, "correct": correct, "total": total, "results": results}


def main():
    print("=" * 60)
    print("DeepSeek V4 Pro TNEWS 评测预测试")
    print("=" * 60)

    print("\n[初始化] DeepSeek 客户端...")
    client = LLMClient("deepseek")
    print(f"  模型: {client.model_id}")
    print(f"  端点: {client.base_url}")

    outputs = {}
    for strategy in ["strategy_a", "strategy_b", "strategy_c"]:
        output = run_test(client, strategy, SAMPLES)
        outputs[strategy] = output

    print(f"\n{'='*60}")
    print("汇总结果")
    print(f"{'='*60}")
    best_strategy = max(outputs, key=lambda s: outputs[s]["accuracy"])
    for strategy, output in outputs.items():
        marker = " ★最佳" if strategy == best_strategy else ""
        print(f"  {strategy}: {output['accuracy']:.1%} ({output['correct']}/{output['total']}){marker}")

    summary = {
        "model": "deepseek",
        "model_id": client.model_id,
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "total_samples": len(SAMPLES),
        "best_strategy": best_strategy,
        "strategies": {s: {"accuracy": o["accuracy"], "correct": o["correct"], "total": o["total"]}
                       for s, o in outputs.items()},
    }
    results_dir = BASE / "results"
    results_dir.mkdir(parents=True, exist_ok=True)
    with open(results_dir / "deepseek_test_results.json", "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)
    print(f"\n结果已保存: results/deepseek_test_results.json")


if __name__ == "__main__":
    main()