# 实验2双论文并行复现计划

> **For agentic workers:** 使用 Workflow + 并行 Agent 分两路同时推进 RF-DETR 和 SSP 的复现。

**Goal:** 在 `experiment2_rfdetr/` 和 `experiment2_ssp/` 下分别完成 RF-DETR Nano（ICLR 2026）和 SSP（Pattern Recognition 2026）两篇论文的代码复现、结果可视化及实验报告（各8+页）。

**Architecture:** 两路并行互不依赖，共享香蕉数据集转换工具（YOLO↔COCO）。RF-DETR 侧重 DETR + NAS 架构在水平目标检测上的应用，SSP 侧重点监督旋转目标检测。两路各自完成训练/推理→可视化→报告生成。

**Tech Stack:** Python 3.10, PyTorch 2.6, CUDA 12.4, RTX 4050 6GB
- RF-DETR: `rfdetr` pip 包, supervision, COCO 格式数据
- SSP: MMRotate, DOTA 子集, 点监督伪标签

---

## 目录结构

```
experiment2_rfdetr/
├── papers/                    # RF-DETR论文PDF+文本
├── scripts/
│   ├── convert_to_coco.py     # 香蕉→COCO格式转换
│   ├── download_weights.py    # 下载预训练权重
│   ├── run_inference.py       # 推理+可视化
│   ├── train_rfdetr.py        # 微调训练
│   └── generate_report.py     # 从模板生成报告
├── results/
│   └── test_images/           # 推理结果图
└── report/                    # 最终报告.docx

experiment2_ssp/
├── papers/                    # SSP论文PDF+文本
├── ssp_code/                  # 从GitHub克隆的源码
├── data/                      # DOTA子集
├── scripts/
│   ├── setup_env.py           # 环境配置
│   ├── download_dota.py       # 下载DOTA子集
│   ├── run_ssp.py             # 运行SSP+推理
│   └── generate_report.py     # 生成报告
├── results/
└── report/
```

---

## 阶段0：环境准备（并行启动）

### Task 0.1: 后台下载 RF-DETR 权重

- **脚本:** `experiment2_rfdetr/scripts/download_weights.py`
- **内容:** 使用 Python requests 从 Google Cloud Storage 下载 349MB 权重到 `~/.roboflow/models/rf-detr-nano.pth`
- **预计时间:** ~30-60 分钟（后台运行）
- **关键:** 用 `stream=True` 显示下载进度

### Task 0.2: 下载/克隆 SSP 代码

- **来源:** `https://github.com/antxinyuan/ssp`
- **方法:** 从 GitHub 下载 zip 或使用 requests 拉取
- **替代:** 若 git clone 被阻止，用 `gh repo clone` 或直接下载 zip

### Task 0.3: 安装依赖

- RF-DETR: `pip install rfdetr supervision` (已完成)
- SSP: `pip install mmrotate mmcv` (可能较复杂)

---

## 阶段1：数据准备（两路并行）

### Task 1.1: 香蕉数据→COCO格式（RF-DETR用）

- **输入:** `experiment1_yolo_detection/dataset/` (YOLO格式)
- **输出:** `experiment2_rfdetr/dataset/` (COCO格式)
- **工具:** supervision 的 `DetectionDataset.from_yolo()` + `.as_coco()`
- **COCO JSON 结构:**
  ```json
  {
    "images": [{"id": 1, "file_name": "xxx.jpg", "width": 256, "height": 256}],
    "categories": [{"id": 0, "name": "banana"}],
    "annotations": [{"id": 1, "image_id": 1, "category_id": 0,
                     "bbox": [xmin, ymin, w, h], "area": w*h, "iscrowd": 0}]
  }
  ```

### Task 1.2: 下载 DOTA-v1.0 子集（SSP用）

- 只下载 DOTA 子集（如只保留 ship/plane/harbor 等 3-5 类）
- 或使用预计算伪标签 (HuggingFace)

---

## 阶段2：推理与训练

### Task 2.1: RF-DETR 预训练模型推理

1. 加载 `RFDETRNano.from_checkpoint("rf-detr-nano.pth")`
2. 对香蕉验证集100张图跑 `model.predict()`
3. 与 YOLOv8 结果对比（mAP, 可视化）

### Task 2.2: RF-DETR 微调训练（可选）

- 在香蕉 COCO 数据集上 fine-tune
- `model.train(dataset_dir=..., epochs=50, batch_size=4, grad_accum_steps=4)`
- 对比微调前后的检测效果

### Task 2.3: SSP 运行

- 如果用 mmrotate 跑通，在 DOTA 子集上推理
- 展示旋转检测框效果图
- 关键指标：mAP

---

## 阶段3：报告生成（两路各8+页）

### 报告结构
```
一、问题及背景简述
    任务定义 + 现实意义
二、方法原理（重点）
    RF-DETR: DETR架构 + NAS搜索 + 权重共享 + DINOv2骨干
    SSP:    点监督弱监督学习 + 空间分区 + 语义解耦
三、主要方法
    实验环境 + 数据集 + 数据预处理 + 模型配置与训练
四、实验结果与分析
    定量指标 + 可视化 + 与YOLOv8对比/SSP基线对比
五、总结
```

---

## 执行顺序

```
时间线:
├─ [后台并行]
│  ├─ 0.1 RF-DETR权重下载 ─────────────────────────── (~30-60min)
│  └─ 0.2 SSP代码获取 → 环境安装 → DOTA下载 ──── (~20min)
├─ [前台串行]
│  ├─ 1.1 香蕉→COCO转换 ──── 5min
│  ├─ 2.1 RF-DETR推理 ─────── 5min（等权重下载完才能做）
│  ├─ 2.2 RF-DETR微调 ─────── 15min
│  ├─ 2.3 SSP推理 ────────────（等SSP环境配好）
│  ├─ 两路可视化结果 ───────── 10min
│  └─ 两路报告生成 ────────── 20min
```

## 回退方案

若 SSP 无法跑通（mmrotate 环境冲突 / DOTA 下载太慢 / 代码不完整）：
- 改为在 RF-DETR 报告中做更多实验（不同输入尺寸、不同 epoch、与 YOLOv8 详细对比）
- SSP 部分用论文原文分析 + 伪代码解释代替实际运行结果
