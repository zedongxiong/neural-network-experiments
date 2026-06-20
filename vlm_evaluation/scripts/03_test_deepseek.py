"""
DeepSeek 评测预测试脚本
用20条测试样本验证流程是否能跑通
"""
import json, sys, time
from pathlib import Path

# 获取项目根目录（兼容直接运行和exec方式）
try:
    BASE = Path(__file__).resolve().parent.parent
except NameError:
    BASE = Path(sys.argv[0]).resolve().parent.parent if sys.argv[0] else Path.cwd()

SCRIPTS_DIR = BASE / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from llm_client import LLMClient

# ===== 加载测试样本 =====
SAMPLES_PATH = BASE / "data" / "test_samples.json"
with open(SAMPLES_PATH, "r", encoding="utf-8") as f:
    SAMPLES = json.load(f)

# ===== Prompt模板（从config读取） =====
import yaml
with open(BASE / "config" / "prompts.yaml", "r", encoding="utf-8") as f:
    PROMPTS = yaml.safe_load(f)

# ===== 类别列表（用于解析校验） =====
VALID_LABELS = ["民生故事", "文化", "娱乐", "体育", "财经", "房产", "汽车",
                "教育", "科技", "军事", "旅游", "国际", "证券", "农业", "游戏"]


def parse_label(raw_text: str) -> str:
    """从模型输出中解析类别名称"""
    text = raw_text.strip()

    # 1. 直接匹配
    if text in VALID_LABELS:
        return text

    # 2. 包含匹配
    for label in VALID_LABELS:
        if label in text:
            return label

    # 3. 去除"类别:"前缀
    for prefix in ["类别：", "类别:", "分类：", "分类:", "label：", "label:"]:
        if text.startswith(prefix):
            candidate = text[len(prefix):].strip()
            if candidate in VALID_LABELS:
                return candidate

    # 4. JSON格式
    try:
        parsed = json.loads(text)
        for key in ["label", "category", "类别", "分类"]:
            if key in parsed and parsed[key] in VALID_LABELS:
                return parsed[key]
    except:
        pass

    # 5. 代码块
    cleaned = text.replace("```json", "").replace("```", "").strip()
    if cleaned in VALID_LABELS:
        return cleaned

    # 6. 从CoT输出中提取最后一行
    lines = text.strip().split("\n")
    for line in reversed(lines):
        line = line.strip()
        for prefix in ["类别：", "类别:", "分类：", "分类:", "label:", "label："]:
            if prefix in line:
                candidate = line.split(prefix)[-1].strip()
                if candidate in VALID_LABELS:
                    return candidate
        if line in VALID_LABELS:
            return line

    return "PARSE_FAILED"


def run_test(client: LLMClient, strategy: str, samples: list) -> dict:
    """用指定策略跑一组测试"""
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

        res_entry = {
            "id": sample["id"],
            "sentence": sample["sentence"],
            "true_label": true_label,
            "predicted": predicted,
            "raw_output": result.get("text", ""),
            "is_correct": is_correct,
            "response_time": result.get("response_time", 0),
            "token_usage": result.get("token_usage", {}),
            "success": result.get("success", False),
            "error": result.get("error", None),
        }
        results.append(res_entry)

        emoji = "✅" if is_correct else "❌"
        time_str = f"{result.get('response_time', 0):.2f}s"
        print(f" {emoji} 预测={predicted} 真实={true_label} ({time_str})")

        # 速率控制（已在client中处理，这里再加一层保险）
        time.sleep(0.2)

    accuracy = correct / total if total > 0 else 0
    print(f"\n  策略 {strategy} 准确率: {accuracy:.1%} ({correct}/{total})")

    return {
        "strategy": strategy,
        "accuracy": accuracy,
        "correct": correct,
        "total": total,
        "results": results,
    }


def main():
    print("=" * 60)
    print("DeepSeek TNEWS 评测预测试")
    print("=" * 60)

    # 初始化客户端
    print("\n[初始化] DeepSeek 客户端...")
    client = LLMClient("deepseek")
    print(f"  模型: {client.model_id}")
    print(f"  端点: {client.base_url}")

    # 运行3种策略
    outputs = {}
    for strategy in ["strategy_a", "strategy_b", "strategy_c"]:
        output = run_test(client, strategy, SAMPLES)
        outputs[strategy] = output

    # 汇总
    print(f"\n{'='*60}")
    print("汇总结果")
    print(f"{'='*60}")
    best_strategy = max(outputs, key=lambda s: outputs[s]["accuracy"])
    for strategy, output in outputs.items():
        marker = " ★最佳" if strategy == best_strategy else ""
        print(f"  {strategy}: {output['accuracy']:.1%} ({output['correct']}/{output['total']}){marker}")

    # 保存结果
    summary = {
        "model": "deepseek",
        "model_id": client.model_id,
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "total_samples": len(SAMPLES),
        "best_strategy": best_strategy,
        "strategies": {s: {"accuracy": o["accuracy"], "correct": o["correct"], "total": o["total"]}
                       for s, o in outputs.items()},
        "full_results": outputs,
    }

    results_dir = BASE / "results"
    results_dir.mkdir(parents=True, exist_ok=True)
    output_path = results_dir / "deepseek_test_results.json"
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)
    print(f"\n结果已保存: {output_path}")


if __name__ == "__main__":
    main()