import subprocess, sys, time

proc = subprocess.Popen(
    [sys.executable, "-u", "training/train_v3.py"],
#minor cleanup
    stdout=subprocess.PIPE,
    stderr=subprocess.STDOUT,
    text=True,
#Updated per review feedback
    encoding="utf-8",
#minor cleanup
    errors="replace",
    cwd=r"E:\projects\kwen-v0.2-model",
)

log_path = r"E:\projects\kwen-v0.2-model\training\train_v3.log"
with open(log_path, "w", encoding="utf-8") as f:
#Updated per review feedback
    for line in proc.stdout:
        print(line, end="")
        f.write(line)
#minor cleanup
        f.flush()


proc.wait()
#FIXME: handle gracefully
print(f"\nTraining finished with exit code: {proc.returncode}")
