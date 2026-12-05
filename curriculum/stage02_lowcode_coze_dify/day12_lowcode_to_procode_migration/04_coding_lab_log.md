# Day 12 课堂代码实操记录（Lab Execution Log）

> **实操日期**：Day 12（16:30 – 18:00）  
> **工作目录**：`curriculum/stage02_lowcode_coze_dify/day12_lowcode_to_procode_migration/code`  
> **录屏成品**：`../exports/day12_lab_demo.gif`

---

## 一、核心交付文件清单

1. [`migration_assessor.py`](file:///home/antigravity/ab6539763/FDE_70124/curriculum/stage02_lowcode_coze_dify/day12_lowcode_to_procode_migration/code/migration_assessor.py)：基于节点规模、QPS 峰值、有状态循环、RBAC 事务和 P95 延迟的五维低代码技术债量化评估引擎。
2. [`test_day12.py`](file:///home/antigravity/ab6539763/FDE_70124/curriculum/stage02_lowcode_coze_dify/day12_lowcode_to_procode_migration/code/test_day12.py)：Pytest 自动化回归断言（验证轻量场景保留低代码、重型高并发场景明确触发向 Pro-Code 迁移及P95/成本优化量化依据）。

---

## 二、真机命令执行实录

### 1. 运行三类企业工作流迁移量化对比
```bash
$ python3 migration_assessor.py
{
  "workflow_name": "FAQ_Weekend_Activity",
  "debt_score": 0,
  "recommendation": "KEEP_LOWCODE",
  "dify_estimated_p95_ms": 274.8,
  "procode_estimated_p95_ms": 66.2,
  "monthly_platform_cost_delta_pct": 0.0
}
{
  "workflow_name": "OmniRetail_Guide_Hybrid",
  "debt_score": 40,
  "recommendation": "HYBRID_BFF_EXTRACT",
  "dify_estimated_p95_ms": 454.0,
  "procode_estimated_p95_ms": 104.6,
  "monthly_platform_cost_delta_pct": -18.0
}
{
  "workflow_name": "OmniRetail_Core_Double11",
  "debt_score": 100,
  "recommendation": "MIGRATE_TO_PROCODE",
  "dify_estimated_p95_ms": 1024.0,
  "procode_estimated_p95_ms": 219.0,
  "monthly_platform_cost_delta_pct": -42.0
}
```

### 2. 运行 Pytest 验证
```bash
$ python3 -m pytest test_day12.py -v
test_day12.py::test_simple_workflow_stays_in_lowcode PASSED              [ 50%]
test_day12.py::test_complex_high_qps_workflow_migrates_to_procode PASSED [100%]
```

---

## 三、踩坑与阶段总结

- **切忌全盘否定低代码**：`KEEP_LOWCODE` 是我们特地写进测试断言的一等公民分支，提醒工程师用 80% 敏捷低代码覆盖快速试错业务，把稀缺资深研发人力集中在那 20% 真正值得写 Pro-Code 的核心节点上。
- **Stage 02 联合验证全通**：从 Day 06 到 Day 12 全部 7 天的 Python 核心引擎与单测均已零外部依赖在离线 sandbox 中可 100% 复现验证，随时做好向项目 #3 `OmniRetail-FDE` 汇合上线准备！
