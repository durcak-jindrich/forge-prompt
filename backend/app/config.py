import os
from dotenv import load_dotenv

load_dotenv()

# Load the SSH command into the environment if it's provided
# This is crucial for GitPython to use the correct SSH key
git_ssh_command = os.getenv("GIT_SSH_COMMAND")
if git_ssh_command:
    os.environ["GIT_SSH_COMMAND"] = git_ssh_command

REPO_URL = os.getenv("REPO_URL")
REPO_LOCAL_PATH = os.getenv("REPO_LOCAL_PATH", "./repo")
FRONTEND_ORIGIN = os.getenv("FRONTEND_ORIGIN", "http://localhost:5173")

if not REPO_URL:
    print("Warning: REPO_URL environment variable is not set.")

