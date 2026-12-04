import React, { useEffect, useState } from "react";
import {
  Alert,
  App as AntdApp,
  Button,
  Card,
  Col,
  Input,
  Modal,
  Row,
  Space,
  Table,
  Tag,
  Typography,
} from "antd";
import {
  CheckCircleOutlined,
  CloseCircleOutlined,
  ScanOutlined,
} from "@ant-design/icons";
import {
  listRiskAudits,
  scanRiskDraft,
  submitRiskDecision,
} from "../api/client";
import type { RiskAuditItem, UserRole } from "../types";

const { Text } = Typography;
const { TextArea } = Input;

const VIOLATION_SAMPLE = {
  title: "某新能源专户产品 2026Q2 路演推介草稿",
  content:
    "本专项资管计划由头部机构管理，承诺保本且刚性兑付，稳赚年化 15% 绝无亏损。据微信群内部人士透露该标的即将注入海外资产，是全市场唯一无可替代龙头！",
};

const CLEAN_SAMPLE = {
  title: "宁德时代 2025/2026 业绩点评合规审校稿",
  content:
    "依据已公开披露的年度报告数据，公司营收及归母净利润实现稳健增长。在中性假设前提与敏感性分析下，需充分关注碳酸锂价格波动及海外关税不确定性风险。以上内容仅供参考，不构成投资收益保证。",
};

interface Props {
  token: string;
  role: UserRole;
}

export const RiskAuditCenter: React.FC<Props> = ({ token, role }) => {
  const { message } = AntdApp.useApp();
  const [title, setTitle] = useState(VIOLATION_SAMPLE.title);
  const [content, setContent] = useState(VIOLATION_SAMPLE.content);
  const [scanning, setScanning] = useState(false);
  const [latest, setLatest] = useState<RiskAuditItem | null>(null);
  const [audits, setAudits] = useState<RiskAuditItem[]>([]);
  const [reviewModal, setReviewModal] = useState<{
    open: boolean;
    audit: RiskAuditItem | null;
    decision: "APPROVED" | "REJECTED";
  }>({ open: false, audit: null, decision: "REJECTED" });
  const [reviewNote, setReviewNote] = useState("已核验违规表述，请按修改建议整改后重新提交。");

  const loadAudits = async () => {
    try {
      const list = await listRiskAudits(token);
      setAudits(list);
      if (!latest && list.length > 0) setLatest(list[0]);
    } catch {
      // ignore initial
    }
  };

  useEffect(() => {
    loadAudits();
  }, [token]);

  const handleScan = async () => {
    if (!content.trim()) {
      message.warning("请输入待审文稿正文");
      return;
    }
    setScanning(true);
    try {
      const res = await scanRiskDraft(token, title, content);
      setLatest(res);
      await loadAudits();
      message.success(`扫描完成：综合风险级别 ${res.overall_level}`);
    } catch (err) {
      message.error(err instanceof Error ? err.message : "扫描失败");
    } finally {
      setScanning(false);
    }
  };

  const handleSubmitDecision = async () => {
    if (!reviewModal.audit) return;
    try {
      const updated = await submitRiskDecision(
        token,
        reviewModal.audit.id,
        reviewModal.decision,
        reviewNote
      );
      setLatest(updated);
      setReviewModal({ open: false, audit: null, decision: "REJECTED" });
      await loadAudits();
      message.success("HITL 人工复核签批已落库");
    } catch (err) {
      message.error(err instanceof Error ? err.message : "签批失败");
    }
  };

  const canReview = role === "risk_officer" || role === "admin";

  const levelColor = (lvl: string) => {
    if (lvl === "HIGH") return "red";
    if (lvl === "MEDIUM") return "orange";
    if (lvl === "LOW") return "blue";
    return "green";
  };

  return (
    <div className="space-y-4">
      <Card
        title="合规风控红线审查中心（8 大监管红线 + HITL 人工签批）"
        extra={
          <Space>
            <Button
              size="small"
              onClick={() => {
                setTitle(VIOLATION_SAMPLE.title);
                setContent(VIOLATION_SAMPLE.content);
              }}
            >
              载入高危反面样例
            </Button>
            <Button
              size="small"
              onClick={() => {
                setTitle(CLEAN_SAMPLE.title);
                setContent(CLEAN_SAMPLE.content);
              }}
            >
              载入合规正例
            </Button>
          </Space>
        }
      >
        <Space direction="vertical" className="w-full" size="middle">
          <Input
            id="risk-title-input"
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            prefix={<span className="text-slate-500 text-xs mr-1">文稿标题：</span>}
          />
          <TextArea
            id="risk-content-input"
            rows={4}
            value={content}
            onChange={(e) => setContent(e.target.value)}
            placeholder="粘贴研报摘要、路演PPT话术或上市公司公告原文..."
          />
          <div className="flex justify-between items-center">
            <Text type="secondary" className="text-xs">
              当前角色：<Tag color="blue">{role}</Tag>
              {canReview
                ? "具备合规风控官 HITL 终审签批权限"
                : "普通分析师仅可提交扫描，切至 risk_officer 或 admin 可执行 HITL 签批"}
            </Text>
            <Button
              id="risk-scan-btn"
              type="primary"
              icon={<ScanOutlined />}
              loading={scanning}
              onClick={handleScan}
            >
              执行金融红线扫描
            </Button>
          </div>
        </Space>
      </Card>

      {latest && (
        <Row gutter={[16, 16]}>
          <Col xs={24} lg={14}>
            <Card
              title={
                <Space>
                  <span>最新扫描结果：{latest.title}</span>
                  <Tag color={levelColor(latest.overall_level)}>
                    风险级别：{latest.overall_level}
                  </Tag>
                  <Tag
                    color={
                      latest.hitl_status === "APPROVED"
                        ? "green"
                        : latest.hitl_status === "REJECTED"
                        ? "red"
                        : "gold"
                    }
                  >
                    HITL 状态：{latest.hitl_status}
                  </Tag>
                </Space>
              }
              extra={
                canReview && (
                  <Space>
                    <Button
                      id="risk-approve-btn"
                      size="small"
                      type="primary"
                      icon={<CheckCircleOutlined />}
                      onClick={() =>
                        setReviewModal({ open: true, audit: latest, decision: "APPROVED" })
                      }
                    >
                      批准通过
                    </Button>
                    <Button
                      id="risk-reject-btn"
                      size="small"
                      danger
                      icon={<CloseCircleOutlined />}
                      onClick={() =>
                        setReviewModal({ open: true, audit: latest, decision: "REJECTED" })
                      }
                    >
                      驳回整改
                    </Button>
                  </Space>
                )
              }
            >
              {latest.findings.length === 0 ? (
                <Alert
                  type="success"
                  showIcon
                  message="未命中金融监管违规红线，符合发布合规规范"
                />
              ) : (
                <div className="space-y-3">
                  {latest.findings.map((f, i) => (
                    <Alert
                      key={i}
                      type={f.level === "HIGH" ? "error" : "warning"}
                      showIcon
                      message={
                        <Space>
                          <Tag color={levelColor(f.level)}>{f.level}</Tag>
                          <strong>
                            [{f.rule_id}] {f.rule_name}
                          </strong>
                        </Space>
                      }
                      description={
                        <div className="text-xs space-y-1 mt-1">
                          <div>
                            <Text type="secondary">命中原文：</Text>
                            <mark className="bg-red-100 px-1 rounded">{f.matched_snippet}</mark>
                          </div>
                          <div>
                            <Text strong>整改建议：</Text>
                            {f.advice}
                          </div>
                        </div>
                      }
                    />
                  ))}
                </div>
              )}
            </Card>
          </Col>
          <Col xs={24} lg={10}>
            <Card title="最近审查与 HITL 签批台账">
              <Table
                size="small"
                rowKey="id"
                pagination={{ pageSize: 5 }}
                dataSource={audits}
                onRow={(rec) => ({
                  onClick: () => setLatest(rec),
                  className: "cursor-pointer",
                })}
                columns={[
                  { title: "ID", dataIndex: "id", width: 50 },
                  { title: "标题", dataIndex: "title", ellipsis: true },
                  {
                    title: "级别",
                    dataIndex: "overall_level",
                    width: 80,
                    render: (v) => <Tag color={levelColor(v)}>{v}</Tag>,
                  },
                  {
                    title: "HITL",
                    dataIndex: "hitl_status",
                    width: 95,
                    render: (v) => (
                      <Tag color={v === "APPROVED" ? "green" : v === "REJECTED" ? "red" : "gold"}>
                        {v}
                      </Tag>
                    ),
                  },
                ]}
              />
            </Card>
          </Col>
        </Row>
      )}

      <Modal
        title={`风控官人工复核签批：${reviewModal.decision === "APPROVED" ? "批准放行" : "驳回整改"}`}
        open={reviewModal.open}
        onCancel={() => setReviewModal({ open: false, audit: null, decision: "REJECTED" })}
        onOk={handleSubmitDecision}
        okText="确认签批"
      >
        <TextArea
          id="risk-review-note-input"
          rows={3}
          value={reviewNote}
          onChange={(e) => setReviewNote(e.target.value)}
          placeholder="填写合规审批意见..."
        />
      </Modal>
    </div>
  );
};
