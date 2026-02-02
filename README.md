# Prompt Forge

A collaborative, version-controlled repository for AI prompts, powered by Git.

## Overview

Prompt Forge is a minimal web application that provides a user-friendly interface for managing a library of AI prompts stored in a Git repository. It allows teams to create, edit, view, and track the history of prompts in a centralized and collaborative way.

## Tech Stack

*   **Backend:** Python, FastAPI, GitPython
*   **Frontend:** React (Vite), TypeScript, Tailwind CSS
*   **API Communication:** REST

## Getting Started

### Prerequisites

*   [Git](https://git-scm.com/)
*   [Python](https://www.python.org/downloads/) (3.9+)
*   [Node.js](https://nodejs.org/) (20.x+) and npm
*   [uv](https://github.com/astral-sh/uv) (Python package installer, recommended)

### 1. Set Up a Git Repository

This application needs a Git repository to store prompts. For local testing, you can create a bare repository inside your project folder.

```bash
# 1. Create a bare repository in your project directory
mkdir prompt_repo.git
cd prompt_repo.git
git init --bare
cd ..

# 2. Add an initial empty commit so the app can clone it
git clone ./prompt_repo.git temp_clone
cd temp_clone
git commit --allow-empty -m "Initial commit"
git push origin main
cd ..
rm -rf temp_clone
```

### 2. Configure the Backend

The backend needs to know the path to your repository.

```bash
cd backend

# Create a virtual environment and install dependencies using uv.
# uv automatically manages activation for subsequent commands executed via 'uv run'.
uv venv
uv pip install -e .

# Create a .env file from the example
cp .env.example .env
```

Now, open `backend/.env` and set `REPO_URL` to the **absolute path** of the `prompt_repo.git` directory you created in the previous step.

For example:
```
REPO_URL=/Users/your-user/path-to-project/prompt_repo.git
```

### 3. Run the Backend

# Make sure your virtual environment is activated and dependencies are installed
# source .venv/bin/activate

```bash
cd backend
# Run the backend server within the virtual environment managed by uv
uv run uvicorn app.main:app --reload
```

The API will be running at `http://localhost:8000`. You can visit `http://localhost:8000/docs` to see the OpenAPI documentation.

### 4. Configure and Run the Frontend

```bash
cd prompt-forge/frontend

# Install Node.js dependencies
npm install

# Run the frontend development server
npm run dev
```

The frontend will be running at `http://localhost:5173` (or another port if 5173 is in use).

## Running Tests

### Backend Tests

To run the backend tests:

```bash
cd backend
# Run tests within the virtual environment managed by uv
uv run pytest
```

## How to Use

This document provides a brief guide on how to use the Prompt Forge application.

### 1. Initial Setup (Admin/First Time)

Before using the application, the backend must be configured to point to a Git repository.
Refer to the "Getting Started" section in the main `README.md` for detailed instructions on how to set up a Git repository and configure the backend's `.env` file (`REPO_URL`).

### 2. Navigating the Application

*   **Home Page (`/`)**: Displays a list of all prompts found in the configured Git repository. Each prompt is shown as a card.
*   **Create New Prompt (`/create`)**: Access this page via the "New Prompt" button in the navigation bar.
*   **Prompt Detail Page (`/prompts/:id`)**: Click on any prompt card on the Home Page to view its content and history.

### 3. Creating a New Prompt

1.  Navigate to the **Create New Prompt** page (click "New Prompt" in the header).
2.  **Prompt Path**: Enter the desired file path for your prompt. This defines its location and name within the Git repository (e.g., `category/my-awesome-prompt.txt`, `general/welcome.md`).
3.  **Prompt Content**: Type or paste the actual prompt text.
4.  **Commit Message**: Provide a clear and descriptive commit message for this new prompt (e.g., "Add initial system message for user onboarding").
5.  Click "Create Prompt". The application will commit and push your new prompt to the Git repository.

### 4. Viewing a Prompt

1.  From the **Home Page**, click on any prompt card.
2.  The Prompt Detail Page will display the prompt's content in a read-only view.

### 5. Editing a Prompt

1.  On the **Prompt Detail Page**, switch to the "Edit" tab.
2.  **Prompt Content**: Modify the prompt text in the provided textarea.
3.  **Commit Message**: Enter a concise commit message describing your changes (e.g., "Refine tone for welcome message", "Fix typo in email prompt").
4.  Click "Update Prompt". A confirmation dialog will appear.
5.  Confirm the update. Your changes will be committed and pushed to the Git repository, creating a new version of the prompt.

### 6. Viewing Prompt History

1.  On the **Prompt Detail Page**, stay on the "View" tab.
2.  Scroll down to the "Version History" section.
3.  You will see a list of commits related to that specific prompt file, including the commit hash, author, date, and message.

---

**Note:** The application interacts directly with your Git repository. All changes (creation, updates) result in Git commits and pushes to the remote repository. Ensure your backend has the necessary permissions (e.g., SSH key configured) to push to the repository.

