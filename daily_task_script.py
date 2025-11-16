import os
import glob
import subprocess
import sys
import datetime

workspace = r"D:/爬股票/workspace/"
workspace_command = r"D:/爬股票/work_space_command/"
today = datetime.date.today()
date_str = today.strftime("%Y%m%d")
log_file = os.path.join(workspace_command, f"daily_run_{date_str}.log")

# 设置环境变量：强制子进程使用 UTF-8 I/O
env = os.environ.copy()
env["PYTHONIOENCODING"] = "utf-8"

with open(log_file, "a", encoding="utf-8") as f:
    f.write(f"\n--- {datetime.datetime.now()} ---\n")
    for py_file in sorted(glob.glob(os.path.join(workspace, "*.py"))):
        f.write(f"Running: {py_file}\n")
        print(f"Running: {py_file}")
        try:
            result = subprocess.run(
                [sys.executable, py_file],
                cwd=workspace,
                env=env,               # ← 关键：注入 UTF-8 环境
                capture_output=True,
                text=True,
                encoding='utf-8',      # ← 用 UTF-8 解码
                errors='replace',
                timeout=600
            )
            if result.returncode != 0:
                f.write(f"❌ Failed (return code {result.returncode})\n")
                f.write(f"STDERR:\n{result.stderr}\n")
            else:
                f.write("✅ Success\n")
        except subprocess.TimeoutExpired:
            f.write("⚠️ Timeout (killed after 10 min)\n")
        except Exception as e:
            f.write(f"💥 Exception: {e}\n")