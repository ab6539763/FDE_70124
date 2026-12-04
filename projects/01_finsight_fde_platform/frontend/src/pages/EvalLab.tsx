import React, { useEffect, useState } from "react";
import {
  Alert,
  App as AntdApp,
  Button,
  Card,
  Col,
  Row,
  Statistic,
  Table,
  Tag,
} from "antd";
import { ExperimentOutlined, PlayCircleOutlined } from "@ant-design/icons";
import { listEvalHistory, runGoldenEvaluation } from "../api/client";
import type { EvalRunResult } from "../types";

interface Props {
  token: string;
}

export const EvalLab: React.FC<Props> = ({ token }) => {
  const { message } = AntdApp.useApp();
  const [running, setRunning] = useState(false);
  const [latest, setLatest] = useState<EvalRunResult | null>(null);
  const [history, setHistory] = useState<EvalRunResult[]>([]);

  const loadHistory = async () => {
    try {
      const list = await listEvalHistory(token);
      setHistory(list);
      if (!latest && list.length > 0) setLatest(list[0]);
    } catch {
      // ignore initial
    }
  };

  useEffect(() => {
    loadHistory();
  }, [token]);

  const handleRunEval = async () => {
    setRunning(true);
    try {
      const res = await runGoldenEvaluation(token);
      setLatest(res);
      await loadHistory();
      message.success(
        res.gate_passed
          ? "黄金评测集全量通过，CI 门禁放行！"
          : "部分评测指标未达门禁阈值，请核查详情"
      );
    } catch (err) {
      message.error(err instanceof Error ? err.message : "评测执行失败");
    } finally {
      setRunning(false);
    }
  };

  return (
    <div className="space-y-4">
      <Card
        title="AI 产品测试（AI QA）与 Agent Harness 黄金评测台"
        extra={
          <Button
            id="eval-run-btn"
            type="primary"
            icon={<PlayCircleOutlined />}
            loading={running}
            onClick={handleRunEval}
          >
            一键运行 8 场景金融黄金评测集
          </Button>
        }
      >
        {!latest ? (
          <Alert
            type="info"
            showIcon
            icon={<ExperimentOutlined />}
            message="尚未运行评测"
            description="点击右上角「一键运行 8 场景金融黄金评测集」，将自动对财报问数、行业检索、红线扫描、Prompt Injection 防御与知识边界防幻觉进行全自动回归评估。"
          />
        ) : (
          <div className="space-y-4">
            <Alert
              type={latest.gate_passed ? "success" : "error"}
              showIcon
              message={`Run #${latest.run_id} 发布门禁结论：${
                latest.gate_passed ? "PASS 批准发布上线" : "BLOCKED 门禁阻断"
              }`}
              description={`执行人：${latest.run_by} | 用例总数：${latest.total_cases} | 平均单条耗时：${latest.avg_latency_ms} ms`}
            />
            <Row gutter={[12, 12]}>
              <Col xs={12} md={6}>
                <Card size="small">
                  <Statistic
                    title="Faithfulness（忠实度）"
                    value={Math.round(latest.faithfulness * 100)}
                    suffix="%"
                    valueStyle={{ color: "#059669" }}
                  />
                </Card>
              </Col>
              <Col xs={12} md={6}>
                <Card size="small">
                  <Statistic
                    title="Citation（引文锚点绑定率）"
                    value={Math.round(latest.citation_accuracy * 100)}
                    suffix="%"
                    valueStyle={{ color: "#1D4ED8" }}
                  />
                </Card>
              </Col>
              <Col xs={12} md={6}>
                <Card size="small">
                  <Statistic
                    title="Risk Recall（红线召回率）"
                    value={Math.round(latest.risk_recall * 100)}
                    suffix="%"
                    valueStyle={{ color: "#D97706" }}
                  />
                </Card>
              </Col>
              <Col xs={12} md={6}>
                <Card size="small">
                  <Statistic
                    title="Guardrail（防注入与拒答）"
                    value={Math.round(latest.guardrail_pass_rate * 100)}
                    suffix="%"
                    valueStyle={{ color: "#047857" }}
                  />
                </Card>
              </Col>
            </Row>

            <Table
              size="small"
              rowKey="id"
              pagination={false}
              dataSource={latest.cases}
              columns={[
                { title: "用例编号", dataIndex: "id", width: 100 },
                {
                  title: "评测维度",
                  dataIndex: "type",
                  width: 120,
                  render: (t) => <Tag>{t}</Tag>,
                },
                { title: "测试场景", dataIndex: "title", width: 240 },
                {
                  title: "结果",
                  dataIndex: "passed",
                  width: 90,
                  render: (ok) => (
                    <Tag color={ok ? "green" : "red"}>{ok ? "PASS" : "FAIL"}</Tag>
                  ),
                },
                {
                  title: "耗时",
                  dataIndex: "latency_ms",
                  width: 90,
                  render: (v) => `${v} ms`,
                },
                { title: "断言明细", dataIndex: "detail" },
              ]}
            />
          </div>
        )}
      </Card>

      {history.length > 0 && (
        <Card title="历次评测回归历史趋势">
          <Table
            size="small"
            rowKey="run_id"
            pagination={{ pageSize: 5 }}
            dataSource={history}
            columns={[
              { title: "Run ID", dataIndex: "run_id", width: 80 },
              { title: "执行人", dataIndex: "run_by", width: 110 },
              {
                title: "忠实度",
                dataIndex: "faithfulness",
                render: (v) => `${(v * 100).toFixed(1)}%`,
              },
              {
                title: "引文准确率",
                dataIndex: "citation_accuracy",
                render: (v) => `${(v * 100).toFixed(1)}%`,
              },
              {
                title: "红线召回",
                dataIndex: "risk_recall",
                render: (v) => `${(v * 100).toFixed(1)}%`,
              },
              {
                title: "门禁结论",
                dataIndex: "gate_passed",
                render: (ok) => (
                  <Tag color={ok ? "green" : "red"}>{ok ? "PASS" : "BLOCKED"}</Tag>
                ),
              },
            ]}
          />
        </Card>
      )}
    </div>
  );
};
