import { Button, Layout } from "antd";
import { Outlet, useLocation, useNavigate } from "react-router-dom";
import { useEffect } from "react";
import styles from "./style.module.scss";

type Props = React.PropsWithChildren<object>;

const { Header, Content } = Layout;

const AdminLayout: React.FC<Props> = () => {
  const location = useLocation();
  const navigate = useNavigate();

  useEffect(() => {
    // Check authentication status
    const isAuthenticated = localStorage.getItem("isAdminLogin") !== null;

    if (!isAuthenticated && location.pathname !== "/admin/login") {
      // Redirect to login if not authenticated
      navigate("/admin/login", { replace: true });
    }
  }, [location.pathname, navigate]);

  // Show login page without layout
  if (location.pathname === "/admin/login") {
    return <Outlet />;
  }

  return (
    <Layout className={styles.layout}>
      <Header className={styles.header}>
        <div className={styles.headerTitle}>Admin Panel</div>
        <div>
          <Button
            className={styles.logoutButton}
            onClick={() => {
              localStorage.removeItem("isAdminLogin");
              navigate("/admin/login");
            }}
          >
            Logout
          </Button>
        </div>
      </Header>
      <Content className={styles.content}>
        <Outlet />
      </Content>
    </Layout>
  );
};

export default AdminLayout;
