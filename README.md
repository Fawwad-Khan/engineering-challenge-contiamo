# What's for Dinner - Recipe Recommendation API

A FastAPI-based recipe recommendation service that uses RAG (Retrieval-Augmented Generation) with Haystack and OpenAI to suggest recipes based on available ingredients.

## Features

- **Text-based ingredient input**: Describe your available ingredients in natural language
- **Image-based ingredient detection**: Upload a photo of your ingredients (bonus feature)
- **RAG-powered recommendations**: Uses vector similarity search and GPT-4o to generate personalized recipes
- **PostgreSQL with pgvector**: Efficient vector storage and similarity search
- **RESTful API**: Clean, well-structured API with FastAPI

## Architecture

The application uses a modern RAG pipeline with integrated image processing:

### Pipeline Components:

1. **ExtractFoodItemsFromImage**: Extracts ingredients from uploaded images using GPT-4o vision
2. **IngredientsMerger**: Merges text and image-extracted ingredients
3. **OpenAITextEmbedder**: Generates embeddings using text-embedding-3-small
4. **PgvectorEmbeddingRetriever**: Finds similar recipes from the vector store
5. **PromptBuilder**: Constructs prompts with ingredients and retrieved recipes
6. **OpenAIGenerator**: Generates final recommendations using GPT-4o

### Pipeline Flow:

```
Image → ExtractFoodItemsFromImage ↘
                                    IngredientsMerger → TextEmbedder → Retriever → PromptBuilder → Generator
Text Input ────────────────────────↗
```

The pipeline handles all processing internally, keeping the API layer clean and focused on HTTP concerns.

## Setup

### Prerequisites

- Python 3.12+
- Docker and Docker Compose
- OpenAI API key
- uv package manager

### Installation

1. Clone the repository and navigate to the project directory

2. Install dependencies using uv:

```bash
uv sync
```

3. Set up environment variables:

```bash
cp .env.example .env
# Edit .env and add your OpenAI API key
# Optionally configure LOG_LEVEL (DEBUG, INFO, WARNING, ERROR, CRITICAL)
```

4. Start the PostgreSQL database:

```bash
docker compose up --watch
```

5. Ingest the recipe data:

```bash
# Default: ingest from data/recipes
uv run -m whats_for_dinner.cmds.ingest

# Or specify a custom path
uv run -m whats_for_dinner.cmds.ingest /path/to/recipes

# For a fresh start (delete existing data first)
RECREATE_TABLE_ON_INGEST=True uv run -m whats_for_dinner.cmds.ingest
```

### Running the Application

Start the FastAPI server:

```bash
docker compose up --watch
```

The API will be available at `http://localhost:8000`
API documentation: `http://localhost:8000/docs`

## API Usage

### Health Check

```bash
curl http://localhost:8000/api/v1/health
```

### Recipe Recommendation

**Important:** The API expects multipart/form-data format. The `image` field must be a file upload, not a string.

#### With text ingredients only:

```bash
curl -X POST http://localhost:8000/api/v1/recommend_recipe \
  -F "ingredients_text=chicken, rice, vegetables, soy sauce"
```

#### With image upload only:

```bash
curl -X POST http://localhost:8000/api/v1/recommend_recipe \
  -F "image=@data/example_food_photos/food1.webp"
```

#### With both text and image:

```bash
curl -X POST http://localhost:8000/api/v1/recommend_recipe \
  -F "ingredients_text=chicken, rice" \
  -F "image=@data/example_food_photos/food1.webp"
```

### Response Format

The API returns a JSON response with:

- `recipe`: Markdown-formatted recipe with title, ingredients, and instructions
- `ingredients_found`: (Optional) Ingredients detected from uploaded image

Example response:

```json
{
  "recipe": "# Chicken Stir-Fry\n\n## Ingredients\n- 2 chicken breasts...",
  "ingredients_found": "- Chicken\n- Bell peppers\n- Onions..."
}
```

## Project Structure

```
src
└── whats_for_dinner
    ├── app.py               # FastAPI app factory with lifespan management
    ├── cmds
    │   ├── healthcheck.py   # Simple health check command
    │   ├── ingest.py        # Recipe data ingestion script
    │   └── __init__.py
    ├── config.py            # Configuration management
    ├── custom_components.py # Image processing component
    ├── dependencies.py     # FastAPI dependency injection
    ├── document_store.py   # PGVector store setup
    ├── ingestion.py       # Recipe data ingestion logic
    ├── __init__.py
    ├── merger_component.py # IngredientsMerger component
    ├── models.py           # Pydantic models
    ├── pipeline.py         # Haystack RAG pipeline
    └── routes.py          # API endpoints
```

## Assumptions

1. **Recipe Data Format**: Recipes are provided as text files with a specific structure (title, ingredients, instructions)
2. **Embedding Model**: Using OpenAI's text-embedding-3-small (1536 dimensions) for consistency
3. **Retrieval Strategy**: Top-5 similar recipes are retrieved and synthesized by GPT-4o
4. **Image Processing**: Images are converted to JPEG format before sending to OpenAI Vision API
5. **Error Handling**: The system gracefully handles image processing failures and continues with text input

## Development Notes

- The application uses FastAPI's lifespan context manager for proper resource initialization
- Dependency injection is used for accessing shared resources (pipeline, document store)
- The pgvector extension handles automatic table creation
- Image processing accepts any file-like object (BinaryIO protocol)

---

# Frontend Application

A modern React + TypeScript frontend application built with Vite, providing an intuitive interface for recipe recommendations and recipe management.

## Frontend Features

- **User Interface**:

  - Text-based ingredient input
  - Image upload for ingredient detection
  - Real-time recipe recommendations
  - Responsive design with Ant Design components

- **Admin Interface**:
  - Recipe management dashboard
  - Full CRUD operations (Create, Read, Update, Delete)
  - Search and filter functionality
  - Mock authentication system

## Frontend Architecture

### Technology Stack

- **Framework**: React 19 with TypeScript
- **Build Tool**: Vite (with Rolldown)
- **UI Library**: Ant Design 6
- **Routing**: React Router 7
- **Data Fetching**: SWR (stale-while-revalidate)
- **Styling**: SCSS Modules
- **Testing**: Vitest with React Testing Library

### Project Structure

```
frontend/
├── src/
│   ├── components/          # Reusable UI components
│   │   ├── ErrorBoundary/  # Global error handling
│   │   ├── RecipeFormModal/  # Create/Edit recipe modal
│   │   └── RecipeViewModal/  # View recipe details modal
│   ├── hooks/              # Custom React hooks
│   │   ├── useRecipe.ts    # Recipe recommendation logic
│   │   └── useManageRecipe.ts  # Recipe CRUD operations
│   ├── layout/             # Layout components
│   │   ├── MainLayout/     # User-facing layout
│   │   └── AdminLayout/    # Admin dashboard layout
│   ├── pages/              # Page components
│   │   ├── RecommendRecipe/  # Recipe recommendation page
│   │   ├── ManageRecipe/   # Recipe management dashboard
│   │   └── AdminLogin/     # Admin authentication page
│   ├── router/             # Route configuration
│   ├── types/              # TypeScript type definitions
│   ├── utils/              # Utility functions
│   │   ├── fetcher.ts      # API client wrapper
│   │   └── validators.ts   # Data validation functions
│   ├── config.ts           # API configuration
│   └── main.tsx            # Application entry point
├── public/                 # Static assets
└── package.json
```

## Frontend Setup

### Prerequisites

- Node.js 18+ and npm
- Backend API running on `http://localhost:8080`

### Installation

1. Navigate to the frontend directory:

```bash
cd frontend
```

2. Install dependencies:

```bash
npm install
```

3. (Optional) Configure environment variables:

```bash
# Create .env file in frontend directory
VITE_API_BASE_URL=http://localhost:8080
VITE_ADMIN_USERNAME=admin
VITE_ADMIN_PASSWORD=admin123
```

### Running the Frontend

Start the development server:

```bash
npm run dev
```

The frontend will be available at `http://localhost:5173`

### Building for Production

```bash
npm run build
npm run preview  # Preview production build
```

## Frontend Usage

### User Interface - Recipe Recommendations

1. **Access the application**: Navigate to `http://localhost:5173`

2. **Text Mode**:

   - Select "Text" mode
   - Enter your available ingredients (e.g., "chicken, rice, soy sauce, vegetables")
   - Click the send button or press Enter
   - View the generated recipe recommendation

3. **Image Mode**:
   - Select "Image" mode
   - Drag and drop or click to upload an image of your ingredients
   - Click the send button
   - The AI will detect ingredients from the image and recommend a recipe

### Admin Interface - Recipe Management

1. **Access admin login**: Navigate to `http://localhost:5173/admin/login`

2. **Login credentials** (default):

   - Username: `admin`
   - Password: `admin123`

3. **Manage recipes**: After login, you'll be redirected to `http://localhost:5173/admin/recipe`

4. **Operations**:
   - **Create**: Click "Add New Recipe" button, fill in the form, and submit
   - **View**: Click the eye icon on any recipe row
   - **Edit**: Click the edit icon, modify fields, and save
   - **Delete**: Click the delete icon and confirm
   - **Search**: Use the search bar to filter recipes by title or ingredients

### Recipe File Formats

When creating recipes via the admin interface or API, use these formats:

**Text Format (.txt)**:

```
Chicken Stir-Fry

Ingredients:
- 2 chicken breasts, diced
- 1 cup rice
- Mixed vegetables
- Soy sauce

Instructions:
1. Cook rice according to package directions
2. Stir-fry chicken until golden
3. Add vegetables and cook until tender
4. Add soy sauce and serve over rice
```

**JSON Format (.json)**:

```json
{
  "title": "Chicken Stir-Fry",
  "ingredients": [
    "2 chicken breasts, diced",
    "1 cup rice",
    "Mixed vegetables",
    "Soy sauce"
  ],
  "instructions": [
    "Cook rice according to package directions",
    "Stir-fry chicken until golden",
    "Add vegetables and cook until tender",
    "Add soy sauce and serve over rice"
  ]
}
```

## Fullstack Architecture

### System Overview

```
┌─────────────────┐         ┌──────────────────┐         ┌────────────────┐
│                 │         │                  │         │                │
│  React Frontend │ ──HTTP──▶  FastAPI Backend │ ◀────▶  │   PostgreSQL   │
│   (Port 5173)   │         │   (Port 8080)    │         │   + pgvector   │
│                 │         │                  │         │                │
└─────────────────┘         └──────────────────┘         └────────────────┘
                                     │
                                     │ API Calls
                                     ▼
                            ┌─────────────────┐
                            │   OpenAI API    │
                            │  - GPT-4o       │
                            │  - Vision       │
                            │  - Embeddings   │
                            └─────────────────┘
```

### Request Flow

1. **User submits ingredients** → Frontend validates and sends to backend
2. **Backend processes request**:
   - Extracts ingredients from text/image
   - Generates embeddings
   - Retrieves similar recipes from database
   - Uses GPT-4o to generate personalized recommendation
3. **Response returned** → Frontend displays formatted recipe

### Admin Flow

1. **Admin creates recipe** → Frontend validates and uploads
2. **Backend processes recipe**:
   - Parses and validates recipe data
   - Generates embeddings for ingredients
   - Stores in PostgreSQL with vector index
3. **Recipe available** → Immediately searchable for recommendations

## Testing

### Frontend Tests

```bash
cd frontend

# Run tests in watch mode
npm test

# Run tests with UI
npm run test:ui

# Generate coverage report
npm run test:coverage
```

**Test Coverage**:

- ✅ Utility functions (validators, fetchers)
- ✅ Custom hooks (useRecipe, useManageRecipe)
- ⚠️ Component tests (optional)

See [frontend/TESTING.md](frontend/TESTING.md) for detailed testing documentation.

## API Integration

The frontend integrates with the following backend endpoints:

### Public Endpoints

- `POST /api/v1/recommend_recipe` - Get recipe recommendations
- `GET /api/v1/health` - Health check

### Admin Endpoints

- `GET /api/v1/admin/recipes` - List all recipes
- `GET /api/v1/admin/recipes/{id}` - Get recipe by ID
- `POST /api/v1/admin/recipes` - Create new recipe
- `PUT /api/v1/admin/recipes/{id}` - Update recipe
- `DELETE /api/v1/admin/recipes/{id}` - Delete recipe

API configuration is managed in [frontend/src/config.ts](frontend/src/config.ts).

## Development Workflow

### Running the Full Stack

1. **Start backend** (in project root):

```bash
docker compose up --watch
```

2. **Ingest recipes** (first time only):

```bash
uv run -m whats_for_dinner.cmds.ingest
```

3. **Start frontend** (in frontend directory):

```bash
cd frontend
npm run dev
```

4. **Access applications**:
   - Frontend: http://localhost:5173
   - Backend API: http://localhost:8080
   - API Docs: http://localhost:8080/docs
   - Admin: http://localhost:5173/admin/login

### Linting

```bash
# Frontend
cd frontend
npm run lint

# Backend
uv run ruff check src/
uv run ruff format src/
```

## Troubleshooting

### Frontend Issues

**CORS errors**: Ensure backend is running on port 8080 and CORS is properly configured

**API connection failed**: Check that `VITE_API_BASE_URL` in .env matches your backend URL

**Build errors**: Clear node_modules and reinstall:

```bash
rm -rf node_modules package-lock.json
npm install
```

### Backend Issues

**Database connection failed**: Ensure PostgreSQL is running via Docker Compose

**Embedding errors**: Verify `OPENAI_API_KEY` is set in .env file

**Recipe not found**: Run ingestion command to populate the database

## Frontend Assumptions

1. **Authentication**: Mock authentication using localStorage (production would use JWT/sessions)
2. **Error Handling**: User-friendly messages with error boundaries for unexpected failures
3. **Data Validation**: Client-side validation before API calls for better UX
4. **Image Formats**: Supports JPEG, PNG, and WebP for ingredient photos
5. **Responsive Design**: Optimized for desktop and tablet, basic mobile support
