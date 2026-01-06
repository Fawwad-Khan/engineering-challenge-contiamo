import React, { useEffect } from "react";
import { Modal, Form, Input } from "antd";
import type { Recipe } from "../../types/recipe";
import styles from "./styles.module.scss";

interface RecipeFormModalProps {
  visible: boolean;
  editingRecipe: Recipe | null;
  onSubmit: (values: {
    title: string;
    ingredients: string;
    instructions: string;
  }) => Promise<void>;
  onCancel: () => void;
}

const RecipeFormModal: React.FC<RecipeFormModalProps> = ({
  visible,
  editingRecipe,
  onSubmit,
  onCancel,
}) => {
  const [form] = Form.useForm();

  // Populate form when editing
  useEffect(() => {
    if (editingRecipe) {
      form.setFieldsValue({
        title: editingRecipe.title,
        ingredients: editingRecipe.ingredients.join("\n"),
        instructions: editingRecipe.instructions.join("\n"),
      });
    } else {
      form.resetFields();
    }
  }, [editingRecipe, form]);

  const handleSubmit = async () => {
    try {
      const values = await form.validateFields();
      await onSubmit(values);
      form.resetFields();
    } catch (error) {
      console.error("Validation failed:", error);
    }
  };

  const handleCancel = () => {
    form.resetFields();
    onCancel();
  };

  return (
    <Modal
      title={editingRecipe ? "Edit Recipe" : "Add New Recipe"}
      open={visible}
      onOk={handleSubmit}
      onCancel={handleCancel}
      okText={editingRecipe ? "Update" : "Create"}
      cancelText="Cancel"
      width={600}
      className={styles.recipeFormModal}
    >
      <Form form={form} layout="vertical">
        <Form.Item
          name="title"
          label="Recipe Title"
          rules={[{ required: true, message: "Please enter recipe title" }]}
        >
          <Input placeholder="Enter recipe title" />
        </Form.Item>

        <Form.Item
          name="ingredients"
          label="Ingredients"
          rules={[{ required: true, message: "Please enter ingredients" }]}
          extra="Enter one ingredient per line"
        >
          <Input.TextArea
            rows={6}
            placeholder="Sugar&#10;Flour&#10;Eggs&#10;Butter"
          />
        </Form.Item>

        <Form.Item
          name="instructions"
          label="Instructions"
          rules={[{ required: true, message: "Please enter instructions" }]}
          extra="Enter one instruction per line"
        >
          <Input.TextArea
            rows={6}
            placeholder="Mix sugar and butter&#10;Add eggs&#10;Fold in flour&#10;Bake at 350°F"
          />
        </Form.Item>
      </Form>
    </Modal>
  );
};

export default RecipeFormModal;
