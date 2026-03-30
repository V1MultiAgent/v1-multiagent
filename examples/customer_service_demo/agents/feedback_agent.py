#!/usr/bin/env python3
"""
FeedbackAgent - 满意度记录Agent
记录用户评价，更新知识库权重
"""
import sqlite3
import uuid
from datetime import datetime
from typing import Dict, List

class FeedbackAgent:
    def __init__(self, db_path="data/feedback.db"):
        self.name = "FeedbackAgent"
        self.db_path = db_path
        self._init_db()
    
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
        
        # 创建统计表
        conn.execute("""
            CREATE TABLE IF NOT EXISTS feedback_stats (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                intent TEXT,
                total_count INTEGER DEFAULT 0,
                avg_rating REAL DEFAULT 0,
                updated_at TEXT
            )
        """)
        conn.commit()
        conn.close()
    
    def record(self, session_id: str, user_message: str, intent: str,
               reply: str, rating: int = None, feedback_text: str = None):
        """记录单条反馈"""
        conn = sqlite3.connect(self.db_path)
        conn.execute("""
            INSERT INTO feedback 
            (session_id, user_message, intent, reply, rating, feedback_text, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (session_id, user_message, intent, reply, rating, feedback_text,
              datetime.now().isoformat()))
        conn.commit()
        conn.close()
        
        print(f"✅ 反馈已记录: session={session_id[:8]}..., intent={intent}, rating={rating}")
    
    def record_async(self, session_id: str, user_message: str, intent: str,
                    reply: str, rating: int = None, feedback_text: str = None):
        """异步记录（不阻塞主流程）"""
        # 实际实现中可以用线程池或队列
        self.record(session_id, user_message, intent, reply, rating, feedback_text)
    
    def get_stats(self, intent: str = None) -> Dict:
        """获取反馈统计"""
        conn = sqlite3.connect(self.db_path)
        
        if intent:
            cursor = conn.execute("""
                SELECT intent, COUNT(*) as count, AVG(CAST(rating AS REAL)) as avg_rating
                FROM feedback 
                WHERE intent = ? AND rating IS NOT NULL
                GROUP BY intent
            """, (intent,))
        else:
            cursor = conn.execute("""
                SELECT intent, COUNT(*) as count, AVG(CAST(rating AS REAL)) as avg_rating
                FROM feedback 
                WHERE rating IS NOT NULL
                GROUP BY intent
            """)
        
        stats = {}
        for row in cursor:
            stats[row[0]] = {
                "count": row[1],
                "avg_rating": round(row[2], 2) if row[2] else 0
            }
        
        conn.close()
        return stats
    
    def get_recent(self, limit: int = 10) -> List[Dict]:
        """获取最近反馈"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.execute("""
            SELECT session_id, user_message, intent, rating, created_at
            FROM feedback
            ORDER BY created_at DESC
            LIMIT ?
        """, (limit,))
        
        results = []
        for row in cursor:
            results.append({
                "session_id": row[0],
                "user_message": row[1],
                "intent": row[2],
                "rating": row[3],
                "created_at": row[4]
            })
        
        conn.close()
        return results
    
    def update_weight(self, kb_entry_id: str, weight_delta: float):
        """更新知识库权重（好评+权重，差评-权重）"""
        # 简化实现：实际需要更新知识库
        print(f"📊 知识库权重更新: {kb_entry_id} {weight_delta:+.2f}")

# 测试
if __name__ == "__main__":
    import os
    os.chdir("/root/.openclaw/workspace/agents/alex/workspace/v1-demo-business")
    
    fa = FeedbackAgent()
    
    # 记录测试反馈
    fa.record("test-session-001", "我想退款", "refund", "退款处理中", 5, "满意")
    fa.record("test-session-002", "太差了", "complaint", "已升级", 1, "不满")
    
    # 获取统计
    stats = fa.get_stats()
    print(f"\n【反馈统计】{stats}")
    
    # 最近反馈
    recent = fa.get_recent()
    print(f"\n【最近反馈】{recent}")