import { Modal, Typography, Divider, Tag, Space } from "antd";
import { ClockCircleOutlined, FileTextOutlined } from "@ant-design/icons";
import type { Recipe } from "../../types/recipe";
import styles from "./styles.module.scss";

const { Title, Text, Paragraph } = Typography;

interface RecipeViewModalProps {
  recipe: Recipe | null;
  visible: boolean;
  onClose: () => void;
}

const RecipeViewModal = ({
  recipe,
  visible,
  onClose,
}: RecipeViewModalProps) => {
  if (!recipe) return null;

  return (
    <Modal
      open={visible}
      onCancel={onClose}
      footer={null}
      width={800}
      className={styles.recipeModal}
    >
      <div className={styles.modalContent}>
        {/* Header */}
        <div className={styles.header}>
          <Title level={2}>{recipe.title}</Title>
          {recipe.source_file && (
            <Text type="secondary" className={styles.source}>
              <FileTextOutlined /> Source: {recipe.source_file}
            </Text>
          )}
        </div>

        <Divider />

        {/* Ingredients Section */}
        <div className={styles.section}>
          <Title level={4} className={styles.sectionTitle}>
            <span className={styles.icon}>🥘</span> Ingredients
          </Title>
          <Space size={[8, 8]} wrap className={styles.ingredientsList}>
            {recipe.ingredients.map((ingredient, index) => (
              <Tag key={index} color="blue" className={styles.ingredientTag}>
                {ingredient}
              </Tag>
            ))}
          </Space>
        </div>

        <Divider />

        {/* Instructions Section */}
        <div className={styles.section}>
          <Title level={4} className={styles.sectionTitle}>
            <ClockCircleOutlined /> Instructions
          </Title>
          <ol className={styles.instructionsList}>
            {recipe.instructions.map((instruction, index) => (
              <li key={index} className={styles.instructionItem}>
                <Paragraph className={styles.instructionText}>
                  {instruction}
                </Paragraph>
              </li>
            ))}
          </ol>
        </div>

        {/* Recipe Info */}
        <div className={styles.footer}>
          <Space separator={<Divider orientation="vertical" />}>
            <Text type="secondary">
              {recipe.ingredients.length} Ingredients
            </Text>
            <Text type="secondary">{recipe.instructions.length} Steps</Text>
          </Space>
        </div>
      </div>
    </Modal>
  );
};

export default RecipeViewModal;
