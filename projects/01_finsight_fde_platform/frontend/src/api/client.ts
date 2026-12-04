import type {
  AgentStep,
  CitationItem,
  EvalRunResult,
  FinancialKpi,
  KnowledgeDoc,
  KnowledgeHit,
  OpsSummary,
  RiskAuditItem,
  UserInfo,
  UserRole,
} from "../types";

async function apiFetch<T>(
  path: string,
  token: string,
  options: RequestInit = {}
): Promise<T> {
  const headers: Record<string, string> = {
    "Content-Type": "application/json",
    ...(options.headers as Record<string, string> | undefined),
  };
  if (token) {
    headers["Authorization"] = `Bearer ${token}`;
  }
  const resp = await fetch(path, { ...options, headers });
  if (!resp.ok) {
    const errText = await resp.text();
    let msg = `HTTP ${resp.status}`;
    try {
      const parsed = JSON.parse(errText);
      msg = parsed.detail || msg;
    } catch {
      if (errText) msg = errText;
    }
    throw new Error(msg);
  }
  return (await resp.json()) as T;
}

export async function demoSwitchLogin(
  username: UserRole
): Promise<{ access_token: string; user: UserInfo }> {
  return apiFetch("/api/v1/auth/login", "", {
    method: "POST",
    body: JSON.stringify({ username, password: "", demo_switch: true }),
  });
}

export async function fetchHealth(): Promise<{
  status: string;
  service: string;
  llm_mode: string;
}> {
  return apiFetch("/health", "");
}

export interface StreamCallbacks {
  onStep: (step: AgentStep) => void;
  onKpis: (kpis: FinancialKpi[]) => void;
  onCitations: (citations: CitationItem[]) => void;
  onToken: (delta: string) => void;
  onMetrics: (metrics: {
    trace_id: string;
    mode: string;
    guardrail_blocked: boolean;
    block_reason: string;
    tokens: number;
    cost_cny: number;
    latency_ms: number;
  }) => void;
}

export async function streamResearchQuery(
  token: string,
  query: string,
  topK: number,
  cb: StreamCallbacks
): Promise<void> {
  const resp = await fetch("/api/v1/research/stream", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      Authorization: `Bearer ${token}`,
    },
    body: JSON.stringify({ query, top_k: topK }),
  });
  if (!resp.ok || !resp.body) {
    throw new Error(`流式请求失败: HTTP ${resp.status}`);
  }
  const reader = resp.body.getReader();
  const decoder = new TextDecoder("utf-8");
  let buffer = "";

  while (true) {
    const { done, value } = await reader.read();
    if (done) break;
    buffer += decoder.decode(value, { stream: true });
    const frames = buffer.split("\n\n");
    buffer = frames.pop() || "";

    for (const frame of frames) {
      const lines = frame.split("\n").map((l) => l.trim());
      let evtName = "message";
      let dataStr = "";
      for (const line of lines) {
        if (line.startsWith("event:")) evtName = line.slice(6).trim();
        else if (line.startsWith("data:")) dataStr = line.slice(5).trim();
      }
      if (!dataStr) continue;
      const data = JSON.parse(dataStr);
      if (evtName === "step") cb.onStep(data as AgentStep);
      else if (evtName === "kpis") cb.onKpis((data.items || []) as FinancialKpi[]);
      else if (evtName === "citations") cb.onCitations((data.items || []) as CitationItem[]);
      else if (evtName === "token") cb.onToken(String(data.delta || ""));
      else if (evtName === "metrics") cb.onMetrics(data);
    }
  }
}

export async function scanRiskDraft(
  token: string,
  title: string,
  content: string
): Promise<RiskAuditItem> {
  return apiFetch("/api/v1/risk/scan", token, {
    method: "POST",
    body: JSON.stringify({ title, content }),
  });
}

export async function listRiskAudits(token: string): Promise<RiskAuditItem[]> {
  return apiFetch("/api/v1/risk/audits", token);
}

export async function submitRiskDecision(
  token: string,
  auditId: number,
  decision: "APPROVED" | "REJECTED",
  reviewNote: string
): Promise<RiskAuditItem> {
  return apiFetch(`/api/v1/risk/audits/${auditId}/decision`, token, {
    method: "POST",
    body: JSON.stringify({ decision, review_note: reviewNote }),
  });
}

export async function listKnowledgeDocs(token: string): Promise<KnowledgeDoc[]> {
  return apiFetch("/api/v1/knowledge/docs", token);
}

export async function createKnowledgeDoc(
  token: string,
  payload: Omit<KnowledgeDoc, "id" | "created_at">
): Promise<KnowledgeDoc> {
  return apiFetch("/api/v1/knowledge/docs", token, {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export async function searchKnowledgeHybrid(
  token: string,
  query: string,
  topK: number
): Promise<{ query: string; total_chunks: number; latency_ms: number; hits: KnowledgeHit[] }> {
  return apiFetch("/api/v1/knowledge/search", token, {
    method: "POST",
    body: JSON.stringify({ query, top_k: topK }),
  });
}

export async function runGoldenEvaluation(token: string): Promise<EvalRunResult> {
  return apiFetch("/api/v1/evals/run", token, { method: "POST" });
}

export async function listEvalHistory(token: string): Promise<EvalRunResult[]> {
  return apiFetch("/api/v1/evals/history", token);
}

export async function fetchOpsSummary(token: string): Promise<OpsSummary> {
  return apiFetch("/api/v1/ops/summary", token);
}

export async function fetchPrometheusText(): Promise<string> {
  const resp = await fetch("/metrics");
  return await resp.text();
}
