#!/usr/bin/env python3
"""
UserAgent - 对外接口Agent
负责接收用户消息，返回最终回复
"""
import json
from typing import Dict

class UserAgent:
    def __init__(self):
        self.name = "小e客服"
        self.welcome_msg = "您好！我是智能客服小e，请问有什么可以帮您？"
    
    async def receive(self, user_message: str) -> Dict:
        """接收用户消息"""
        return {
            "status": "received",
            "message": user_message,
            "agent": self.name
        }
    
    async def respond(self, reply: str, session_id: str = None) -> Dict:
        """返回回复给用户"""
        return {
            "status": "success",
            "reply": reply,
            "session_id": session_id,
            "agent": self.name
        }
    
    def get_welcome(self) -> str:
        """获取欢迎消息"""
        return self.welcome_msg

# 测试
if __name__ == "__main__":
    import asyncio
    
    async def test():
        ua = UserAgent()
        print(f"【系统】{ua.get_welcome()}")
        
        # 测试接收
        result = await ua.receive("我想退款")
        print(f"【接收】{result}")
        
        # 测试回复
        result = await ua.respond("您的退款申请已提交", "session-001")
        print(f"【回复】{result}")
    
    asyncio.run(test())