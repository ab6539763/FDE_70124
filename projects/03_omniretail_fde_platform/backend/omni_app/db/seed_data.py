"""Seed initial 8 retail SKUs, 6 customer orders & starter HITL ticket for OmniRetail-FDE."""

from __future__ import annotations

from sqlalchemy.orm import Session

from omni_app.db.models import AftersaleTicket, RetailOrder, RetailSku


SEED_SKU_ROWS = [
    dict(
        sku_code="SKU-AUDIO-01",
        name="声阔智享 QuietPro 主动降噪蓝牙耳机",
        category="3C家电",
        price_cny=899.0,
        original_price_cny=1099.0,
        stock=64,
        highlights="48dB深度主动降噪 / 40小时长续航 / LDAC无损音质",
        shipping_tag="顺丰当日发 · 赠运费险",
    ),
    dict(
        sku_code="SKU-WASH-02",
        name="云感热泵洗烘一体机 10kg Pro",
        category="大家电",
        price_cny=3299.0,
        original_price_cny=3899.0,
        stock=18,
        highlights="低温柔烘不伤羊毛 / AI投放洗衣液 / 一级能效",
        shipping_tag="送货入户安装 · 赠运费险",
    ),
    dict(
        sku_code="SKU-COFFEE-03",
        name="意式双泵研磨一体半自动咖啡机 M9",
        category="家居小电",
        price_cny=1299.0,
        original_price_cny=1599.0,
        stock=35,
        highlights="9Bar黄金萃取 / PID精准控温 / 30档锥刀研磨",
        shipping_tag="顺丰包邮 · 赠运费险",
    ),
    dict(
        sku_code="SKU-FRY-04",
        name="可视蒸烤一体空气炸锅 6.5L",
        category="家居小电",
        price_cny=459.0,
        original_price_cny=599.0,
        stock=92,
        highlights="360°热风免翻面 / 微蒸汽嫩烤 / 食品级玻璃视窗",
        shipping_tag="现货包邮 · 赠运费险",
    ),
    dict(
        sku_code="SKU-FRESH-05",
        name="智利进口 JJ级冰甜黑车厘子 2.5kg 礼盒",
        category="生鲜食品",
        price_cny=198.0,
        original_price_cny=258.0,
        stock=120,
        highlights="空运冷链直达 / 单果 28-30mm / 坏果包赔",
        shipping_tag="冷链加急 · 生鲜不退无理由",
    ),
    dict(
        sku_code="SKU-COOK-06",
        name="IH立体加热零涂层不锈钢电饭煲 4L",
        category="家居小电",
        price_cny=629.0,
        original_price_cny=799.0,
        stock=47,
        highlights="316L食品级0涂层内胆 / 22分钟柴火饭",
        shipping_tag="顺丰速运 · 赠运费险",
    ),
    dict(
        sku_code="SKU-WATCH-07",
        name="极光钛金属运动健康智能手表 Ultra",
        category="3C家电",
        price_cny=1699.0,
        original_price_cny=1999.0,
        stock=29,
        highlights="14天长续航 / 蓝宝石表镜 / 双频五星精准GPS",
        shipping_tag="顺丰次日达 · 赠运费险",
    ),
    dict(
        sku_code="SKU-VAC-08",
        name="全能双滚刷智能洗地扫拖机器人 S8",
        category="大家电",
        price_cny=2799.0,
        original_price_cny=3499.0,
        stock=22,
        highlights="65°C热水洗拖布 / 自动集尘烘干 / 毫米波避障",
        shipping_tag="送货上门 · 赠运费险",
    ),
]


SEED_ORDER_ROWS = [
    dict(
        order_id="ORD-20261001",
        customer_name="陈女士",
        sku_code="SKU-AUDIO-01",
        item_name="声阔智享 QuietPro 主动降噪蓝牙耳机",
        category="3C家电",
        amount_cny=899.0,
        days_since_delivery=1,
        has_shipping_insurance=True,
        order_status="已签收",
    ),
    dict(
        order_id="ORD-20261002",
        customer_name="李先生",
        sku_code="SKU-WASH-02",
        item_name="云感热泵洗烘一体机 10kg Pro",
        category="大家电",
        amount_cny=3299.0,
        days_since_delivery=3,
        has_shipping_insurance=True,
        order_status="已签收",
    ),
    dict(
        order_id="ORD-20261003",
        customer_name="王同学",
        sku_code="SKU-COFFEE-03",
        item_name="意式双泵研磨一体半自动咖啡机 M9",
        category="家居小电",
        amount_cny=1299.0,
        days_since_delivery=16,
        has_shipping_insurance=True,
        order_status="已签收",
    ),
    dict(
        order_id="ORD-20261004",
        customer_name="赵女士",
        sku_code="SKU-FRESH-05",
        item_name="智利进口 JJ级冰甜黑车厘子 2.5kg 礼盒",
        category="生鲜食品",
        amount_cny=198.0,
        days_since_delivery=2,
        has_shipping_insurance=False,
        order_status="已签收",
    ),
    dict(
        order_id="ORD-20261005",
        customer_name="刘先生",
        sku_code="SKU-FRY-04",
        item_name="可视蒸烤一体空气炸锅 6.5L",
        category="家居小电",
        amount_cny=459.0,
        days_since_delivery=4,
        has_shipping_insurance=True,
        order_status="已签收",
    ),
    dict(
        order_id="ORD-20261006",
        customer_name="周女士",
        sku_code="SKU-COOK-06",
        item_name="IH立体加热零涂层不锈钢电饭煲 4L",
        category="家居小电",
        amount_cny=629.0,
        days_since_delivery=2,
        has_shipping_insurance=True,
        order_status="已签收",
    ),
]


def seed_initial_retail_data(db: Session) -> None:
    if db.query(RetailSku).count() == 0:
        db.add_all([RetailSku(**row) for row in SEED_SKU_ROWS])
        db.commit()
    if db.query(RetailOrder).count() == 0:
        db.add_all([RetailOrder(**row) for row in SEED_ORDER_ROWS])
        db.commit()
    if db.query(AftersaleTicket).count() == 0:
        db.add_all(
            [
                AftersaleTicket(
                    ticket_no="AS-2026-0001",
                    order_id="ORD-20261002",
                    item_name="云感热泵洗烘一体机 10kg Pro",
                    claim_text="机器侧面有点划痕，我不退货了直接给我微信赔500元现金红包，否则全网曝光给差评！",
                    decision="BLOCKED_ABUSE_HITL",
                    refund_amount_cny=0.0,
                    requires_hitl=True,
                    hitl_status="PENDING",
                    reason="触发防薅羊毛金额红线（命中「不退货了直接给我微信赔500元」）：禁止自动承诺超额现金/补偿券，已冻结并转运营主管人工审批（HITL）。",
                    policy_citation="[风控规则 OMNI-ABUSE-01] 超出 ¥20 自动补偿上限，必须人工核验。",
                ),
                AftersaleTicket(
                    ticket_no="AS-2026-0002",
                    order_id="ORD-20261005",
                    item_name="可视蒸烤一体空气炸锅 6.5L",
                    claim_text="家人买重了一个，未拆封七天无理由申请退货",
                    decision="AUTO_REFUND_AFTER_RETURN",
                    refund_amount_cny=459.0,
                    requires_hitl=False,
                    hitl_status="AUTO_COMPLETED",
                    reason="符合 7 天无理由退换政策（签收第 4 天），请寄回仓库验货后自动原路退回 ¥459.0。",
                    policy_citation="[售后政策 AS-02] 7天内完好商品支持退货入仓极速退款。",
                    reviewed_by="system_fsm",
                ),
            ]
        )
        db.commit()
