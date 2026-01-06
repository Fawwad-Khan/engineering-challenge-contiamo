import { describe, it, expect, vi, beforeEach } from "vitest";
import { renderHook } from "@testing-library/react";
import useRecipe from "../useRecipe";
import type { Recipe, CreateRecipeData } from "../../types/recipe";

// Mock fetch
const mockFetch = vi.fn();
globalThis.fetch = mockFetch;

describe("useRecipe", () => {
  beforeEach(() => {
    mockFetch.mockClear();
  });

  it("should create a recipe", async () => {
    const mockData: CreateRecipeData = {
      title: "Test Recipe",
      ingredients: ["flour"],
      instructions: ["Mix"],
    };

    const mockResponse: Recipe = { id: "123", ...mockData };

    mockFetch.mockResolvedValueOnce({
      ok: true,
      json: async () => mockResponse,
    });

    const { result } = renderHook(() => useRecipe());
    const recipe = await result.current.createRecipe(mockData);

    expect(recipe).toEqual(mockResponse);
    expect(mockFetch).toHaveBeenCalledWith(
      expect.stringContaining("/recipes"),
      expect.objectContaining({ method: "POST" })
    );
  });

  it("should update a recipe", async () => {
    const mockData: CreateRecipeData = {
      title: "Updated",
      ingredients: ["flour"],
      instructions: ["Mix"],
    };

    const mockResponse: Recipe = { id: "123", ...mockData };

    mockFetch.mockResolvedValueOnce({
      ok: true,
      json: async () => mockResponse,
    });

    const { result } = renderHook(() => useRecipe());
    const recipe = await result.current.updateRecipe("123", mockData);

    expect(recipe).toEqual(mockResponse);
    expect(mockFetch).toHaveBeenCalledWith(
      expect.stringContaining("/recipes/123"),
      expect.objectContaining({ method: "PUT" })
    );
  });

  it("should delete a recipe", async () => {
    mockFetch.mockResolvedValueOnce({ ok: true });

    const { result } = renderHook(() => useRecipe());
    await result.current.deleteRecipe("123");

    expect(mockFetch).toHaveBeenCalledWith(
      expect.stringContaining("/recipes/123"),
      expect.objectContaining({ method: "DELETE" })
    );
  });

  it("should get recommendation from text", async () => {
    const mockResponse = { recipe: "Recipe text", ingredients_found: null };

    mockFetch.mockResolvedValueOnce({
      ok: true,
      json: async () => mockResponse,
    });

    const { result } = renderHook(() => useRecipe());
    const rec = await result.current.getRecommendation("flour, sugar", "Text");

    expect(rec).toEqual(mockResponse);
  });

  it("should throw error on API failure", async () => {
    mockFetch.mockResolvedValueOnce({
      ok: false,
      status: 400,
      statusText: "Bad Request",
      text: async () => "Error",
    });

    const { result } = renderHook(() => useRecipe());

    await expect(
      result.current.createRecipe({
        title: "Test",
        ingredients: ["flour"],
        instructions: ["Mix"],
      })
    ).rejects.toThrow("Failed to create recipe (400)");
  });
});
