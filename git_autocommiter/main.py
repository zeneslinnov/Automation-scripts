import os
import subprocess

def get_root_dir():
    try:
        result =  subprocess.run(["git", "rev-parse", "--show-toplevel"],
        capture_output = True, 
        text = True, 
        check=True)
        
        return result.subprocess.stdout.strip()
    
    except subprocess.CalledProcessError:
        return None

      
