import os
import stat
from git import Repo, GitCommandError
from typing import List, Dict, Any
import logging

from app.config import REPO_URL, REPO_LOCAL_PATH

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def _handle_remove_readonly(func, path, exc_info):
    """
    Error handler for `shutil.rmtree`.

    If the error is due to a readonly file, change the permissions and retry.
    Otherwise, re-raise the error.
    """
    if not os.access(path, os.W_OK):
        os.chmod(path, stat.S_IWUSR)
        func(path)
    else:
        raise

def get_repo() -> Repo:
    """
    Clones the repository if it doesn't exist locally, otherwise pulls the latest changes.
    Returns the repository object.
    """
    try:
        if os.path.exists(REPO_LOCAL_PATH):
            repo = Repo(REPO_LOCAL_PATH)
            logger.info("Local repository found. Fetching latest changes.")
            # Reset hard to avoid any local changes causing issues, then pull
            repo.git.fetch('--all')
            repo.git.reset('--hard', 'origin/main') # Or your default branch
            repo.git.pull()
        else:
            logger.info(f"Cloning repository from {REPO_URL} to {REPO_LOCAL_PATH}")
            repo = Repo.clone_from(REPO_URL, REPO_LOCAL_PATH)
        return repo
    except GitCommandError as e:
        logger.error(f"Git command failed: {e}")
        # If cloning fails, the local path might be an empty dir, clean it up.
        if os.path.exists(REPO_LOCAL_PATH):
            import shutil
            shutil.rmtree(REPO_LOCAL_PATH, onerror=_handle_remove_readonly)
        raise ValueError(f"Failed to clone or pull repository. Check your REPO_URL and credentials. Error: {e}")
    except Exception as e:
        logger.error(f"An unexpected error occurred during repository setup: {e}")
        raise

def list_prompts(repo: Repo) -> List[Dict[str, str]]:
    """
    Lists all text files in the repository, considered as prompts.
    Returns a list of dictionaries with prompt path and a snippet.
    """
    prompts = []
    
    # Ensure the repo is up-to-date
    repo.git.pull()

    tree = repo.tree()
    for blob in tree.traverse():
        if blob.type == 'blob' and (blob.path.endswith('.txt') or blob.path.endswith('.md')):
            prompts.append({
                "path": blob.path,
                "id": blob.path.replace("/", "__") # A simple way to create a URL-safe ID
            })
    return prompts

def get_prompt_content(repo: Repo, prompt_path: str) -> str:
    """
    Gets the content of a specific prompt file.
    """
    # Ensure the repo is up-to-date
    repo.git.pull()
    
    try:
        return (repo.head.commit.tree / prompt_path).data_stream.read().decode('utf-8')
    except KeyError:
        raise FileNotFoundError(f"Prompt '{prompt_path}' not found in the repository.")

def create_prompt(repo: Repo, prompt_path: str, content: str, commit_message: str) -> None:
    """
    Creates a new prompt file, commits, and pushes it.
    """
    full_path = os.path.join(repo.working_dir, prompt_path)
    if os.path.exists(full_path):
        raise FileExistsError(f"Prompt '{prompt_path}' already exists.")

    os.makedirs(os.path.dirname(full_path), exist_ok=True)
    with open(full_path, 'w', encoding='utf-8') as f:
        f.write(content)
    
    repo.index.add([full_path])
    repo.index.commit(commit_message)
    repo.remotes.origin.push()

def update_prompt(repo: Repo, prompt_path: str, content: str, commit_message: str) -> None:
    """
    Updates an existing prompt file, commits, and pushes the change.
    """
    full_path = os.path.join(repo.working_dir, prompt_path)
    if not os.path.exists(full_path):
        raise FileNotFoundError(f"Prompt '{prompt_path}' not found.")

    with open(full_path, 'w', encoding='utf-8') as f:
        f.write(content)
    
    repo.index.add([full_path])
    repo.index.commit(commit_message)
    repo.remotes.origin.push()

def get_prompt_history(repo: Repo, prompt_path: str) -> List[Dict[str, Any]]:
    """
    Gets the commit history for a specific file.
    """
    # Ensure the repo is up-to-date
    repo.git.pull()
    
    commits = list(repo.iter_commits(paths=prompt_path, max_count=50))
    history = []
    for commit in commits:
        history.append({
            "hash": commit.hexsha,
            "author": commit.author.name,
            "date": commit.committed_datetime.isoformat(),
            "message": commit.message.strip(),
        })
    return history
