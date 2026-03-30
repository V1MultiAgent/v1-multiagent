#!/usr/bin/env python3
"""
ReplyAgent - 回复生成Agent
整合KB结果，生成专业客服回复
"""
import json
import uuid
import sqlite3
from datetime import datetime
from typing import Dict, List

class ReplyAgent:
    def __init__(self):
        self.name = "ReplyAgent"
        self.db_path = "data/feedback.db"
        self._init_db()
        
        # 不同意图的系统提示词
        self.system_prompts = {
            "refund": """你是一个专业电商客服，名字叫小e。
要求：
1. 先表示理解客户的心情
2. 提供清晰的退款流程和时间
3. 结束时问"还有其他可以帮您的吗？" """,
            
            "product_query": """你是一个专业电商客服，名字叫小e。
要求：
1. 介绍产品时简洁专业
2. 突出产品核心价值
3. 如不确定的地方，建议客户联系人工客服
4. 结束时问"还有其他可以帮您的吗？" """,
            
            "complaint": """你是一个专业电商客服，名字叫小e。
要求：
1. 第一时间真诚道歉
2. 表示理解客户的感受
3. 说明会升级处理并承诺回电时间
4. 询问具体情况以便改进
5. 结束时问"还有其他可以帮您的吗？" """,
            
            "chitchat": """你是一个专业电商客服，名字叫小e。
要求：
1. 友好回应
2. 引导到服务相关话题
3. 结束时问"还有其他可以帮您的吗？" """
        }
    
    def _init_db(self):
        """初始化反馈数据库"""
        import os
        os.makedirs("data", exist_ok=True)
        
        conn = sqlite3.connect(self.db_path)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS feedback (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT,
                user_message TEXT,
                intent TEXT,
                reply TEXT,
                rating INTEGER,
                feedback_text TEXT,
                created_at TEXT
            )
        """)
        conn.commit()
        conn.close()
    
    async def generate(self, user_message: str, kb_results: List[Dict], 
                       intent: str, session_id: str = None) -> str:
        """
        生成回复
        """
        session_id = session_id or str(uuid.uuid4())
        
        # 获取系统提示词
        system_prompt = self.system_prompts.get(intent, self.system_prompts["chitchat"])
        
        # 构建上下文
        kb_context = ""
        if kb_results:
            kb_context = "\n参考知识库：\n"
            for r in kb_results:
                kb_context += f"- {r['title']}: {r['content']}\n"
        
        # 模拟LLM生成（简化版，实际会调用MiniMax API）
        return self._generate_reply(system_prompt, user_message, kb_context, intent)
    
    def _generate_reply(self, system_prompt: str, user_message: str, 
                       kb_context: str, intent: str) -> str:
        """基于规则生成回复（简化版，实际使用LLM）"""
        
        if intent == "refund":
            if "订单号" in user_message or "123456" in user_message:
                return "您好！我理解您希望退款的心情。订单123456的退款申请已提交，预计1-3个工作日内原路返回至您的支付账户。如有疑问，请随时联系。请问还有其他可以帮您的吗？"
            return "您好！我理解您希望退款的心情。我们支持7天无理由退款（商品需完好不影响二次销售）。请问您的订单号是多少？我来帮您查询处理。请问还有其他可以帮您的吗？"
        
        elif intent == "product_query":
            if "功能" in user_message or "有什么用" in user_message:
                return "您好！感谢您的咨询。我们的产品具备三大核心功能：\n1. AI智能客服 - 7×24小时秒级响应\n2. 智能推荐系统 - 提升转化率15-25%\n3. 数据分析看板 - 洞察业务决策\n\n如您想了解更多功能详情，欢迎联系我们的产品顾问。请问还有其他可以帮您的吗？"
            if "价格" in user_message or "多少钱" in user_message:
                return "您好！我们的产品价格如下：\n- 基础版：399元/月\n- 专业版：799元/月  \n- 企业版：1999元/月\n\n不同版本功能不同，企业版包含私有化部署和专属客服。请问您想了解哪个版本？请问还有其他可以帮您的吗？"
            return "您好！感谢您的咨询。您可以通过产品文档了解详细功能，或联系我们的产品顾问获取专业建议。请问还有其他可以帮您的吗？"
        
        elif intent == "complaint":
            return "非常抱歉给您带来不好的体验！我们已将您的反馈升级给专属客服团队，将在2小时内联系您。同时，我们真诚地希望了解具体问题，以便我们改进。请问可以详细描述一下情况吗？请问还有其他可以帮您的吗？"
        
        else:  # chitchat
            return "您好！我是智能客服小e，很高兴为您服务。请问有什么可以帮到您的？"
    
    def record_feedback(self, session_id: str, user_message: str, intent: str,
                       reply: str, rating: int = None, feedback_text: str = None):
        """记录反馈到数据库"""
        conn = sqlite3.connect(self.db_path)
        conn.execute("""
            INSERT INTO feedback 
            (session_id, user_message, intent, reply, rating, feedback_text, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (session_id, user_message, intent, reply, rating, feedback_text,
              datetime.now().isoformat()))
        conn.commit()
        conn.close()

# 测试
if __name__ == "__main__":
    import asyncio
    import os
    
    async def test():
        os.chdir("/root/.openclaw/workspace/agents/alex/workspace/v1-demo-business")
        
        ra = ReplyAgent()
        
        # 测试生成回复
        kb_results = [
            {"title": "7天无理由退款", "content": "自收到商品之日起7天内可申请退款"}
        ]
        
        reply = await ra.generate("我想退款", kb_results, "refund")
        print(f"【回复】{reply}")
        
        # 测试记录反馈
        ra.record_feedback("test-session", "我想退款", "refund", reply, 5, "满意")
        print("【反馈已记录】")
    
    asyncio.run(test())