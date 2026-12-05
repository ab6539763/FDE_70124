import React, { useEffect, useState } from "react";
import { Alert, App as AntdApp, Button, Card, Col, Input, Row, Space, Tag, Typography } from "antd";
import { CodeOutlined, CheckCircleOutlined, CloseCircleOutlined } from "@ant-design/icons";
import { fetchDslSamples, lintDslYaml } from "../api/client";
import type { DslLintResult } from "../types";

const { Text } = Typography;

export const DslGovernance: React.FC = () => {
  const { message } = AntdApp.useApp();
  const [cleanSample, setCleanSample] = useState("");
  const [badSample, setBadSample] = useState("");
  const [yamlText, setYamlText] = useState("");
  const [filename, setFilename] = useState("omni_aftersale.yml");
  const [result, setResult] = useState<DslLintResult | null>(null);
  const [loading, setLoading] = useState(false);

  const runLint = async (content: string, fname: string) => {
    setLoading(true);
    try {
      const res = await lintDslYaml(content, fname);
      setResult(res);
    } catch (err) {
      message.error(`DSL 检查失败: ${err instanceof Error ? err.message : String(err)}`);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchDslSamples()
      .then((s) => {
        setCleanSample(s.clean_yaml);
        setBadSample(s.insecure_yaml);
        setYamlText(s.clean_yaml);
        runLint(s.clean_yaml, "omni_aftersale.yml");
      })
      .catch(() => {
        /* ignore */
      });
  }, []);

  return (
    <Row gutter={16}>
      <Col xs={24} lg={13}>
        <Card
          title={
            <Space>
              <CodeOutlined style={{ color: "#1D4ED8" }} />
              <span>Dify YAML DSL GitOps 治理编辑器</span>
            </Space>
          }
          extra={
            <Space size={8}>
              <Button
                id="dsl-load-bad-btn"
                size="small"
                danger
                onClick={() => {
                  setYamlText(badSample);
                  setFilename("leaked_secret_draft.yml");
                }}
              >
                加载高危泄密草稿
              </Button>
              <Button
                id="dsl-load-clean-btn"
                size="small"
                onClick={() => {
                  setYamlText(cleanSample);
                  setFilename("omni_aftersale.yml");
                }}
              >
                加载合规生产 DSL
              </Button>
              <Button
                id="dsl-lint-btn"
                type="primary"
                size="small"
                loading={loading}
                onClick={() => runLint(yamlText, filename)}
              >
                执行 GitOps Lint 扫描
              </Button>
            </Space>
          }
        >
          <Input.TextArea
            id="dsl-yaml-editor"
            className="mono-box"
            rows={18}
            value={yamlText}
            onChange={(e) => setYamlText(e.target.value)}
            style={{ fontSize: 12.5, background: "#F8FAFC" }}
          />
        </Card>
      </Col>

      <Col xs={24} lg={11}>
        <Card title="安全规范与 DAG 连通性门禁报告">
          {result ? (
            <Space direction="vertical" style={{ width: "100%" }} size={14}>
              <Alert
                type={result.valid ? "success" : "error"}
                showIcon
                icon={result.valid ? <CheckCircleOutlined /> : <CloseCircleOutlined />}
                message={
                  result.valid
                    ? `GitOps 门禁通过（PASS）：${result.filename}`
                    : `GitOps 门禁阻断合入（BLOCKED）：${result.filename}`
                }
                description={`应用名：${result.summary.app_name || "-"} ｜ 模式：${result.summary.mode || "-"} ｜ 节点数：${
                  result.summary.nodes ?? 0
                } ｜ 边连线数：${result.summary.edges ?? 0}`}
              />

              {result.issues.map((issue, idx) => (
                <Card key={idx} size="small" style={{ borderColor: issue.level === "error" ? "#FCA5A5" : "#E2E8F0" }}>
                  <Space direction="vertical" size={4} style={{ width: "100%" }}>
                    <Space>
                      <Tag color={issue.level === "error" ? "red" : issue.level === "warning" ? "gold" : "green"}>
                        {issue.level.toUpperCase()}
                      </Tag>
                      <Text strong>{issue.rule}</Text>
                    </Space>
                    <Text style={{ fontSize: 13 }}>{issue.message}</Text>
                  </Space>
                </Card>
              ))}
            </Space>
          ) : (
            <Text type="secondary">点击上方“执行 GitOps Lint 扫描”开始检测...</Text>
          )}
        </Card>
      </Col>
    </Row>
  );
};
