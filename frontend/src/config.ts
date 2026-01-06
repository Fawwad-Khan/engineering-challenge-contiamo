// Use environment variable with fallback to localhost for development
const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://localhost:8080";

export const API_ROUTES = {
  RECOMMEND_RECIPE: `${API_BASE_URL}/api/v1/recommend_recipe`,
  RECIPES: `${API_BASE_URL}/api/v1/admin/recipes`,
  RECIPE_BY_ID: (id: string) => `${API_BASE_URL}/api/v1/admin/recipes/${id}`,
} as const;
