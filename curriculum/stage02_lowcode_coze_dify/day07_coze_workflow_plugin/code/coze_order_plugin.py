"""Day 07: Coze Custom OpenAPI Plugin for Order Lookup & Multi-Turn Slot Filling Machine."""

from __future__ import annotations

from dataclasses import dataclass, field
import json
import re
from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel, Field


PLUGIN_ORDERS = {
    "ORD-2026-001": {
        "order_id": "ORD-2026-001",
        "user_id": "u-101",
        "item_name": "云感智能洗烘一体机 Pro",
        "category": "3C家电",
        "amount_cny": 3299.0,
        "days_since_delivery": 3,
        "has_shipping_insurance": True,
        "logistics_status": "已签收（杭州滨江仓）",
    },
    "ORD-2026-002": {
        "order_id": "ORD-2026-002",
        "user_id": "u-101",
        "item_name": "降噪蓝牙无线耳机 X5",
        "category": "3C家电",
        "amount_cny": 899.0,
        "days_since_delivery": 1,
        "has_shipping_insurance": True,
        "logistics_status": "已签收（外包装破损报备）",
    },
    "ORD-2026-003": {
        "order_id": "ORD-2026-003",
        "user_id": "u-999",
        "item_name": "智利车厘子 5斤装",
        "category": "生鲜食品",
        "amount_cny": 198.0,
        "days_since_delivery": 2,
        "has_shipping_insurance": False,
        "logistics_status": "已签收",
    },
}


class OrderCheckRequest(BaseModel):
    order_id: str = Field(..., pattern=r"^ORD-\d{4}-\d{3}$")
    user_id: str = Field(..., min_length=2)
    issue_type: str = Field(default="QUERY")


plugin_app = FastAPI(title="Coze Custom Order ERP Plugin", version="1.0.0")


@plugin_app.post("/plugins/order-check")
def check_order_plugin(
    req: OrderCheckRequest,
    x_plugin_key: str = Header(default="coze-plugin-demo-key"),
) -> dict[str, object]:
    if x_plugin_key != "coze-plugin-demo-key":
        raise HTTPException(status_code=401, detail="Invalid Plugin API Key")
    order = PLUGIN_ORDERS.get(req.order_id)
    if not order:
        raise HTTPException(status_code=404, detail=f"订单 {req.order_id} 不存在")
    if order["user_id"] != req.user_id:
        raise HTTPException(status_code=403, detail="越权拒绝：仅允许查询本人名下订单")
    return {
        "ok": True,
        "order": order,
        "card_actions": ["申请极速售后", "查看物流轨迹", "转人工专员"],
    }


@dataclass
class SlotConversationState:
    user_id: str
    order_id: str = ""
    issue_type: str = ""
    turns: list[str] = field(default_factory=list)

    def handle_user_message(self, text: str) -> dict[str, object]:
        self.turns.append(text)
        m_ord = re.search(r"ORD-\d{4}-\d{3}", text.upper())
        if m_ord:
            self.order_id = m_ord.group(0)
        if any(k in text for k in ("破损", "摔坏", "碎了")):
            self.issue_type = "DAMAGED"
        elif any(k in text for k in ("退货", "不想要", "七天")):
            self.issue_type = "RETURN_7D"
        elif any(k in text for k in ("物流", "查单", "到哪")):
            self.issue_type = "LOGISTICS"

        if not self.order_id:
            return {
                "ready_for_plugin": False,
                "missing_slot": "order_id",
                "bot_reply": "请问您要处理的订单号是多少？（格式例如 ORD-2026-002）",
            }
        if not self.issue_type:
            return {
                "ready_for_plugin": False,
                "missing_slot": "issue_type",
                "bot_reply": f"已锁定订单 {self.order_id}，请问是「物流破损」「七天退货」还是「查物流」？",
            }
        return {
            "ready_for_plugin": True,
            "missing_slot": None,
            "plugin_payload": {
                "order_id": self.order_id,
                "user_id": self.user_id,
                "issue_type": self.issue_type,
            },
            "bot_reply": f"槽位已齐备，正在调用 Coze OpenAPI Plugin 核验 {self.order_id}...",
        }


if __name__ == "__main__":
    print("=== [演示 1] 导出可一键导入 Coze（扣子）的 OpenAPI 3.1 Schema ===")
    schema = plugin_app.openapi()
    print("OpenAPI Title:", schema["info"]["title"], "| Paths:", list(schema["paths"].keys()))

    print("\n=== [演示 2] 多轮槽位追问 -> 触发 FastAPI Plugin 真实校验 ===")
    conv = SlotConversationState(user_id="u-101")
    for msg in ["你好，我买的耳机有点问题", "单号是 ORD-2026-002", "快递外包装摔坏破损了"]:
        step_res = conv.handle_user_message(msg)
        print(f"用户: {msg} -> Bot: {step_res['bot_reply']}")

    from fastapi.testclient import TestClient

    client = TestClient(plugin_app)
    resp = client.post("/plugins/order-check", json=step_res["plugin_payload"])
    print("Plugin 实时返回:", json.dumps(resp.json(), ensure_ascii=False))
