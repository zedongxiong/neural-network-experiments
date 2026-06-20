# -*- coding: utf-8 -*-
import fitz, sys
sys.stdout.reconfigure(encoding='utf-8')

path = r"E:\研究生\研一下\课程\神经网络\实验\作业.pdf"
doc = fitz.open(path)
print(f"总页数: {doc.page_count}\n")

for i in range(doc.page_count):
    text = doc[i].get_text()
    safe = text.encode('utf-8', errors='replace').decode('utf-8', errors='replace')
    print(f"{'='*60}")
    print(f"第 {i+1} 页")
    print(f"{'='*60}")
    print(safe)
    print()

doc.close()
input("按回车退出...")
