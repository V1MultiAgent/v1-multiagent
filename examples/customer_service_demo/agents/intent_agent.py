#!/usr/bin/env python3
"""
IntentAgent - 意图识别Agent
负责判断用户意图（退款/查询/投诉/咨询）
"""
import json
import yaml
from typing import Dict, List

class IntentAgent:
    def __init__(self, config_path="config/intents.yaml"):
        self.name = "IntentAgent"
        self.intents = self._load_intents(config_path)
    
    def _load_intents(self, config_path: str) -> List[Dict]:
        """加载意图配置"""
        try:
            with open(config_path, encoding="utf-8") as f:
                data = yaml.safe_load(f)
            return data["intents"]
        except Exception as e:
            print(f"⚠️ 加载配置失败: {e}")
            return []
    
    async def analyze(self, user_message: str) -> Dict:
        """
        分析用户消息，返回意图和置信度
        使用规则匹配 + 关键词触发
        """
        user_message_lower = user_message.lower()
        
        # 关键词匹配
        intent_scores = []
        for intent in self.intents:
            score = 0
            matched_keywords = []
            for kw in intent.get("trigger_keywords", []):
                if kw in user_message:
                    score += 1
                    matched_keywords.append(kw)
            
            if score > 0:
                confidence = min(0.5 + (score * 0.15), 1.0)
                intent_scores.append({
                    "intent": intent["name"],
                    "confidence": confidence,
                    "keywords": matched_keywords,
                    "escalation": intent.get("escalation", False),
                    "kb_topic": intent.get("kb_topic")
                })
        
        # 返回最佳匹配
        if intent_scores:
            intent_scores.sort(key=lambda x: x["confidence"], reverse=True)
            best = intent_scores[0]
            return {
                "intent": best["intent"],
                "confidence": best["confidence"],
                "matched_keywords": best["keywords"],
                "escalation": best["escalation"],
                "kb_topic": best["kb_topic"],
                "reason": f"匹配关键词: {', '.join(best['keywords'])}"
            }
        
        # 默认闲聊
        return {
            "intent": "chitchat",
            "confidence": 0.5,
            "matched_keywords": [],
            "escalation": False,
            "kb_topic": None,
            "reason": "未匹配到具体意图，默认为闲聊"
        }
    
    def get_kb_topic(self, intent: str) -> str:
        """获取意图对应的知识库主题"""
        for intent_cfg in self.intents:
            if intent_cfg["name"] == intent:
                return intent_cfg.get("kb_topic")
        return None
    
    def is_escalation(self, intent: str) -> bool:
        """判断是否需要人工介入"""
        for intent_cfg in self.intents:
            if intent_cfg["name"] == intent:
                return intent_cfg.get("escalation", False)
        return False

# 测试
if __name__ == "__main__":
    import asyncio
    import os
    
    async def test():
        # 确保在正确目录
        os.chdir("/root/.openclaw/workspace/agents/alex/workspace/v1-demo-business")
        
        ia = IntentAgent()
        
        test_cases = [
            "我想退款，订单号是123456",
            "你们的产品的功能有哪些？",
            "太差了，产品完全不能用，垃圾产品",
            "你好，在吗？"
        ]
        
        for msg in test_cases:
            print(f"\n【输入】{msg}")
            result = await ia.analyze(msg)
            print(f"【意图】{result['intent']} (置信度: {result['confidence']:.2f})")
            print(f"【原因】{result['reason']}")
            print(f"【知识库】{result['kb_topic']}")
            print(f"【需人工】{'是' if result['escalation'] else '否'}")
    
    asyncio.run(test())