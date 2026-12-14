from pathlib import Path
import sys
import subprocess

def is_git_repo():
    currdir = Path.cwd()

    while True:
        git_folder = currdir/".git"
        if git_folder.exists():
            result = subprocess.run(["git", "rev-parse", "--is-inside-work-tree"], 
                                    cwd=currdir, 
                                    capture_output=True, 
                                    text=True)
            if result.returncode == 0 and result.stdout.strip() == "true":
                return True
            else:
                return False
        if currdir.parent == currdir:
            break
        currdir = currdir.parent
    return False

def get_root_dir():
    try:
        result =  subprocess.run(["git", "rev-parse", "--show-toplevel"],
        capture_output = True, 
        text = True, 
        check=True)
        
        return result.stdout.strip()
    
    except subprocess.CalledProcessError:
        return None

def is_remote_repo_exist():
    try:
        result = subprocess.run(["git", "remote"], capture_output=True, text=True, check=True)
        if result.stdout.strip() == "":
            return False
        return True
    except subprocess.CalledProcessError as e:
        raise RuntimeError(f"Error: {e}")

def can_access_remote(active_curr_branch):
    name_result = subprocess.run(["git", "config", "--get", f"branch.{active_curr_branch}.remote"], capture_output=True, text=True)
    if name_result.returncode == 0:
        remote_name = name_result.stdout.strip()
        if remote_name == ".":
            raise RuntimeError("Not an external repository")
        elif remote_name == "":
            raise RuntimeError("Not a valid repository name")
        result = subprocess.run(["git", "ls-remote", remote_name], capture_output=True, text=True)
        if result.returncode == 0:
            return True
        raise RuntimeError(f"Error: {result.stderr}")
    raise RuntimeError(f"Error: {name_result.stderr}")

def is_upstream_configured(active_curr_branch):
    is_remote_configured = subprocess.run(["git", "config", "--get", f"branch.{active_curr_branch}.remote"], capture_output=True, text=True)
    if is_remote_configured.returncode == 1:
        return False
    elif is_remote_configured.returncode != 0:
        raise RuntimeError(f"Error: {is_remote_configured.stderr}")
    
    is_dest_configured = subprocess.run(["git", "config", "--get", f"branch.{active_curr_branch}.merge"], capture_output=True, text=True)
    if is_dest_configured.returncode == 1:
        return False
    elif is_dest_configured.returncode != 0:
        raise RuntimeError(f"Error: {is_dest_configured.stderr}")
    
    return True

def has_untracked_files():
    try:
        result = subprocess.run(["git", "ls-files","--others", "--exclude-standard"], capture_output=True, text=True, check=True)
        untracked_files = result.stdout.strip()
        if untracked_files == "":
            return False
        else:
            return True
    except subprocess.CalledProcessError as e:
        raise RuntimeError(f"Error: {e}")

def has_unstaged_changes():
    result = subprocess.run(["git", "diff", "--exit-code"], capture_output=True, text=True)
    if result.returncode == 0:
        return False
    elif result.returncode == 1:
        return True
    raise RuntimeError(f"Error: {result.stderr}")

def has_staged_changes():
    result = subprocess.run(["git", "diff", "--cached", "--exit-code"], capture_output=True, text=True)
    if result.returncode == 0:
        return False
    elif result.returncode == 1:
        return True
    raise RuntimeError(f"Error: {result.stderr}")

def has_unpushed_commits():
    fetch_result = subprocess.run(["git", "fetch"], capture_output=True, text=True)
    if fetch_result.returncode != 0:
        raise RuntimeError(f"Error: {fetch_result.stderr}")

    result = subprocess.run(["git", "rev-list", "--left-right", "--count", "HEAD...@{u}"], capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(f"Error: {result.stderr}")

    try:
        loc, ups = result.stdout.strip().split()
        loc = int(loc)
        ups = int(ups)

        if loc > 0 and ups == 0:
            return True
        elif loc > 0 and ups > 0:
            raise RuntimeError("A divergent branch")
        else:
            return False
    except ValueError as e:
        raise RuntimeError(f"Error: {e}")

def get_remote_url(active_curr_branch):
    try:
        #checking if the current HEAD is detached
        subprocess.run(["git", "symbolic-ref", "-q", "HEAD"], check=True)

        #get the current remote repo name that is connected to the local repo by upstream branch
        remote_name = subprocess.run(["git", "config", "--get", f"branch.{active_curr_branch}.remote"], capture_output=True, text=True,check=True).stdout.strip()

        #get the current remote repo address that is connected to the local repo by upstream branch
        remote_url = subprocess.run(["git", "remote", "get-url", f"{remote_name}"], capture_output=True, text=True, check=True).stdout.strip()
    except subprocess.CalledProcessError as e:
        raise RuntimeError(f"Error: {e}")

    return remote_url

def get_active_curr_branch():
    result = subprocess.run(["git", "branch", "--show-current"], capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(f"Error: {result.stderr}")
    active_branch = result.stdout.strip()
    return active_branch

def has_head_detached():
    #checking if the current HEAD is detached
    result = subprocess.run(["git", "symbolic-ref", "-q", "HEAD"], capture_output=True, text=True)
    if result.returncode == 0:
        return False
    elif result.returncode == 1:
        return True
    raise RuntimeError(f"Error: {result.stderr}")

def stage_changes():
    try:
        subprocess.run(["git", "add", "."], check = True)
    except subprocess.CalledProcessError as e:
        raise RuntimeError(f"Error: {e}")

def commit_changes(message):
    try:
        subprocess.run(["git", "commit", "-m", message], check = True)
    except subprocess.CalledProcessError as e:
        raise RuntimeError(f"Error: {e}")

def push_changes():
    try:
        subprocess.run(["git", "push"], check = True)
    except subprocess.CalledProcessError as e:
        raise RuntimeError(f"Error: {e}")

def main():
    try:
        if not is_git_repo():
            raise RuntimeError("This is not a git repository")
        
        if not is_remote_repo_exist():
            raise RuntimeError("No remote repository found")
        
        if has_head_detached():
            raise RuntimeError("A detached HEAD occured")
        
        curr_branch = get_active_curr_branch()

        if can_access_remote(curr_branch):

            if not is_upstream_configured(curr_branch):
                raise RuntimeError("Upstream branch is not configured yet")

            if has_unstaged_changes() or has_untracked_files():
                stage_changes()
            else:
                print("There is no unstaged changes")

            if has_staged_changes():
                mess = input("Enter your commit message here: ")
                commit_changes(mess)
            else:
                print("There is no staged changes")

            if has_unpushed_commits():
                push_changes()
            else:
                print("No unpushed commits")

            print("Program finished!")
    except RuntimeError as e:
        print(f"Error: {e}")
        sys.exit(1)

main()