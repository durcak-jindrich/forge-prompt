import pytest
from unittest.mock import MagicMock, patch, mock_open
import os
import shutil

from app.services import git_service
from git import Repo, GitCommandError

# Mock the REPO_LOCAL_PATH and REPO_URL for testing
@pytest.fixture(autouse=True)
def mock_config():
    with patch("app.services.git_service.REPO_LOCAL_PATH", "/tmp/test_repo"), \
         patch("app.services.git_service.REPO_URL", "git@example.com/test_repo.git"):
        yield

def test_get_repo_clones_if_not_exists(mock_repo):
    with patch("os.path.exists", return_value=False), \
         patch("git.Repo.clone_from", return_value=mock_repo) as mock_clone:
        
        repo = git_service.get_repo()
        mock_clone.assert_called_once_with("git@example.com/test_repo.git", "/tmp/test_repo")
        assert repo == mock_repo

def test_get_repo_pulls_if_exists(mock_repo):
    with patch("os.path.exists", return_value=True):
        # Mock Repo constructor to return our mock_repo
        with patch("app.services.git_service.Repo", return_value=mock_repo) as mock_repo_constructor:
            repo = git_service.get_repo()
            mock_repo_constructor.assert_called_once_with("/tmp/test_repo")
            mock_repo.git.fetch.assert_called_once_with('--all')
            mock_repo.git.reset.assert_called_once_with('--hard', 'origin/main')
            mock_repo.git.pull.assert_called_once()
            assert repo == mock_repo

def test_get_repo_handles_clone_error():
    with patch("os.path.exists", return_value=False), \
         patch("git.Repo.clone_from", side_effect=GitCommandError("clone", 1, "error")),
         patch("os.path.exists", return_value=True), \
         patch("shutil.rmtree") as mock_rmtree: # Mock rmtree if cleanup happens
        with pytest.raises(ValueError, match="Failed to clone or pull repository"):
            git_service.get_repo()
        mock_rmtree.assert_called_once_with("/tmp/test_repo", onerror=git_service._handle_remove_readonly)


def test_list_prompts(mock_repo):
    mock_tree = MagicMock()
    mock_repo.head.commit.tree = mock_tree

    # Create mock blobs for .txt and .md files
    mock_blob_txt = MagicMock()
    mock_blob_txt.type = 'blob'
    mock_blob_txt.path = 'category/prompt1.txt'
    mock_blob_txt.id = 'category__prompt1.txt'

    mock_blob_md = MagicMock()
    mock_blob_md.type = 'blob'
    mock_blob_md.path = 'general/prompt2.md'
    mock_blob_md.id = 'general__prompt2.md'
    
    # Mock a non-text file
    mock_blob_img = MagicMock()
    mock_blob_img.type = 'blob'
    mock_blob_img.path = 'images/img.png'

    # Mock a tree (directory)
    mock_tree_dir = MagicMock()
    mock_tree_dir.type = 'tree'
    mock_tree_dir.path = 'category'

    mock_tree.traverse.return_value = [
        mock_tree_dir,
        mock_blob_txt,
        mock_blob_md,
        mock_blob_img,
    ]

    prompts = git_service.list_prompts(mock_repo)
    assert len(prompts) == 2
    assert {"path": "category/prompt1.txt", "id": "category__prompt1.txt"} in prompts
    assert {"path": "general/prompt2.md", "id": "general__prompt2.md"} in prompts
    mock_repo.git.pull.assert_called_once()

def test_get_prompt_content(mock_repo):
    mock_repo.head.commit.tree.__truediv__.return_value.data_stream.read.return_value = b"Test content"
    content = git_service.get_prompt_content(mock_repo, "test/prompt.txt")
    assert content == "Test content"
    mock_repo.git.pull.assert_called_once()


def test_get_prompt_content_not_found(mock_repo):
    mock_repo.head.commit.tree.__truediv__.side_effect = KeyError
    with pytest.raises(FileNotFoundError):
        git_service.get_prompt_content(mock_repo, "nonexistent/prompt.txt")
    mock_repo.git.pull.assert_called_once()


def test_create_prompt(mock_repo):
    with patch("os.path.exists", return_value=False), \
         patch("os.makedirs"), \
         patch("builtins.open", mock_open()) as mock_file:
        
        git_service.create_prompt(mock_repo, "new/prompt.txt", "New content", "Add new prompt")
        
        mock_file().write.assert_called_once_with("New content")
        mock_repo.index.add.assert_called_once_with([os.path.join("/tmp/test_repo", "new/prompt.txt")])
        mock_repo.index.commit.assert_called_once_with("Add new prompt")
        mock_repo.remotes.origin.push.assert_called_once()

def test_create_prompt_already_exists():
    with patch("os.path.exists", return_value=True):
        with pytest.raises(FileExistsError):
            git_service.create_prompt(MagicMock(), "existing/prompt.txt", "Content", "Message")

def test_update_prompt(mock_repo):
    with patch("os.path.exists", return_value=True), \
         patch("builtins.open", mock_open()) as mock_file:
        
        git_service.update_prompt(mock_repo, "existing/prompt.txt", "Updated content", "Update prompt")
        
        mock_file().write.assert_called_once_with("Updated content")
        mock_repo.index.add.assert_called_once_with([os.path.join("/tmp/test_repo", "existing/prompt.txt")])
        mock_repo.index.commit.assert_called_once_with("Update prompt")
        mock_repo.remotes.origin.push.assert_called_once()

def test_update_prompt_not_found():
    with patch("os.path.exists", return_value=False):
        with pytest.raises(FileNotFoundError):
            git_service.update_prompt(MagicMock(), "nonexistent/prompt.txt", "Content", "Message")

def test_get_prompt_history(mock_repo):
    mock_commit1 = MagicMock()
    mock_commit1.hexsha = "hash1"
    mock_commit1.author.name = "Author1"
    mock_commit1.committed_datetime.isoformat.return_value = "2023-01-01T12:00:00"
    mock_commit1.message = "Commit message 1"

    mock_commit2 = MagicMock()
    mock_commit2.hexsha = "hash2"
    mock_commit2.author.name = "Author2"
    mock_commit2.committed_datetime.isoformat.return_value = "2023-01-02T12:00:00"
    mock_commit2.message = "Commit message 2"

    mock_repo.iter_commits.return_value = [mock_commit1, mock_commit2]

    history = git_service.get_prompt_history(mock_repo, "test/prompt.txt")
    
    mock_repo.iter_commits.assert_called_once_with(paths="test/prompt.txt", max_count=50)
    assert len(history) == 2
    assert history[0]["hash"] == "hash1"
    assert history[1]["hash"] == "hash2"
    mock_repo.git.pull.assert_called_once()
