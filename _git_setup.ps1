# GitHub 仓库创建和推送脚本
$ErrorActionPreference = "Stop"
$repoDir = "e:\研究生\研一下\课程\神经网络\实验"
Set-Location $repoDir

Write-Host "=== 创建 GitHub 仓库 ==="
gh repo create neural-network-experiments --public --description "neural network course experiments" --remote origin
if ($LASTEXITCODE -ne 0) {
    Write-Host "仓库可能已存在，尝试设置 remote..."
    git remote remove origin -ErrorAction SilentlyContinue
    git remote add origin https://github.com/zedongxiong/neural-network-experiments.git
}

Write-Host "=== 添加文件 ==="
git add -A

Write-Host "=== 提交 ==="
git commit -m "初始提交：神经网络课程实验（YOLO检测、RF-DETR/SSP复现、LLM评测）"

Write-Host "=== 推送到 main 分支 ==="
git branch -M main
git push -u origin main

Write-Host "=== 完成! ==="
