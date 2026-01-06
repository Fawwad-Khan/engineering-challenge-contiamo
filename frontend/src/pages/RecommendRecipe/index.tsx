import { useRef, useState } from "react";
import {
  Button,
  Card,
  Input,
  Segmented,
  Typography,
  Upload,
  message,
} from "antd";
import type { UploadFile, UploadProps } from "antd";
import { InboxOutlined, SendOutlined } from "@ant-design/icons";
import remarkGfm from "remark-gfm";
import ReactMarkdown from "react-markdown";
import styles from "./styles.module.scss";
import useRecipe from "../../hooks/useRecipe";

const { Title, Text } = Typography;
const { Dragger } = Upload;

type UiState = "idle" | "loading" | "success" | "error";
type Mode = "Text" | "Image";

// Constants
const SCROLL_DELAY = 0; // Delay for scroll-into-view after result render
const ALLOWED_IMAGE_TYPES = [
  "image/jpeg",
  "image/jpg",
  "image/png",
  "image/webp",
];
const RecommendRecipe = () => {
  const { getRecommendation } = useRecipe();

  const [mode, setMode] = useState<Mode>("Text");
  const [ingredientsText, setIngredientsText] = useState("");
  const [selectedFile, setSelectedFile] = useState<UploadFile | null>(null);

  const [uiState, setUiState] = useState<UiState>("idle");
  const [resultText, setResultText] = useState<string>("");

  const resultTopRef = useRef<HTMLDivElement | null>(null);

  const canSubmit =
    uiState !== "loading" &&
    ((mode === "Text" && ingredientsText.trim().length > 0) ||
      (mode === "Image" && !!selectedFile));

  const onModeChange = (next: Mode) => {
    setMode(next);
    // Explicit + predictable: clear the other input when switching modes
    if (next === "Text") setSelectedFile(null);
    else setIngredientsText("");
  };

  const onRecommend = async () => {
    if (!canSubmit) return;

    setUiState("loading");

    try {
      const recommendation = await getRecommendation(
        mode === "Text"
          ? ingredientsText
          : (selectedFile!.originFileObj as File),
        mode
      );

      setResultText(recommendation.recipe);
      setUiState("success");

      setTimeout(() => {
        resultTopRef.current?.scrollIntoView({
          behavior: "smooth",
          block: "start",
        });
      }, SCROLL_DELAY);
    } catch (error) {
      console.error("Failed to get recommendation:", error);
      setUiState("error");
      message.error(
        error instanceof Error
          ? error.message
          : "Failed to generate recommendation. Please try again."
      );
    }
  };

  const onClearResult = () => {
    setUiState("idle");
    setResultText("");
  };

  const draggerProps: UploadProps = {
    multiple: false,
    maxCount: 1,
    showUploadList: true,
    beforeUpload: (file) => {
      const isValidImage = ALLOWED_IMAGE_TYPES.includes(file.type);
      if (!isValidImage) {
        message.error("Please upload a valid image file (JPG, PNG, or WebP).");
        return Upload.LIST_IGNORE;
      }
      setSelectedFile(file as UploadFile);
      return false; // prevent auto upload (UI-only)
    },
    onRemove: () => {
      setSelectedFile(null);
    },
    disabled: uiState === "loading",
  };

  return (
    <div className={styles.page}>
      <header className={styles.header}>
        <Title level={4} className={styles.title}>
          Recipe recommendation
        </Title>
      </header>

      <main className={styles.main}>
        <div className={styles.container}>
          <div ref={resultTopRef} />

          {uiState === "idle" && (
            <Card className={styles.card}>
              <Text type="secondary">
                Choose an input mode below and generate a recipe.
              </Text>
            </Card>
          )}

          {uiState === "loading" && (
            <Card className={styles.card}>
              <Text>Generating…</Text>
            </Card>
          )}

          {uiState === "error" && (
            <Card className={styles.card}>
              <Text type="danger">
                Failed to generate recommendation. Please try again with
                different ingredients.
              </Text>
            </Card>
          )}

          {uiState === "success" && (
            <Card className={styles.card}>
              <ReactMarkdown remarkPlugins={[remarkGfm]}>
                {resultText}
              </ReactMarkdown>
            </Card>
          )}
        </div>
      </main>

      <footer className={styles.footer}>
        <div className={styles.container}>
          <div className={styles.composerTop}>
            <Segmented
              value={mode}
              options={["Text", "Image"]}
              onChange={(val) => onModeChange(val as Mode)}
              className={styles.segmented}
              disabled={uiState === "loading"}
            />

            <Button
              type="link"
              onClick={onClearResult}
              disabled={uiState === "loading"}
              className={styles.clearLink}
            >
              Clear result
            </Button>
          </div>

          <div className={styles.composerRow}>
            {/* Fixed-height input area to avoid layout jump between modes */}
            <div className={styles.inputPane}>
              {mode === "Text" ? (
                <Input.TextArea
                  value={ingredientsText}
                  onChange={(e) => setIngredientsText(e.target.value)}
                  placeholder="Enter ingredients…"
                  disabled={uiState === "loading"}
                  className={styles.textarea}
                  onKeyDown={(e) => {
                    if (e.key === "Enter" && !e.shiftKey) {
                      e.preventDefault();
                      onRecommend();
                    }
                  }}
                />
              ) : (
                <div className={styles.draggerWrap}>
                  <Dragger {...draggerProps} className={styles.dragger}>
                    <p className={styles.dragIcon}>
                      <InboxOutlined />
                    </p>
                    <p className={styles.dragText}>
                      {selectedFile
                        ? "Image selected"
                        : "Click or drag image to upload"}
                    </p>
                    <p className={styles.dragHint}>
                      {selectedFile
                        ? "You can replace or remove it below."
                        : "PNG/JPG supported"}
                    </p>
                  </Dragger>
                </div>
              )}
            </div>

            <Button
              type="primary"
              icon={<SendOutlined />}
              onClick={onRecommend}
              disabled={!canSubmit}
              loading={uiState === "loading"}
              className={styles.primaryBtn}
            >
              Recommend
            </Button>
          </div>
          <div className={styles.hintRow}>
            <Text type="secondary">
              {mode === "Text" ? (
                "Enter to run, Shift+Enter for a new line."
              ) : (
                <>&nbsp;</>
              )}
            </Text>
          </div>
        </div>
      </footer>
    </div>
  );
};

export default RecommendRecipe;
