import pytest
from fastapi.testclient import TestClient
from git import Repo
from unittest.mock import MagicMock, patch

from app.main import app
from app.services import git_service

@pytest.fixture(name="client")
def client_fixture():
    """
    Fixture for a FastAPI test client.
    """
    with TestClient(app) as test_client:
        yield test_client

@pytest.fixture(name="mock_repo")
def mock_repo_fixture():
    """
    Fixture for a mocked GitPython Repo object.
    """
    with patch("app.services.git_service.Repo", autospec=True) as mock_repo_class:
        mock_repo_instance = MagicMock(spec=Repo)
        mock_repo_class.return_value = mock_repo_instance
        
        # Mock common attributes/methods used in git_service
        mock_repo_instance.working_dir = "/tmp/mock_repo"
        mock_repo_instance.index = MagicMock()
        mock_repo_instance.remotes.origin.push = MagicMock()
        mock_repo_instance.git.pull = MagicMock()
        mock_repo_instance.git.fetch = MagicMock()
        mock_repo_instance.git.reset = MagicMock()
        mock_repo_instance.head.commit.tree.traverse.return_value = [] # Default empty
        
        yield mock_repo_instance

@pytest.fixture(name="mock_get_repo")
def mock_get_repo_fixture(mock_repo):
    """
    Fixture to patch git_service.get_repo() to return our mock_repo.
    """
    with patch("app.routers.prompts.get_repo_dependency", return_value=mock_repo) as _patch:
        yield _patch
