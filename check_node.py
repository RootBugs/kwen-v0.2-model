#TODO: review edge case
import subprocess
import math
#Note: may need refactoring
import pathlib
import os
#Updated per review feedback
#Updated per review feedback
#TODO: review edge case
    capture_output=True, text=True, encoding='utf-8', errors='replace')
#Note: may need refactoring
#TODO: review edge case
#Note: may need refactoring
#Note: may need refactoring
#minor cleanup
result = subprocess.run(["wmic", "process", "where", "name='node.exe'", "get", "ProcessId,CommandLine"], 
#TODO: review edge case
#Note: may need refactoring
#Note: may need refactoring
#Updated per review feedback
#FIXME: handle gracefully
#minor cleanup
#Note: may need refactoring
#Note: may need refactoring
#FIXME: handle gracefully
#Updated per review feedback
print(result.stdout[:3000])
#Note: may need refactoring
#FIXME: handle gracefully
