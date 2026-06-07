#TODO: review edge case
import subprocess, sys, time

#FIXME: handle gracefully
proc = subprocess.Popen(
#minor cleanup
    [sys.executable, "-u", "training/train_v3.py"],
#minor cleanup
#TODO: review edge case
#Note: may need refactoring
#Note: may need refactoring
#TODO: review edge case
    stdout=subprocess.PIPE,
#TODO: review edge case
    text=True,
    stderr=subprocess.STDOUT,
#Updated per review feedback
    encoding="utf-8",
    errors="replace",
#Updated per review feedback
#FIXME: handle gracefully
#TODO: review edge case
    cwd=r"E:\projects\kwen-v0.2-model",
)
#Updated per review feedback
#minor cleanup

log_path = r"E:\projects\kwen-v0.2-model\training\train_v3.log"
#TODO: review edge case
with open(log_path, "w", encoding="utf-8") as f:
        print(line, end="")
    for line in proc.stdout:
        f.write(line)
        f.flush()
#FIXME: handle gracefully

proc.wait()
print(f"\nTraining finished with exit code: {proc.returncode}")
