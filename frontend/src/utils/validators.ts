import type {
  Recipe,
  RecipeListResponse,
  CreateRecipeData,
} from "../types/recipe";

/**
 * Validates if a value is a non-empty string
 */
const isNonEmptyString = (value: unknown): value is string => {
  return typeof value === "string" && value.trim().length > 0;
};

/**
 * Validates if a value is a string array
 */
const isStringArray = (value: unknown): value is string[] => {
  return (
    Array.isArray(value) && value.every((item) => typeof item === "string")
  );
};

/**
 * Validates Recipe object structure
 */
export const validateRecipe = (data: unknown): data is Recipe => {
  if (!data || typeof data !== "object") {
    return false;
  }

  const recipe = data as Partial<Recipe>;

  return (
    isNonEmptyString(recipe.id) &&
    isNonEmptyString(recipe.title) &&
    isStringArray(recipe.ingredients) &&
    recipe.ingredients.length > 0 &&
    isStringArray(recipe.instructions) &&
    recipe.instructions.length > 0 &&
    (recipe.source_file === undefined || typeof recipe.source_file === "string")
  );
};

/**
 * Validates RecipeListResponse structure
 */
export const validateRecipeListResponse = (
  data: unknown
): data is RecipeListResponse => {
  if (!data || typeof data !== "object") {
    return false;
  }

  const response = data as Partial<RecipeListResponse>;

  return (
    Array.isArray(response.recipes) &&
    response.recipes.every(validateRecipe) &&
    typeof response.total === "number" &&
    response.total >= 0
  );
};

/**
 * Validates CreateRecipeData structure
 */
export const validateCreateRecipeData = (
  data: unknown
): data is CreateRecipeData => {
  if (!data || typeof data !== "object") {
    return false;
  }

  const recipeData = data as Partial<CreateRecipeData>;

  return (
    isNonEmptyString(recipeData.title) &&
    isStringArray(recipeData.ingredients) &&
    recipeData.ingredients.length > 0 &&
    isStringArray(recipeData.instructions) &&
    recipeData.instructions.length > 0
  );
};

/**
 * Safely parses and validates API response
 */
export const parseApiResponse = <T>(
  data: unknown,
  validator: (data: unknown) => data is T,
  errorMessage: string
): T => {
  if (!validator(data)) {
    throw new Error(`${errorMessage}: Invalid response structure`);
  }
  return data;
};
