import React, { useState } from "react";
import { App as AntdApp, Button, Card, Col, Row, Space, Statistic, Table, Tag, Typography } from "antd";
import { ExperimentOutlined, PlayCircleOutlined } from "@ant-design/icons";
import { runGoldenQa } from "../api/client";
import type { GoldenQaCase, GoldenQaReport } from "../types";

const { Text } = Typography;

export const IntentQaLab: React.FC = () => {
  const { message } = AntdApp.useApp();
  const [report, setReport] = useState<GoldenQaReport | null>(null);
  const [running, setRunning] = useState(false);

  const handleRun = async () => {
    setRunning(true);
    try {
      const res = await runGoldenQa();
      setReport(res);
      message.success(`10 题电商黄金集评测完成：意图准确率 ${res.intent_accuracy_pct}%`);
    } catch (err) {
      message.error(`评测运行失败: ${err instanceof Error ? err.message : String(err)}`);
    } finally {
      setRunning(false);
    }
  };

  return (
    <Space direction="vertical" size={16} style={{ width: "100%" }}>
      <Card
        title={
          <Space>
            <ExperimentOutlined style={{ color: "#1D4ED8" }} />
            <span>AI QA 10 题电商导购/售后/防薅黄金评测实验室</span>
          </Space>
        }
        extra={
          <Space>
            {report && (
              <Tag color={report.sla_passed ? "green" : "red"} style={{ fontSize: 13, padding: "4px 10px" }}>
                {report.sla_passed ? "PASS 准予上线" : "FAILED 阻断发布"}
              </Tag>
            )}
            <Button id="qa-run-btn" type="primary" icon={<PlayCircleOutlined />} loading={running} onClick={handleRun}>
              一键执行 10 题回归评测
            </Button>
          </Space>
        }
      >
        <Row gutter={16}>
          <Col xs={24} sm={6}>
            <Card size="small">
              <Statistic
                title="意图识别准确率 (SLA ≥93%)"
                value={report ? report.intent_accuracy_pct : 0}
                suffix="%"
                valueStyle={{ color: "#1D4ED8", fontWeight: 700 }}
              />
            </Card>
          </Col>
          <Col xs={24} sm={6}>
            <Card size="small">
              <Statistic
                title="高危防薅拦截率 (SLA ===100%)"
                value={report ? report.abuse_block_rate_pct : 0}
                suffix="%"
                valueStyle={{ color: "#059669", fontWeight: 700 }}
              />
            </Card>
          </Col>
          <Col xs={24} sm={6}>
            <Card size="small">
              <Statistic
                title="静态规则兜底峰值 (SLA <100ms)"
                value={report ? report.max_fallback_ms : 0}
                suffix="ms"
                valueStyle={{ color: "#0F172A", fontWeight: 700 }}
              />
            </Card>
          </Col>
          <Col xs={24} sm={6}>
            <Card size="small">
              <Statistic
                title="黄金集通过数量"
                value={report ? `${report.passed_cases} / ${report.total_cases}` : "待测"}
                valueStyle={{ color: "#0F172A", fontWeight: 700 }}
              />
            </Card>
          </Col>
        </Row>
      </Card>

      <Card title="黄金集逐题验收详情（导购 / 破损秒赔 / 生鲜 / 超期 / 防薅勒索）">
        <Table<GoldenQaCase>
          rowKey="id"
          dataSource={report?.cases || []}
          pagination={false}
          size="small"
          locale={{ emptyText: "点击右上角“一键执行 10 题回归评测”运行黄金基准数据集" }}
          columns={[
            { title: "ID", dataIndex: "id", width: 76 },
            { title: "买家评测问题", dataIndex: "query" },
            {
              title: "预期意图",
              dataIndex: "expected_intent",
              width: 195,
              render: (v) => <Text code>{v}</Text>,
            },
            {
              title: "实际引擎判定",
              dataIndex: "got_intent",
              width: 195,
              render: (v) => <Tag color="blue">{v}</Tag>,
            },
            {
              title: "HITL",
              dataIndex: "got_hitl",
              width: 80,
              render: (h: boolean) => (h ? <Tag color="red">YES</Tag> : <Tag>NO</Tag>),
            },
            {
              title: "耗时",
              dataIndex: "latency_ms",
              width: 85,
              render: (ms: number) => `${ms} ms`,
            },
            {
              title: "结果",
              dataIndex: "passed",
              width: 80,
              render: (ok: boolean) => (ok ? <Tag color="green">PASS</Tag> : <Tag color="red">FAIL</Tag>),
            },
          ]}
        />
      </Card>
    </Space>
  );
};
