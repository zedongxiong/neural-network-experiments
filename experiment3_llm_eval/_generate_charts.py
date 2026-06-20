# -*- coding: utf-8 -*-
"""
生成C-Eval评测对比图表
用法: python _generate_charts.py
"""
import json, os, sys
from pathlib import Path

try:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import matplotlib.font_manager as fm
    import numpy as np
    HAS_MPL = True
except ImportError:
    HAS_MPL = False
    print("警告: matplotlib 未安装，无法生成图表")
    print("请运行: pip install matplotlib numpy")

RESULTS_DIR = Path("E:\\vlm_eval\\results")
FIGURES_DIR = RESULTS_DIR / "figures"
FIGURES_DIR.mkdir(parents=True, exist_ok=True)

# 模型配置
MODELS = ["deepseek", "qwen", "kimi", "glm"]
MODEL_LABELS = {
    "deepseek": "DeepSeek V4 Pro",
    "qwen": "Qwen 3.7 Max",
    "glm": "GLM-5.2",
    "kimi": "Kimi K2.7",
}
MODEL_COLORS = {
    "deepseek": "#4A90D9",
    "qwen": "#E67E22",
    "glm": "#2ECC71",
    "kimi": "#9B59B6",
}

SUBJECTS = [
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


def load_results():
    """加载所有模型结果"""
    data = {}
    for m in MODELS:
        path = RESULTS_DIR / f"{m}_ceval_results.json"
        if path.exists():
            with open(path, "r", encoding="utf-8") as f:
                data[m] = json.load(f)
            print(f"  [OK] {m}: {data[m].get('total_correct',0)}/{data[m].get('total_questions',0)} = {data[m].get('overall_accuracy',0)*100:.2f}%")
        else:
            print(f"  [--] {m}: 无结果")
    return data


def find_cn_font():
    """查找中文字体"""
    font_candidates = [
        "C:\\Windows\\Fonts\\msyh.ttc",       # 微软雅黑
        "C:\\Windows\\Fonts\\simsun.ttc",      # 宋体
        "C:\\Windows\\Fonts\\simhei.ttf",      # 黑体
        "C:\\Windows\\Fonts\\SourceHanSansSC-Regular.otf",
        "/System/Library/Fonts/PingFang.ttc",
    ]
    for fp in font_candidates:
        if os.path.exists(fp):
            return fp
    # 尝试自动查找
    for f in fm.findSystemFonts():
        if "yahei" in f.lower() or "simsun" in f.lower():
            return f
    return None


def plot_overall_comparison(data):
    """柱状图：总体准确率对比"""
    models_done = [m for m in MODELS if m in data]
    if not models_done:
        return

    scores = [data[m]["overall_accuracy"] * 100 for m in models_done]
    labels = [MODEL_LABELS[m] for m in models_done]
    colors = [MODEL_COLORS[m] for m in models_done]

    fig, ax = plt.subplots(figsize=(8, 5))
    bars = ax.bar(labels, scores, color=colors, width=0.5, edgecolor="gray", linewidth=0.5)

    # 在柱子上标数值
    for bar, score in zip(bars, scores):
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.3,
                f"{score:.2f}%", ha="center", va="bottom", fontsize=11, fontweight="bold")

    ax.set_ylim(80, 100)
    ax.set_ylabel("准确率 (%)", fontsize=12)
    ax.set_title("C-Eval 总体准确率对比", fontsize=14, fontweight="bold")
    ax.axhline(y=90, color="gray", linestyle="--", alpha=0.3)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    fp = FIGURES_DIR / "overall_comparison.png"
    fig.savefig(fp, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"  [图] 总体对比: {fp}")


def plot_subject_radar(data):
    """雷达图：各科目准确率"""
    models_done = [m for m in MODELS if m in data]
    if not models_done:
        return

    categories = [name for _, name in SUBJECTS]
    N = len(categories)
    angles = np.linspace(0, 2 * np.pi, N, endpoint=False).tolist()
    angles += angles[:1]  # 闭合

    fig, ax = plt.subplots(figsize=(10, 10), subplot_kw=dict(polar=True))

    for m in models_done:
        scores = []
        for key, _ in SUBJECTS:
            if key in data[m]["subjects"]:
                scores.append(data[m]["subjects"][key]["accuracy"] * 100)
            else:
                scores.append(0)
        scores += scores[:1]
        ax.plot(angles, scores, "o-", linewidth=2, label=MODEL_LABELS[m], color=MODEL_COLORS[m])
        ax.fill(angles, scores, alpha=0.05, color=MODEL_COLORS[m])

    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(categories, fontsize=9)
    ax.set_ylim(60, 100)
    ax.set_yticks([60, 70, 80, 90, 100])
    ax.set_yticklabels(["60%", "70%", "80%", "90%", "100%"], fontsize=8, color="gray")
    ax.set_title("C-Eval 各科目准确率雷达图", fontsize=14, fontweight="bold", pad=20)
    ax.legend(loc="upper right", bbox_to_anchor=(1.3, 1.1))

    fp = FIGURES_DIR / "subject_radar.png"
    fig.savefig(fp, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"  [图] 雷达图: {fp}")


def plot_subject_bar(data):
    """分组柱状图：各科目详细对比"""
    models_done = [m for m in MODELS if m in data]
    if not models_done:
        return

    n_subjects = len(SUBJECTS)
    n_models = len(models_done)
    x = np.arange(n_subjects)
    width = 0.8 / n_models

    fig, ax = plt.subplots(figsize=(16, 6))

    for i, m in enumerate(models_done):
        scores = []
        for key, _ in SUBJECTS:
            if key in data[m]["subjects"]:
                scores.append(data[m]["subjects"][key]["accuracy"] * 100)
            else:
                scores.append(0)
        offset = (i - (n_models - 1) / 2) * width
        bars = ax.bar(x + offset, scores, width, label=MODEL_LABELS[m], color=MODEL_COLORS[m])

    ax.set_xticks(x)
    ax.set_xticklabels([name for _, name in SUBJECTS], fontsize=9, rotation=30, ha="right")
    ax.set_ylabel("准确率 (%)", fontsize=12)
    ax.set_title("C-Eval 各科目准确率对比", fontsize=14, fontweight="bold")
    ax.set_ylim(60, 100)
    ax.axhline(y=90, color="gray", linestyle="--", alpha=0.3)
    ax.legend(fontsize=10, loc="lower right")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    fp = FIGURES_DIR / "subject_comparison.png"
    fig.savefig(fp, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"  [图] 科目对比: {fp}")


def print_table(data):
    """打印文本格式的对比表格"""
    models_done = [m for m in MODELS if m in data]
    if not models_done:
        print("没有数据")
        return

    # 表头
    header = f"{'科目':<12}"
    for m in models_done:
        header += f"  {MODEL_LABELS[m]:>14}"
    print(header)
    print("=" * len(header))

    # 各科
    for key, name in SUBJECTS:
        row = f"{name:<12}"
        for m in models_done:
            if key in data[m]["subjects"]:
                acc = data[m]["subjects"][key]["accuracy"] * 100
                row += f"  {acc:>13.2f}%"
            else:
                row += f"  {'N/A':>14}"
        print(row)

    print("=" * len(header))

    # 总体
    row = f"{'总体':<12}"
    for m in models_done:
        acc = data[m]["overall_accuracy"] * 100
        row += f"  {acc:>13.2f}%"
    print(row)

    # 排名
    print(f"\n排名:")
    sorted_models = sorted(models_done, key=lambda m: data[m]["overall_accuracy"], reverse=True)
    for i, m in enumerate(sorted_models, 1):
        d = data[m]
        print(f"  {i}. {MODEL_LABELS[m]}: {d['overall_accuracy']*100:.2f}% ({d['total_correct']}/{d['total_questions']})")


def main():
    print("加载结果...")
    data = load_results()

    if not data:
        print("没有可用结果")
        return

    print("\n" + "=" * 60)
    print_table(data)

    if HAS_MPL:
        # 设置中文字体
        cn_font = find_cn_font()
        if cn_font:
            font_prop = fm.FontProperties(fname=cn_font)
            plt.rcParams["font.family"] = font_prop.get_name()
            plt.rcParams["axes.unicode_minus"] = False
            print(f"\n使用字体: {cn_font}")
        else:
            print("\n[警告] 未找到中文字体，图表中的中文可能显示为方框")

        print("\n生成图表...")
        plot_overall_comparison(data)
        plot_subject_radar(data)
        plot_subject_bar(data)
        print(f"\n图表已保存至: {FIGURES_DIR}")
    else:
        print("\n[提示] 安装 matplotlib 后可生成图表: pip install matplotlib numpy")


if __name__ == "__main__":
    main()