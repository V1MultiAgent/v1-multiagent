# 🎯 V1-MultiAgent 智能客服场景 Demo

> 基于 V1-MultiAgent 开源框架的完整智能客服系统演示

[![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

---

## 📋 概述

这是一个基于 **V1-MultiAgent** 框架构建的**智能客服系统**，演示了5个专业Agent如何协作完成客服全流程。

### 🎯 核心价值

- **模块化设计**：每个Agent职责单一，易于扩展
- **可配置意图**：YAML配置管理，无需改代码
- **知识库驱动**：JSON知识库，支持动态更新
- **数据持久化**：SQLite记录交互，支持统计分析

---

## 🏗️ 技术架构

```
┌─────────────────────────────────────────────────────────────────┐
│                      User Message                               │
│                   "我想退款，订单号是123456"                      │
└─────────────────────────┬───────────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────────┐
│  1. IntentAgent - 意图识别                                        │
│     ├─ 规则匹配 + 关键词触发                                       │
│     ├─ 返回: intent=refund, confidence=0.65                       │
│     └─ 标记: 是否需要人工介入 (escalation)                          │
└─────────────────────────┬───────────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────────┐
│  2. KBAgent - 知识库检索                                          │
│     ├─ 根据kb_topic查询知识库                                       │
│     ├─ 返回Top-3相关条目                                          │
│     └─ 提供回复上下文支撑                                          │
└─────────────────────────┬───────────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────────┐
│  3. ReplyAgent - 回复生成                                         │
│     ├─ 整合意图 + 知识库 + 系统提示词                               │
│     ├─ 模拟LLM生成逻辑                                            │
│     └─ 返回最终客服回复                                            │
└─────────────────────────┬───────────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────────┐
│  4. FeedbackAgent - 反馈记录                                      │
│     ├─ 记录交互到SQLite                                            │
│     ├─ 统计满意度评分                                              │
│     └─ 更新知识库权重                                              │
└─────────────────────────┬───────────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────────┐
│  5. UserAgent - 结果返回                                          │
│     ├─ 封装最终回复                                                │
│     └─ 返回完整结果字典                                            │
└─────────────────────────────────────────────────────────────────┘
```

---

## 📁 目录结构

```
customer_service_demo/
├── main.py                    # 入口，运行5个测试案例
│
├── config/
│   └── intents.yaml           # 意图配置（可自定义扩展）
│
├── data/
│   ├── knowledge_base.json    # 知识库数据
│   └── feedback.db           # 反馈数据库（自动创建）
│
├── agents/                    # 5个Agent实现
│   ├── intent_agent.py        # 意图识别
│   ├── kb_agent.py           # 知识库检索
│   ├── reply_agent.py        # 回复生成
│   ├── feedback_agent.py     # 反馈记录
│   └── user_agent.py         # 对外接口
│
└── workflow/
    └── customer_service.py   # 工作流编排
```

---

## 🚀 快速开始

### 前置条件

- Python 3.10+
- 依赖：`pyyaml`（其他为标准库）

### 安装依赖

```bash
cd examples/customer_service_demo
pip install pyyaml
```

### 运行Demo

```bash
python main.py
```

### 输出示例

```
============================================================
V1-MultiAgent 商业场景Demo - 智能客服系统
============================================================
🔧 初始化智能客服工作流...
✅ 5个Agent已就绪


============================================================
🚀 V1-MultiAgent 智能客服 Demo - 5个Agent全流程
============================================================

============================================================
测试 1/5
============================================================
📥 收到消息: 我想退款，订单号是123456
--------------------------------------------------
🔍 [Agent 1/5] IntentAgent - 意图识别中...
   → 意图: refund (置信度: 0.65)
   → 原因: 匹配关键词: 退款

📚 [Agent 2/5] KBAgent - 查询知识库 [refund_policy]
   → 找到 3 条相关内容
      - 订单查询退款
      - 7天无理由退款
      - 质量问题退款

✍️  [Agent 3/5] ReplyAgent - 生成回复中...
   → 回复生成完成

💾 [Agent 4/5] FeedbackAgent - 记录交互...
✅ 反馈已记录: session=session-..., intent=refund, rating=None

📤 [Agent 5/5] UserAgent - 返回结果
--------------------------------------------------
【最终回复】您好！我理解您希望退款的心情。订单123456的退款申请已提交，预计1-3个工作日内原路返回至您的支付账户。如有疑问，请随时联系。请问还有其他可以帮您的吗？


============================================================
📊 反馈统计
============================================================

✅ Demo 完成!
```

---

## 📊 测试案例

| 序号 | 用户消息 | 识别意图 | 知识库 | 需人工 |
|------|----------|----------|--------|--------|
| 1 | 我想退款，订单号是123456 | refund | refund_policy | 否 |
| 2 | 你们的产品的功能有哪些？ | product_query | product_knowledge | 否 |
| 3 | 太差了，产品完全不能用，垃圾产品 | complaint | complaint_sop | 是 |
| 4 | 你好，在吗？ | chitchat | 无 | 否 |
| 5 | 价格多少钱？ | product_query | product_knowledge | 否 |

---

## ⚙️ 配置说明

### 意图配置 (config/intents.yaml)

```yaml
intents:
  - name: refund
    trigger_keywords: [退款, 退货, 取消订单]
    confidence_threshold: 0.7
    kb_topic: refund_policy
    escalation: false

  - name: product_query
    trigger_keywords: [产品, 功能, 价格, 规格, 怎么用]
    confidence_threshold: 0.6
    kb_topic: product_knowledge
    escalation: false

  - name: complaint
    trigger_keywords: [投诉, 差评, 太差, 垃圾]
    confidence_threshold: 0.5
    kb_topic: complaint_sop
    escalation: true    # ⚠️ 投诉自动转人工

  - name: chitchat
    trigger_keywords: [你好, 在吗, 聊聊]
    confidence_threshold: 0.5
    kb_topic: null      # 无需知识库
    escalation: false
```

### 扩展新意图

在 `intents.yaml` 中添加新的意图配置即可，无需修改代码：

```yaml
  - name: shipping_query
    trigger_keywords: [物流, 快递, 到哪了, 发货]
    confidence_threshold: 0.6
    kb_topic: shipping_knowledge
    escalation: false
```

### 知识库扩展 (data/knowledge_base.json)

```json
{
  "shipping_knowledge": {
    "description": "物流查询知识库",
    "entries": [
      {
        "id": "SH-001",
        "keywords": ["物流", "发货", "快递"],
        "title": "发货时间",
        "content": "下单后24小时内发货，快递一般3-5天送达。"
      }
    ]
  }
}
```

---

## 🔧 接入真实LLM

当前Demo使用规则模拟回复。接入真实LLM（如MiniMax）的示例：

```python
# reply_agent.py 中的 _generate_reply 方法
async def _generate_with_llm(self, system_prompt, user_message, kb_context):
    from openai import OpenAI
    
    client = OpenAI(api_key="your-api-key", base_url="https://api.minimax.io")
    
    response = client.chat.completions.create(
        model="MiniMax-Text-01",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"{kb_context}\n\n用户问题: {user_message}"}
        ]
    )
    
    return response.choices[0].message.content
```

---

## 📈 数据统计

反馈数据存储在 `data/feedback.db`，可用SQL查询：

```bash
sqlite3 data/feedback.db

-- 查看所有反馈
SELECT * FROM feedback;

-- 按意图统计
SELECT intent, COUNT(*) as count, AVG(rating) as avg_rating 
FROM feedback 
WHERE rating IS NOT NULL 
GROUP BY intent;

-- 最近10条
SELECT session_id, user_message, intent, rating, created_at 
FROM feedback 
ORDER BY created_at DESC 
LIMIT 10;
```

---

## 🌐 部署指南

### 本地部署

```bash
# 克隆项目
git clone https://github.com/V1MultiAgent/v1-multiagent.git
cd v1-multiagent

# 进入Demo目录
cd examples/customer_service_demo

# 安装依赖
pip install pyyaml

# 运行
python main.py
```

### Docker 部署

```dockerfile
FROM python:3.10-slim

WORKDIR /app
COPY . /app

RUN pip install pyyaml

CMD ["python", "main.py"]
```

### API 服务化

将Demo封装为HTTP服务：

```python
# server.py
from fastapi import FastAPI
from workflow.customer_service import CustomerServiceWorkflow

app = FastAPI()
workflow = CustomerServiceWorkflow()

@app.post("/chat")
async def chat(message: str):
    result = await workflow.handle(message)
    return {"reply": result["reply"], "intent": result["intent"]}
```

---

## 🔮 扩展方向

| 功能 | 说明 | 优先级 |
|------|------|--------|
| 多轮对话 | 保持对话上下文 | 高 |
| 真实LLM接入 | MiniMax/OpenAI | 高 |
| 飞书集成 | 消息推送 | 中 |
| 向量检索 | 语义匹配 | 中 |
| 意图学习 | 从反馈中学习 | 低 |

---

## 📚 相关文档

- [V1-MultiAgent 框架主仓库](https://github.com/V1MultiAgent/v1-multiagent)
- [智能客服商业场景Demo](https://github.com/V1MultiAgent/v1-multiagent/tree/master/examples/customer_service_demo)

---

## 📄 许可证

MIT License - 详见项目根目录 [LICENSE](../LICENSE)

---

**整理时间**: 2026-03-30  
**维护者**: Alex (CTO) | V1MultiAgent Team