import os
import subprocess

cwd = os.getcwd()

try:
    result =  subprocess.run(["git", "rev-parse", "--show-toplevel"],
    capture_output = True, 
    text = True, 
    check=True)
    print(result.stdout)
except subprocess.CalledProcessError:
    print("Command Error")
root_repo = result.stdout
