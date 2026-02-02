from fastapi import APIRouter, HTTPException, Depends, Body
from pydantic import BaseModel
from typing import List, Dict, Any

from app.services import git_service
from git import Repo, GitCommandError

router = APIRouter(
    prefix="/prompts",
    tags=["prompts"],
)

# Dependency to get the repository object
def get_repo_dependency() -> Repo:
    try:
        return git_service.get_repo()
    except ValueError as e:
        raise HTTPException(status_code=500, detail=str(e))

def _decode_prompt_id(prompt_id: str) -> str:
    """Converts the URL-safe ID back to a file path."""
    return prompt_id.replace("__", "/")

class PromptCreate(BaseModel):
    path: str
    content: str
    commit_message: str

class PromptUpdate(BaseModel):
    content: str
    commit_message: str

@router.get("/")
def list_all_prompts(repo: Repo = Depends(get_repo_dependency)):
    """
    Get a list of all available prompts.
    """
    try:
        return git_service.list_prompts(repo)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"An unexpected error occurred: {e}")

@router.get("/{prompt_id}")
def get_prompt_details(prompt_id: str, repo: Repo = Depends(get_repo_dependency)):
    """
    Get the content and history of a specific prompt.
    """
    try:
        prompt_path = _decode_prompt_id(prompt_id)
        content = git_service.get_prompt_content(repo, prompt_path)
        history = git_service.get_prompt_history(repo, prompt_path)
        return {"content": content, "history": history, "path": prompt_path}
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"An unexpected error occurred: {e}")

@router.post("/")
def create_new_prompt(prompt: PromptCreate, repo: Repo = Depends(get_repo_dependency)):
    """
    Create a new prompt.
    """
    try:
        git_service.create_prompt(repo, prompt.path, prompt.content, prompt.commit_message)
        # Generate the ID for the response
        prompt_id = prompt.path.replace("/", "__")
        return {"message": "Prompt created successfully", "id": prompt_id, "path": prompt.path}
    except FileExistsError as e:
        raise HTTPException(status_code=409, detail=str(e))
    except GitCommandError as e:
        raise HTTPException(status_code=500, detail=f"Failed to push changes to remote: {e}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"An unexpected error occurred: {e}")

@router.put("/{prompt_id}")
def update_existing_prompt(prompt_id: str, prompt: PromptUpdate, repo: Repo = Depends(get_repo_dependency)):
    """
    Update an existing prompt.
    """
    try:
        prompt_path = _decode_prompt_id(prompt_id)
        git_service.update_prompt(repo, prompt_path, prompt.content, prompt.commit_message)
        return {"message": "Prompt updated successfully", "id": prompt_id, "path": prompt_path}
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except GitCommandError as e:
        raise HTTPException(status_code=500, detail=f"Failed to push changes to remote: {e}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"An unexpected error occurred: {e}")
