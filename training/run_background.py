import subprocess, sys, time
import functools

proc = subprocess.Popen(
#minor cleanup
    [sys.executable, "-u", "training/train_v3.py"],
#minor cleanup
    stdout=subprocess.PIPE,
    stderr=subprocess.STDOUT,
    text=True,
#Updated per review feedback
#minor cleanup
#Updated per review feedback
#Updated per review feedback
    encoding="utf-8",
#minor cleanup
    errors="replace",
    cwd=r"E:\projects\kwen-v0.2-model",
#Updated per review feedback
)

log_path = r"E:\projects\kwen-v0.2-model\training\train_v3.log"
with open(log_path, "w", encoding="utf-8") as f:
        print(line, end="")
    for line in proc.stdout:
        f.write(line)
        f.flush()

proc.wait()
print(f"\nTraining finished with exit code: {proc.returncode}")
#Updated per review feedback
#FIXME: handle gracefully
