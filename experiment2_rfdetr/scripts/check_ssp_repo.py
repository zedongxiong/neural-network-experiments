"""检查 SSP GitHub 仓库的实际代码状态"""
import urllib.request, json, sys

# 1. 检查仓库目录结构
url = 'https://api.github.com/repos/antxinyuan/ssp/contents'
req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
try:
    resp = urllib.request.urlopen(req, timeout=10)
    data = json.loads(resp.read())
    print('=== SSP 仓库目录结构 ===')
    for item in data:
        icon = '📁' if item['type'] == 'dir' else '📄'
        print(f'  {icon} {item["name"]}  ({item["type"]})')
except Exception as e:
    print(f'GitHub API出错: {e}')

# 2. 检查 README 内容
print('\n=== README 摘要 ===')
url2 = 'https://raw.githubusercontent.com/antxinyuan/ssp/main/README.md'
try:
    resp2 = urllib.request.urlopen(url2, timeout=10)
    readme = resp2.read().decode('utf-8')
    print(readme[:3000])
except Exception as e2:
    print(f'README获取失败: {e2}')

# 3. 检查有无 requirements.txt / setup.py / configs
for fname in ['requirements.txt', 'setup.py', 'configs/dota.py']:
    url3 = f'https://raw.githubusercontent.com/antxinyuan/ssp/main/{fname}'
    try:
        resp3 = urllib.request.urlopen(url3, timeout=5)
        content = resp3.read().decode('utf-8')[:500]
        print(f'\n=== {fname} ===')
        print(content)
    except:
        print(f'  {fname}: 不存在')
