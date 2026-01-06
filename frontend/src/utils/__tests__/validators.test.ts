import { describe, it, expect } from "vitest";
import {
  validateRecipe,
  validateRecipeListResponse,
  validateCreateRecipeData,
  parseApiResponse,
} from "../validators";
import type {
  Recipe,
  RecipeListResponse,
  CreateRecipeData,
} from "../../types/recipe";

describe("validators", () => {
  describe("validateRecipe", () => {
    it("should validate a valid recipe", () => {
      const validRecipe: Recipe = {
        id: "123",
        title: "Chocolate Cake",
        ingredients: ["flour", "sugar", "cocoa"],
        instructions: ["Mix ingredients", "Bake at 350F"],
        source_file: "recipes.json",
      };

      expect(validateRecipe(validRecipe)).toBe(true);
    });

    it("should validate a valid recipe without source_file", () => {
      const validRecipe = {
        id: "123",
        title: "Chocolate Cake",
        ingredients: ["flour", "sugar", "cocoa"],
        instructions: ["Mix ingredients", "Bake at 350F"],
      };

      expect(validateRecipe(validRecipe)).toBe(true);
    });

    it("should reject recipe with missing id", () => {
      const invalidRecipe = {
        title: "Chocolate Cake",
        ingredients: ["flour"],
        instructions: ["Mix"],
      };

      expect(validateRecipe(invalidRecipe)).toBe(false);
    });

    it("should reject recipe with empty id", () => {
      const invalidRecipe = {
        id: "",
        title: "Chocolate Cake",
        ingredients: ["flour"],
        instructions: ["Mix"],
      };

      expect(validateRecipe(invalidRecipe)).toBe(false);
    });

    it("should reject recipe with missing title", () => {
      const invalidRecipe = {
        id: "123",
        ingredients: ["flour"],
        instructions: ["Mix"],
      };

      expect(validateRecipe(invalidRecipe)).toBe(false);
    });

    it("should reject recipe with empty ingredients array", () => {
      const invalidRecipe = {
        id: "123",
        title: "Chocolate Cake",
        ingredients: [],
        instructions: ["Mix"],
      };

      expect(validateRecipe(invalidRecipe)).toBe(false);
    });

    it("should reject recipe with non-string ingredients", () => {
      const invalidRecipe = {
        id: "123",
        title: "Chocolate Cake",
        ingredients: [123, "flour"],
        instructions: ["Mix"],
      };

      expect(validateRecipe(invalidRecipe)).toBe(false);
    });

    it("should reject recipe with empty instructions array", () => {
      const invalidRecipe = {
        id: "123",
        title: "Chocolate Cake",
        ingredients: ["flour"],
        instructions: [],
      };

      expect(validateRecipe(invalidRecipe)).toBe(false);
    });

    it("should reject null or undefined", () => {
      expect(validateRecipe(null)).toBe(false);
      expect(validateRecipe(undefined)).toBe(false);
    });

    it("should reject non-object types", () => {
      expect(validateRecipe("string")).toBe(false);
      expect(validateRecipe(123)).toBe(false);
      expect(validateRecipe(true)).toBe(false);
    });
  });

  describe("validateRecipeListResponse", () => {
    it("should validate a valid recipe list response", () => {
      const validResponse: RecipeListResponse = {
        recipes: [
          {
            id: "1",
            title: "Cake",
            ingredients: ["flour"],
            instructions: ["Mix"],
          },
          {
            id: "2",
            title: "Cookies",
            ingredients: ["sugar"],
            instructions: ["Bake"],
          },
        ],
        total: 2,
      };

      expect(validateRecipeListResponse(validResponse)).toBe(true);
    });

    it("should validate an empty recipe list", () => {
      const validResponse = {
        recipes: [],
        total: 0,
      };

      expect(validateRecipeListResponse(validResponse)).toBe(true);
    });

    it("should reject response with invalid recipe", () => {
      const invalidResponse = {
        recipes: [
          {
            id: "1",
            title: "Cake",
            ingredients: [], // Empty array
            instructions: ["Mix"],
          },
        ],
        total: 1,
      };

      expect(validateRecipeListResponse(invalidResponse)).toBe(false);
    });

    it("should reject response with missing recipes array", () => {
      const invalidResponse = {
        total: 0,
      };

      expect(validateRecipeListResponse(invalidResponse)).toBe(false);
    });

    it("should reject response with non-array recipes", () => {
      const invalidResponse = {
        recipes: "not an array",
        total: 0,
      };

      expect(validateRecipeListResponse(invalidResponse)).toBe(false);
    });

    it("should reject response with negative total", () => {
      const invalidResponse = {
        recipes: [],
        total: -1,
      };

      expect(validateRecipeListResponse(invalidResponse)).toBe(false);
    });

    it("should reject response with missing total", () => {
      const invalidResponse = {
        recipes: [],
      };

      expect(validateRecipeListResponse(invalidResponse)).toBe(false);
    });
  });

  describe("validateCreateRecipeData", () => {
    it("should validate valid create recipe data", () => {
      const validData: CreateRecipeData = {
        title: "New Recipe",
        ingredients: ["ingredient1", "ingredient2"],
        instructions: ["step1", "step2"],
      };

      expect(validateCreateRecipeData(validData)).toBe(true);
    });

    it("should reject data with empty title", () => {
      const invalidData = {
        title: "",
        ingredients: ["ingredient1"],
        instructions: ["step1"],
      };

      expect(validateCreateRecipeData(invalidData)).toBe(false);
    });

    it("should reject data with whitespace-only title", () => {
      const invalidData = {
        title: "   ",
        ingredients: ["ingredient1"],
        instructions: ["step1"],
      };

      expect(validateCreateRecipeData(invalidData)).toBe(false);
    });

    it("should reject data with empty ingredients", () => {
      const invalidData = {
        title: "Recipe",
        ingredients: [],
        instructions: ["step1"],
      };

      expect(validateCreateRecipeData(invalidData)).toBe(false);
    });

    it("should reject data with empty instructions", () => {
      const invalidData = {
        title: "Recipe",
        ingredients: ["ingredient1"],
        instructions: [],
      };

      expect(validateCreateRecipeData(invalidData)).toBe(false);
    });

    it("should reject data with non-string ingredients", () => {
      const invalidData = {
        title: "Recipe",
        ingredients: [123, "ingredient"],
        instructions: ["step1"],
      };

      expect(validateCreateRecipeData(invalidData)).toBe(false);
    });
  });

  describe("parseApiResponse", () => {
    it("should return data when validation passes", () => {
      const validRecipe: Recipe = {
        id: "1",
        title: "Test",
        ingredients: ["flour"],
        instructions: ["mix"],
      };

      const result = parseApiResponse(
        validRecipe,
        validateRecipe,
        "Failed to validate"
      );

      expect(result).toEqual(validRecipe);
    });

    it("should throw error when validation fails", () => {
      const invalidData = {
        id: "1",
        title: "Test",
        ingredients: [],
        instructions: [],
      };

      expect(() =>
        parseApiResponse(invalidData, validateRecipe, "Failed to validate")
      ).toThrow("Failed to validate: Invalid response structure");
    });

    it("should include custom error message in thrown error", () => {
      const invalidData = { invalid: true };
      const errorMessage = "Custom validation error";

      expect(() =>
        parseApiResponse(invalidData, validateRecipe, errorMessage)
      ).toThrow(`${errorMessage}: Invalid response structure`);
    });
  });
});
