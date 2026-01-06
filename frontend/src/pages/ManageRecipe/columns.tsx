import { Button, Space, Tag, Tooltip } from "antd";
import { EditOutlined, DeleteOutlined, EyeOutlined } from "@ant-design/icons";
import type { Recipe } from "../../types/recipe";

interface ColumnHandlers {
  handleView: (recipe: Recipe) => void;
  handleEdit: (recipe: Recipe) => void;
  handleDelete: (id: string) => void;
}

export const getRecipeColumns = ({
  handleView,
  handleEdit,
  handleDelete,
}: ColumnHandlers) => [
  {
    title: "Title",
    dataIndex: "title",
    key: "title",
    sorter: (a: Recipe, b: Recipe) => a.title.localeCompare(b.title),
  },
  {
    title: "Ingredients",
    dataIndex: "ingredients",
    key: "ingredients",
    render: (ingredients: string[], record: Recipe) => {
      console.log("Rendering ingredients for recipe:", record.title, record);
      return (
        <>
          {ingredients.slice(0, 3).map((ingredient, index) => (
            <Tag key={index} color="blue">
              {ingredient}
            </Tag>
          ))}
          {ingredients.length > 3 && (
            <Tooltip title={ingredients.slice(3).join(", ")}>
              <Tag color="default">+{ingredients.length - 3} more</Tag>
            </Tooltip>
          )}
        </>
      );
    },
  },
  {
    title: "Instructions",
    dataIndex: "instructions",
    key: "instructions",
    render: (instructions: string[]) => `${instructions.length} steps`,
  },
  {
    title: "Actions",
    key: "actions",
    render: (_: unknown, record: Recipe) => (
      <Space>
        <Button
          type="link"
          icon={<EyeOutlined />}
          onClick={() => handleView(record)}
        >
          View
        </Button>
        <Button
          type="link"
          icon={<EditOutlined />}
          onClick={() => handleEdit(record)}
        >
          Edit
        </Button>
        <Button
          type="link"
          danger
          icon={<DeleteOutlined />}
          onClick={() => handleDelete(record.id)}
        >
          Delete
        </Button>
      </Space>
    ),
  },
];
