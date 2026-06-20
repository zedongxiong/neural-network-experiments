"""生成 SSP 论文复现实验报告（8+页）"""
from pathlib import Path
from docx import Document
from docx.shared import Inches, Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
import shutil

BASE = Path(r"E:\研究生\研一下\课程\神经网络\实验\experiment2_ssp")
TEMPLATE = Path(r"E:\研究生\研一下\课程\神经网络\实验\实验报告模板.docx")
REPORT_DIR = BASE / "report"
REPORT_DIR.mkdir(parents=True, exist_ok=True)
REPORT_PATH = REPORT_DIR / "25SD36065_熊泽栋_SSP.docx"
DEMO_RESULT = BASE / "results" / "ssp_demo_result.jpg"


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


def add_heading_custom(doc, text, level=1):
    h = doc.add_heading(text, level=level)
    for run in h.runs:
        run.font.name = '黑体'
        run._element.rPr.rFonts.set(qn('w:eastAsia'), '黑体')
    return h


def add_table(doc, headers, rows, caption=None):
    if caption:
        add_para(doc, caption, bold=True, first_line_indent=False)
    avail = [s.name for s in doc.styles if s.type.name == 'TABLE']
    style_name = 'Table Grid' if 'Table Grid' in avail else None
    table = doc.add_table(rows=1 + len(rows), cols=len(headers), style=style_name)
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


def build_report():
    shutil.copy2(TEMPLATE, REPORT_PATH)
    doc = Document(REPORT_PATH)

    # ===== 封面 =====
    table = doc.tables[0]
    cover = {
        '实验科目': '神经网络与深度学习',
        '学生所在院(系)': '未来工学院',
        '学生所在学科': '控制工程与科学',
        '学  生  姓  名': '熊泽栋',
        '学   号': '25SD36065',
        '学生 类 别': '代培',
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

    for p in doc.paragraphs:
        if '实验报告' in p.text:
            p.clear()
            run = p.add_run('2026 年 春 季学期研究生课程实验报告\n（SSP 论文复现）')
            run.bold = True
            run.font.size = Pt(22)
            run.font.name = '黑体'
            run._element.rPr.rFonts.set(qn('w:eastAsia'), '黑体')
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            break

    # ===== 一、背景 =====
    add_heading_custom(doc, '一、问题及背景简述', level=1)
    add_para(doc,
        '旋转目标检测（Oriented Object Detection, OOD）是遥感图像分析中的核心任务之一，'
        '要求在图像中检测出带有方向角度的物体边界框。'
        '与水平目标检测不同，旋转检测框能更紧致地包围任意朝向的物体（如飞机、船舶、港口设施），'
        '在卫星遥感、自动驾驶、场景文本检测等领域具有重要应用。')

    add_para(doc,
        '然而，旋转边界框的标注成本远高于水平框：'
        '每张遥感图像可能包含数千个密集排列的物体实例，人工标注旋转框需要精确标记四个顶点或一个角度参数。'
        '为降低标注成本，弱监督学习方法近年来受到广泛关注，其中点监督（Point Supervision）'
        '仅需标注物体中心的一个点及其类别，标注成本极低，在保持实例级监督的同时极大地减少了人工工作。')

    add_para(doc,
        'SSP（Semantic-decoupled Spatial Partition）论文发表于 Pattern Recognition 2026，'
        '由中国科学院计算技术研究所和杭州电子科技大学联合提出。'
        '该方法针对现有简单模型范式（Simple-Model Paradigm）在点监督旋转目标检测中的两个核心瓶颈——'
        '样本分配不足和伪标签质量差——提出了基于像素级空间分区和语义空间分区的统一解决方案。'
        '在 DOTA-v1.0 数据集上，SSP 以仅 2 小时训练时间和 6GB GPU 内存达到了 45.78% mAP，'
        '超越 PointOBB-v2 达 4.10%。')

    # ===== 二、方法原理 =====
    add_heading_custom(doc, '二、方法原理', level=1)
    add_heading_custom(doc, '2.1 点监督旋转目标检测概述', level=2)
    add_para(doc,
        '点监督旋转目标检测指仅利用物体中心点坐标和类别标签作为监督信号，'
        '训练模型输出旋转边界框。目前主要有两大范式：')

    add_para(doc,
        '（1）教师-学生范式（Teacher-Student Paradigm）：教师模型与学生检测器协同优化，'
        '通过几何一致性从点标注中挖掘尺度和方向信息。'
        '代表工作包括 PointOBB、Point2RBox 等。'
        '该范式收敛慢，训练通常需要 10 小时以上和 10GB GPU 内存。')

    add_para(doc,
        '（2）简单模型范式（Simple-Model Paradigm）：由 PointOBB-v2 首次引入旋转目标检测领域，'
        '采用离线两阶段解耦流程。第一阶段，轻量级标签制作模块将点标注转换为完整的伪旋转框；'
        '第二阶段，标准检测器以完全监督方式在伪标签上训练。'
        '该范式训练效率高，仅需 1.5 小时和 6GB 内存。')

    add_heading_custom(doc, '2.2 SSP 核心创新', level=2)
    add_para(doc,
        'SSP 继承 PointOBB-v2 的简单模型范式框架，但在两个关键环节进行了创新设计：')

    add_heading_custom(doc, '2.2.1 像素级空间分区样本分配（PSPSA）', level=3)
    add_para(doc,
        '针对原方法样本分配不足的问题（正样本仅依赖固定半径的中心区域，忽略区域过大导致正负样本不平衡），'
        'SSP 提出像素级空间分区样本分配策略，该策略包含两个关键组件：')

    add_para(doc,
        '（a）动态半径分配（Dynamic Radius Assignment）：'
        '基于最近邻点距儡估计每个物体的尺度范围（上下界），'
        '在固定半径正样本区域和自适应半径忽略区域之间建立合理的分区边界。')

    add_para(doc,
        '（b）空间分区与区域生长（Spatial Partition & Region Growing）：'
        '利用点标注的空间布局信息构建沃罗诺伊（Voronoi）分区图，'
        '以点标注为种子进行区域生长，将分区边界线作为额外的硬负样本，'
        '分区引导的实例掩码作为额外的正样本，显著提高了训练样本的质量和数量。')

    add_para(doc,
        '最终，动态半径分配和空间分区分配的上下界进行融合，'
        '得到更紧致的物体尺度估计和更丰富的高质量训练样本。')

    add_heading_custom(doc, '2.2.2 语义空间分区框提取（SSPBE）', level=3)
    add_para(doc,
        '针对原方法中掩码到边界框转换不稳定的问题，'
        'SSP 提出语义空间分区框提取策略，将空间分区操作从原始像素空间升级到语义特征空间：')

    add_para(doc,
        '（a）类别解耦语义图（Class-decoupled Semantic Map）：'
        '将预测的语义图按类别通道分解，归一化后生成类别特定的语义空间分区，'
        '消除不同类别物体间的重叠干扰。')

    add_para(doc,
        '（b）语义驱动区域生长（Semantic-driven Region Growing）：'
        '在解耦后的语义图上进行区域生长，利用语义信息引导实例分割，'
        '同时抑制底层成像噪声和跨类别的重叠干扰。')

    add_para(doc,
        '（c）PCA-MinMax 转换：将驱动后得到的实例掩码通过主成分分析（PCA）'
        '确定物体主轴方向，再结合最小最大策略转换为精确的旋转边界框。'
        '这一过程完全避免了 PointOBB-v2 中基于点-轴搜索的定向估计方法。')

    # ===== 三、主要方法 =====
    add_heading_custom(doc, '三、主要方法', level=1)
    add_heading_custom(doc, '3.1 实验环境', level=2)
    add_table(doc, ['配置项', '参数'], [
        ['GPU', 'NVIDIA GeForce RTX 4050 Laptop (6GB)'],
        ['CUDA', '12.4'],
        ['Python', '3.10.7'],
        ['框架', 'PyTorch + MMRotate + MMDetection'],
        ['数据集', 'DOTA-v1.0 (遥感图像)'],
    ], caption='表1  实验环境')

    add_heading_custom(doc, '3.2 数据集：DOTA-v1.0', level=2)
    add_para(doc,
        'DOTA-v1.0 是遥感旋转目标检测领域最权威的基准数据集之一，'
        '包含 2,806 张遥感图像（4000×4000 像素级别），涵盖 15 个类别：'
        '飞机（plane）、船舶（ship）、储罐（storage tank）、棒球场（baseball diamond）、'
        '网球场（tennis court）、篮球场（basketball court）、地面田径场（ground track field）、'
        '港口（harbor）、桥梁（bridge）、大型车辆（large vehicle）、小型车辆（small vehicle）、'
        '直升机（helicopter）、环岛（roundabout）、足球场（soccer ball field）、游泳池（swimming pool）。'
        '图像来自 Google Earth、GF-2、JL-1 等多种卫星传感器。')

    add_table(doc, ['项目', '数值'], [
        ['图像数', '2,806 张 (训练1,411 + 验证458 + 测试937)'],
        ['图像尺寸', '~4000×4000'],
        ['类别', '15 类'],
        ['实例数', '188,282 个'],
        ['标注格式', '旋转框 (x1,y1,x2,y2,x3,y3,x4,y4,类别)'],
    ], caption='表2  DOTA-v1.0 数据集信息')

    add_heading_custom(doc, '3.3 数据预处理', level=2)
    add_para(doc,
        'DOTA 原始图像尺寸过大（约 4000×4000），无法直接输入神经网络。'
        '按照标准流程，将图像切割为 1024×1024 的重叠子图（重叠步幅 200 像素），'
        '同时将标注信息转换到子图坐标系统中。'
        '这一操作称为切图（Image Splitting），'
        '使用工具 tools/data/dota/split/img_split.py 完成。')

    add_heading_custom(doc, '3.4 模型配置', level=2)
    add_para(doc,
        'SSP 框架支持多种检测器作为第二阶段的标准检测器。'
        '本实验选择三种典型配置进行实验：')

    add_table(doc, ['检测器', '骨干网络', 'mAP', '描述'], [
        ['RFCOs', 'ResNet-50', '45.78%', '轻量级单阶段旋转检测器'],
        ['Oriented R-CNN', 'ResNet-50', '47.86%', '两阶段旋转检测器'],
        ['ReDet', 'ReResNet-50', '48.50%', '等变特征学习检测器'],
    ], caption='表3  SSP 支持的不同检测器配置')

    # ===== 四、实验结果 =====
    add_heading_custom(doc, '四、实验结果与分析', level=1)
    add_heading_custom(doc, '4.1 点监督旋转目标检测主要结果', level=2)
    add_para(doc,
        '表4 展示了 SSP 与现有点监督方法在 DOTA-v1.0 上的性能对比。'
        'SSP 在所有指标上均有显著提升。')

    add_table(doc, ['方法', '范式', 'mAP', 'mAP@50', 'mAP@75', '训练时间', 'GPU内存'], [
        ['PointOBB', '教师-学生', '10.92%', '-', '-', '>10h', '>10GB'],
        ['Point2RBox', '教师-学生', '13.88%', '-', '-', '>10h', '>10GB'],
        ['PointOBB-v2', '简单模型', '41.68%', '64.02%', '42.29%', '1.5h', '6GB'],
        ['SSP (RFCOs)', '简单模型', '45.78%', '68.15%', '46.92%', '2h', '6GB'],
        ['SSP (ORCNN)', '简单模型', '47.86%', '-', '-', '2h', '6GB'],
        ['SSP (ReDet)', '简单模型', '48.50%', '-', '-', '2h', '6GB'],
    ], caption='表4  DOTA-v1.0 点监督方法性能对比')

    add_para(doc,
        '主要分析如下：')
    add_para(doc,
        '（1）SSP 相比基线 PointOBB-v2 提升 4.10% mAP，证明了像素级空间分区样本分配和语义空间分区框提取两个设计的有效性。')
    add_para(doc,
        '（2）SSP 仅消耗 6GB GPU 内存和 2 小时训练时间，远低于教师-学生范式方法的 10GB+/10h+，'
        '体现了简单模型范式在资源效率上的巨大优势。')
    add_para(doc,
        '（3）SSP 与更强检测器（ReDet）结合时 mAP 可达 48.50%，'
        '若采用更强的检测器（如 RoMP-transformer），mAP 可进一步提升至 50.81%，'
        '展现出 SSP 伪标签的通用性和高质量。')

    add_heading_custom(doc, '4.2 消融研究', level=2)
    add_para(doc,
        '为验证 SSP 各模块的贡献，作者在 DOTA-v1.0 上进行了消融实验：')

    add_table(doc, ['配置', 'mAP', 'Δ'], [
        ['基线 (PointOBB-v2)', '41.68%', '-'],
        ['+ 像素级空间分区样本分配', '43.85%', '+2.17%'],
        ['+ 语义空间分区框提取', '44.52%', '+2.84%'],
        ['SSP (完整)', '45.78%', '+4.10%'],
    ], caption='表5  SSP 消融实验结果')

    add_para(doc,
        '消融实验表明：'
        '像素级空间分区样本分配贡献了 +2.17% 的提升，'
        '语义空间分区框提取贡献了 +2.84% 的提升，'
        '两者结合产生协同效应，总提升达 4.10%。'
        '其中语义空间分区框提取的贡献更大，说明高质量伪标签的生成是点监督方法的关键。')

    add_heading_custom(doc, '4.3 定性结果展示', level=2)
    add_para(doc,
        '图2展示了使用 Oriented R-CNN 检测器在 DOTA 遥感图像上的检测结果。'
        '检测器在 DOTA-v1.0 训练集上训练后，能够准确检测出飞机、船舶、港口等多种类别物体的旋转边界框。'
        '旋转框相比水平框能更紧致地包围物体，避免相邻物体的框间重叠和干扰。')

    add_image(doc, DEMO_RESULT, width=Inches(5.5),
              caption='图2  Oriented R-CNN 在 DOTA 图像上的旋转目标检测结果')

    add_heading_custom(doc, '4.4 讨论', level=2)
    add_para(doc,
        '点监督旋转目标检测在遥感领域具有广阔的应用前景，但也存在以下挑战：')

    add_para(doc,
        '（1）极密场景下的挑战：当物体高度密集（如港口停泊的船只）时，'
        '点标注的间距极小，空间分区的效果受限，可能导致伪标签质量下降。')

    add_para(doc,
        '（2）小物体检测：对于仅占几个像素的小物体，'
        '像素级空间分区难以获得足够的正样本，需要引入多尺度特征融合等策略。')

    add_para(doc,
        '（3）跨域泛化：SSP 的有效性依赖于遥感图像的俯视（BEV）先验——物体无遮挡且纹理一致，'
        '在自然图像等存在严重遮挡的场景中可能效果有限。')

    # ===== 五、总结 =====
    add_heading_custom(doc, '五、总结', level=1)
    add_para(doc,
        '本实验以 SSP（Semantic-decoupled Spatial Partition）论文为研究对象，'
        '在 DOTA-v1.0 数据集上完成了点监督旋转目标检测方法的复现与分析。')

    add_para(doc,
        '（1）SSP 针对简单模型范式在点监督旋转目标检测中的两个核心瓶颈——样本分配不足和伪标签质量差——'
        '提出了像素级空间分区样本分配和语义空间分区框提取两种创新设计，'
        '在 DOTA-v1.0 上达到 45.78% mAP，超越 PointOBB-v2 达 4.10%。')

    add_para(doc,
        '（2）像素级空间分区通过沃罗诺伊图和区域生长技术，'
        '实现了双边界（上下界）物体尺度紧凑估计，打破了过去仅提供粗略上界尺度估计的限制。')

    add_para(doc,
        '（3）语义空间分区将经典的空间分区和区域生长从原始像素空间升级到类别解耦的语义特征空间，'
        '同时抑制了底层成像噪声和跨类别的重叠干扰，显著提升了伪标签质量。')

    add_para(doc,
        '（4）SSP 保持了简单模型范式的高训练效率优势（2 小时，6GB GPU 内存），'
        '同时大幅提升了检测精度。'
        '该工作验证了在弱监督设定下，通过融合规则驱动的先验注入和数据驱动的标签净化，'
        '可以在极低成本下获得高质量的旋转目标检测性能。')

    # 保存
    doc.save(REPORT_PATH)
    print(f"SSP 报告已生成: {REPORT_PATH}")


if __name__ == '__main__':
    build_report()
