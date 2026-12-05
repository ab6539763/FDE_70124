import { useEffect, useState } from "react";
import { App as AntdApp, Badge, Layout, Menu, Select, Space, Spin, Tag, Typography } from "antd";
import {
  CodeOutlined,
  DashboardOutlined,
  ExperimentOutlined,
  SafetyOutlined,
  ShoppingOutlined,
} from "@ant-design/icons";
import { fetchMe, getToken, loginDemoRole } from "./api/client";
import { AftersaleDesk } from "./pages/AftersaleDesk";
import { DslGovernance } from "./pages/DslGovernance";
import { IntentQaLab } from "./pages/IntentQaLab";
import { RetailOpsMonitor } from "./pages/RetailOpsMonitor";
import { ShoppingCopilot } from "./pages/ShoppingCopilot";
import type { UserProfile } from "./types";

const { Header, Sider, Content } = Layout;
const { Text } = Typography;

type NavKey = "copilot" | "aftersale" | "dsl" | "qa" | "ops";

export default function App() {
  const { message } = AntdApp.useApp();
  const [user, setUser] = useState<UserProfile | null>(null);
  const [navKey, setNavKey] = useState<NavKey>("copilot");
  const [booting, setBooting] = useState(true);
  const [cartCount, setCartCount] = useState(0);

  useEffect(() => {
    async function boot() {
      try {
        if (getToken()) {
          const me = await fetchMe();
          setUser(me);
        } else {
          const logged = await loginDemoRole("shopper_agent", "shopper123", false);
          setUser({
            username: logged.username,
            display_name: logged.display_name,
            role: logged.role,
            department: logged.department,
            tenant_id: logged.tenant_id,
          });
        }
      } catch {
        const logged = await loginDemoRole("shopper_agent", "shopper123", false);
        setUser({
          username: logged.username,
          display_name: logged.display_name,
          role: logged.role,
          department: logged.department,
          tenant_id: logged.tenant_id,
        });
      } finally {
        setBooting(false);
      }
    }
    boot();
  }, []);

  const handleRoleSwitch = async (username: string) => {
    try {
      const switched = await loginDemoRole(username, "", true);
      setUser({
        username: switched.username,
        display_name: switched.display_name,
        role: switched.role,
        department: switched.department,
        tenant_id: switched.tenant_id,
      });
      message.success(`已切换演示角色：${switched.display_name}`);
    } catch (err) {
      message.error(`角色切换失败：${err instanceof Error ? err.message : String(err)}`);
    }
  };

  if (booting || !user) {
    return (
      <div style={{ display: "flex", flexDirection: "column", gap: 12, justifyContent: "center", alignItems: "center", height: "100vh" }}>
        <Spin size="large" />
        <Text type="secondary">正在连接 OmniRetail-FDE Headless BFF 网关并初始化 JWT...</Text>
      </div>
    );
  }

  return (
    <Layout style={{ minHeight: "100vh" }}>
      <Sider width={246} theme="light" style={{ borderRight: "1px solid #E2E8F0" }}>
        <div style={{ padding: "18px 16px", borderBottom: "1px solid #E2E8F0" }}>
          <Space direction="vertical" size={2}>
            <Space size={8}>
              <span
                style={{
                  display: "inline-flex",
                  width: 28,
                  height: 28,
                  borderRadius: 6,
                  background: "#1D4ED8",
                  color: "#fff",
                  fontWeight: 700,
                  alignItems: "center",
                  justifyContent: "center",
                }}
              >
                O
              </span>
              <Text strong style={{ fontSize: 16, color: "#0F172A" }}>
                OmniRetail-FDE
              </Text>
            </Space>
            <Text type="secondary" style={{ fontSize: 12 }}>
              Stage 02 企业级全渠道智能平台
            </Text>
          </Space>
        </div>

        <Menu
          mode="inline"
          selectedKeys={[navKey]}
          onClick={({ key }) => setNavKey(key as NavKey)}
          style={{ borderRight: 0, marginTop: 8 }}
          items={[
            { key: "copilot", icon: <ShoppingOutlined />, label: "智能导购工作台" },
            { key: "aftersale", icon: <SafetyOutlined />, label: "售后风控审批台 (HITL)" },
            { key: "dsl", icon: <CodeOutlined />, label: "Dify DSL 治理台" },
            { key: "qa", icon: <ExperimentOutlined />, label: "Intent QA 评测室" },
            { key: "ops", icon: <DashboardOutlined />, label: "AIOps 运行监控台" },
          ]}
        />
      </Sider>

      <Layout>
        <Header
          style={{
            background: "#FFFFFF",
            borderBottom: "1px solid #E2E8F0",
            padding: "0 20px",
            display: "flex",
            alignItems: "center",
            justifyContent: "space-between",
          }}
        >
          <Space size={10}>
            <Tag color="blue">Coze + Dify Headless BFF</Tag>
            <Text type="secondary" style={{ fontSize: 13 }}>
              租户隔离：{user.tenant_id}
            </Text>
          </Space>

          <Space size={14}>
            <Badge count={cartCount} showZero color="#1D4ED8">
              <Tag>加购件数</Tag>
            </Badge>
            <Space size={6}>
              <Text type="secondary" style={{ fontSize: 12.5 }}>
                RBAC 演练账号：
              </Text>
              <Select
                id="role-switcher"
                style={{ width: 250 }}
                value={user.username}
                onChange={handleRoleSwitch}
                options={[
                  { value: "shopper_agent", label: "林小雨 · 智能导购客服 (Agent)" },
                  { value: "ops_manager", label: "周明哲 · 运营主管 (HITL)" },
                  { value: "admin", label: "苏致远 · 系统管理员 (Admin)" },
                ]}
              />
            </Space>
          </Space>
        </Header>

        <Content style={{ padding: 20, background: "#F4F6F9" }}>
          {navKey === "copilot" && <ShoppingCopilot user={user} onCartChange={setCartCount} />}
          {navKey === "aftersale" && <AftersaleDesk user={user} />}
          {navKey === "dsl" && <DslGovernance />}
          {navKey === "qa" && <IntentQaLab />}
          {navKey === "ops" && <RetailOpsMonitor user={user} />}
        </Content>
      </Layout>
    </Layout>
  );
}
