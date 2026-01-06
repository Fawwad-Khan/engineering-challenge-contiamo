import { validateRecipeListResponse, parseApiResponse } from "./validators";

// Fetcher function for SWR - reusable across the app
export const fetcher = async (url: string) => {
  const response = await fetch(url);
  if (!response.ok) {
    const errorText = await response.text();
    throw new Error(
      `Failed to fetch data from ${url} (${response.status}): ${errorText || response.statusText}`
    );
  }
  const data = await response.json();
  
  // Validate response structure for recipe list endpoints
  if (url.includes("/api/v1/admin/recipes") && !url.includes("/api/v1/admin/recipes/")) {
    return parseApiResponse(data, validateRecipeListResponse, "Invalid recipe list response");
  }
  
  return data;
};
