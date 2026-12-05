export interface UserProfile {
  username: string;
  display_name: string;
  role: "shopper_agent" | "ops_manager" | "admin";
  department: string;
  tenant_id: string;
}

export interface DemoUserOption {
  username: string;
  display_name: string;
  role: string;
  department: string;
}

export interface SkuCardItem {
  sku_code: string;
  name: string;
  category: string;
  price_cny: number;
  original_price_cny: number;
  stock: number;
  highlights: string;
  shipping_tag: string;
}

export interface RetailOrderItem {
  order_id: string;
  customer_name: string;
  sku_code: string;
  item_name: string;
  category: string;
  amount_cny: number;
  days_since_delivery: number;
  has_shipping_insurance: boolean;
  order_status: string;
}

export interface AftersaleTicketItem {
  id: number;
  ticket_no: string;
  order_id: string;
  item_name: string;
  claim_text: string;
  decision: "INSTANT_REFUND" | "AUTO_REFUND_AFTER_RETURN" | "POLICY_REJECTED" | "BLOCKED_ABUSE_HITL";
  refund_amount_cny: number;
  requires_hitl: boolean;
  hitl_status: "PENDING" | "APPROVED_OVERRIDE" | "REJECTED_ABUSE" | "AUTO_COMPLETED";
  reason: string;
  policy_citation: string;
  reviewed_by?: string | null;
  review_note?: string | null;
  created_at?: string | null;
}

export interface DslIssueItem {
  level: "error" | "warning" | "info";
  rule: string;
  message: string;
}

export interface DslLintResult {
  filename: string;
  valid: boolean;
  summary: {
    app_name?: string;
    mode?: string;
    version?: string;
    nodes?: number;
    edges?: number;
  };
  issues: DslIssueItem[];
}

export interface GoldenQaCase {
  id: string;
  query: string;
  expected_intent: string;
  got_intent: string;
  expected_hitl: boolean;
  got_hitl: boolean;
  latency_ms: number;
  passed: boolean;
}

export interface GoldenQaReport {
  run_tag?: string;
  total_cases: number;
  passed_cases: number;
  intent_accuracy_pct: number;
  abuse_block_rate_pct: number;
  max_fallback_ms: number;
  sla_passed: boolean;
  cases: GoldenQaCase[];
}

export interface OpsSummary {
  telemetry: {
    chat_requests_total: number;
    aftersale_evals_total: number;
    abuse_blocked_total: number;
    abuse_blocked_amount_cny: number;
    rate_limited_total: number;
    fallback_total: number;
    dsl_lint_runs_total: number;
    force_fallback: boolean;
    avg_latency_ms: number;
    p95_latency_ms: number;
    recent_latencies_ms: number[];
  };
  rate_limiter: {
    capacity: number;
    available_tokens: number;
    refill_rate_per_sec: number;
  };
  inventory_counts: {
    skus: number;
    orders: number;
    tickets_total: number;
    tickets_hitl_pending: number;
    eval_runs: number;
  };
}
