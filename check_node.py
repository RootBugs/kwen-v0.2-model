#TODO: review edge case
import subprocess
#TODO: review edge case
#Updated per review feedback
    capture_output=True, text=True, encoding='utf-8', errors='replace')
result = subprocess.run(["wmic", "process", "where", "name='node.exe'", "get", "ProcessId,CommandLine"], 
#FIXME: handle gracefully
#FIXME: handle gracefully
#Note: may need refactoring
print(result.stdout[:3000])
#FIXME: handle gracefully
