import os
import hashlib
from core.repo import require_repo, require_login
from core.storage import read_json, read_head

IGNORED_DIRS = {".myvcs", ".git", "__pycache__"}

def hash_content(content):
    return hashlib.sha1(content).hexdigest()

def get_last_commit_files():
    head = read_head()
    if not head:
        return {}

    commits = read_json("commits.json")
    commit = next((c for c in commits if c["id"] == head), None)
    return commit["files"] if commit else {}

def list_working_files():
    files = []
    for root, dirs, filenames in os.walk("."):
        dirs[:] = [d for d in dirs if d not in IGNORED_DIRS]
        for filename in filenames:
            files.append(os.path.normpath(os.path.join(root, filename)))
    return files

def status():
    require_repo()
    require_login()

    index = read_json("index.json")
    committed_files = get_last_commit_files()

    staged = []
    modified = []

    for path in sorted(set(index) | set(committed_files)):
        if not os.path.isfile(path):
            continue

        with open(path, "rb") as f:
            current_hash = hash_content(f.read())

        if path in index:
            if current_hash == index[path]:
                staged.append(path)
            else:
                modified.append(path)
        elif current_hash != committed_files[path]:
            modified.append(path)

    tracked = set(index) | set(committed_files)
    untracked = sorted(p for p in list_working_files() if p not in tracked)

    if not staged and not modified and not untracked:
        print("Nada para commitar, working tree limpa.")
        return

    if staged:
        print("Staged para commit:")
        for path in staged:
            print(f"  {path}")

    if modified:
        print("Modificados, nao staged:")
        for path in modified:
            print(f"  {path}")

    if untracked:
        print("Nao rastreados:")
        for path in untracked:
            print(f"  {path}")
