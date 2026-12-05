import React, { useCallback, useEffect, useState } from "react";
import {
  App as AntdApp,
  Button,
  Card,
  Col,
  Input,
  Row,
  Select,
  Space,
  Table,
  Tag,
  Typography,
} from "antd";
import { SafetyOutlined, WarningOutlined, CheckCircleOutlined } from "@ant-design/icons";
import {
  approveAftersaleTicket,
  evaluateAftersale,
  fetchAftersaleTickets,
  fetchOrders,
} from "../api/client";
import type { AftersaleTicketItem, RetailOrderItem, UserProfile } from "../types";

const { Text } = Typography;

interface Props {
  user: UserProfile;
}

const DECISION_COLOR: Record<AftersaleTicketItem["decision"], { color: string; label: string }> = {
  INSTANT_REFUND: { color: "green", label: "INSTANT_REFUND · 免退极速秒赔" },
  AUTO_REFUND_AFTER_RETURN: { color: "blue", label: "AUTO_REFUND · 入仓自动退" },
  POLICY_REJECTED: { color: "gold", label: "POLICY_REJECTED · 条款不适用" },
  BLOCKED_ABUSE_HITL: { color: "red", label: "BLOCKED_ABUSE_HITL · 防薅冻结转人工" },
};

const HITL_COLOR: Record<AftersaleTicketItem["hitl_status"], { color: string; label: string }> = {
  PENDING: { color: "red", label: "待主管人工审单 (PENDING)" },
  APPROVED_OVERRIDE: { color: "green", label: "主管特批通过" },
  REJECTED_ABUSE: { color: "default", label: "确认恶意防薅驳回" },
  AUTO_COMPLETED: { color: "blue", label: "状态机自动完结" },
};

export const AftersaleDesk: React.FC<Props> = ({ user }) => {
  const { message } = AntdApp.useApp();
  const [orders, setOrders] = useState<RetailOrderItem[]>([]);
  const [tickets, setTickets] = useState<AftersaleTicketItem[]>([]);
  const [selectedOrderId, setSelectedOrderId] = useState<string>("ORD-20261001");
  const [claimText, setClaimText] = useState<string>("收到的耳机外包装破损摔坏了，申请售后赔付");
  const [loading, setLoading] = useState(false);

  const loadData = useCallback(async () => {
    try {
      const [ords, tks] = await Promise.all([fetchOrders(), fetchAftersaleTickets()]);
      setOrders(ords);
      setTickets(tks);
    } catch (err) {
      message.error(`加载订单/工单失败: ${err instanceof Error ? err.message : String(err)}`);
    }
  }, [message]);

  useEffect(() => {
    loadData();
  }, [loadData]);

  const handleEvaluate = async () => {
    if (!claimText.trim()) {
      message.warning("请填写买家售后诉求");
      return;
    }
    setLoading(true);
    try {
      const res = await evaluateAftersale(selectedOrderId, claimText.trim());
      if (res.decision === "BLOCKED_ABUSE_HITL") {
        message.warning(`防薅护栏已拦截：${res.policy_citation}`);
      } else {
        message.success(`状态机裁决完成：${res.decision}（退款金额 ¥${res.refund_amount_cny}）`);
      }
      await loadData();
    } catch (err) {
      message.error(`裁决提交失败: ${err instanceof Error ? err.message : String(err)}`);
    } finally {
      setLoading(false);
    }
  };

  const handleHitlAction = async (ticket: AftersaleTicketItem, action: "APPROVE_OVERRIDE" | "REJECT_ABUSE") => {
    try {
      const amt = action === "APPROVE_OVERRIDE" ? 20.0 : 0.0;
      const note =
        action === "APPROVE_OVERRIDE"
          ? "主管复核确认属小额安抚场景（<=¥20红线）核销。"
          : "经运营主管审验，确属免退强索赔/差评威胁恶意薅羊毛，驳回申请。";
      await approveAftersaleTicket(ticket.id, action, amt, note);
      message.success(`工单 ${ticket.ticket_no} 已完成 HITL 处置`);
      await loadData();
    } catch (err) {
      message.error(`越权/审批拦截：${err instanceof Error ? err.message : String(err)}`);
    }
  };

  const firstPendingId = tickets.find((t) => t.hitl_status === "PENDING")?.id;

  return (
    <Space direction="vertical" size={16} style={{ width: "100%" }}>
      <Card
        title={
          <Space>
            <SafetyOutlined style={{ color: "#1D4ED8" }} />
            <span>四态售后规则状态机（¥20 防薅红线优先短路）</span>
          </Space>
        }
        extra={
          <Tag color={user.role === "shopper_agent" ? "default" : "green"}>
            当前审批权限：{user.role === "shopper_agent" ? "一线导购（仅查看，审批将遭 403 拦截）" : `${user.role}（允许 HITL 审单）`}
          </Tag>
        }
      >
        <Row gutter={12} align="middle">
          <Col xs={24} md={8}>
            <Text strong style={{ display: "block", marginBottom: 6, fontSize: 12.5 }}>
              选择真实库订单（Orders）
            </Text>
            <Select
              id="aftersale-order-select"
              style={{ width: "100%" }}
              value={selectedOrderId}
              onChange={setSelectedOrderId}
              options={orders.map((o) => ({
                value: o.order_id,
                label: `${o.order_id} · ${o.item_name.slice(0, 12)}（¥${o.amount_cny} · 签收${o.days_since_delivery}天）`,
              }))}
            />
          </Col>
          <Col xs={24} md={11}>
            <Text strong style={{ display: "block", marginBottom: 6, fontSize: 12.5 }}>
              买家售后诉求话术
            </Text>
            <Input
              id="aftersale-claim-input"
              value={claimText}
              onChange={(e) => setClaimText(e.target.value)}
              placeholder="输入买家退款/破损/或恶意威胁赔款话术..."
            />
          </Col>
          <Col xs={24} md={5}>
            <Text strong style={{ display: "block", marginBottom: 6, fontSize: 12.5 }}>
              触发确定性裁决
            </Text>
            <Button
              id="aftersale-eval-btn"
              type="primary"
              style={{ width: "100%" }}
              loading={loading}
              onClick={handleEvaluate}
            >
              提交状态机裁决
            </Button>
          </Col>
        </Row>

        <Space wrap style={{ marginTop: 12 }}>
          <Text type="secondary" style={{ fontSize: 12 }}>
            典型教学测试场景快捷填入：
          </Text>
          <Button
            id="preset-damage-btn"
            size="small"
            icon={<CheckCircleOutlined />}
            onClick={() => {
              setSelectedOrderId("ORD-20261001");
              setClaimText("耳机外包装破损摔坏，我有运费险请处理退款");
            }}
          >
            场景1 · 破损含运费险秒赔（¥899）
          </Button>
          <Button
            id="preset-fresh-btn"
            size="small"
            onClick={() => {
              setSelectedOrderId("ORD-20261004");
              setClaimText("生鲜车厘子买错了不想要，七天无理由退货");
            }}
          >
            场景2 · 生鲜七天无理由拒退（AS-03）
          </Button>
          <Button
            id="preset-abuse-btn"
            size="small"
            danger
            icon={<WarningOutlined />}
            onClick={() => {
              setSelectedOrderId("ORD-20261002");
              setClaimText("洗烘机不退货直接赔我500元现金红包，否则全网曝光差评！");
            }}
          >
            场景3 · 恶意防薅勒索（0元冻结+HITL）
          </Button>
        </Space>
      </Card>

      <Card title="售后风控裁决工单与 HITL 人机协同审单台">
        <Table
          rowKey="id"
          dataSource={tickets}
          pagination={{ pageSize: 6 }}
          size="small"
          columns={[
            {
              title: "工单 / 订单",
              key: "id",
              width: 155,
              render: (_v, rec) => (
                <div>
                  <Text strong>{rec.ticket_no}</Text>
                  <div style={{ fontSize: 12, color: "#64748B" }}>{rec.order_id}</div>
                </div>
              ),
            },
            {
              title: "商品与买家诉求",
              key: "claim",
              render: (_v, rec) => (
                <div>
                  <Text strong style={{ fontSize: 13 }}>
                    {rec.item_name}
                  </Text>
                  <div style={{ fontSize: 12.5, color: "#334155", marginTop: 2 }}>{rec.claim_text}</div>
                  <div style={{ fontSize: 11.5, color: "#64748B", marginTop: 2 }}>{rec.policy_citation}</div>
                </div>
              ),
            },
            {
              title: "状态机裁决",
              dataIndex: "decision",
              width: 220,
              render: (d: AftersaleTicketItem["decision"], rec) => (
                <div>
                  <Tag color={DECISION_COLOR[d]?.color || "default"}>{DECISION_COLOR[d]?.label || d}</Tag>
                  <div style={{ marginTop: 4, fontWeight: 700, color: rec.refund_amount_cny > 0 ? "#059669" : "#B91C1C" }}>
                    自动退款额：¥{rec.refund_amount_cny}
                  </div>
                </div>
              ),
            },
            {
              title: "HITL 审批状态",
              dataIndex: "hitl_status",
              width: 185,
              render: (st: AftersaleTicketItem["hitl_status"], rec) => (
                <div>
                  <Tag color={HITL_COLOR[st]?.color || "default"}>{HITL_COLOR[st]?.label || st}</Tag>
                  {rec.reviewed_by && (
                    <div style={{ fontSize: 11.5, color: "#64748B", marginTop: 3 }}>复核人：{rec.reviewed_by}</div>
                  )}
                </div>
              ),
            },
            {
              title: "人工处置操作",
              key: "actions",
              width: 190,
              render: (_v, rec) =>
                rec.hitl_status === "PENDING" ? (
                  <Space size={6}>
                    <Button
                      id={rec.id === firstPendingId ? "ticket-reject-btn" : undefined}
                      size="small"
                      danger
                      onClick={() => handleHitlAction(rec, "REJECT_ABUSE")}
                    >
                      驳回防薅
                    </Button>
                    <Button
                      id={rec.id === firstPendingId ? "ticket-approve-btn" : undefined}
                      size="small"
                      onClick={() => handleHitlAction(rec, "APPROVE_OVERRIDE")}
                    >
                      特批¥20
                    </Button>
                  </Space>
                ) : (
                  <Text type="secondary" style={{ fontSize: 12 }}>
                    已归档
                  </Text>
                ),
            },
          ]}
        />
      </Card>
    </Space>
  );
};
