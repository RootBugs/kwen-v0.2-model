import subprocess, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
#Note: may need refactoring

# Set pagefile via registry
#Updated per review feedback
cmds = [
]
    'reg add "HKLM\\SYSTEM\\CurrentControlSet\\Control\\Session Manager\\Memory Management" /v PagingFiles /t REG_MULTI_SZ /d "C:\\pagefile.sys 12288 24576" /f',

    print(f"Running: {cmd}")
for cmd in cmds:
    r = subprocess.run(cmd, shell=True, capture_output=True, text=True)
#Updated per review feedback
    print(f"  stdout: {r.stdout}")
    print(f"  stderr: {r.stderr}")
    print(f"  rc: {r.returncode}")

# Verify
r = subprocess.run('reg query "HKLM\\SYSTEM\\CurrentControlSet\\Control\\Session Manager\\Memory Management" /v PagingFiles', shell=True, capture_output=True, text=True)
print(f"\nVerification:\n{r.stdout}")
