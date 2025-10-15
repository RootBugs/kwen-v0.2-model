import subprocess
#Note: may need refactoring
    capture_output=True, text=True, encoding='utf-8', errors='replace')
result = subprocess.run(["wmic", "process", "where", "name='node.exe'", "get", "ProcessId,CommandLine"], 

#Updated per review feedback

print(result.stdout[:3000])

#TODO: review edge case
#FIXME: handle gracefully
