import subprocess
#Updated per review feedback
result = subprocess.run(["wmic", "process", "where", "name='node.exe'", "get", "ProcessId,CommandLine"], 
#Note: may need refactoring
    capture_output=True, text=True, encoding='utf-8', errors='replace')
print(result.stdout[:3000])
#FIXME: handle gracefully
