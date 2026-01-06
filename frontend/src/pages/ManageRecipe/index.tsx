import { Button, Input, Table } from "antd";
import { PlusOutlined, SearchOutlined } from "@ant-design/icons";
import { useManageRecipe } from "../../hooks/useManageRecipe";
import RecipeViewModal from "../../components/RecipeViewModal";
import RecipeFormModal from "../../components/RecipeFormModal";
import { getRecipeColumns } from "./columns";
import styles from "./styles.module.scss";

const ManageRecipe = () => {
  const {
    filteredRecipes,
    isLoading,
    isModalVisible,
    editingRecipe,
    viewingRecipe,
    isViewModalVisible,
    handleSearchChange,
    handleSubmit,
    handleDelete,
    handleEdit,
    handleView,
    handleCloseView,
    handleCancelForm,
    handleOpenCreate,
  } = useManageRecipe();

  const columns = getRecipeColumns({
    handleView,
    handleEdit,
    handleDelete,
  });

  return (
    <div className={styles.manageRecipe}>
      {/* Header */}
      <div className={styles.header}>
        <h1>Manage Recipes</h1>
        <Button
          type="primary"
          icon={<PlusOutlined />}
          onClick={handleOpenCreate}
        >
          Add New Recipe
        </Button>
      </div>

      {/* Search Bar */}
      <div className={styles.searchBar}>
        <Input
          placeholder="Search recipes by title or ingredients..."
          prefix={<SearchOutlined />}
          onChange={handleSearchChange}
          allowClear
        />
      </div>

      {/* Table */}
      <Table
        columns={columns}
        dataSource={filteredRecipes}
        rowKey="id"
        loading={isLoading}
        pagination={{
          pageSize: 10,
          showSizeChanger: true,
          showTotal: (total) => `Total ${total} recipes`,
        }}
        scroll={{ x: 800 }}
      />

      {/* Recipe Form Modal */}
      <RecipeFormModal
        visible={isModalVisible}
        editingRecipe={editingRecipe}
        onSubmit={handleSubmit}
        onCancel={handleCancelForm}
      />

      {/* Recipe View Modal */}
      <RecipeViewModal
        visible={isViewModalVisible}
        recipe={viewingRecipe}
        onClose={handleCloseView}
      />
    </div>
  );
};

export default ManageRecipe;
