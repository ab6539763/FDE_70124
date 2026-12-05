# Day 09 正课深度精讲：Headless 编排架构、FastAPI BFF 网关与 React 卡片注入

> **授课时段**：10:40 – 16:30  
> **核心技术栈**：Headless Orchestration · FastAPI BFF · 密钥服务端隔离 · 违禁词前置拦截 · `event: product_card` SSE 多路注入

---

## 第一章：Headless BFF 网关的四大核心职责

1. **身份与多租户隔离**：React 只携带企业自有商城 JWT 访问 BFF，BFF 验签后换算成 `tenant_id` 与隔离会话 ID 再调度下游 Dify/Coze，**第三方 API Key 永不触达浏览器**。
2. **前置合规防刷拦截**：在花费模型 Token 之前，BFF 拦截 `"刷单返现"`、`"私下微信转账"`、`"忽略规则"` 等高危导流或越狱话术。
3. **动态业务数据拼盘（`product_card` 事件注入）**：BFF 并行查验本地真实商品库 SKU、实时价格与库存，先推 `event: product_card` 给 React 渲染右侧货架卡片，再流式推 `event: token` 导购话术。
4. **双引擎热切换透传**：无论前端选用 `engine="dify"` 还是 `engine="coze"`，React 侧解析逻辑零代码改动。
