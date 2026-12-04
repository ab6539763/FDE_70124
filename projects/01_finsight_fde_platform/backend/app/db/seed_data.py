"""Seed realistic Chinese financial research and compliance knowledge base."""

from __future__ import annotations

from sqlalchemy.orm import Session
from app.db.models import KnowledgeDocument


SEED_DOCUMENTS = [
    {
        "doc_code": "FIN-NEV-2026-01",
        "title": "宁德时代新能源龙头 2025/2026 年报核心财务摘要",
        "category": "上市公司财报",
        "section": "核心财务指标与现金流",
        "page_ref": "P12-P15",
        "content": (
            "宁德时代 2025 年度实现营业收入 4180.6 亿元，同比增长 14.8%；实现归母净利润 548.2 亿元，"
            "同比增长 22.4%，加权平均净资产收益率 ROE 达到 23.6%。经营活动产生的现金流量净额 964.5 亿元，"
            "资产负债率优化至 63.2%，毛利率提升至 24.9%，海外储能出货占比升至 31%。2026 年 Q1 延续高景气，"
            "动力与储能电池出货同比增速达 26%，研发投入占比维持在 5.1%，但需关注碳酸锂价格波动及欧美碳足迹关税壁垒。"
        ),
    },
    {
        "doc_code": "FIN-SEMI-2026-02",
        "title": "2026 半导体先进封装与国产算力芯片深度研报",
        "category": "行业深度研报",
        "section": "CoWoS 产能与 HBM 供应链",
        "page_ref": "P08-P11",
        "content": (
            "2026 年全球 AI 推理算力需求爆发推动 2.5D/3D 先进封装产能紧缺，CoWoS 扩产同比提升 65%。"
            "国内头部芯片设计企业 AI 推理芯片业务收入同比增长 118%，综合毛利率 58.4%，净利率 19.2%。"
            "上游测试设备与封装基板国产替代率从 2024 年的 22% 跃升至 38%。核心风险提示：高端光刻及 HBM3e "
            "高带宽存储供应受地缘管制与良率爬坡影响，若下游云厂商资本开支放缓将引发估值回撤。"
        ),
    },
    {
        "doc_code": "FIN-BANK-2026-03",
        "title": "华东城商行 2026 Q1 资产质量与流动性季报",
        "category": "银行风控季报",
        "section": "不良贷款与拨备覆盖率",
        "page_ref": "P04-P07",
        "content": (
            "截至 2026 年一季度末，该城商行总资产 1.86 万亿元，净息差（NIM）稳定在 1.62%，环比收窄 2bp。"
            "不良贷款率为 0.94%，较年初下降 0.03 个百分点；拨备覆盖率维持在 382.5%，具备充足风险缓冲空间。"
            "核心一级资本充足率 11.45%，流动性覆盖率 LCR 达 148.2%，远高于监管 100% 最低红线。"
            "重点监测领域：商业地产及部分地方融资平台存量展期贷款关注类迁徙率为 1.38%，需持续强化贷后穿透监控。"
        ),
    },
    {
        "doc_code": "REG-CSRC-2026-04",
        "title": "证监会证券研究报告发布合规红线与执业规范指引",
        "category": "监管合规条例",
        "section": "禁止性陈述与风险披露",
        "page_ref": "P01-P03",
        "content": (
            "根据发布证券研究报告执业规范：第一，严禁使用“保本”“刚性兑付”“零风险”“稳赚不赔”“必涨”等确定性收益误导表述；"
            "第二，严禁使用“全市场唯一”“历史最强”“绝对第一”等绝对化夸大宣传用语；"
            "第三，凡涉及未来盈利预测与目标估值，必须明确披露核心假设前提、敏感性分析及不确定性风险提示；"
            "第四，严禁引用未经官方披露的内幕传闻、小道消息或未核实社交媒体的非公开信息。"
        ),
    },
    {
        "doc_code": "REG-INFO-2026-05",
        "title": "上市公司关联交易与重大信息披露审查实务指南",
        "category": "监管合规条例",
        "section": "关联方资金往来核查",
        "page_ref": "P18-P21",
        "content": (
            "合规风控官在审查重大融资或并购公告时，必须重点核查是否存在未披露的关联交易、大股东资金占用或违规担保。"
            "若发现公司向实际控制人关联方拆借资金超过净资产 5% 而未履行独立董事审核与股东大会表决程序，"
            "属于重大信息披露违规红线，必须拦截发布并要求补充专项独立财务顾问核查意见与资金归还时间表。"
        ),
    },
    {
        "doc_code": "FIN-QUANT-2026-06",
        "title": "量化多资产风控压力测试与流动性 VaR 基线",
        "category": "量化风控规范",
        "section": "极端情景回撤边界",
        "page_ref": "P09-P12",
        "content": (
            "机构级投研组合执行压力测试须覆盖 99% 置信区间 10 日 VaR（风险价值）与单日股债双杀情景。"
            "当组合单日杠杆率超过 1.4 倍且 10 日 VaR 突破组合净值 6.5% 预警阈值时，风控引擎必须自动降仓至中性敞口。"
            "所有自动风控模型不得绕过风控官人工复核（HITL）直接向交易所下发大额清仓指令，须保留完整 TraceID 审计记录。"
        ),
    },
]


def seed_initial_documents(db: Session) -> int:
    existing_codes = {row[0] for row in db.query(KnowledgeDocument.doc_code).all()}
    added = 0
    for item in SEED_DOCUMENTS:
        if item["doc_code"] not in existing_codes:
            db.add(KnowledgeDocument(**item))
            added += 1
    if added:
        db.commit()
    return added
