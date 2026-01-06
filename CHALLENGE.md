# Fullstack GenAI Challenge

You are tasked with creating a fullstack application that provides recipe recommendations based on the supplied list of ingredients, with an admin interface for recipe management.

We are looking for a PoC style solution that is well thought out, well documented, and well structured. We are not looking for a perfect solution, but rather a solution that you can explain, defend, and is heading in the right direction. Spend no more than 5 hours on this challenge, avoid the temptation to over-engineer or polish it.

## Requirements

We want you to extend the existing backend API and create a simple frontend application. We are expecting

  - **MVP (Required):**
    - UI for text-based recipe recommendation working
    - Simple UI for admin views
    - Updated README with run instructions
  - **Nice to Have:**
    - Image input for ingredients
    - Full CRUD (update, delete)
    - Advanced error handling
    - Detailed documentation

### 1. Backend API

#### Use the Existing Endpoint
- This endpoint is already implemented.
- **Endpoint:** `/api/v1/recommend_recipe`
- **Functionality:**
  - Accepts ingredients as text input.
  - Uses ChatGPT 4o (API key will be provided).
  - Flexible text or image input (no specific schema required).
  - Returns recipe instructions as a text string..

#### New Admin Endpoint
- Create a new endpoint for recipe ingestion.
- **Endpoint:** `/api/v1/admin/recipes` (or similar)
- **Functionality:**
  - Allows ingesting new recipes into the database.
  - Consider appropriate data validation and error handling.
  - Ideally, reuse the existing recipe ingestion logic.
  - (Optionally) The endpoint supports additional CRUD operations for recipe management.


### 2. Frontend Application

- **Location:** Implement in a subfolder named `frontend`
- **Core Technologies:** React and TypeScript (required)
- **Additional Stack:** Any other framework or library decisions are left to you
- **User Interface:**
  - Recipe recommendation interface for end users
  - Clean, intuitive design for ingredient input
  - Display recipe recommendations effectively
- **Admin Interface:**
  - Recipe management UI for administrators
  - CRUD operations for recipes (at minimum: create and list)
  - **Authentication:** Implement fake/mock authentication for simplicity (e.g., hardcoded credentials or a simple toggle)
  - Should be clearly separated from the user-facing interface

### 3. Data Sources

- **Recipes:** Use the provided dataset of recipes in `data.zip`.
- **Database:** Leverage tthe existing Postgres database to find the best matching recipes.

### 4. Project Setup

- **Backend Configuration:** Provided `pyproject.toml` using [uv](https://docs.astral.sh/uv/).
- **Project Layout:** Use a [`src` layout](https://packaging.python.org/en/latest/discussions/src-layout-vs-flat-layout/) for backend.
- **Frontend Setup:** Your choice of build tools and configuration (Vite, Create React App, etc.)
- **Docker:** You are NOT required or expected to extend the docker-compose.yaml
- **Environment Variables:** Set `OPENAI_API_KEY` in a `.env` file (example provided)
- **Backend runs on:** `http://localhost:8080` (via Docker Compose)

### 5. Documentation

- **README:** Update the README to include:
  - How to run both backend and frontend applications.
  - A brief solution architecture description for the fullstack application.
  - Examples of how to use both the API and UI.
  - Instructions for accessing the admin interface.
- **Documentation:** Time permitting:
  - (Bonus) you can create a `CONVENTIONS.md` file to document your recommended frontend coding style and best practices.
  - Avoid creating a document for technology choices, rationale, and assumptions made. This can be covered in the the review session

### 7. Time Management

- **Research:** Spend the first hour researching relevant tutorials if needed.
- **Development Time:** Spend no more than 5 hours on this challenge.


## Submission
- When finished, email us a zip archive of your `git` repository.
    -  Use `git archive --format=zip HEAD -o "fullstack-challenge-$NAME.zip"`
- Ensure the repository contains all source code (backend and frontend), the updated `README.md`, and any other files required to run the solution.

> [!NOTE]
> A final note/suggestion. We know that this is not a trivial task, beyond the technical details in the code, we are also looking to see how you approach it and what decisions you make. Don't be afraid to make assumptions or adjust on the fly, but be prepared to explain why you made those decisions.
>
> Good luck!
