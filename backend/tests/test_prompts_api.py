import pytest
from fastapi.testclient import TestClient
from unittest.mock import MagicMock, patch

def test_read_root(client: TestClient):
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "message": "Welcome to Prompt Forge API"}

def test_list_all_prompts(client: TestClient, mock_get_repo):
    mock_repo_instance = mock_get_repo.return_value
    mock_repo_instance.git.pull.return_value = None # Mock pull success
    mock_repo_instance.tree.traverse.return_value = [
        MagicMock(type='blob', path='category/prompt1.txt'),
        MagicMock(type='blob', path='general/prompt2.md'),
    ]
    
    response = client.get("/prompts")
    assert response.status_code == 200
    assert response.json() == [
        {"path": "category/prompt1.txt", "id": "category__prompt1.txt"},
        {"path": "general/prompt2.md", "id": "general__prompt2.md"},
    ]

def test_get_prompt_details(client: TestClient, mock_get_repo):
    mock_repo_instance = mock_get_repo.return_value
    mock_repo_instance.git.pull.return_value = None # Mock pull success
    mock_repo_instance.head.commit.tree.__truediv__.return_value.data_stream.read.return_value = b"Test content"
    mock_repo_instance.iter_commits.return_value = [
        MagicMock(hexsha="hash1", author=MagicMock(name="Author1"), committed_datetime=MagicMock(isoformat=lambda: "2023-01-01T12:00:00"), message="Commit message 1")
    ]

    response = client.get("/prompts/category__prompt1.txt")
    assert response.status_code == 200
    assert response.json()["content"] == "Test content"
    assert len(response.json()["history"]) == 1
    assert response.json()["history"][0]["hash"] == "hash1"
    assert response.json()["path"] == "category/prompt1.txt"

def test_get_prompt_details_not_found(client: TestClient, mock_get_repo):
    mock_repo_instance = mock_get_repo.return_value
    mock_repo_instance.git.pull.return_value = None # Mock pull success
    mock_repo_instance.head.commit.tree.__truediv__.side_effect = KeyError("File not found")
    
    response = client.get("/prompts/nonexistent__prompt.txt")
    assert response.status_code == 404
    assert "Prompt 'nonexistent/prompt.txt' not found" in response.json()["detail"]

def test_create_new_prompt(client: TestClient, mock_get_repo):
    mock_repo_instance = mock_get_repo.return_value
    
    with patch("os.path.exists", return_value=False), \
         patch("builtins.open", MagicMock()), 
         patch("os.makedirs"):
        
        response = client.post("/prompts", json={
            "path": "new/prompt.txt",
            "content": "New prompt content",
            "commit_message": "Add new prompt"
        })
        assert response.status_code == 200
        assert response.json()["message"] == "Prompt created successfully"
        assert response.json()["id"] == "new__prompt.txt"
        
        mock_repo_instance.index.add.assert_called_once()
        mock_repo_instance.index.commit.assert_called_once_with("Add new prompt")
        mock_repo_instance.remotes.origin.push.assert_called_once()

def test_create_new_prompt_already_exists(client: TestClient, mock_get_repo):
    mock_repo_instance = mock_get_repo.return_value
    
    with patch("os.path.exists", return_value=True):
        response = client.post("/prompts", json={
            "path": "existing/prompt.txt",
            "content": "Content",
            "commit_message": "Message"
        })
        assert response.status_code == 409
        assert "Prompt 'existing/prompt.txt' already exists" in response.json()["detail"]

def test_update_existing_prompt(client: TestClient, mock_get_repo):
    mock_repo_instance = mock_get_repo.return_value
    
    with patch("os.path.exists", return_value=True), \
         patch("builtins.open", MagicMock()):
        
        response = client.put("/prompts/existing__prompt.txt", json={
            "content": "Updated content",
            "commit_message": "Update existing prompt"
        })
        assert response.status_code == 200
        assert response.json()["message"] == "Prompt updated successfully"
        
        mock_repo_instance.index.add.assert_called_once()
        mock_repo_instance.index.commit.assert_called_once_with("Update existing prompt")
        mock_repo_instance.remotes.origin.push.assert_called_once()

def test_update_existing_prompt_not_found(client: TestClient, mock_get_repo):
    mock_repo_instance = mock_get_repo.return_value
    
    with patch("os.path.exists", return_value=False):
        response = client.put("/prompts/nonexistent__prompt.txt", json={
            "content": "Updated content",
            "commit_message": "Update nonexistent prompt"
        })
        assert response.status_code == 404
        assert "Prompt 'nonexistent/prompt.txt' not found" in response.json()["detail"]
