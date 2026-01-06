import { API_ROUTES } from "../config";
import type { CreateRecipeData } from "../types/recipe";

export interface IRecommendationResponse {
  recipe: string;
  ingredients_found: string | null;
}

const useRecipe = (onMutate?: () => void) => {
  // Create new recipe by converting form data to .txt file
  const createRecipe = async (recipeData: CreateRecipeData): Promise<void> => {
    // Validate input data
    if (!recipeData.title || !recipeData.title.trim()) {
      throw new Error("Recipe title is required");
    }
    if (!recipeData.ingredients || recipeData.ingredients.length === 0) {
      throw new Error("At least one ingredient is required");
    }
    if (!recipeData.instructions || recipeData.instructions.length === 0) {
      throw new Error("At least one instruction is required");
    }

    // Convert recipe data to .txt format
    const txtContent = `${
      recipeData.title
    }\n\nIngredients:\n${recipeData.ingredients.join(
      "\n"
    )}\n\nInstructions:\n${recipeData.instructions.join("\n")}`;

    // Create a File object with the recipe title as filename
    const filename = `${recipeData.title
      .replace(/[^a-z0-9]/gi, "_")
      .toLowerCase()}.txt`;
    const file = new File([txtContent], filename, { type: "text/plain" });

    // Send file via FormData
    const formData = new FormData();
    formData.append("file", file);

    const response = await fetch(API_ROUTES.RECIPES, {
      method: "POST",
      body: formData,
    });
    if (!response.ok) {
      const errorText = await response.text();
      throw new Error(
        `Failed to create recipe (${response.status}): ${
          errorText || response.statusText
        }`
      );
    }

    // Trigger cache revalidation if callback provided
    onMutate?.();
  };

  // Update existing recipe by converting form data to .txt file
  const updateRecipe = async (
    id: string,
    recipeData: CreateRecipeData
  ): Promise<void> => {
    // Validate input data
    if (!recipeData.title || !recipeData.title.trim()) {
      throw new Error("Recipe title is required");
    }
    if (!recipeData.ingredients || recipeData.ingredients.length === 0) {
      throw new Error("At least one ingredient is required");
    }
    if (!recipeData.instructions || recipeData.instructions.length === 0) {
      throw new Error("At least one instruction is required");
    }

    // Convert recipe data to .txt format
    const txtContent = `${
      recipeData.title
    }\n\nIngredients:\n${recipeData.ingredients.join(
      "\n"
    )}\n\nInstructions:\n${recipeData.instructions.join("\n")}`;

    // Create a File object with the recipe title as filename
    const filename = `${recipeData.title
      .replace(/[^a-z0-9]/gi, "_")
      .toLowerCase()}.txt`;
    const file = new File([txtContent], filename, { type: "text/plain" });

    // Send file via FormData
    const formData = new FormData();
    formData.append("file", file);

    const response = await fetch(API_ROUTES.RECIPE_BY_ID(id), {
      method: "PUT",
      body: formData,
    });
    if (!response.ok) {
      const errorText = await response.text();
      throw new Error(
        `Failed to update recipe (${response.status}): ${
          errorText || response.statusText
        }`
      );
    }

    // Trigger cache revalidation if callback provided
    onMutate?.();
  };

  // Delete recipe
  const deleteRecipe = async (id: string): Promise<void> => {
    const response = await fetch(API_ROUTES.RECIPE_BY_ID(id), {
      method: "DELETE",
    });
    if (!response.ok) {
      const errorText = await response.text();
      throw new Error(
        `Failed to delete recipe (${response.status}): ${
          errorText || response.statusText
        }`
      );
    }
    // Trigger cache revalidation if callback provided
    onMutate?.();
  };

  // Get recommendation
  const getRecommendation = async (
    ingredients: string | File,
    mode: "Text" | "Image"
  ): Promise<IRecommendationResponse> => {
    const formData = new FormData();

    if (mode === "Text") {
      formData.append("ingredients_text", ingredients as string);
    } else {
      formData.append("image", ingredients as File);
    }

    const response = await fetch(API_ROUTES.RECOMMEND_RECIPE, {
      method: "POST",
      body: formData,
    });

    if (!response.ok) {
      const errorText = await response.text();
      throw new Error(
        `Failed to get recipe recommendation (${response.status}): ${
          errorText || response.statusText
        }`
      );
    }

    const data = await response.json();
    return data;
  };

  return {
    createRecipe,
    updateRecipe,
    deleteRecipe,
    getRecommendation,
  };
};

export default useRecipe;
