# -*- coding: utf-8 -*-
"""
C-Eval 标准评测循环
用法: python run_eval.py --model deepseek --subjects college_physics
"""
import os, sys, json, time, re, argparse
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE / "scripts"))
os.environ["HF_HUB_DISABLE_SYMLINKS_WARNING"] = "1"

from llm_client import LLMClient

DATA_DIR = BASE / "data" / "ceval"
RESULTS_DIR = BASE / "results"
RESULTS_DIR.mkdir(parents=True, exist_ok=True)

SUBJECT_NAMES = {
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


def format_example(item, include_answer=True):
    text = f"问题：{item['question']}\n"
    text += f"A. {item['A']}\n"
    text += f"B. {item['B']}\n"
    text += f"C. {item['C']}\n"
    text += f"D. {item['D']}\n"
    if include_answer:
        text += f"答案：{item['answer']}\n"
    else:
        text += "答案："
    return text


def build_prompt(subject_name, dev_examples, test_item):
    prompt = f"以下是中国关于{subject_name}考试的单项选择题，请选出其中的正确答案。\n\n"
    for ex in dev_examples:
        prompt += format_example(ex, include_answer=True) + "\n"
    prompt += format_example(test_item, include_answer=False)
    prompt += "\n请直接输出答案字母（A/B/C/D）。"
    return prompt


def extract_answer(text):
    """从模型输出中提取答案字母，取最后一次出现的匹配"""
    text = text.strip().upper()
    if text in ("A", "B", "C", "D"):
        return text
    matches = []
    for m in re.finditer(r"答案[：:]\s*([A-D])", text):
        matches.append(m.group(1))
    for m in re.finditer(r"[因故所][此而]?选\s*([A-D])", text):
        matches.append(m.group(1))
    for m in re.finditer(r"正确的是\s*([A-D])", text):
        matches.append(m.group(1))
    for m in re.finditer(r"正确选项是\s*([A-D])", text):
        matches.append(m.group(1))
    for m in re.finditer(r"\b([A-D])\b", text):
        matches.append(m.group(1))
    return matches[-1] if matches else "EXTRACT_FAILED"


def load_subject_data(subj_key):
    test_path = DATA_DIR / subj_key / "test.json"
    dev_path = DATA_DIR / subj_key / "dev.json"
    if not test_path.exists() or not dev_path.exists():
        return None, None
    with open(test_path, "r", encoding="utf-8") as f:
        test_data = json.load(f)
    with open(dev_path, "r", encoding="utf-8") as f:
        dev_data = json.load(f)
    return test_data, dev_data


def evaluate_subject(client, subj_key, subject_name):
    test_data, dev_data = load_subject_data(subj_key)
    if test_data is None:
        print(f"  [skip] {subj_key}: no data")
        return None

    total = len(test_data)
    correct = 0
    results = []

    print(f"\n  {subject_name} ({subj_key}) — {total}题")

    for i, item in enumerate(test_data):
        prompt = build_prompt(subject_name, dev_data[:5], item)
        result = client.predict(
            messages=[{"role": "user", "content": prompt}],
            max_tokens=client.max_tokens,
            temperature=0,
        )
        raw = result.get("text", "")
        predicted = extract_answer(raw)
        true_answer = item["answer"]
        is_correct = predicted == true_answer
        if is_correct:
            correct += 1

        results.append({
            "id": item["id"],
            "true_answer": true_answer,
            "predicted": predicted,
            "is_correct": is_correct,
            "response_time": result.get("response_time", 0),
            "tokens": result.get("token_usage", {}).get("total", 0),
        })

        if (i + 1) % 50 == 0:
            print(f"    [{i+1}/{total}] acc={correct/(i+1):.1%}")

    accuracy = correct / total if total > 0 else 0
    print(f"    [{subject_name}] Accuracy: {accuracy:.2%} ({correct}/{total})")
    return {
        "subject": subj_key,
        "subject_name": subject_name,
        "accuracy": accuracy,
        "correct": correct,
        "total": total,
        "results": results,
    }


def _save_interim(model_name, model_id, all_results, subject_names):
    """保存中间结果（每科结束后调用）"""
    if not all_results:
        return
    total_correct = sum(r["correct"] for r in all_results.values())
    total_q = sum(r["total"] for r in all_results.values())
    summary = {
        "model": model_name,
        "model_id": model_id,
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "overall_accuracy": total_correct / total_q if total_q > 0 else 0,
        "total_correct": total_correct,
        "total_questions": total_q,
        "subjects": {k: {"name": v["subject_name"], "accuracy": v["accuracy"], "correct": v["correct"], "total": v["total"]} for k, v in all_results.items()},
        "full_results": all_results,
    }
    output_path = RESULTS_DIR / f"{model_name}_ceval_results.json"
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)
    completed = list(all_results.keys())
    print(f"  [interim] saved {len(completed)}/{len(subject_names)} subjects ({total_correct}/{total_q} = {total_correct/total_q:.2%})")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", default="deepseek")
    parser.add_argument("--subjects", default="")
    args = parser.parse_args()

    subjects = [(s, SUBJECT_NAMES.get(s, s)) for s in args.subjects.split(",")] if args.subjects else list(SUBJECT_NAMES.items())

    print(f"C-Eval — {args.model}, {len(subjects)} subjects\n")
    client = LLMClient(args.model)
    print(f"  model={client.model_id}, endpoint={client.base_url}\n")

    # 断点续跑：加载已有结果
    all_results = {}
    resume_path = RESULTS_DIR / f"{args.model}_ceval_results.json"
    if resume_path.exists():
        try:
            with open(resume_path, "r", encoding="utf-8") as f:
                existing = json.load(f)
            if existing.get("full_results"):
                all_results = existing["full_results"]
                print(f"  [resume] 已有 {len(all_results)} 科结果，跳过已完成的科目")
        except:
            pass

    for subj_key, subj_name in subjects:
        if subj_key in all_results:
            print(f"  [skip] {subj_name} 已完成，跳过")
            continue
        r = evaluate_subject(client, subj_key, subj_name)
        if r:
            all_results[subj_key] = r
        # 每科结束后保存中间结果（防崩溃）
        _save_interim(args.model, client.model_id, all_results, SUBJECT_NAMES)

    print(f"\n{'='*50}")
    print("Summary")
    total_correct = sum(r["correct"] for r in all_results.values())
    total_q = sum(r["total"] for r in all_results.values())
    for r in all_results.values():
        print(f"  {r['subject_name']}: {r['accuracy']:.2%}")
    print(f"  OVERALL: {total_correct}/{total_q} = {total_correct/total_q:.2%}")

    summary = {
        "model": args.model,
        "model_id": client.model_id,
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "overall_accuracy": total_correct / total_q,
        "total_correct": total_correct,
        "total_questions": total_q,
        "subjects": {k: {"name": v["subject_name"], "accuracy": v["accuracy"], "correct": v["correct"], "total": v["total"]} for k, v in all_results.items()},
        "full_results": all_results,
    }
    output_path = RESULTS_DIR / f"{args.model}_ceval_results.json"
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)
    print(f"\nSaved: {output_path}")


if __name__ == "__main__":
    main()