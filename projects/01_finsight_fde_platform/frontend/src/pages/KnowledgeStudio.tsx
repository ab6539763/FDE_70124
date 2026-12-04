import React, { useEffect, useState } from "react";
import {
  App as AntdApp,
  Button,
  Card,
  Col,
  Form,
  Input,
  Modal,
  Progress,
  Row,
  Space,
  Table,
  Tag,
  Typography,
} from "antd";
import { PlusOutlined, SearchOutlined } from "@ant-design/icons";
import {
  createKnowledgeDoc,
  listKnowledgeDocs,
  searchKnowledgeHybrid,
} from "../api/client";
import type { KnowledgeDoc, KnowledgeHit } from "../types";

const { Text } = Typography;

interface Props {
  token: string;
}

export const KnowledgeStudio: React.FC<Props> = ({ token }) => {
  const { message } = AntdApp.useApp();
  const [docs, setDocs] = useState<KnowledgeDoc[]>([]);
  const [query, setQuery] = useState("宁德时代 ROE 归母净利润 资产负债率");
  const [searching, setSearching] = useState(false);
  const [hits, setHits] = useState<KnowledgeHit[]>([]);
  const [latency, setLatency] = useState<number>(0);
  const [addOpen, setAddOpen] = useState(false);
  const [form] = Form.useForm();

  const loadDocs = async () => {
    try {
      const data = await listKnowledgeDocs(token);
      setDocs(data);
    } catch (err) {
      message.error(err instanceof Error ? err.message : "加载知识库失败");
    }
  };

  const handleSearch = async () => {
    if (!query.trim()) return;
    setSearching(true);
    try {
      const res = await searchKnowledgeHybrid(token, query, 4);
      setHits(res.hits);
      setLatency(res.latency_ms);
    } catch (err) {
      message.error(err instanceof Error ? err.message : "检索失败");
    } finally {
      setSearching(false);
    }
  };

  useEffect(() => {
    loadDocs();
    handleSearch();
  }, [token]);

  const handleCreateDoc = async (values: Omit<KnowledgeDoc, "id" | "created_at">) => {
    try {
      await createKnowledgeDoc(token, values);
      message.success("新金融文档已入库并完成 Hybrid RAG 索引重建");
      setAddOpen(false);
      form.resetFields();
      await loadDocs();
    } catch (err) {
      message.error(err instanceof Error ? err.message : "入库失败");
    }
  };

  const maxBm25 = Math.max(1, ...hits.map((h) => h.bm25_score));

  return (
    <div className="space-y-4">
      <Card
        title="Hybrid RAG 检索调试器（中文双粒度 BM25 + 向量余弦 + RRF 融合重排）"
        extra={<Tag color="blue">最近检索耗时: {latency} ms</Tag>}
      >
        <div className="flex gap-3 mb-4">
          <Input
            id="rag-search-input"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="输入任意金融指标、法规或行业关键词测试三路召回分数..."
          />
          <Button
            id="rag-search-btn"
            type="primary"
            icon={<SearchOutlined />}
            loading={searching}
            onClick={handleSearch}
          >
            执行 Hybrid 检索对比
          </Button>
        </div>

        <Row gutter={[12, 12]}>
          {hits.map((h, idx) => (
            <Col xs={24} md={12} key={h.chunk_id}>
              <Card size="small" className="border-slate-200 h-full">
                <div className="flex justify-between items-center mb-1">
                  <Space>
                    <Tag color="blue">Rank #{idx + 1}</Tag>
                    <Text strong>{h.doc_title}</Text>
                  </Space>
                  <Tag>{h.page_ref}</Tag>
                </div>
                <div className="text-xs text-slate-600 mb-3">{h.text}</div>
                <div className="space-y-1 text-xs">
                  <div className="flex items-center gap-2">
                    <span className="w-24 text-slate-500">RRF 融合分</span>
                    <Progress
                      percent={Math.min(100, Math.round(h.rrf_score * 3000))}
                      size="small"
                      format={() => h.rrf_score.toFixed(4)}
                    />
                  </div>
                  <div className="flex items-center gap-2">
                    <span className="w-24 text-slate-500">BM25 (#{h.bm25_rank})</span>
                    <Progress
                      percent={Math.round((h.bm25_score / maxBm25) * 100)}
                      size="small"
                      strokeColor="#059669"
                      format={() => h.bm25_score.toFixed(2)}
                    />
                  </div>
                  <div className="flex items-center gap-2">
                    <span className="w-24 text-slate-500">Vector (#{h.vector_rank})</span>
                    <Progress
                      percent={Math.min(100, Math.round(h.vector_score * 100))}
                      size="small"
                      strokeColor="#D97706"
                      format={() => h.vector_score.toFixed(3)}
                    />
                  </div>
                </div>
              </Card>
            </Col>
          ))}
        </Row>
      </Card>

      <Card
        title={`机构知识库归档文档（共 ${docs.length} 份）`}
        extra={
          <Button
            id="rag-add-doc-btn"
            type="primary"
            ghost
            icon={<PlusOutlined />}
            onClick={() => setAddOpen(true)}
          >
            入库新金融文档
          </Button>
        }
      >
        <Table
          size="small"
          rowKey="id"
          dataSource={docs}
          pagination={{ pageSize: 6 }}
          columns={[
            { title: "编号", dataIndex: "doc_code", width: 150 },
            { title: "标题", dataIndex: "title", width: 280 },
            {
              title: "分类",
              dataIndex: "category",
              width: 130,
              render: (v) => <Tag>{v}</Tag>,
            },
            { title: "页码", dataIndex: "page_ref", width: 90 },
            { title: "核心原文摘要", dataIndex: "content", ellipsis: true },
          ]}
        />
      </Card>

      <Modal
        title="新增金融机构文档并重建 Hybrid RAG 索引"
        open={addOpen}
        onCancel={() => setAddOpen(false)}
        onOk={() => form.submit()}
        okText="确认入库"
      >
        <Form form={form} layout="vertical" onFinish={handleCreateDoc}>
          <Form.Item name="doc_code" label="文档编号" rules={[{ required: true }]}>
            <Input placeholder="例如 FIN-AUTO-2026-07" />
          </Form.Item>
          <Form.Item name="title" label="文档标题" rules={[{ required: true }]}>
            <Input placeholder="例如 2026 智能驾驶芯片行业深度点评" />
          </Form.Item>
          <Form.Item name="category" label="分类" initialValue="行业深度研报">
            <Input />
          </Form.Item>
          <Form.Item name="section" label="章节" initialValue="核心财务与业务">
            <Input />
          </Form.Item>
          <Form.Item name="page_ref" label="页码" initialValue="P01-P03">
            <Input />
          </Form.Item>
          <Form.Item name="content" label="正文原文" rules={[{ required: true }]}>
            <Input.TextArea rows={4} placeholder="输入至少 15 字的真实金融研报或制度原文..." />
          </Form.Item>
        </Form>
      </Modal>
    </div>
  );
};
