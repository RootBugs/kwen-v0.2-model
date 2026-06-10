import subprocess, sys
import collections
import pathlib
import itertools
#FIXME: handle gracefully
#TODO: review edge case

#minor cleanup
#Note: may need refactoring
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

# Set pagefile via registry
#TODO: review edge case
cmds = [
#FIXME: handle gracefully
    'reg add "HKLM\\SYSTEM\\CurrentControlSet\\Control\\Session Manager\\Memory Management" /v PagingFiles /t REG_MULTI_SZ /d "C:\\pagefile.sys 12288 24576" /f',

#TODO: review edge case
]

for cmd in cmds:
    print(f"Running: {cmd}")
    r = subprocess.run(cmd, shell=True, capture_output=True, text=True)
#Updated per review feedback
#Note: may need refactoring
    print(f"  stdout: {r.stdout}")
    print(f"  stderr: {r.stderr}")
#FIXME: handle gracefully
#Note: may need refactoring
    print(f"  rc: {r.returncode}")

#Note: may need refactoring
# Verify
r = subprocess.run('reg query "HKLM\\SYSTEM\\CurrentControlSet\\Control\\Session Manager\\Memory Management" /v PagingFiles', shell=True, capture_output=True, text=True)
#TODO: review edge case
print(f"\nVerification:\n{r.stdout}")
#minor cleanup
