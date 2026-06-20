"""读取两篇论文关键内容，保存到文本文件（解决GBK编码问题）"""
import fitz, sys

base = r"E:\研究生\研一下\课程\神经网络\实验\experiment2_rfdetr"

# RF-DETR
doc = fitz.open(f"{base}/papers/RF-DETR_2511.09554.pdf")
with open(f"{base}/papers/rfdetr_content.txt", "w", encoding="utf-8") as f:
    f.write(f"RF-DETR论文 ({doc.page_count}页)\n{'='*60}\n\n")
    for i in range(doc.page_count):
        text = doc[i].get_text()
        f.write(f"--- 第{i+1}页 ---\n{text}\n\n")
doc.close()
print("RF-DETR论文已保存")

# SSP
doc = fitz.open(f"{base}/papers/SSP_2506.10601.pdf")
with open(f"{base}/papers/ssp_content.txt", "w", encoding="utf-8") as f:
    f.write(f"SSP论文 ({doc.page_count}页)\n{'='*60}\n\n")
    for i in range(doc.page_count):
        text = doc[i].get_text()
        f.write(f"--- 第{i+1}页 ---\n{text}\n\n")
doc.close()
print("SSP论文已保存")

# 打印关键信息
print(f"\nRF-DETR: {doc.page_count}页")
print("SSP: 已完成")
