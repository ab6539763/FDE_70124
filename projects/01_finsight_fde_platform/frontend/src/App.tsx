import React, { useEffect, useState } from "react";
import { App as AntdApp, Layout, Menu, Select, Space, Spin, Tag, Typography } from "antd";
import {
  AuditOutlined,
  DashboardOutlined,
  DatabaseOutlined,
  ExperimentOutlined,
  FundProjectionScreenOutlined,
  SafetyOutlined,
} from "@ant-design/icons";
import { demoSwitchLogin, fetchHealth } from "./api/client";
import { EvalLab } from "./pages/EvalLab";
import { KnowledgeStudio } from "./pages/KnowledgeStudio";
import { OpsMonitor } from "./pages/OpsMonitor";
import { ResearchWorkbench } from "./pages/ResearchWorkbench";
import { RiskAuditCenter } from "./pages/RiskAuditCenter";
import type { UserInfo, UserRole } from "./types";

const { Header, Sider, Content } = Layout;
const { Text } = Typography;

type NavKey = "research" | "risk" | "knowledge" | "evals" | "ops";

export default function App() {
  const { message } = AntdApp.useApp();
  const [nav, setNav] = useState<NavKey>("research");
  const [role, setRole] = useState<UserRole>("analyst");
  const [token, setToken] = useState<string>("");
  const [user, setUser] = useState<UserInfo | null>(null);
  const [llmMode, setLlmMode] = useState<string>("demo");
  const [booting, setBooting] = useState(true);

  const switchRole = async (targetRole: UserRole) => {
    try {
      const res = await demoSwitchLogin(targetRole);
      setToken(res.access_token);
      setUser(res.user);
      setRole(targetRole);
    } catch (err) {
      message.error(err instanceof Error ? err.message : "角色登录切换失败");
    } finally {
      setBooting(false);
    }
  };

  useEffect(() => {
    switchRole("analyst");
    fetchHealth()
      .then((h) => setLlmMode(h.llm_mode))
      .catch(() => {});
  }, []);

  const menuItems = [
    {
      key: "research",
      icon: <FundProjectionScreenOutlined />,
      label: "投研多智能体工作台",
    },
    {
      key: "risk",
      icon: <AuditOutlined />,
      label: "合规风控审查 (HITL)",
    },
    {
      key: "knowledge",
      icon: <DatabaseOutlined />,
      label: "Hybrid RAG 知识库",
    },
    {
      key: "evals",
      icon: <ExperimentOutlined />,
      label: "AI QA 黄金评测台",
    },
    {
      key: "ops",
      icon: <DashboardOutlined />,
      label: "AIOps 可观测大盘",
    },
  ];

  return (
    <Layout className="min-h-screen">
      <Sider
        width={236}
        theme="light"
        className="border-r border-slate-200"
      >
        <div className="px-4 py-4 border-b border-slate-200">
          <div className="flex items-center gap-2 font-bold text-base text-slate-900">
            <SafetyOutlined className="text-blue-700" />
            <span>FinSight-FDE</span>
          </div>
          <div className="text-xs text-slate-500 mt-1">
            金融风控与投研智能中枢
          </div>
        </div>
        <Menu
          mode="inline"
          selectedKeys={[nav]}
          onClick={(e) => setNav(e.key as NavKey)}
          items={menuItems}
          className="border-r-0 pt-2"
        />
      </Sider>

      <Layout>
        <Header className="bg-white border-b border-slate-200 px-6 flex items-center justify-between h-14 leading-none">
          <Space size="middle">
            <Text strong className="text-slate-800 text-sm">
              企业级前后端分离 FDE 交付示范平台
            </Text>
            <Tag color={llmMode === "live" ? "green" : "blue"}>
              运行模式：{llmMode.toUpperCase()}
            </Tag>
            <Tag color="green">健康状态：ONLINE</Tag>
          </Space>

          <Space size="middle">
            <Text type="secondary" className="text-xs">
              {user ? `${user.display_name} · ${user.department}` : "正在认证..."}
            </Text>
            <Select
              id="role-switcher"
              aria-label="切换演示角色"
              value={role}
              onChange={(v) => switchRole(v as UserRole)}
              style={{ width: 185 }}
              options={[
                { value: "analyst", label: "投研分析师 (analyst)" },
                { value: "risk_officer", label: "合规风控官 (risk_officer)" },
                { value: "admin", label: "FDE 管理员 (admin)" },
              ]}
            />
          </Space>
        </Header>

        <Content className="p-5 bg-[#F4F6F9]">
          {booting || !token ? (
            <div className="flex flex-col items-center justify-center gap-3 h-64">
              <Spin size="large" />
              <Text type="secondary">正在初始化机构级 JWT 认证与知识索引...</Text>
            </div>
          ) : (
            <>
              {nav === "research" && <ResearchWorkbench token={token} />}
              {nav === "risk" && <RiskAuditCenter token={token} role={role} />}
              {nav === "knowledge" && <KnowledgeStudio token={token} />}
              {nav === "evals" && <EvalLab token={token} />}
              {nav === "ops" && <OpsMonitor token={token} />}
            </>
          )}
        </Content>
      </Layout>
    </Layout>
  );
}
