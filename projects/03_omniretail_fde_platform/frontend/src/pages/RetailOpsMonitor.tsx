import React, { useCallback, useEffect, useState } from "react";
import { Alert, App as AntdApp, Button, Card, Col, Row, Space, Statistic, Tag, Typography } from "antd";
import { DashboardOutlined, ReloadOutlined, ThunderboltOutlined } from "@ant-design/icons";
import { fetchOpsSummary, fetchPrometheusRaw, triggerChaosOrBurst } from "../api/client";
import type { OpsSummary, UserProfile } from "../types";

const { Text } = Typography;

interface Props {
  user: UserProfile;
}

export const RetailOpsMonitor: React.FC<Props> = ({ user }) => {
  const { message } = AntdApp.useApp();
  const [summary, setSummary] = useState<OpsSummary | null>(null);
  const [promText, setPromText] = useState<string>("");
  const [burstNote, setBurstNote] = useState<string>("");

  const refreshAll = useCallback(async () => {
    try {
      const [s, p] = await Promise.all([fetchOpsSummary(), fetchPrometheusRaw()]);
      setSummary(s);
      setPromText(p);
    } catch (err) {
      message.error(`拉取运维监控失败: ${err instanceof Error ? err.message : String(err)}`);
    }
  }, [message]);

  useEffect(() => {
    refreshAll();
  }, [refreshAll]);

  const handleChaosToggle = async () => {
    try {
      const targetState = !summary?.telemetry.force_fallback;
      const res = await triggerChaosOrBurst({ force_fallback: targetState });
      message.success(res.force_fallback ? "已激活全局 <100ms 静态规则降级演练开关" : "已恢复正常双引擎联调模式");
      await refreshAll();
    } catch (err) {
      message.error(`权限拦截或开关失败: ${err instanceof Error ? err.message : String(err)}`);
    }
  };

  const handleBurstSim = async () => {
    try {
      const res = await triggerChaosOrBurst({
        force_fallback: Boolean(summary?.telemetry.force_fallback),
        simulate_burst_rate_limit: true,
      });
      if (res.burst_simulation) {
        const msgText = `大促突发 18 并发压测完成：放行 ${res.burst_simulation.allowed} 次（满桶10枚），触发 429 限流保护 ${res.burst_simulation.rate_limited_429} 次`;
        setBurstNote(msgText);
        message.info(msgText);
      }
      await refreshAll();
    } catch (err) {
      message.error(`压测权限拦截: ${err instanceof Error ? err.message : String(err)}`);
    }
  };

  return (
    <Space direction="vertical" size={16} style={{ width: "100%" }}>
      <Card
        title={
          <Space>
            <DashboardOutlined style={{ color: "#1D4ED8" }} />
            <span>AIOps 运行监控大盘 · 令牌桶限流、&lt;100ms 降级开关与 Prometheus</span>
          </Space>
        }
        extra={
          <Space wrap>
            <Button id="ops-refresh-btn" icon={<ReloadOutlined />} onClick={refreshAll}>
              刷新监控
            </Button>
            <Button
              id="ops-burst-btn"
              icon={<ThunderboltOutlined />}
              onClick={handleBurstSim}
              disabled={user.role === "shopper_agent"}
            >
              模拟突发爆桶限流 (429)
            </Button>
            <Button
              id="ops-chaos-btn"
              type={summary?.telemetry.force_fallback ? "primary" : "default"}
              danger={!summary?.telemetry.force_fallback}
              onClick={handleChaosToggle}
              disabled={user.role === "shopper_agent"}
            >
              {summary?.telemetry.force_fallback ? "恢复正常 Dify/Coze" : "强制切换静态兜底演练"}
            </Button>
          </Space>
        }
      >
        {user.role === "shopper_agent" && (
          <Alert
            type="warning"
            showIcon
            style={{ marginBottom: 14 }}
            message="当前为导购客服权限（shopper_agent）：降级开关与并发演练操作已按 RBAC 锁定；请切换上方角色为 ops_manager 或 admin 操作。"
          />
        )}
        {burstNote && <Alert type="info" showIcon style={{ marginBottom: 14 }} message={burstNote} />}

        <Row gutter={16}>
          <Col xs={12} sm={6}>
            <Card size="small">
              <Statistic title="BFF 导购总请求" value={summary?.telemetry.chat_requests_total ?? 0} />
            </Card>
          </Col>
          <Col xs={12} sm={6}>
            <Card size="small">
              <Statistic
                title="TokenBucket 429 拦截数"
                value={summary?.telemetry.rate_limited_total ?? 0}
                valueStyle={{ color: "#D97706" }}
              />
            </Card>
          </Col>
          <Col xs={12} sm={6}>
            <Card size="small">
              <Statistic
                title="防薅拦截金额守护"
                value={summary?.telemetry.abuse_blocked_amount_cny ?? 0}
                prefix="¥"
                valueStyle={{ color: "#059669" }}
              />
            </Card>
          </Col>
          <Col xs={12} sm={6}>
            <Card size="small">
              <Statistic
                title="P95 BFF 响应延时"
                value={summary?.telemetry.p95_latency_ms ?? 0}
                suffix="ms"
                valueStyle={{ color: "#1D4ED8" }}
              />
            </Card>
          </Col>
        </Row>

        <div style={{ marginTop: 14 }}>
          <Space wrap>
            <Tag color="blue">商品 SKU 库存总数：{summary?.inventory_counts.skus ?? 0}</Tag>
            <Tag color="blue">订单实库总数：{summary?.inventory_counts.orders ?? 0}</Tag>
            <Tag color={summary?.inventory_counts.tickets_hitl_pending ? "red" : "green"}>
              待审防薅工单：{summary?.inventory_counts.tickets_hitl_pending ?? 0}
            </Tag>
            <Tag>令牌桶容量：{summary?.rate_limiter.capacity ?? 60}（当前余量 {summary?.rate_limiter.available_tokens ?? 60}）</Tag>
          </Space>
        </div>
      </Card>

      <Card
        title="Prometheus 实时指标文本暴露（GET /metrics）"
        extra={
          <Button id="ops-prom-btn" size="small" onClick={refreshAll}>
            拉取原始 /metrics
          </Button>
        }
      >
        <pre
          id="ops-prom-pre"
          className="mono-box"
          style={{
            margin: 0,
            padding: 14,
            background: "#F8FAFC",
            border: "1px solid #E2E8F0",
            borderRadius: 8,
            fontSize: 12.5,
            color: "#0F172A",
            overflowX: "auto",
          }}
        >
          {promText || "# 正在加载 Prometheus 监控指标..."}
        </pre>
        <Text type="secondary" style={{ fontSize: 12, display: "block", marginTop: 8 }}>
          可直接对接 Prometheus / Grafana 采集本服务 <code>/metrics</code> 端点，实时告警降级开关状态与 429 限流突刺。
        </Text>
      </Card>
    </Space>
  );
};
