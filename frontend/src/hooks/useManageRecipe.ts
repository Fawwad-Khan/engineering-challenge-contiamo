import { useState, useRef, useEffect } from "react";
import { message, Modal } from "antd";
import useSWR from "swr";
import useRecipe from "./useRecipe";
import type { RecipeListResponse, Recipe } from "../types/recipe";
import { fetcher } from "../utils/fetcher";
import { API_ROUTES } from "../config";

export const useManageRecipe = () => {
  // SWR for data fetching
  const { data, error, isLoading, mutate } = useSWR<RecipeListResponse>(
    API_ROUTES.RECIPES,
    fetcher,
    {
      revalidateOnFocus: false,
      revalidateOnReconnect: false,
      dedupingInterval: 60000,
    }
  );

  const recipes = data?.recipes || [];
  const { createRecipe, updateRecipe, deleteRecipe } = useRecipe(mutate);

  // State management
  const [searchQuery, setSearchQuery] = useState("");
  const [isModalVisible, setIsModalVisible] = useState(false);
  const [editingRecipe, setEditingRecipe] = useState<Recipe | null>(null);
  const [viewingRecipe, setViewingRecipe] = useState<Recipe | null>(null);
  const [isViewModalVisible, setIsViewModalVisible] = useState(false);
  const debounceTimerRef = useRef<ReturnType<typeof setTimeout> | null>(null);
  const isMountedRef = useRef(true);

  // Debounced search handler
  const handleSearchChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const value = e.target.value;

    if (debounceTimerRef.current) {
      clearTimeout(debounceTimerRef.current);
    }

    debounceTimerRef.current = setTimeout(() => {
      // Only update state if component is still mounted
      if (isMountedRef.current) {
        setSearchQuery(value);
      }
    }, 300);
  };

  // Cleanup timer on unmount
  useEffect(() => {
    isMountedRef.current = true;
    return () => {
      isMountedRef.current = false;
      if (debounceTimerRef.current) {
        clearTimeout(debounceTimerRef.current);
        debounceTimerRef.current = null;
      }
    };
  }, []);

  // Show error if fetch failed
  useEffect(() => {
    if (error) {
      message.error("Failed to load recipes");
    }
  }, [error]);

  // Filter recipes based on search query
  const filteredRecipes = recipes.filter((recipe) => {
    const query = searchQuery.toLowerCase();
    return (
      recipe.title.toLowerCase().includes(query) ||
      recipe.ingredients.some((ingredient) =>
        ingredient.toLowerCase().includes(query)
      )
    );
  });

  // Handle form submission (create/update)
  const handleSubmit = async (values: {
    title: string;
    ingredients: string;
    instructions: string;
  }) => {
    try {
      const ingredients = values.ingredients
        .split("\n")
        .filter((item: string) => item.trim());
      const instructions = values.instructions
        .split("\n")
        .filter((item: string) => item.trim());

      const recipeData = {
        title: values.title,
        ingredients,
        instructions,
      };

      if (editingRecipe) {
        await updateRecipe(editingRecipe.id, recipeData);
        message.success("Recipe updated successfully");
      } else {
        await createRecipe(recipeData);
        message.success("Recipe created successfully");
      }

      setIsModalVisible(false);
      setEditingRecipe(null);
    } catch (error) {
      message.error("Failed to save recipe");
      console.error("Error saving recipe:", error);
    }
  };

  // Handle delete with confirmation
  const handleDelete = (id: string) => {
    Modal.confirm({
      title: "Delete Recipe",
      content: "Are you sure you want to delete this recipe?",
      okText: "Delete",
      okType: "danger",
      onOk: async () => {
        try {
          await deleteRecipe(id);
          message.success("Recipe deleted successfully");
        } catch (error) {
          message.error("Failed to delete recipe");
          console.error("Error deleting recipe:", error);
        }
      },
    });
  };

  // Handle edit button click
  const handleEdit = (recipe: Recipe) => {
    setEditingRecipe(recipe);
    setIsModalVisible(true);
  };

  // Handle view button click
  const handleView = (recipe: Recipe) => {
    setViewingRecipe(recipe);
    setIsViewModalVisible(true);
  };

  // Handle modal closures
  const handleCloseView = () => {
    setIsViewModalVisible(false);
    setViewingRecipe(null);
  };

  const handleCancelForm = () => {
    setIsModalVisible(false);
    setEditingRecipe(null);
  };

  const handleOpenCreate = () => {
    setIsModalVisible(true);
  };

  return {
    // Data
    filteredRecipes,
    isLoading,

    // Modal states
    isModalVisible,
    editingRecipe,
    viewingRecipe,
    isViewModalVisible,

    // Handlers
    handleSearchChange,
    handleSubmit,
    handleDelete,
    handleEdit,
    handleView,
    handleCloseView,
    handleCancelForm,
    handleOpenCreate,
  };
};
