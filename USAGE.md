# Prompt Forge - How to Use

This document provides a brief guide on how to use the Prompt Forge application.

## 1. Initial Setup (Admin/First Time)

Before using the application, the backend must be configured to point to a Git repository.
Refer to the "Getting Started" section in the main `README.md` for detailed instructions on how to set up a Git repository and configure the backend's `.env` file (`REPO_URL`).

## 2. Navigating the Application

*   **Home Page (`/`)**: Displays a list of all prompts found in the configured Git repository. Each prompt is shown as a card.
*   **Create New Prompt (`/create`)**: Access this page via the "New Prompt" button in the navigation bar.
*   **Prompt Detail Page (`/prompts/:id`)**: Click on any prompt card on the Home Page to view its content and history.

## 3. Creating a New Prompt

1.  Navigate to the **Create New Prompt** page (click "New Prompt" in the header).
2.  **Prompt Path**: Enter the desired file path for your prompt. This defines its location and name within the Git repository (e.g., `category/my-awesome-prompt.txt`, `general/welcome.md`).
3.  **Prompt Content**: Type or paste the actual prompt text.
4.  **Commit Message**: Provide a clear and descriptive commit message for this new prompt (e.g., "Add initial system message for user onboarding").
5.  Click "Create Prompt". The application will commit and push your new prompt to the Git repository.

## 4. Viewing a Prompt

1.  From the **Home Page**, click on any prompt card.
2.  The Prompt Detail Page will display the prompt's content in a read-only view.

## 5. Editing a Prompt

1.  On the **Prompt Detail Page**, switch to the "Edit" tab.
2.  **Prompt Content**: Modify the prompt text in the provided textarea.
3.  **Commit Message**: Enter a concise commit message describing your changes (e.g., "Refine tone for welcome message", "Fix typo in email prompt").
4.  Click "Update Prompt". A confirmation dialog will appear.
5.  Confirm the update. Your changes will be committed and pushed to the Git repository, creating a new version of the prompt.

## 6. Viewing Prompt History

1.  On the **Prompt Detail Page**, stay on the "View" tab.
2.  Scroll down to the "Version History" section.
3.  You will see a list of commits related to that specific prompt file, including the commit hash, author, date, and message.

---

**Note:** The application interacts directly with your Git repository. All changes (creation, updates) result in Git commits and pushes to the remote repository. Ensure your backend has the necessary permissions (e.g., SSH key configured) to push to the repository.
