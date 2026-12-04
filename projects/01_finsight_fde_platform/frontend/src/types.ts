export type UserRole = "analyst" | "risk_officer" | "admin";

export interface UserInfo {
  username: string;
  display_name: string;
  role: UserRole;
  department: string;
}

export interface CitationItem {
  index: number;
  doc_code: string;
  doc_title: string;
  section: string;
  page_ref: string;
  rrf_score: number;
  bm25_score: number;
  vector_score: number;
  snippet: string;
}

export interface AgentStep {
  stage: string;
  status: string;
  detail: string;
  duration_ms: number;
}

export interface FinancialKpi {
  label: string;
  value: string;
}

export interface RiskFinding {
  rule_id: string;
  rule_name: string;
  level: "HIGH" | "MEDIUM" | "LOW";
  matched_snippet: string;
  advice: string;
}

export interface RiskAuditItem {
  id: number;
  submitted_by: string;
  title: string;
  content: string;
  overall_level: string;
  findings: RiskFinding[];
  hitl_status: "PENDING" | "APPROVED" | "REJECTED";
  reviewer: string;
  review_note: string;
  created_at: string;
  reviewed_at: string;
}

export interface KnowledgeDoc {
  id: number;
  doc_code: string;
  title: string;
  category: string;
  section: string;
  page_ref: string;
  content: string;
  created_at: string;
}

export interface KnowledgeHit {
  chunk_id: string;
  doc_code: string;
  doc_title: string;
  category: string;
  section: string;
  page_ref: string;
  text: string;
  bm25_score: number;
  vector_score: number;
  rrf_score: number;
  bm25_rank: number;
  vector_rank: number;
}

export interface EvalCaseResult {
  id: string;
  type: string;
  title: string;
  passed: boolean;
  score: number;
  latency_ms: number;
  detail: string;
}

export interface EvalRunResult {
  run_id: number;
  run_by: string;
  total_cases: number;
  faithfulness: number;
  citation_accuracy: number;
  risk_recall: number;
  guardrail_pass_rate: number;
  avg_latency_ms: number;
  total_duration_ms?: number;
  gate_passed: boolean;
  cases: EvalCaseResult[];
  created_at: string;
}

export interface OpsSummary {
  total_requests: number;
  avg_latency_ms: number;
  p95_latency_ms: number;
  total_tokens: number;
  total_cost_cny: number;
  guardrail_blocks: number;
  endpoint_breakdown: Array<{
    endpoint: string;
    count: number;
    avg_ms: number;
    tokens: number;
  }>;
  recent_logs: Array<{
    id: number;
    trace_id: string;
    username: string;
    role: string;
    endpoint: string;
    latency_ms: number;
    tokens: number;
    cost_cny: number;
    guardrail_blocked: boolean;
    status_code: number;
    detail: string;
    created_at: string;
  }>;
}
