#!/usr/bin/env python3
"""
KBAgent - 知识库查询Agent
从本地知识库检索相关知识条目
"""
import json
from typing import Dict, List

class KBAgent:
    def __init__(self, kb_path="data/knowledge_base.json"):
        self.name = "KBAgent"
        self.knowledge_base = self._load_kb(kb_path)
    
    def _load_kb(self, kb_path: str) -> Dict:
        """加载知识库"""
        try:
            with open(kb_path, encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            print(f"⚠️ 加载知识库失败: {e}")
            return {}
    
    async def search(self, topic: str, query: str, top_k: int = 3) -> List[Dict]:
        """
        搜索知识库，返回top_k条相关内容
        """
        if not topic or topic not in self.knowledge_base:
            return []
        
        topic_data = self.knowledge_base[topic]
        entries = topic_data.get("entries", [])
        
        # 关键词匹配
        results = []
        query_lower = query.lower()
        
        for item in entries:
            score = 0
            for kw in item.get("keywords", []):
                if kw in query:
                    score += 1
                # 也检查标题
                if kw in item.get("title", ""):
                    score += 0.5
            
            if score > 0:
                item_copy = item.copy()
                item_copy["score"] = score
                results.append(item_copy)
        
        # 按分数排序
        results.sort(key=lambda x: x["score"], reverse=True)
        
        return results[:top_k]
    
    def get_topics(self) -> List[str]:
        """获取所有知识库主题"""
        return list(self.knowledge_base.keys())

# 测试
if __name__ == "__main__":
    import asyncio
    import os
    
    async def test():
        os.chdir("/root/.openclaw/workspace/agents/alex/workspace/v1-demo-business")
        
        kb = KBAgent()
        print(f"【知识库主题】{kb.get_topics()}")
        
        # 测试搜索
        results = await kb.search("refund_policy", "我想退款")
        print(f"\n【搜索退款】找到 {len(results)} 条结果")
        for r in results:
            print(f"  - {r['title']}: {r['content'][:50]}...")
    
    asyncio.run(test())