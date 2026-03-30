# 智能客服场景 Demo

基于 V1-MultiAgent 框架的完整智能客服系统演示。

## 🎯 场景说明

实现一个5个专业Agent协作的智能客服系统：
1. **IntentAgent** - 意图识别（退款/查询/投诉/咨询）
2. **KBAgent** - 知识库检索
3. **ReplyAgent** - 回复生成
4. **FeedbackAgent** - 反馈记录
5. **UserAgent** - 结果返回

## 📁 目录结构

```
customer_service_demo/
├── main.py              # 入口，运行5个测试案例
├── intents.yaml         # 意图配置
├── knowledge_base.json  # 知识库数据
├── agents/              # 5个Agent实现
│   ├── intent_agent.py
│   ├── kb_agent.py
│   ├── reply_agent.py
│   ├── feedback_agent.py
│   └── user_agent.py
└── workflow/
    └── customer_service.py  # 工作流编排
```

## 🚀 运行

```bash
cd examples/customer_service_demo
pip install pyyaml
python main.py
```

## 📊 测试案例

| 案例 | 用户消息 | 意图 |
|------|----------|------|
| 1 | 我想退款，订单号是123456 | refund |
| 2 | 你们的产品的功能有哪些？ | product_query |
| 3 | 太差了，产品完全不能用，垃圾产品 | complaint |
| 4 | 你好，在吗？ | chitchat |
| 5 | 价格多少钱？ | product_query |

## 🎨 输出示例

```
============================================================
V1-MultiAgent 商业场景Demo - 智能客服系统
============================================================
🔧 初始化智能客服工作流...
✅ 5个Agent已就绪

📥 收到消息: 我想退款，订单号是123456
--------------------------------------------------
🔍 [Agent 1/5] IntentAgent - 意图识别中...
   → 意图: refund (置信度: 0.65)
   → 原因: 匹配关键词: 退款

📚 [Agent 2/5] KBAgent - 查询知识库 [refund_policy]
   → 找到 3 条相关内容

✍️  [Agent 3/5] ReplyAgent - 生成回复中...
   → 回复生成完成

💾 [Agent 4/5] FeedbackAgent - 记录交互...

📤 [Agent 5/5] UserAgent - 返回结果
【最终回复】您好！我理解您希望退款的心情。订单123456的退款申请已提交...
```