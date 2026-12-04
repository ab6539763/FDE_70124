import React, { useEffect, useState } from "react";
import {
  App as AntdApp,
  Button,
  Card,
  Col,
  Drawer,
  Input,
  Row,
  Select,
  Space,
  Statistic,
  Table,
  Tag,
} from "antd";
import { CodeOutlined, ReloadOutlined } from "@ant-design/icons";
import { fetchOpsSummary, fetchPrometheusText } from "../api/client";
import type { OpsSummary } from "../types";

interface Props {
  token: string;
}

export const OpsMonitor: React.FC<Props> = ({ token }) => {
  const { message } = AntdApp.useApp();
  const [summary, setSummary] = useState<OpsSummary | null>(null);
  const [loading, setLoading] = useState(false);
  const [roleFilter, setRoleFilter] = useState<string>("ALL");
  const [searchText, setSearchText] = useState("");
  const [promOpen, setPromOpen] = useState(false);
  const [promText, setPromText] = useState("");

  const loadData = async () => {
    setLoading(true);
    try {
      const data = await fetchOpsSummary(token);
      setSummary(data);
    } catch (err) {
      message.error(err instanceof Error ? err.message : "加载 AIOps 数据失败");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, [token]);

  const handleOpenPrometheus = async () => {
    try {
      const txt = await fetchPrometheusText();
      setPromText(txt);
      setPromOpen(true);
    } catch {
      message.error("拉取 Prometheus /metrics 失败");
    }
  };

  const filteredLogs = (summary?.recent_logs || []).filter((log) => {
    if (roleFilter !== "ALL" && log.role !== roleFilter) return false;
    if (
      searchText.trim() &&
      !log.trace_id.includes(searchText) &&
      !log.endpoint.includes(searchText) &&
      !log.detail.includes(searchText)
    ) {
      return false;
    }
    return true;
  });

  return (
    <div className="space-y-4">
      <Card
        title="AIOps 全链路可观测与合规审计大盘"
        extra={
          <Space>
            <Button
              id="ops-prom-btn"
              icon={<CodeOutlined />}
              onClick={handleOpenPrometheus}
            >
              查看 Prometheus /metrics
            </Button>
            <Button
              id="ops-refresh-btn"
              type="primary"
              ghost
              icon={<ReloadOutlined />}
              loading={loading}
              onClick={loadData}
            >
              刷新实时指标
            </Button>
          </Space>
        }
      >
        <Row gutter={[12, 12]}>
          <Col xs={12} sm={8} lg={4}>
            <Card size="small" className="bg-slate-50">
              <Statistic title="总审计请求数" value={summary?.total_requests ?? 0} />
            </Card>
          </Col>
          <Col xs={12} sm={8} lg={4}>
            <Card size="small" className="bg-slate-50">
              <Statistic
                title="平均延迟"
                value={summary?.avg_latency_ms ?? 0}
                suffix="ms"
              />
            </Card>
          </Col>
          <Col xs={12} sm={8} lg={4}>
            <Card size="small" className="bg-slate-50">
              <Statistic
                title="P95 延迟"
                value={summary?.p95_latency_ms ?? 0}
                suffix="ms"
              />
            </Card>
          </Col>
          <Col xs={12} sm={8} lg={4}>
            <Card size="small" className="bg-slate-50">
              <Statistic title="累计 Token" value={summary?.total_tokens ?? 0} />
            </Card>
          </Col>
          <Col xs={12} sm={8} lg={4}>
            <Card size="small" className="bg-slate-50">
              <Statistic
                title="累计成本"
                value={summary?.total_cost_cny ?? 0}
                precision={4}
                prefix="¥"
              />
            </Card>
          </Col>
          <Col xs={12} sm={8} lg={4}>
            <Card size="small" className="bg-slate-50">
              <Statistic
                title="护栏拦截次数"
                value={summary?.guardrail_blocks ?? 0}
                valueStyle={{ color: "#DC2626" }}
              />
            </Card>
          </Col>
        </Row>
      </Card>

      <Row gutter={[16, 16]}>
        <Col xs={24} lg={8}>
          <Card title="按接口耗时分布统计">
            <Table
              size="small"
              rowKey="endpoint"
              pagination={false}
              dataSource={summary?.endpoint_breakdown || []}
              columns={[
                { title: "接口路径", dataIndex: "endpoint", ellipsis: true },
                { title: "次数", dataIndex: "count", width: 60 },
                {
                  title: "平均耗时",
                  dataIndex: "avg_ms",
                  width: 90,
                  render: (v) => `${v}ms`,
                },
              ]}
            />
          </Card>
        </Col>
        <Col xs={24} lg={16}>
          <Card
            title="全链路 Trace 审计日志明细"
            extra={
              <Space>
                <Select
                  size="small"
                  value={roleFilter}
                  onChange={setRoleFilter}
                  style={{ width: 130 }}
                  options={[
                    { value: "ALL", label: "全部角色" },
                    { value: "analyst", label: "analyst" },
                    { value: "risk_officer", label: "risk_officer" },
                    { value: "admin", label: "admin" },
                  ]}
                />
                <Input
                  size="small"
                  placeholder="过滤 TraceID / 路径"
                  value={searchText}
                  onChange={(e) => setSearchText(e.target.value)}
                  style={{ width: 180 }}
                />
              </Space>
            }
          >
            <Table
              size="small"
              rowKey="id"
              pagination={{ pageSize: 7 }}
              dataSource={filteredLogs}
              columns={[
                { title: "TraceID", dataIndex: "trace_id", width: 130 },
                {
                  title: "角色",
                  dataIndex: "role",
                  width: 95,
                  render: (r) => <Tag color="blue">{r}</Tag>,
                },
                { title: "接口", dataIndex: "endpoint", width: 170, ellipsis: true },
                {
                  title: "耗时",
                  dataIndex: "latency_ms",
                  width: 75,
                  render: (v) => `${v}ms`,
                },
                {
                  title: "护栏",
                  dataIndex: "guardrail_blocked",
                  width: 75,
                  render: (b) =>
                    b ? <Tag color="red">拦截</Tag> : <Tag color="green">正常</Tag>,
                },
                { title: "明细", dataIndex: "detail", ellipsis: true },
              ]}
            />
          </Card>
        </Col>
      </Row>

      <Drawer
        title="Prometheus /metrics 原始指标暴露视图"
        open={promOpen}
        onClose={() => setPromOpen(false)}
        width={560}
      >
        <pre className="bg-slate-900 text-slate-100 p-4 rounded-lg text-xs overflow-auto leading-6">
          {promText}
        </pre>
      </Drawer>
    </div>
  );
};
