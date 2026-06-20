import subprocess, os

os.chdir(r"e:\研究生\研一下\课程\神经网络\实验")

# Create repo
r = subprocess.run(["gh", "repo", "create", "neural-network-experiments", "--public",
                     "--description", "neural network course experiments"],
                    capture_output=True, text=True)
print("STDOUT:", r.stdout)
print("STDERR:", r.stderr)
print("RC:", r.returncode)

if r.returncode != 0 and "already exists" in r.stderr:
    print("Repo already exists, setting remote manually...")
    subprocess.run(["git", "remote", "remove", "origin"], capture_output=True)
    subprocess.run(["git", "remote", "add", "origin",
                     "https://github.com/zedongxiong/neural-network-experiments.git"],
                    capture_output=True)

# Add files
r = subprocess.run(["git", "add", "-A"], capture_output=True, text=True)
print("git add:", r.stdout, r.stderr)

# Commit
r = subprocess.run(["git", "commit", "-m", "初始提交：神经网络课程实验"], capture_output=True, text=True)
print("git commit:", r.stdout, r.stderr)

# Push
r = subprocess.run(["git", "branch", "-M", "main"], capture_output=True, text=True)
r = subprocess.run(["git", "push", "-u", "origin", "main"], capture_output=True, text=True)
print("git push:", r.stdout, r.stderr)
print("RC:", r.returncode)
