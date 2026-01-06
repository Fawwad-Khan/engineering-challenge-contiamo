# Python Project Conventions

## Core Principles

- Use modern Python (3.12+) with strict type hints
- Make interfaces clear and explicit
- Prioritize readability and maintainability
- Separate business logic flows from implementation details
- Use async where it makes sense
- Avoid `# type: ignore` and `Any`
- Use Generics where appropriate

## Function Categories

1. Business Logic Functions

   - Readable, top-down flow
   - Minimal implementation details
   - Clear conditional paths

2. Helper Functions
   - Functional and stateless
   - Single purpose
   - Implementation focused

Note: Split functions that serve multiple purposes based on conditions

## Development Environment

- Package and project management: `uv`
- Code formatting/linting/static analysis: ruff and pyright
- Testing: pytest with colocated tests

## Type System Conventions

```python
# Use built-in types
list, dict, type  # Not List, Dict, Type

# Use pipe operator for unions
str | int  # Not Union[str, int]
str | None  # Not Optional[str]

# Prefer Pydantic models, use TypedDicts when necessary
# Avoid dataclasses
```

## Code Structure Patterns

### Early Returns

Prefer early returns to reduce nesting and improve readability. Use them for:

- Guard clauses (validation, preconditions)
- Special cases or alternative paths
- Error conditions

```python
def process_user(user: User) -> None:
    if not user.is_active:
        return

    # Main flow continues without nesting
    process_active_user(user)
```

### API Layer (FastAPI)

```python
@router.post("/orders")
async def create_order(order: OrderCreate) -> OrderResponse:
    # Thin controllers, delegate to service layer
    return await order_service.create_order(order)
```

### Service Layer

```python
async def process_order(order: OrderCreate) -> Order:
    # Business logic flows should be readable top-down
    validated_order = await validate_order_items(order)
    payment = await process_payment(validated_order)
    return await create_order_with_payment(validated_order, payment)
```

### Repository Pattern

```python
class UserRepository:
    # Encapsulate database operations
    async def get_by_email(self, email: str) -> User | None:
        return await User.get_by_email(email)
```

## Database

- Use SQLModel for database models (based on Pydantic and SQLAlchemy)
- No manual alembic migrations - use `alembic --autogenerate`
- Keep database logic isolated in repositories

## Testing

- Colocate tests in `<module>_test.py`
- Mark async tests with `@pytest.mark.anyio`
- Use async fixtures with `async def`
- Use `async def` for test functions that rely on async fixtures

```python
async def test_create_user(client: AsyncClient):
    response = await client.post("/users", json={"name": "Test"})
    assert response.status_code == 200
```

## Error Handling

```python
# Define domain-specific exceptions
class OrderError(Exception): pass
class InsufficientInventoryError(OrderError): pass

# Handle at API layer
@app.exception_handler(OrderError)
async def order_error_handler(request, exc: OrderError):
    return JSONResponse(status_code=400, content={"error": str(exc)})
```

## Logging

```python
import logging
logger = logging.getLogger(__name__)

# Use for debugging
logger.info("Processing order", extra={"order_id": order.id})
```

## Documentation

### Docstrings

- Add detailed docstrings (args, returns, raises) only for:
  - Public API endpoints
  - Service layer entry points
  - Class constructors
  - Complex public functions that other developers will use
- For internal/helper functions, focus on WHY when documentation is needed

```python
# Detailed docstring for entry point
async def create_order(order_data: OrderCreate) -> Order:
    """Create a new order in the system.

    Args:
        order_data: Order creation data including items and customer info

    Returns:
        Created order with generated ID and status

    Raises:
        InvalidOrderError: If order validation fails
        PaymentError: If payment processing fails
    """

# Simple or no docstring for internal helper
async def validate_order_items(items: list[OrderItem]) -> bool:
    # Basic validation before order processing
    return all(item.quantity > 0 for item in items)
```

### Code Comments

- Explain WHY, not WHAT
- Focus on:
  - Business context and domain knowledge
  - Non-obvious implications
  - Complex business rules
  - Workarounds and their reasons
  - Links to relevant documentation or tickets
  - Warning about potential pitfalls

Bad:

```python
# open the file
f = open(file_path)
```

Good:

```python
# Cache must be warmed up before serving requests
# to ensure < 100ms response times
warm_up_cache()
```

If you need to explain WHAT the code does, consider:

- Improving variable/function names
- Breaking complex logic into well-named helper functions
- Adding type hints
- Using more explicit data structures

## Configuration

- Use Pydantic Settings with environment variables
- Separate configurations for different environments

# Git

## Commit Messages

We follow a simplified version of [Conventional Commits](https://www.conventionalcommits.org/). Each commit message must follow the format:

`<type>[!]: <description>`

Where `description` is a clear, concise summary of the change, and `type` must be one of:

- `feat`: New features or significant enhancements
- `fix`: Bug fixes and error corrections
- `chore`: Maintenance tasks, dependency updates, docs, test coverage, etc.
- `refactor`: Code restructuring without adding features or fixing bugs

For breaking changes, append a `!` after the type. Examples:

```
feat: implement user authentication flow
fix: handle empty API responses
feat!: change authentication API interface
```

Note: We use a simplified format that does not include scopes (e.g., no parentheses) or footers. Breaking changes are indicated using the `!` notation.

## Branch Naming

Branch names should follow the pattern:
`<type>-<description>`

Where `type` matches our commit types and `description` is a brief, hyphen-separated description:

- `feat-user-authentication`
- `fix-api-response-handling`
- `chore-dependency-updates`

Optionally, include the ticket number after the type and before the description:

- `feat-CON-123-user-authentication`

## Commit Signing

We recommend signing commits with your SSH or GPG key, see

- https://docs.github.com/en/authentication/managing-commit-signature-verification/signing-commits and
- https://docs.github.com/en/authentication/managing-commit-signature-verification/telling-git-about-your-signing-key#telling-git-about-your-ssh-key for more information.

When creating commits, use the `-s` flag to sign the commit, for example:

```
git commit -s -m "feat: implement user authentication flow"
```

---

# Frontend (React + TypeScript) Conventions

## Core Principles

- Use TypeScript with strict mode enabled
- Prioritize component composition over inheritance
- Keep components focused and single-purpose
- Prefer functional components with hooks over class components
- Make data flow explicit and predictable
- Write self-documenting code through clear naming

## Technology Stack

- **Framework**: React 19 with TypeScript
- **Build Tool**: Vite with Rolldown
- **UI Library**: Ant Design 6
- **Routing**: React Router 7
- **Data Fetching**: SWR (stale-while-revalidate pattern)
- **Styling**: SCSS Modules (component-scoped styles)
- **Testing**: Vitest + React Testing Library
- **Linting**: ESLint with TypeScript and React plugins

## Project Structure

```
src/
├── components/     # Reusable UI components
├── hooks/          # Custom React hooks
├── layout/         # Layout wrapper components
├── pages/          # Page-level components
├── router/         # Route configuration
├── types/          # Shared TypeScript types
├── utils/          # Utility functions
├── test/           # Test setup and utilities
├── config.ts       # App configuration
└── main.tsx        # Entry point
```

### File Organization

- **Components**: One component per directory with index.tsx and styles
- **Colocation**: Keep related files together (component + styles + tests)
- **Index files**: Use index.tsx for cleaner imports
- **Test files**: Place in `__tests__` subdirectories

```
components/
└── RecipeCard/
    ├── index.tsx              # Component implementation
    ├── styles.module.scss     # Component styles
    └── __tests__/
        └── RecipeCard.test.tsx
```

## TypeScript Conventions

### Type Definitions

```typescript
// Use type for simple object shapes and unions
type Recipe = {
  id: string;
  title: string;
  ingredients: string[];
  instructions: string[];
};

// Use interface for extendable contracts
interface ApiResponse<T> {
  data: T;
  error?: string;
}

// Prefer union types over enums
type Status = "idle" | "loading" | "success" | "error";

// Use const assertions for literal types
const MODES = ["text", "image"] as const;
type Mode = (typeof MODES)[number];
```

### Avoid Any

```typescript
// Bad
const handleData = (data: any) => {};

// Good
const handleData = (data: unknown) => {
  if (isRecipe(data)) {
    // Type-safe handling
  }
};
```

## Component Patterns

### Component Structure

```tsx
// 1. Imports (grouped: React, third-party, local)
import { useState, useEffect } from "react";
import { Button } from "antd";
import { Recipe } from "../../types/recipe";
import styles from "./styles.module.scss";

// 2. Types (props interface)
interface RecipeCardProps {
  recipe: Recipe;
  onEdit?: (id: string) => void;
  onDelete?: (id: string) => void;
}

// 3. Component (destructure props)
const RecipeCard = ({ recipe, onEdit, onDelete }: RecipeCardProps) => {
  // Hooks first
  const [isExpanded, setIsExpanded] = useState(false);

  // Event handlers
  const handleEdit = () => {
    onEdit?.(recipe.id);
  };

  // Early returns for conditional rendering
  if (!recipe) {
    return null;
  }

  // Main render
  return <div className={styles.card}>{/* JSX */}</div>;
};

// 4. Export
export default RecipeCard;
```

### Props Conventions

```typescript
// Optional callbacks with ? suffix
interface CardProps {
  title: string; // Required
  description?: string; // Optional value
  onEdit?: () => void; // Optional callback
}

// Use children for composition
interface LayoutProps {
  children: React.ReactNode;
}

// Discriminated unions for variant props
type ButtonProps =
  | { variant: "link"; href: string }
  | { variant: "button"; onClick: () => void };
```

### Hooks Usage

```typescript
// Custom hooks for reusable logic
const useRecipe = () => {
  const [recipe, setRecipe] = useState<Recipe | null>(null);
  const [loading, setLoading] = useState(false);

  const fetchRecipe = async (id: string) => {
    setLoading(true);
    try {
      const data = await api.getRecipe(id);
      setRecipe(data);
    } catch (error) {
      console.error("Failed to fetch recipe:", error);
    } finally {
      setLoading(false);
    }
  };

  return { recipe, loading, fetchRecipe };
};
```

### State Management

- Use `useState` for local component state
- Use `useReducer` for complex state logic
- Use SWR for server state (caching, revalidation)
- Lift state up when shared between components
- Keep state as close to where it's used as possible

```typescript
// SWR for data fetching
const { data, error, isLoading, mutate } = useSWR<Recipe[]>(
  "/api/recipes",
  fetcher
);

// Local UI state
const [isModalOpen, setIsModalOpen] = useState(false);
```

## Styling Conventions

### SCSS Modules

```scss
// styles.module.scss
.container {
  display: flex;
  gap: 1rem;

  .title {
    font-size: 1.5rem;
    font-weight: bold;
  }

  // Nested media queries
  @media (max-width: 768px) {
    flex-direction: column;
  }
}

// Use kebab-case for class names
.recipe-card {
}
```

```tsx
// Import and use
import styles from "./styles.module.scss";

const Component = () => (
  <div className={styles.container}>
    <h1 className={styles.title}>Title</h1>
  </div>
);
```

### Ant Design Integration

- Use Ant Design components as base building blocks
- Customize via SCSS and theme configuration
- Avoid inline styles unless dynamic

```tsx
// Good: Use Ant Design with custom styling
<Button type="primary" className={styles.customButton}>
  Submit
</Button>
```

## Data Fetching

### SWR Pattern

```typescript
// Define fetcher utility
const fetcher = async (url: string) => {
  const response = await fetch(url);
  if (!response.ok) {
    throw new Error("API request failed");
  }
  return response.json();
};

// Use in components
const RecipeList = () => {
  const { data, error, isLoading, mutate } = useSWR<Recipe[]>(
    "/api/recipes",
    fetcher,
    {
      revalidateOnFocus: false,
      dedupingInterval: 2000,
    }
  );

  // Mutate after updates
  const handleCreate = async (recipe: RecipeInput) => {
    await api.createRecipe(recipe);
    mutate(); // Refresh data
  };
};
```

### API Client

```typescript
// Centralize API configuration
export const API_ROUTES = {
  RECIPES: `${API_BASE_URL}/api/v1/admin/recipes`,
  RECIPE_BY_ID: (id: string) => `${API_BASE_URL}/api/v1/admin/recipes/${id}`,
} as const;

// Type-safe API functions
export const api = {
  async getRecipes(): Promise<Recipe[]> {
    const response = await fetch(API_ROUTES.RECIPES);
    return response.json();
  },
};
```

## Error Handling

### Error Boundaries

```tsx
// Wrap app in error boundary
const App = () => (
  <ErrorBoundary>
    <Router />
  </ErrorBoundary>
);
```

### User-Friendly Error Messages

```typescript
// Convert errors to user-friendly messages
const getErrorMessage = (error: unknown): string => {
  if (error instanceof Error) {
    return error.message;
  }
  return "An unexpected error occurred. Please try again.";
};
```

## Form Handling

### Ant Design Forms

```tsx
const RecipeForm = () => {
  const [form] = Form.useForm();

  const handleSubmit = async (values: RecipeInput) => {
    try {
      await api.createRecipe(values);
      message.success("Recipe created successfully");
      form.resetFields();
    } catch (error) {
      message.error(getErrorMessage(error));
    }
  };

  return (
    <Form form={form} onFinish={handleSubmit} layout="vertical">
      <Form.Item
        name="title"
        label="Title"
        rules={[{ required: true, message: "Please enter a title" }]}
      >
        <Input />
      </Form.Item>
    </Form>
  );
};
```

## Testing Conventions

### Test File Structure

```typescript
import { describe, it, expect } from "vitest";
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import RecipeCard from "../RecipeCard";

describe("RecipeCard", () => {
  const mockRecipe = {
    id: "1",
    title: "Test Recipe",
    ingredients: ["ingredient 1"],
    instructions: ["step 1"],
  };

  it("should render recipe title", () => {
    render(<RecipeCard recipe={mockRecipe} />);
    expect(screen.getByText("Test Recipe")).toBeInTheDocument();
  });

  it("should call onEdit when edit button is clicked", async () => {
    const user = userEvent.setup();
    const onEdit = vi.fn();

    render(<RecipeCard recipe={mockRecipe} onEdit={onEdit} />);
    await user.click(screen.getByRole("button", { name: /edit/i }));

    expect(onEdit).toHaveBeenCalledWith("1");
  });
});
```

### Testing Best Practices

- Test user behavior, not implementation details
- Use `screen.getByRole` over `getByTestId` when possible
- Use `userEvent` over `fireEvent` for realistic interactions
- Mock API calls and external dependencies
- Focus on critical user paths

## Performance Considerations

```tsx
// Memoize expensive calculations
const sortedRecipes = useMemo(
  () => recipes.sort((a, b) => a.title.localeCompare(b.title)),
  [recipes]
);

// Memoize callbacks passed to child components
const handleClick = useCallback(
  (id: string) => {
    // Handle click
  },
  [
    /* dependencies */
  ]
);

// Code split routes
const ManageRecipe = lazy(() => import("./pages/ManageRecipe"));
```

## Accessibility

- Use semantic HTML elements
- Provide meaningful alt text for images
- Ensure keyboard navigation works
- Use ARIA labels when necessary
- Test with screen readers

```tsx
// Good accessibility
<button onClick={handleDelete} aria-label="Delete recipe" disabled={isDeleting}>
  <DeleteIcon />
</button>
```

## Code Comments

- Explain WHY, not WHAT
- Document complex business logic
- Add JSDoc for exported functions/components with complex APIs
- Keep comments up-to-date with code changes

```typescript
// Bad: Comments obvious code
// Increment counter by 1
setCount(count + 1);

// Good: Explains business context
// Wait for animation to complete before scrolling to result
// to prevent jarring jump during transition
setTimeout(() => {
  resultRef.current?.scrollIntoView({ behavior: "smooth" });
}, ANIMATION_DURATION);
```

## Configuration

### Environment Variables

```typescript
// Access via import.meta.env
const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || "http://localhost:8080";

// Prefix with VITE_ to expose to client
// VITE_API_BASE_URL=http://localhost:8080
```

## Common Patterns

### Controlled vs Uncontrolled Components

```tsx
// Controlled: Ant Design forms handle state internally
<Form form={form} onFinish={handleSubmit}>
  <Form.Item name="title">
    <Input />
  </Form.Item>
</Form>;

// Controlled: Manual state management
const [value, setValue] = useState("");
<Input value={value} onChange={(e) => setValue(e.target.value)} />;
```

### Composition over Props Drilling

```tsx
// Use children and composition to avoid prop drilling
const Layout = ({ children }: { children: React.ReactNode }) => (
  <div className={styles.layout}>
    <Header />
    <main>{children}</main>
    <Footer />
  </div>
);
```

## Code Quality

### Linting

```bash
npm run lint  # Run ESLint
```

### Type Checking

```bash
npm run build  # TypeScript compiles during build
```

### Pre-commit Checks

- Run linter before committing
- Ensure TypeScript compilation succeeds
- Run tests for affected code

## Migration and Updates

- Keep dependencies up-to-date
- Test thoroughly after major upgrades
- Follow React and TypeScript best practices as they evolve
- Update this document as conventions change
