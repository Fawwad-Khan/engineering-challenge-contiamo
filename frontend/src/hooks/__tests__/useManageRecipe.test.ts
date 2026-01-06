import { describe, it, expect, vi, beforeEach } from "vitest";
import { renderHook, act, waitFor } from "@testing-library/react";
import { useManageRecipe } from "../useManageRecipe";
import type { Recipe } from "../../types/recipe";

// Mock dependencies
vi.mock("antd", () => ({
  message: { success: vi.fn(), error: vi.fn() },
  Modal: { confirm: vi.fn() },
}));

vi.mock("swr", () => ({ default: vi.fn() }));
vi.mock("../useRecipe", () => ({ default: vi.fn() }));

import useSWR from "swr";
import useRecipe from "../useRecipe";
import { Modal } from "antd";

describe("useManageRecipe", () => {
  const mockRecipes: Recipe[] = [
    {
      id: "1",
      title: "Chocolate Cake",
      ingredients: ["flour", "cocoa"],
      instructions: ["Mix", "Bake"],
    },
  ];

  const mockCreate = vi.fn();
  const mockUpdate = vi.fn();
  const mockDelete = vi.fn();

  beforeEach(() => {
    vi.clearAllMocks();

    (useRecipe as any).mockReturnValue({
      createRecipe: mockCreate,
      updateRecipe: mockUpdate,
      deleteRecipe: mockDelete,
    });

    (useSWR as any).mockReturnValue({
      data: { recipes: mockRecipes, total: 1 },
      error: null,
      isLoading: false,
      mutate: vi.fn(),
    });
  });

  it("should initialize with recipes", () => {
    const { result } = renderHook(() => useManageRecipe());

    expect(result.current.filteredRecipes).toEqual(mockRecipes);
    expect(result.current.isLoading).toBe(false);
  });

  it("should filter recipes by search", async () => {
    const { result } = renderHook(() => useManageRecipe());

    act(() => {
      result.current.handleSearchChange({
        target: { value: "Chocolate" },
      } as any);
    });

    await waitFor(
      () => {
        expect(result.current.filteredRecipes).toHaveLength(1);
      },
      { timeout: 500 }
    );
  });

  it("should open and close modals", () => {
    const { result } = renderHook(() => useManageRecipe());

    act(() => result.current.handleOpenCreate());
    expect(result.current.isModalVisible).toBe(true);

    act(() => result.current.handleCancelForm());
    expect(result.current.isModalVisible).toBe(false);
  });

  it("should create a recipe", async () => {
    mockCreate.mockResolvedValueOnce({ id: "2", title: "New" });

    const { result } = renderHook(() => useManageRecipe());

    await act(async () => {
      await result.current.handleSubmit({
        title: "New",
        ingredients: "flour",
        instructions: "Mix",
      });
    });

    expect(mockCreate).toHaveBeenCalled();
    expect(result.current.isModalVisible).toBe(false);
  });

  it("should delete a recipe after confirmation", async () => {
    mockDelete.mockResolvedValueOnce(undefined);
    (Modal.confirm as any).mockImplementation(({ onOk }: any) => onOk());

    const { result } = renderHook(() => useManageRecipe());

    await act(async () => {
      result.current.handleDelete("1");
    });

    await waitFor(() => {
      expect(mockDelete).toHaveBeenCalledWith("1");
    });
  });
});
