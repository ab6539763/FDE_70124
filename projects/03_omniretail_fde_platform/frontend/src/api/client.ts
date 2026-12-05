import type {
  AftersaleTicketItem,
  DemoUserOption,
  DslLintResult,
  GoldenQaReport,
  OpsSummary,
  RetailOrderItem,
  SkuCardItem,
  UserProfile,
} from "../types";

const TOKEN_KEY = "omniretail_fde_jwt";

export function getToken(): string | null {
  return localStorage.getItem(TOKEN_KEY);
}

export function setToken(token: string): void {
  localStorage.setItem(TOKEN_KEY, token);
}

async function apiFetch<T>(url: string, init: RequestInit = {}): Promise<T> {
  const token = getToken();
  const headers: Record<string, string> = {
    "Content-Type": "application/json",
    ...(init.headers as Record<string, string> | undefined),
  };
  if (token) {
    headers["Authorization"] = `Bearer ${token}`;
  }
  const resp = await fetch(url, { ...init, headers });
  if (!resp.ok) {
    let detail = `HTTP ${resp.status}`;
    try {
      const data = await resp.json();
      detail = data.detail || detail;
    } catch {
      // ignore json parse error
    }
    throw new Error(detail);
  }
  return resp.json() as Promise<T>;
}

export async function loginDemoRole(username: string, password = "", demoSwitch = false) {
  const data = await apiFetch<{
    access_token: string;
    username: string;
    display_name: string;
    role: UserProfile["role"];
    department: string;
    tenant_id: string;
  }>("/api/v1/retail/auth/login", {
    method: "POST",
    body: JSON.stringify({ username, password, demo_switch: demoSwitch }),
  });
  setToken(data.access_token);
  return data;
}

export async function fetchMe(): Promise<UserProfile> {
  return apiFetch<UserProfile>("/api/v1/retail/auth/me");
}

export async function fetchDemoUsers(): Promise<DemoUserOption[]> {
  return apiFetch<DemoUserOption[]>("/api/v1/retail/auth/demo-users");
}

export async function fetchSkus(): Promise<SkuCardItem[]> {
  return apiFetch<SkuCardItem[]>("/api/v1/retail/skus");
}

export interface StreamHandlers {
  onStep: (payload: { stage: string; tenant: string; engine: string; mode: string; fallback: boolean }) => void;
  onCards: (items: SkuCardItem[]) => void;
  onToken: (delta: string) => void;
  onDone: (payload: { status: string; engine: string; mode: string; latency_ms: number }) => void;
}

export async function streamHeadlessChat(
  params: { query: string; engine: "dify" | "coze"; simulate_timeout: boolean },
  handlers: StreamHandlers
): Promise<void> {
  const token = getToken();
  const resp = await fetch("/api/v1/retail/chat/stream", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
    },
    body: JSON.stringify(params),
  });
  if (!resp.ok) {
    let detail = `HTTP ${resp.status}`;
    try {
      const err = await resp.json();
      detail = err.detail || detail;
    } catch {
      // ignore
    }
    throw new Error(detail);
  }
  const reader = resp.body?.getReader();
  if (!reader) throw new Error("浏览器未返回可读 SSE 流");

  const decoder = new TextDecoder("utf-8");
  let buffer = "";

  while (true) {
    const { done, value } = await reader.read();
    if (done) break;
    buffer += decoder.decode(value, { stream: true });
    const frames = buffer.split("\n\n");
    buffer = frames.pop() ?? "";
    for (const frame of frames) {
      if (!frame.trim()) continue;
      let eventType = "message";
      let dataLine = "";
      for (const line of frame.split("\n")) {
        if (line.startsWith("event:")) {
          eventType = line.slice(6).trim();
        } else if (line.startsWith("data:")) {
          dataLine = line.slice(5).trim();
        }
      }
      if (!dataLine) continue;
      const parsed = JSON.parse(dataLine);
      if (eventType === "step") handlers.onStep(parsed);
      else if (eventType === "product_card") handlers.onCards(parsed.items || []);
      else if (eventType === "token") handlers.onToken(parsed.delta || "");
      else if (eventType === "done") handlers.onDone(parsed);
    }
  }
}

export async function fetchOrders(): Promise<RetailOrderItem[]> {
  return apiFetch<RetailOrderItem[]>("/api/v1/retail/orders");
}

export async function fetchAftersaleTickets(): Promise<AftersaleTicketItem[]> {
  return apiFetch<AftersaleTicketItem[]>("/api/v1/retail/aftersale/tickets");
}

export async function evaluateAftersale(order_id: string, claim_text: string): Promise<AftersaleTicketItem> {
  return apiFetch<AftersaleTicketItem>("/api/v1/retail/aftersale/evaluate", {
    method: "POST",
    body: JSON.stringify({ order_id, claim_text }),
  });
}

export async function approveAftersaleTicket(
  ticketId: number,
  action: "APPROVE_OVERRIDE" | "REJECT_ABUSE",
  override_amount_cny: number,
  review_note: string
): Promise<AftersaleTicketItem> {
  return apiFetch<AftersaleTicketItem>(`/api/v1/retail/aftersale/tickets/${ticketId}/approve`, {
    method: "POST",
    body: JSON.stringify({ action, override_amount_cny, review_note }),
  });
}

export async function fetchDslSamples(): Promise<{ clean_yaml: string; insecure_yaml: string }> {
  return apiFetch<{ clean_yaml: string; insecure_yaml: string }>("/api/v1/retail/dsl/sample");
}

export async function lintDslYaml(yaml_content: string, filename: string): Promise<DslLintResult> {
  return apiFetch<DslLintResult>("/api/v1/retail/dsl/lint", {
    method: "POST",
    body: JSON.stringify({ yaml_content, filename }),
  });
}

export async function runGoldenQa(): Promise<GoldenQaReport> {
  return apiFetch<GoldenQaReport>("/api/v1/retail/evals/run_golden", {
    method: "POST",
  });
}

export async function fetchOpsSummary(): Promise<OpsSummary> {
  return apiFetch<OpsSummary>("/api/v1/retail/ops/summary");
}

export async function triggerChaosOrBurst(payload: {
  force_fallback: boolean;
  simulate_burst_rate_limit?: boolean;
}) {
  return apiFetch<{
    force_fallback: boolean;
    burst_simulation: { total_requests: number; allowed: number; rate_limited_429: number; bucket_capacity: number } | null;
    telemetry: OpsSummary["telemetry"];
  }>("/api/v1/retail/ops/chaos", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export async function fetchPrometheusRaw(): Promise<string> {
  const resp = await fetch("/metrics");
  if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
  return resp.text();
}
