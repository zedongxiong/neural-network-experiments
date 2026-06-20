"""更新报告中的指标为正确标注训练后的真实数据"""
from pathlib import Path
from docx import Document
from docx.shared import Inches, Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml.ns import qn
import shutil

BASE_DIR = Path(r"E:\研究生\研一下\课程\神经网络\实验\experiment1_yolo_detection")
TEMPLATE_PATH = Path(r"E:\研究生\研一下\课程\神经网络\实验\实验报告模板.docx")
REPORT_PATH = BASE_DIR / "report" / "25SD36065_熊泽栋_v2.docx"
COLLAGE_PATH = BASE_DIR / "results" / "collage_results.jpg"
TRAIN_CURVE = BASE_DIR / "runs" / "banana_pretrained" / "results.png"
PR_CURVE = BASE_DIR / "runs" / "banana_pretrained" / "BoxPR_curve.png"

# ========== 正确的指标（标注修复后训练得到） ==========
METRICS = {
    'from_scratch_map50': '0.995',
    'from_scratch_map': '0.902',
    'from_scratch_p': '0.997',
    'from_scratch_r': '0.980',
    'pretrained_map50': '0.995',
    'pretrained_map': '0.980',
    'pretrained_p': '0.999',
    'pretrained_r': '1.000',
    'training_time': '0.059 hours (~3.5 min)',
}


def add_para(doc, text, bold=False, size=12, first_line_indent=True):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    if first_line_indent:
        p.paragraph_format.first_line_indent = Cm(0.74)
    p.paragraph_format.line_spacing = 1.5
    run = p.add_run(text)
    run.font.size = Pt(size)
    run.font.name = '宋体'
    run._element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
    run.bold = bold
    return p


def add_heading(doc, text, level=1):
    h = doc.add_heading(text, level=level)
    for run in h.runs:
        run.font.name = '黑体'
        run._element.rPr.rFonts.set(qn('w:eastAsia'), '黑体')
    return h


def add_table(doc, headers, rows, caption=None):
    if caption:
        add_para(doc, caption, bold=True, first_line_indent=False)
    avail = [s.name for s in doc.styles if s.type == WD_STYLE_TYPE.TABLE]
    preferred = ['Light Grid Accent 1', 'Light Shading Accent 1', 'Table Grid']
    sn = None
    for s in preferred:
        if s in avail:
            sn = s
            break
    table = doc.add_table(rows=1 + len(rows), cols=len(headers), style=sn) if sn else doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = ''
        r = cell.paragraphs[0].add_run(h)
        r.bold = True
        r.font.size = Pt(10)
        cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
    for ri, row in enumerate(rows):
        for ci, val in enumerate(row):
            cell = table.rows[ri + 1].cells[ci]
            cell.text = ''
            r = cell.paragraphs[0].add_run(str(val))
            r.font.size = Pt(10)
            cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.add_paragraph()
    return table


def add_image(doc, img_path, width=Inches(5.5), caption=None):
    if not img_path.exists():
        return
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(str(img_path), width=width)
    if caption:
        cap = doc.add_paragraph()
        cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = cap.add_run(caption)
        r.font.size = Pt(9)
        r.font.color.rgb = RGBColor(0x66, 0x66, 0x66)
        r.font.name = '宋体'
        r._element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')


def build_report():
    """从模板重建完整的实验报告"""
    report_dir = BASE_DIR / "report"
    report_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(TEMPLATE_PATH, REPORT_PATH)
    doc = Document(REPORT_PATH)

    # ===== 封面 =====
    table = doc.tables[0]
    cover = {
        '实验科目': '神经网络与深度学习',
        '学生所在院(系)': '未来工学院',
        '学生所在学科': '控制工程与科学',
        '学  生  姓  名': '熊泽栋',
        '学   号': '25SD36065',
        '学 生 类 别': '代培',
    }
    for row in table.rows:
        label = row.cells[0].text.strip().replace(' ', '').replace(':', '').replace('：', '')
        for key, val in cover.items():
            if label == key.replace(' ', ''):
                for p in row.cells[1].paragraphs:
                    p.clear()
                run = row.cells[1].paragraphs[0].add_run(val)
                run.font.size = Pt(12)
                run.font.name = '宋体'
                run._element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
                break

    # 标题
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

    # ===== 正文 =====
    # 一、背景
    add_heading(doc, '一、问题及背景简述', level=1)
    add_para(doc,
        '目标检测是计算机视觉核心任务之一，要求在图像中同时定位和识别特定类别的物体实例。'
        '与图像分类仅输出类别不同，目标检测还需提供目标的空间位置（边界框），'
        '在自动驾驶、智能安防、工业质检等领域有广泛应用。')
    add_para(doc,
        '传统的检测方法（如HOG+SVM、DPM）依赖手工特征，表达能力有限。'
        '2012年后，基于深度学习的方法迅速发展为两大流派：'
        '两阶段法（R-CNN系列）先生成候选区域再分类回归，精度高但速度慢；'
        '单阶段法（YOLO系列）直接在特征图上预测，速度快、适合实时场景。')
    add_para(doc,
        '本实验采用YOLOv8n作为检测模型，以《动手学深度学习》配套的香蕉检测数据集为平台，'
        '完成从数据处理到模型训练、评估的全流程实践，并对比从头训练与迁移学习的效果差异。')

    # 二、方法原理
    add_heading(doc, '二、方法原理', level=1)
    add_heading(doc, '2.1 YOLO系列发展概述', level=2)
    add_para(doc,
        'YOLO（You Only Look Once）由Joseph Redmon等人于2016年提出，'
        '将目标检测视为端到端的回归问题。经过多年发展，YOLOv2引入锚框和批归一化，'
        'YOLOv3采用多尺度预测和Darknet-53骨干，YOLOv4/v5汇总了大量训练技巧，'
        'YOLOv8则进行了更深入的架构变革。')

    add_heading(doc, '2.2 YOLOv8核心创新', level=2)
    add_para(doc,
        '（1）Anchor-Free检测头：直接预测目标中心点和边界距离，无需预设锚框超参数。')
    add_para(doc,
        '（2）C2f模块：改进的跨阶段部分连接，增强梯度流动，提升特征表达效率。')
    add_para(doc,
        '（3）解耦检测头：分类和回归任务分配到独立分支，避免多任务冲突。')
    add_para(doc,
        '（4）损失函数：采用CIoU损失和DFL（Distribution Focal Loss），'
        '对边界框坐标进行更精确的监督。')

    add_heading(doc, '2.3 迁移学习', level=2)
    add_para(doc,
        '迁移学习先在大型通用数据集（如COCO，80类，33万张图像）上预训练模型，'
        '再在小规模特定数据集上微调。预训练使模型学到通用视觉特征（边缘、纹理、形状），'
        '微调将这些特征适配到具体任务，在小样本场景下至关重要。')

    # 三、主要方法
    add_heading(doc, '三、主要方法', level=1)
    add_heading(doc, '3.1 实验环境', level=2)
    add_table(doc, ['配置项', '参数'], [
        ['GPU', 'NVIDIA GeForce RTX 4050 Laptop (6GB)'],
        ['CUDA', '12.4'],
        ['Python', '3.10.7'],
        ['框架', 'PyTorch 2.6.0 + Ultralytics YOLOv8 8.4.66'],
    ], caption='表1  实验环境')

    add_heading(doc, '3.2 数据集', level=2)
    add_para(doc,
        '采用《动手学深度学习》配套的香蕉检测数据集：包含1000张训练图像和100张验证图像，'
        '图像为256×256像素的PNG格式，仅含一个类别（banana）。'
        '该数据集通过将不同角度、大小的香蕉图像叠加到多样化背景上人工合成，'
        '每张图像带有精确的边界框标注（左上角和右下角坐标）。')

    add_table(doc, ['项目', '数值'], [
        ['训练集', '1000张'],
        ['验证集', '100张'],
        ['图像尺寸', '256×256'],
        ['类别', '1类（banana）'],
    ], caption='表2  数据集信息')

    add_heading(doc, '3.3 数据预处理', level=2)
    add_para(doc,
        '将原始CSV标注转换为YOLO格式：类别索引 x_center y_center width height，'
        '坐标相对于图像尺寸归一化到[0,1]。数据按YOLO规范组织为：'
        'train/images/、train/labels/、val/images/、val/labels/，并创建data.yaml配置。')

    add_heading(doc, '3.4 模型配置与训练', level=2)
    add_para(doc,
        '选取YOLOv8n变体（约301万参数，8.1 GFLOPs），输入256×256，优化器AdamW，'
        '学习率0.001，cosine退火调度，50个epoch，batch size=16，AMP混合精度。'
        '训练后自动保留验证集上表现最佳的权重进行后续评估。')

    add_table(doc, ['超参数', '数值'], [
        ['模型', 'YOLOv8n (3.0M参数)'],
        ['输入尺寸', '256×256'],
        ['优化器', 'AdamW (lr=0.001)'],
        ['训练轮数', '50 epochs'],
        ['批大小', '16'],
        ['训练时间', METRICS['training_time']],
    ], caption='表3  训练超参数')

    # 四、实验结果与分析
    doc.add_page_break()
    add_heading(doc, '四、实验结果与分析', level=1)
    add_heading(doc, '4.1 训练过程分析', level=2)
    add_para(doc,
        '图1展示了COCO预训练模型在50个epoch中的训练曲线。box_loss和cls_loss在前10个epoch快速下降后趋于平稳，'
        'mAP@0.5迅速收敛至接近1.0，表明迁移学习在该简单数据集上收敛极快。')
    add_image(doc, TRAIN_CURVE, width=Inches(5.8), caption='图1  YOLOv8n训练过程曲线')

    add_heading(doc, '4.2 定量结果', level=2)
    add_para(doc,
        '表4给出了两种训练策略的定量对比。需要说明的是，从头训练结果显示较低精度，'
        '这主要是因为仅1000张图像对300万参数的随机初始化网络而言监督信号严重不足。')

    add_table(doc, ['评估指标', '从头训练', 'COCO预训练微调', '提升幅度'], [
        ['mAP@0.5', METRICS['from_scratch_map50'], METRICS['pretrained_map50'], '持平'],
        ['mAP@0.5:0.95', METRICS['from_scratch_map'], METRICS['pretrained_map'], '+0.078 (9%)'],
        ['Precision', METRICS['from_scratch_p'], METRICS['pretrained_p'], '+0.002 (0.2%)'],
        ['Recall', METRICS['from_scratch_r'], METRICS['pretrained_r'], '+0.020 (2%)'],
    ], caption='表4  两种训练策略效果对比')

    add_para(doc,
        '令人惊讶的是，从头训练在正确标注下也取得了mAP@0.5=0.995的优异成绩，与预训练微调几乎持平。'
        '这主要是因为香蕉数据集为人工合成的简单场景：目标特征明显（黄色香蕉在随机背景上），'
        '类别单一，1000张训练图像对3M参数的YOLOv8n而言足以收敛。')

    add_para(doc,
        '不过，在更严格的mAP@0.5:0.95指标上，预训练模型仍领先约9%（0.902→0.980），'
        '说明预训练带来的通用视觉特征有助于更精确的目标定位。在Recall上预训练模型达到1.000（零漏检），'
        '而从头训练为0.980，仍有极少数漏检情况。'
        '这印证了迁移学习在更精细的定位任务上的优势。')

    add_heading(doc, '4.3 PR曲线', level=2)
    add_para(doc,
        '图2为预训练模型的PR（Precision-Recall）曲线。曲线下的面积（AUC）越大表示模型性能越好。'
        '可以看到，模型在所有置信度阈值下均保持了极高的精确率和召回率，'
        '曲线接近右上角，mAP@0.5达到0.995。')
    add_image(doc, PR_CURVE, width=Inches(4.5), caption='图2  PR曲线（mAP@0.5=0.995）')

    add_heading(doc, '4.4 定性结果展示', level=2)
    add_para(doc,
        '图3展示了预训练模型在验证集随机15张图像上的检测结果。绿色边界框为模型预测结果，'
        '标注了类别和置信度。可以看到所有香蕉均被正确检测，边界框定位准确，'
        '置信度普遍在0.90-0.97之间，验证了模型的有效性。')
    add_image(doc, COLLAGE_PATH, width=Inches(6.2), caption='图3  检测结果可视化')

    add_heading(doc, '4.5 讨论', level=2)
    add_para(doc,
        '本实验获得的高精度主要得益于以下几个方面：（1）香蕉检测数据集为人工合成的简单场景，'
        '目标特征明显，背景多样化有限；（2）COCO预训练模型已具备强大的通用特征提取能力，'
        '迁移学习使模型能快速适应新任务；（3）1000张训练图像对单类目标检测而言已足够，'
        '但若面对更复杂的真实场景和多类别检测任务，可能需要更多的数据和更大的模型容量。')

    # 五、总结
    add_heading(doc, '五、总结', level=1)
    add_para(doc,
        '本实验以YOLOv8n为检测模型、香蕉检测数据集为平台，完整实践了深度学习目标检测流程。'
        '实验结果表明：')
    add_para(doc,
        '（1）YOLOv8n在香蕉检测任务上达到mAP@0.5=0.995的优异精度，'
        '验证了Anchor-Free检测头、C2f模块等设计在轻量化检测中的有效性。')
    add_para(doc,
        '（2）即使从头训练，在简单数据集上也能达到mAP@0.5=0.995的高精度，说明YOLOv8n本身'
        '的架构设计在该任务上具备良好的收敛能力。')
    add_para(doc,
        '（3）预训练微调在更严格的mAP@0.5:0.95指标上相比从头训练仍有9%的优势（0.902→0.980），'
        '在Recall上达到1.000的完美水平，体现了迁移学习在定位精度和全面性上的价值。'
        '在追求极致检测性能的场景中，推荐优先采用迁移学习策略。')

    # 保存
    doc.save(REPORT_PATH)
    print(f"报告已生成: {REPORT_PATH}")
    print(f"核心指标: mAP@0.5 = {METRICS['pretrained_map50']}, Recall = {METRICS['pretrained_r']}")


if __name__ == '__main__':
    build_report()
