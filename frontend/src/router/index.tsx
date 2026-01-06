import { createBrowserRouter, RouterProvider } from "react-router-dom";

import MainLayout from "../layout/MainLayout";
import AdminLayout from "../layout/AdminLayout";
import RecommendRecipe from "../pages/RecommendRecipe";
import ManageRecipe from "../pages/ManageRecipe";
import AdminLogin from "../pages/AdminLogin";

const Router = () => {
  const router = createBrowserRouter([
    {
      path: "/",
      element: <MainLayout />,
      children: [
        {
          path: "/",
          element: <RecommendRecipe />,
        },
      ],
    },
    {
      path: "/admin",
      element: <AdminLayout />,
      children: [
        {
          path: "/admin/login",
          element: <AdminLogin />,
        },
        {
          path: "/admin/recipe",
          element: <ManageRecipe />,
        },
      ],
    },
  ]);

  return <RouterProvider router={router} />;
};

export default Router;
