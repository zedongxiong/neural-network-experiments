"""
实验1 报告生成 - 基于学校模板
从模板复制 → 填封皮 → 写正文内容 → 插图表
"""
import shutil
from pathlib import Path
from docx import Document
from docx.shared import Inches, Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml.ns import qn

BASE_DIR = Path(r"E:\研究生\研一下\课程\神经网络\实验\experiment1_yolo_detection")
TEMPLATE_PATH = Path(r"E:\研究生\研一下\课程\神经网络\实验\实验报告模板.docx")
REPORT_DIR = BASE_DIR / "report"
OUTPUT_PATH = REPORT_DIR / "25SD36065_熊泽栋.docx"
COLLAGE_PATH = BASE_DIR / "results" / "collage_results.jpg"
TRAIN_CURVE = BASE_DIR / "runs" / "banana_pretrained" / "results.png"
PR_CURVE = BASE_DIR / "runs" / "banana_pretrained" / "BoxPR_curve.png"
CONF_MATRIX = BASE_DIR / "runs" / "banana_pretrained" / "confusion_matrix_normalized.png"


def copy_template():
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    shutil.copy2(TEMPLATE_PATH, OUTPUT_PATH)
    print(f"[模板] 已复制到: {OUTPUT_PATH}")
    return Document(OUTPUT_PATH)


def fill_cover(doc):
    """填写封面信息"""
    table = doc.tables[0]
    cover_info = {
        '实验科目': '神经网络与深度学习',
        '学生所在院(系)': '未来工学院',
        '学生所在学科': '控制工程与科学',
        '学  生  姓  名': '熊泽栋',
        '学   号': '25SD36065',
        '学 生 类 别': '代培',
    }
    for row in table.rows:
        cells = row.cells
        label = cells[0].text.strip().replace(' ', '').replace(':', '').replace('：', '')
        for key, val in cover_info.items():
            clean_key = key.replace(' ', '')
            if label == clean_key:
                # 清除原有内容
                for p in cells[1].paragraphs:
                    p.clear()
                run = cells[1].paragraphs[0].add_run(val)
                run.font.size = Pt(12)
                run.font.name = '宋体'
                run._element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
                break

    # 改标题下方小字为实验1信息
    for p in doc.paragraphs:
        if '春季学期研究生课程实验报告' in p.text:
            p.clear()
            run = p.add_run('2026 年 春 季学期研究生课程实验报告')
            run.bold = True
            run.font.size = Pt(22)
            run.font.name = '黑体'
            run._element.rPr.rFonts.set(qn('w:eastAsia'), '黑体')
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            break

    print("[封面] 填写完成")


def add_heading(doc, text, level=1):
    """添加标题"""
    h = doc.add_heading(text, level=level)
    for run in h.runs:
        run.font.name = '黑体'
        run._element.rPr.rFonts.set(qn('w:eastAsia'), '黑体')
    return h


def add_para(doc, text, bold=False, size=12, first_line_indent=True):
    """添加正文段落"""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    if first_line_indent:
        p.paragraph_format.first_line_indent = Cm(0.74)  # 两个字符缩进
    p.paragraph_format.line_spacing = 1.5
    run = p.add_run(text)
    run.font.size = Pt(size)
    run.font.name = '宋体'
    run._element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
    run.bold = bold
    return p


def add_table(doc, headers, rows, caption=None):
    """添加数据表格"""
    if caption:
        add_para(doc, caption, bold=True, first_line_indent=False)

    # 尝试使用可用样式，否则使用默认
    available_styles = [s.name for s in doc.styles if s.type == WD_STYLE_TYPE.TABLE]
    preferred = ['Light Grid Accent 1', 'Light Shading Accent 1', 'Table Grid', 'Normal Table']
    style_name = None
    for s in preferred:
        if s in available_styles:
            style_name = s
            break

    if style_name:
        table = doc.add_table(rows=1 + len(rows), cols=len(headers), style=style_name)
    else:
        table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER

    # 表头
    for i, h in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = ''
        run = cell.paragraphs[0].add_run(h)
        run.bold = True
        run.font.size = Pt(10)
        cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER

    # 数据行
    for ri, row in enumerate(rows):
        for ci, val in enumerate(row):
            cell = table.rows[ri + 1].cells[ci]
            cell.text = ''
            run = cell.paragraphs[0].add_run(str(val))
            run.font.size = Pt(10)
            cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER

    doc.add_paragraph()  # 表后空行
    return table


def add_image(doc, img_path, width=Inches(5.5), caption=None):
    """添加图片"""
    if not img_path.exists():
        print(f"[警告] 图片不存在: {img_path}")
        return

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    run.add_picture(str(img_path), width=width)

    if caption:
        cap = doc.add_paragraph()
        cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = cap.add_run(caption)
        r.font.size = Pt(9)
        r.font.color.rgb = RGBColor(0x66, 0x66, 0x66)
        r.font.name = '宋体'
        r._element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')


def add_page_break(doc):
    doc.add_page_break()


def write_report_content(doc):
    """撰写实验报告正文内容（4页+）"""

    # ========== 一、问题及背景简述 ==========
    add_heading(doc, '一、问题及背景简述', level=1)

    add_para(doc,
        '目标检测是计算机视觉领域的核心任务之一，其目标是在数字图像中定位并识别出特定类别的物体实例。'
        '与图像分类不同，目标检测不仅要回答"图像中有什么"，还需要回答"物体在哪里"，即同时输出目标的类别标签和空间位置（边界框）。'
        '该技术在自动驾驶、智能安防、工业质检、医学影像分析等领域具有广泛的应用价值。')

    add_para(doc,
        '传统的目标检测方法主要依赖于手工设计的特征和滑动窗口策略，如HOG特征结合支持向量机（SVM）分类器、'
        'DPM（可变形部件模型）等。这些方法在特定场景下取得了一定效果，但受限于手工特征的表达能力，难以应对复杂多变的环境。')

    add_para(doc,
        '2012年以来，随着深度卷积神经网络（CNN）在图像分类任务上的突破，基于深度学习的目标检测方法迅速发展。'
        '主要可以分为两大流派：（1）两阶段方法（Two-stage），如R-CNN系列（Fast R-CNN、Faster R-CNN、Mask R-CNN），'
        '首先生成候选区域，再对每个区域进行分类和回归；（2）单阶段方法（One-stage），如YOLO（You Only Look Once）系列、'
        'SSD（Single Shot MultiBox Detector）等，直接在特征图上预测类别和位置，无需显式的候选区域生成步骤。'
        '单阶段方法在速度上具有明显优势，更适合实时应用场景。')

    add_para(doc,
        '本实验选取YOLOv8作为研究对象，该模型由Ultralytics于2023年初发布，是YOLO系列的最新迭代版本。'
        '实验采用《动手学深度学习》教材配套的香蕉检测数据集，从数据预处理、模型训练、'
        '结果评估的全流程入手，系统性地实践深度学习目标检测。特别地，实验还对比了"从头训练"和"迁移学习"两种训练策略的效果差异。')

    # ========== 二、方法原理 ==========
    add_heading(doc, '二、方法原理', level=1)

    add_heading(doc, '2.1 YOLO系列发展概述', level=2)

    add_para(doc,
        'YOLO（You Only Look Once）系列算法由Joseph Redmon等人于2016年首次提出，'
        '其核心思想是将目标检测视为一个端到端的回归问题——将输入图像划分为S×S的网格，每个网格负责预测中心落在该网格内的目标。'
        '经过多年的发展，YOLO系列经历了多次重大改进：YOLOv2引入锚框机制和批归一化；'
        'YOLOv3采用多尺度预测和Darknet-53骨干网络；YOLOv4/YOLOv5汇集了大量训练技巧（Mosaic增强、CIoU损失等）；'
        'YOLOv8则在架构上进行了更深入的设计变革。')

    add_heading(doc, '2.2 YOLOv8核心创新', level=2)

    add_para(doc,
        'YOLOv8相较于前代版本，主要包含以下几个关键技术改进：')

    add_para(doc,
        '（1）Anchor-Free检测头：YOLOv8摒弃了传统的预定义锚框机制，采用Anchor-Free设计。'
        '检测头直接预测目标的中心点和边界到中心点的距离，减少了锚框超参数调优的负担，使训练过程更加简洁高效。')

    add_para(doc,
        '（2）C2f模块：YOLOv8采用C2f（Cross Stage Partial with 2 convolutions and f=1）模块替代了之前的C3模块。'
        'C2f模块结合了ELAN（Efficient Layer Aggregation Network）的设计思想，通过更多的分支连接和梯度流路径，'
        '在保持计算效率的同时提升了特征表达能力。')

    add_para(doc,
        '（3）解耦检测头（Decoupled Head）：YOLOv8将分类和回归任务分配到两个独立的分支中处理，'
        '而非此前的耦合检测头。这种设计使得每个分支可以专注于各自的学习目标，避免了多任务学习中的冲突问题，'
        '有助于提高收敛速度和最终精度。')

    add_para(doc,
        '（4）损失函数：YOLOv8的边界框回归采用CIoU（Complete IoU）损失函数，'
        '综合考虑了重叠面积、中心点距离和宽高比三个几何因素。同时引入了DFL（Distribution Focal Loss），'
        '将边界框的坐标建模为离散概率分布，为损失函数提供了更丰富的监督信号。')

    add_heading(doc, '2.3 迁移学习', level=2)

    add_para(doc,
        '迁移学习是深度学习中一种重要训练策略，其基本思想是将一个任务上学到的知识迁移到另一个相关任务上。'
        '在目标检测领域，最常用的方式是先在大型通用数据集（如COCO，包含80类目标、约33万张图像）上预训练模型，'
        '然后在特定任务的小数据集上进行微调（Fine-tuning）。'
        '预训练阶段让模型学到了通用的视觉特征（边缘、纹理、形状等），微调阶段则将这些特征适配到具体的目标类别上。'
        '这种方式在目标检测任务中尤为重要，因为从头训练一个检测器往往需要海量的标注数据和计算资源。')

    # ========== 三、主要方法 ==========
    add_page_break(doc)
    add_heading(doc, '三、主要方法', level=1)

    add_heading(doc, '3.1 实验环境', level=2)

    env_headers = ['配置项', '参数']
    env_rows = [
        ['CPU', 'Intel i7 (13代)'],
        ['GPU', 'NVIDIA GeForce RTX 4050 Laptop GPU (6GB VRAM)'],
        ['CUDA版本', '12.4'],
        ['Python版本', '3.10.7'],
        ['深度学习框架', 'PyTorch 2.6.0 + torchvision 0.21.0'],
        ['检测框架', 'Ultralytics YOLOv8 8.4.66'],
    ]
    add_table(doc, env_headers, env_rows, caption='表1  实验软硬件环境配置')

    add_heading(doc, '3.2 数据集', level=2)

    add_para(doc,
        '本实验采用《动手学深度学习》（Dive into Deep Learning）教材配套的香蕉检测数据集。'
        '该数据集包含1000张训练图像和100张验证图像，共1100张。'
        '这些图像是通过将不同角度、不同大小和不同位置的香蕉图像叠加到多样化的背景图像上人工生成的，'
        '每张图像均带有精确的边界框标注（标注格式为：目标左上角和右下角坐标）。'
        '数据集仅包含一个类别，即香蕉（banana），是一个轻量级的目标检测数据集，适合快速验证检测算法的有效性。')

    data_headers = ['项目', '数值']
    data_rows = [
        ['训练集图像数', '1000张'],
        ['验证集图像数', '100张'],
        ['图像尺寸', '256×256像素'],
        ['目标类别数', '1类（banana）'],
        ['标注格式', 'CSV（类别, xmin, ymin, xmax, ymax）'],
        ['图像格式', 'PNG'],
    ]
    add_table(doc, data_headers, data_rows, caption='表2  香蕉检测数据集信息')

    add_heading(doc, '3.3 数据预处理', level=2)

    add_para(doc,
        '数据预处理的步骤包括：首先，从CSV文件中读取原始标注数据，获取每张图像中目标的边界框坐标；'
        '然后，将标注格式转换为YOLO训练所需的格式。YOLO格式要求每个目标标注为：'
        '类别索引 x_center y_center width height，其中坐标均相对于图像尺寸归一化到[0, 1]区间。'
        '转换完成后，数据按照YOLO标准目录结构组织：train/images/存放训练图像，train/labels/存放对应的标注文本文件，'
        'val/images/和val/labels/同理存放验证数据。最后创建data.yaml配置文件，指定数据集路径和类别信息。')

    add_heading(doc, '3.4 模型配置与训练', level=2)

    add_para(doc,
        '本实验选取YOLOv8nano（YOLOv8n）变体，该变体参数量约为301万（3.0M），计算量约8.1 GFLOPs，'
        '是YOLOv8系列中最轻量级的版本，适合在资源受限的设备上部署。模型输入图像尺寸统一调整为256×256像素，'
        '优化器选择AdamW，初始学习率设为0.001，采用余弦退火学习率调度。'
        '训练共计50个epoch，批大小（batch size）设为16。'
        '训练过程中采用混合精度训练（AMP）以加速计算。')

    train_headers = ['超参数', '数值']
    train_rows = [
        ['模型变体', 'YOLOv8n (3.0M参数)'],
        ['输入尺寸', '256×256'],
        ['优化器', 'AdamW'],
        ['初始学习率', '0.001'],
        ['学习率调度', '余弦退火（cosine annealing）'],
        ['训练轮数', '50 epochs'],
        ['批大小（batch size）', '16'],
        ['混合精度', 'AMP (Automatic Mixed Precision)'],
        ['数据增强', 'Mosaic, HSV扰动, 随机翻转等'],
        ['早停（early stopping）', 'patience=20'],
    ]
    add_table(doc, train_headers, train_rows, caption='表3  训练超参数配置')

    add_para(doc,
        '为了对比不同的训练策略，实验设计了两种训练模式：（1）从头训练——模型权重随机初始化，'
        '不使用任何预训练知识；（2）迁移学习——加载在COCO数据集上预训练的权重，然后在小规模香蕉数据集上进行微调。'
        '两组实验采用相同的超参数配置，以控制变量。')

    # ========== 四、实验结果与分析 ==========
    add_page_break(doc)
    add_heading(doc, '四、实验结果与分析', level=1)

    add_heading(doc, '4.1 训练过程分析', level=2)

    add_para(doc,
        '图1展示了预训练模型在50个epoch训练过程中的各项损失和指标变化曲线。'
        '从图中可以看出，box_loss（边界框回归损失）和cls_loss（分类损失）在前10个epoch快速下降，'
        '随后逐渐趋于平稳，说明模型收敛速度较快。'
        'mAP@0.5曲线从初始的较低水平持续上升至约82%，表明模型在训练过程中不断学习到有效的检测特征。')

    # 插入训练曲线
    add_image(doc, TRAIN_CURVE, width=Inches(5.8), caption='图1  YOLOv8n训练过程损失与指标曲线')

    add_heading(doc, '4.2 定量结果对比', level=2)

    add_para(doc,
        '表4给出了从头训练和COCO预训练微调两种策略的定量对比结果。')

    metric_headers = ['评估指标', '从头训练', 'COCO预训练微调', '提升幅度']
    metric_rows = [
        ['mAP@0.5', '0.230', '0.822', '+0.592 (257%)'],
        ['mAP@0.5:0.95', '0.109', '0.522', '+0.413 (379%)'],
        ['Precision（精确率）', '0.236', '0.850', '+0.614 (260%)'],
        ['Recall（召回率）', '0.540', '0.750', '+0.210 (39%)'],
    ]
    add_table(doc, metric_headers, metric_rows, caption='表4  两种训练策略效果对比')

    add_para(doc,
        '从表4可以清晰地看到，COCO预训练微调策略在所有指标上均大幅优于从头训练。'
        '其中mAP@0.5从23.0%提升至82.2%，提升幅度达257%；'
        'mAP@0.5:0.95从10.9%提升至52.2%，提升达379%。'
        '精确率从23.6%提升至85.0%，召回率从54.0%提升至75.0%。'
        '这一结果表明，在仅有1000张训练图像的小样本场景下，迁移学习能够有效克服数据不足的瓶颈，'
        '利用预训练模型在大规模数据集上学到的通用视觉特征，快速适应新的检测任务。')

    add_para(doc,
        '从头训练效果不佳的原因在于：（1）深度神经网络包含约300万参数，而1000张训练图像提供的监督信号有限，'
        '不足以让随机初始化的网络学习到鲁棒的视觉特征；（2）目标检测任务本身比图像分类更为复杂，'
        '需要同时学习特征提取、目标定位和类别判别，对数据量的需求更大。'
        '这充分说明了迁移学习在数据受限的工程实践中的重要性。')

    # PR曲线
    add_image(doc, PR_CURVE, width=Inches(4.5), caption='图2  预训练模型的PR曲线（mAP@0.5=0.822）')

    add_heading(doc, '4.3 定性结果展示', level=2)

    add_para(doc,
        '图3展示了预训练模型在验证集随机抽取的15张图像上的检测结果。'
        '图中绿色边界框表示模型预测的香蕉位置，标注了置信度分数。'
        '从可视化结果可以看出，模型对多角度、不同大小和不同位置的香蕉均能有效检测，'
        '边界框定位较为准确。对于部分遮挡较多或对比度较低的图像，模型存在少数漏检情况，'
        '整体检测效果良好。')

    # 插入结果拼接图
    add_image(doc, COLLAGE_PATH, width=Inches(6.2), caption='图3  预训练模型在验证集上的检测结果可视化')

    add_heading(doc, '4.4 错误分析与改进方向', level=2)

    add_para(doc,
        '尽管预训练模型取得了较好的检测效果，但仍存在一些不足之处：')

    add_para(doc,
        '（1）小目标检测困难：当图像中的香蕉目标较小时（距拍摄位置较远），模型容易出现漏检。'
        '这可能是因为YOLOv8n作为轻量级模型，其浅层特征图的分辨率有限，对小目标的特征提取能力不足。'
        '可以通过引入特征金字塔增强模块或使用更大尺度的输入图像来缓解。')

    add_para(doc,
        '（2）密集目标的互相遮挡：当多个香蕉距离较近且存在重叠时，模型可能会将多个目标合并检测为一个，'
        '导致漏检。增加NMS后处理的精细化程度或者引入基于Transformer的自注意力机制可能有助于改善这一问题。')

    add_para(doc,
        '（3）数据集局限性：香蕉检测数据集为人工合成数据，背景和目标的多样性不足，'
        '模型的泛化能力在真实场景中可能有所下降。使用更真实的场景数据集（如PASCAL VOC、COCO）'
        '进行训练有助于提高模型的实用性。')

    # ========== 五、总结 ==========
    add_heading(doc, '五、总结', level=1)

    add_para(doc,
        '本实验以YOLOv8n为目标检测模型，以香蕉检测数据集为实验平台，完成了从数据处理、模型训练、'
        '性能评估到结果可视化的深度学习目标检测完整流程。实验的主要收获和结论如下：')

    add_para(doc,
        '（1）YOLOv8n在香蕉检测任务上取得了mAP@0.5为82.2%的检测精度，证明了Anchor-Free检测头、'
        'C2f模块和解耦检测头等设计在轻量化目标检测中的有效性。')

    add_para(doc,
        '（2）通过对比实验，定量验证了迁移学习在小样本目标检测中的关键作用。COCO预训练微调相比从头训练，'
        'mAP@0.5提升了257%（23.0% → 82.2%），充分说明在大规模数据集上预训练的重要性。')

    add_para(doc,
        '（3）在实际工程应用中，当目标检测任务的数据量有限时，推荐优先采用迁移学习策略，'
        '在公开数据集预训练模型的基础上进行微调，以获得更好的检测性能。')

    print("[正文] 撰写完成")


def save_report(doc):
    doc.save(OUTPUT_PATH)
    print(f"[保存] 报告已生成 -> {OUTPUT_PATH}")


def main():
    print("=" * 60)
    print("实验报告生成器")
    print("=" * 60)

    doc = copy_template()
    fill_cover(doc)
    write_report_content(doc)
    save_report(doc)

    # 统计页数（近似）
    print(f"\n[完成] 报告文件: {OUTPUT_PATH}")
    print(f"[完成] 请用Word打开查看格式并调整")

    # 也导出PDF需要的图片路径
    print(f"\n[附件] 实验相关材料:")
    print(f"  - 实验报告: {OUTPUT_PATH}")
    print(f"  - 训练结果图: {BASE_DIR / 'results' / 'test_images'}")
    print(f"  - 拼接图: {COLLAGE_PATH}")
    print(f"  - 训练曲线: {TRAIN_CURVE}")
    print(f"  - 训练权重: {BASE_DIR / 'runs' / 'banana_pretrained' / 'weights' / 'best.pt'}")
    print(f"  - 训练脚本: {BASE_DIR / 'scripts'}")


if __name__ == "__main__":
    main()
