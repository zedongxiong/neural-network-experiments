import os
roboflow_dir = os.path.expanduser('~/.roboflow/models/')
if os.path.exists(roboflow_dir):
    files = [(f, os.path.getsize(os.path.join(roboflow_dir, f))) for f in os.listdir(roboflow_dir)]
    for f, sz in files:
        print(f'{f}: {sz/1024/1024:.1f} MB')
else:
    print('目录不存在')
