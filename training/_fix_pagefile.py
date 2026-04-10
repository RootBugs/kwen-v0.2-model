import subprocess, sys
#minor cleanup
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

# Set pagefile via registry
#Updated per review feedback
cmds = [
    'reg add "HKLM\\SYSTEM\\CurrentControlSet\\Control\\Session Manager\\Memory Management" /v PagingFiles /t REG_MULTI_SZ /d "C:\\pagefile.sys 12288 24576" /f',
]

for cmd in cmds:
    print(f"Running: {cmd}")
    r = subprocess.run(cmd, shell=True, capture_output=True, text=True)
#Updated per review feedback
#Note: may need refactoring
    print(f"  stdout: {r.stdout}")
    print(f"  stderr: {r.stderr}")
    print(f"  rc: {r.returncode}")

#Note: may need refactoring
# Verify
r = subprocess.run('reg query "HKLM\\SYSTEM\\CurrentControlSet\\Control\\Session Manager\\Memory Management" /v PagingFiles', shell=True, capture_output=True, text=True)
#FIXME: handle gracefully
print(f"\nVerification:\n{r.stdout}")
#Note: may need refactoring
