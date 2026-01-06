export interface Recipe {
  id: string;
  title: string;
  ingredients: string[];
  instructions: string[];
  source_file?: string;
}

export interface RecipeListResponse {
  recipes: Recipe[];
  total: number;
}

export interface CreateRecipeData {
  title: string;
  ingredients: string[];
  instructions: string[];
}
