import json
with open(r'e:\研究生\研一下\课程\神经网络\实验\experiment2_rfdetr\dataset\valid\_annotations.coco.json') as f:
    coco = json.load(f)

from collections import Counter
img_obj = Counter()
for ann in coco['annotations']:
    img_obj[ann['image_id']] += 1

print(f'验证集共 {len(coco["images"])} 张图, {len(coco["annotations"])} 个GT框')
print(f'平均每张图 {len(coco["annotations"])/len(coco["images"]):.2f} 个目标')
print()

import random
random.seed(42)
samples = random.sample(coco['images'], min(15, len(coco['images'])))
print('15张抽样图的GT目标数:')
total_gt = 0
for img in samples:
    n = img_obj.get(img['id'], 0)
    total_gt += n
    print(f'  {img["file_name"]}: {n} 个GT框')
print(f'15张共 {total_gt} 个GT框, 平均 {total_gt/15:.1f}/张')
print()
print(f'模型检测到 34 个目标 (threshold=0.3)')
if total_gt > 0:
    print(f'如果GT共{total_gt}个, 则召回率约 {34/total_gt*100:.1f}%')

# Also show GT bbox areas to understand object sizes
areas = [ann['area'] for ann in coco['annotations']]
print(f'\nGT框面积统计: min={min(areas):.0f}, max={max(areas):.0f}, avg={sum(areas)/len(areas):.0f}')
small = sum(1 for a in areas if a < 1024)
medium = sum(1 for a in areas if 1024 <= a < 9216)
large = sum(1 for a in areas if a >= 9216)
print(f'小目标(<32x32): {small}, 中目标: {medium}, 大目标(>=96x96): {large}')
