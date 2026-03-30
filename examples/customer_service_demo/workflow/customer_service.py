#!/usr/bin/env python3
"""
CustomerServiceWorkflow - 智能客服全流程编排
协调5个Agent完成整个客服流程
"""
import uuid
import asyncio
import sys
import os

# 添加当前目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agents.user_agent import UserAgent
from agents.intent_agent import IntentAgent
from agents.kb_agent import KBAgent
from agents.reply_agent import ReplyAgent
from agents.feedback_agent import FeedbackAgent


class CustomerServiceWorkflow:
    def __init__(self):
        print("🔧 初始化智能客服工作流...")
        self.user_agent = UserAgent()
        self.intent_agent = IntentAgent()
        self.kb_agent = KBAgent()
        self.reply_agent = ReplyAgent()
        self.feedback_agent = FeedbackAgent()
        print("✅ 5个Agent已就绪\n")
    
    async def handle(self, user_message: str, session_id: str = None) -> dict:
        """
        处理用户消息，返回完整结果
        """
        session_id = session_id or str(uuid.uuid4())
        
        print(f"📥 收到消息: {user_message}")
        print("-" * 50)
        
        # Step 1: 意图识别
        print("🔍 [Agent 1/5] IntentAgent - 意图识别中...")
        intent_result = await self.intent_agent.analyze(user_message)
        print(f"   → 意图: {intent_result['intent']} (置信度: {intent_result['confidence']:.2f})")
        print(f"   → 原因: {intent_result['reason']}")
        
        # Step 2: 知识库查询
        topic = intent_result.get("kb_topic")
        kb_results = []
        if topic:
            print(f"\n📚 [Agent 2/5] KBAgent - 查询知识库 [{topic}]")
            kb_results = await self.kb_agent.search(topic, user_message)
            print(f"   → 找到 {len(kb_results)} 条相关内容")
            for r in kb_results:
                print(f"      - {r['title']}")
        else:
            print(f"\n📚 [Agent 2/5] KBAgent - 无需查询知识库")
        
        # Step 3: 回复生成
        print(f"\n✍️  [Agent 3/5] ReplyAgent - 生成回复中...")
        reply = await self.reply_agent.generate(
            user_message, kb_results, 
            intent_result["intent"], session_id
        )
        print(f"   → 回复生成完成")
        
        # Step 4: 反馈记录（自动）
        print(f"\n💾 [Agent 4/5] FeedbackAgent - 记录交互...")
        self.feedback_agent.record(
            session_id=session_id,
            user_message=user_message,
            intent=intent_result["intent"],
            reply=reply
        )
        
        # Step 5: 返回结果（UserAgent）
        print(f"\n📤 [Agent 5/5] UserAgent - 返回结果")
        
        result = {
            "session_id": session_id,
            "intent": intent_result["intent"],
            "confidence": intent_result["confidence"],
            "kb_hits": len(kb_results),
            "reply": reply,
            "escalation": intent_result["escalation"]
        }
        
        print("-" * 50)
        print(f"【最终回复】{reply}")
        if result["escalation"]:
            print("⚠️ 标记: 需要人工介入")
        print()
        
        return result
    
    async def run_demo(self):
        """运行演示流程"""
        print("\n" + "=" * 60)
        print("🚀 V1-MultiAgent 智能客服 Demo - 5个Agent全流程")
        print("=" * 60 + "\n")
        
        test_cases = [
            ("我想退款，订单号是123456", "session-001"),
            ("你们的产品的功能有哪些？", "session-002"),
            ("太差了，产品完全不能用，垃圾产品", "session-003"),
            ("你好，在吗？", "session-004"),
            ("价格多少钱？", "session-005"),
        ]
        
        results = []
        for i, (msg, sid) in enumerate(test_cases, 1):
            print(f"\n{'='*60}")
            print(f"测试 {i}/5")
            print("=" * 60)
            result = await self.handle(msg, sid)
            results.append(result)
        
        # 统计
        print("\n" + "=" * 60)
        print("📊 反馈统计")
        print("=" * 60)
        stats = self.feedback_agent.get_stats()
        for intent, data in stats.items():
            print(f"  {intent}: {data['count']}次, 平均评分: {data['avg_rating']:.1f}")
        
        print("\n✅ Demo 完成!")
        return results


if __name__ == "__main__":
    # 确保在正确目录
    os.chdir("/root/.openclaw/workspace/agents/alex/workspace/v1-demo-business")
    
    # 运行Demo
    workflow = CustomerServiceWorkflow()
    asyncio.run(workflow.run_demo())