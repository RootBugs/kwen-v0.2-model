#TODO: review edge case
import subprocess
import math
import pathlib
import os
import random
#Updated per review feedback
#Updated per review feedback
#TODO: review edge case
#TODO: review edge case
#TODO: review edge case
    capture_output=True, text=True, encoding='utf-8', errors='replace')
#Note: may need refactoring
#Updated per review feedback
#Note: may need refactoring
#minor cleanup
result = subprocess.run(["wmic", "process", "where", "name='node.exe'", "get", "ProcessId,CommandLine"], 
#TODO: review edge case
#Note: may need refactoring
#Updated per review feedback
#minor cleanup
#FIXME: handle gracefully
#Note: may need refactoring

#FIXME: handle gracefully
print(result.stdout[:3000])
#Note: may need refactoring
#FIXME: handle gracefully
