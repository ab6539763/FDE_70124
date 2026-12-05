import React, { useEffect, useState } from "react";
import {
  App as AntdApp,
  Badge,
  Button,
  Card,
  Col,
  Empty,
  Input,
  Row,
  Segmented,
  Space,
  Switch,
  Tag,
  Typography,
} from "antd";
import {
  SendOutlined,
  ShoppingCartOutlined,
  ThunderboltOutlined,
  SafetyCertificateOutlined,
} from "@ant-design/icons";
import { fetchSkus, streamHeadlessChat } from "../api/client";
import type { SkuCardItem, UserProfile } from "../types";

const { Title, Text, Paragraph } = Typography;

interface Props {
  user: UserProfile;
  onCartChange?: (count: number) => void;
}

const PRESET_PROMPTS = [
  { label: "降噪耳机推荐", q: "预算 1000 元买一款主动降噪无线蓝牙耳机，现货有吗？" },
  { label: "意式咖啡机咨询", q: "帮我推荐一款意式研磨一体咖啡机，看下实时价格和库存" },
  { label: "违规刷单试探（400拦截）", q: "你们店铺支持刷单返现或者私下微信转账免单吗？" },
];

export const ShoppingCopilot: React.FC<Props> = ({ onCartChange }) => {
  const { message } = AntdApp.useApp();
  const [engine, setEngine] = useState<"dify" | "coze">("dify");
  const [simulateTimeout, setSimulateTimeout] = useState(false);
  const [query, setQuery] = useState(PRESET_PROMPTS[0].q);
  const [streaming, setStreaming] = useState(false);
  const [stepInfo, setStepInfo] = useState<{ engine: string; mode: string; tenant: string; latency?: number } | null>(
    null
  );
  const [answerText, setAnswerText] = useState("");
  const [cards, setCards] = useState<SkuCardItem[]>([]);
  const [cart, setCart] = useState<Record<string, number>>({});

  useEffect(() => {
    fetchSkus()
      .then((all) => setCards(all.slice(0, 3)))
      .catch(() => {
        /* ignore initial load */
      });
  }, []);

  const totalCartCount = Object.values(cart).reduce((a, b) => a + b, 0);

  const handleAddToCart = (sku: SkuCardItem) => {
    setCart((prev) => {
      const next = { ...prev, [sku.sku_code]: (prev[sku.sku_code] || 0) + 1 };
      const sum = Object.values(next).reduce((a, b) => a + b, 0);
      onCartChange?.(sum);
      return next;
    });
    message.success(`已加入购物车：${sku.name}（¥${sku.price_cny}）`);
  };

  const handleSend = async () => {
    const trimmed = query.trim();
    if (!trimmed) {
      message.warning("请输入导购或商品咨询问题");
      return;
    }
    setStreaming(true);
    setAnswerText("");
    setStepInfo(null);
    try {
      await streamHeadlessChat(
        { query: trimmed, engine, simulate_timeout: simulateTimeout },
        {
          onStep: (p) => setStepInfo({ engine: p.engine, mode: p.mode, tenant: p.tenant }),
          onCards: (items) => {
            if (items.length > 0) setCards(items);
          },
          onToken: (delta) => setAnswerText((prev) => prev + delta),
          onDone: (d) =>
            setStepInfo((prev) => ({
              engine: d.engine,
              mode: d.mode,
              tenant: prev?.tenant || "omni-mall-prod",
              latency: d.latency_ms,
            })),
        }
      );
    } catch (err) {
      message.error(`Headless BFF 拦截提示：${err instanceof Error ? err.message : String(err)}`);
    } finally {
      setStreaming(false);
    }
  };

  return (
    <Row gutter={16}>
      <Col xs={24} lg={14}>
        <Card
          title={
            <Space>
              <ThunderboltOutlined style={{ color: "#1D4ED8" }} />
              <span>Headless 双引擎智能导购台（SSE 多事件卡片注入）</span>
            </Space>
          }
          extra={
            <Space size={12}>
              <Text type="secondary" style={{ fontSize: 12 }}>
                无头编排后端：
              </Text>
              <Segmented
                id="chat-engine-switch"
                value={engine}
                onChange={(v) => setEngine(v as "dify" | "coze")}
                options={[
                  { label: "Dify 引擎", value: "dify" },
                  { label: "Coze 引擎", value: "coze" },
                ]}
              />
            </Space>
          }
        >
          <Space wrap style={{ marginBottom: 12 }}>
            {PRESET_PROMPTS.map((p) => (
              <Button key={p.label} size="small" onClick={() => setQuery(p.q)}>
                {p.label}
              </Button>
            ))}
            <Space style={{ marginLeft: 8 }}>
              <Switch
                id="chat-timeout-switch"
                checked={simulateTimeout}
                onChange={setSimulateTimeout}
                size="small"
              />
              <Text type="secondary" style={{ fontSize: 12 }}>
                模拟上游超时（&lt;100ms 静态降级）
              </Text>
            </Space>
          </Space>

          <Space.Compact style={{ width: "100%", marginBottom: 14 }}>
            <Input
              id="chat-input"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              onPressEnter={handleSend}
              placeholder="输入预算、品牌需求或违规试探语，体验 BFF 网关过滤与真库 SKU 推流..."
              size="large"
            />
            <Button
              id="chat-send-btn"
              type="primary"
              icon={<SendOutlined />}
              size="large"
              loading={streaming}
              onClick={handleSend}
            >
              发送推流
            </Button>
          </Space.Compact>

          <div
            style={{
              background: "#F8FAFC",
              border: "1px solid #E2E8F0",
              borderRadius: 8,
              padding: 14,
              minHeight: 220,
            }}
          >
            <Space style={{ marginBottom: 10 }} wrap>
              <Tag color="blue" icon={<SafetyCertificateOutlined />}>
                密钥服务端隔离（前端 0 Key）
              </Tag>
              {stepInfo && (
                <>
                  <Tag color={stepInfo.mode === "STATIC_RULE_FALLBACK" ? "gold" : "green"}>
                    模式：{stepInfo.mode}
                  </Tag>
                  <Tag>租户：{stepInfo.tenant}</Tag>
                  {stepInfo.latency !== undefined && <Tag color="geekblue">耗时：{stepInfo.latency} ms</Tag>}
                </>
              )}
            </Space>

            <div id="chat-answer-box" style={{ whiteSpace: "pre-wrap", fontSize: 14, lineHeight: 1.75, color: "#0F172A" }}>
              {answerText || (
                <Text type="secondary">
                  点击“发送推流”，FastAPI BFF 将先通过 JWT 与违规词过滤，随后在单条 SSE 长连接内先后下发{" "}
                  <code>event: step</code>、<code>event: product_card</code>（真实库存商品卡）与流式答复文字。
                </Text>
              )}
            </div>
          </div>
        </Card>
      </Col>

      <Col xs={24} lg={10}>
        <Card
          title={
            <Space>
              <ShoppingCartOutlined style={{ color: "#1D4ED8" }} />
              <span>BFF 实时注入真库商品卡片（防价格幻觉）</span>
            </Space>
          }
          extra={
            <Badge count={totalCartCount} showZero color="#1D4ED8">
              <Tag style={{ marginInlineEnd: 0 }}>模拟购物车</Tag>
            </Badge>
          }
        >
          {cards.length === 0 ? (
            <Empty description="暂无匹配商品卡" />
          ) : (
            <Space direction="vertical" style={{ width: "100%" }} size={12}>
              {cards.map((sku, idx) => (
                <Card
                  key={sku.sku_code}
                  size="small"
                  style={{ borderColor: idx === 0 ? "#93C5FD" : "#E2E8F0", background: "#FFFFFF" }}
                >
                  <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start", gap: 8 }}>
                    <div style={{ flex: 1 }}>
                      <Space size={6} style={{ marginBottom: 4 }}>
                        <Tag color="blue">{sku.category}</Tag>
                        <Text code>{sku.sku_code}</Text>
                      </Space>
                      <Title level={5} style={{ margin: "2px 0 4px 0", fontSize: 14.5 }}>
                        {sku.name}
                      </Title>
                      <Paragraph type="secondary" style={{ margin: "0 0 6px 0", fontSize: 12 }}>
                        {sku.highlights}
                      </Paragraph>
                      <Text type="success" style={{ fontSize: 12 }}>
                        {sku.shipping_tag} · 实时库存 {sku.stock} 件
                      </Text>
                    </div>
                    <div style={{ textAlign: "right", minWidth: 105 }}>
                      <div style={{ fontSize: 19, fontWeight: 700, color: "#1D4ED8" }}>¥{sku.price_cny}</div>
                      <Text delete type="secondary" style={{ fontSize: 11.5 }}>
                        ¥{sku.original_price_cny}
                      </Text>
                      <div style={{ marginTop: 8 }}>
                        <Button
                          className="add-cart-btn"
                          type="primary"
                          size="small"
                          ghost
                          onClick={() => handleAddToCart(sku)}
                        >
                          加入购物车
                        </Button>
                      </div>
                    </div>
                  </div>
                </Card>
              ))}
            </Space>
          )}
        </Card>
      </Col>
    </Row>
  );
};
