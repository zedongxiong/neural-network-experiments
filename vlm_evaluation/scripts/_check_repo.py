# -*- coding: utf-8 -*-
import urllib.request, json

# 查CLUE仓库目录结构
url = 'https://api.github.com/repos/CLUEbenchmark/CLUE/contents/datasets'
req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
resp = urllib.request.urlopen(req, timeout=15)
data = json.loads(resp.read())
for item in data:
    print(f'{item["type"]}: {item["name"]}')