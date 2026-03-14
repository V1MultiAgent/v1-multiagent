"""
记忆系统模块
支持短期记忆、长期记忆、向量存储、记忆检索
"""

import asyncio
import json
import time
from typing import Any, Dict, List, Optional, Callable
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from collections import deque
import hashlib


class MemoryType(Enum):
    """记忆类型"""
    EPISODIC = "episodic"    # 情景记忆 - 具体事件
    SEMANTIC = "semantic"    # 语义记忆 - 知识概念
    PROCEDURAL = "procedural" # 程序记忆 - 技能流程
    WORKING = "working"      # 工作记忆 - 短期缓存


class MemoryImportance(Enum):
    """记忆重要性"""
    LOW = 1
    NORMAL = 2
    HIGH = 3
    CRITICAL = 4


@dataclass
class Memory:
    """记忆单元"""
    id: str
    type: MemoryType
    content: Any
    importance: MemoryImportance = MemoryImportance.NORMAL
    tags: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)
    created_at: datetime = field(default_factory=datetime.now)
    accessed_at: datetime = field(default_factory=datetime.now)
    access_count: int = 0
    decay_score: float = 1.0  # 衰减分数
    
    def access(self):
        """访问记忆"""
        self.accessed_at = datetime.now()
        self.access_count += 1
        self.decay_score = min(1.0, self.decay_score + 0.1)
        
    def should_decay(self, threshold: float = 0.3) -> bool:
        """是否应该衰减"""
        return self.decay_score < threshold


class WorkingMemory:
    """工作记忆 - 短期记忆缓存"""
    
    def __init__(self, max_size: int = 10):
        self.max_size = max_size
        self._memory: deque = deque(maxlen=max_size)
        self._index: Dict[str, Memory] = {}
        
    def push(self, memory: Memory):
        """推入记忆"""
        self._memory.append(memory)
        if memory.id in self._index:
            del self._index[memory.id]
        self._index[memory.id] = memory
        
    def get(self, memory_id: str) -> Optional[Memory]:
        """获取记忆"""
        if memory_id in self._index:
            mem = self._index[memory_id]
            mem.access()
            return mem
        return None
    
    def get_recent(self, n: int = 5) -> List[Memory]:
        """获取最近 N 条记忆"""
        return list(self._memory)[-n:]
    
    def search(self, query: str) -> List[Memory]:
        """简单关键词搜索"""
        results = []
        query_lower = query.lower()
        for mem in reversed(self._memory):
            if query_lower in str(mem.content).lower():
                results.append(mem)
        return results[:5]
    
    def clear(self):
        """清空工作记忆"""
        self._memory.clear()
        self._index.clear()
        
    def __len__(self):
        return len(self._memory)


class SemanticMemory:
    """语义记忆 - 知识图谱式存储"""
    
    def __init__(self):
        self._entities: Dict[str, Dict] = {}
        self._relations: List[Dict] = []
        
    def add_entity(self, entity_id: str, data: Dict, entity_type: str = "concept"):
        """添加实体"""
        self._entities[entity_id] = {
            "id": entity_id,
            "type": entity_type,
            "data": data,
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat()
        }
        
    def update_entity(self, entity_id: str, data: Dict):
        """更新实体"""
        if entity_id in self._entities:
            self._entities[entity_id]["data"].update(data)
            self._entities[entity_id]["updated_at"] = datetime.now().isoformat()
            
    def get_entity(self, entity_id: str) -> Optional[Dict]:
        """获取实体"""
        return self._entities.get(entity_id)
    
    def add_relation(self, from_id: str, to_id: str, relation_type: str, weight: float = 1.0):
        """添加关系"""
        self._relations.append({
            "from": from_id,
            "to": to_id,
            "type": relation_type,
            "weight": weight
        })
        
    def find_related(self, entity_id: str, relation_type: Optional[str] = None) -> List[Dict]:
        """查找相关实体"""
        results = []
        for rel in self._relations:
            if rel["from"] == entity_id and (relation_type is None or rel["type"] == relation_type):
                results.append(rel)
            elif rel["to"] == entity_id and (relation_type is None or rel["type"] == relation_type):
                results.append(rel)
        return results
    
    def query(self, filters: Dict) -> List[Dict]:
        """查询实体"""
        results = []
        for entity in self._entities.values():
            match = True
            for key, value in filters.items():
                if key in entity.get("data", {}):
                    if entity["data"][key] != value:
                        match = False
                        break
            if match:
                results.append(entity)
        return results


class EpisodicMemory:
    """情景记忆 - 事件序列存储"""
    
    def __init__(self, max_size: int = 1000):
        self.max_size = max_size
        self._episodes: deque = deque(maxlen=max_size)
        
    def add_episode(self, episode: Dict):
        """添加事件"""
        self._episodes.append({
            "id": hashlib.md5(str(time.time()).encode()).hexdigest()[:8],
            "data": episode,
            "timestamp": datetime.now().isoformat(),
            "importance": MemoryImportance.NORMAL.value
        })
        
    def get_recent(self, n: int = 10) -> List[Dict]:
        """获取最近事件"""
        return list(self._episodes)[-n:]
    
    def get_by_timerange(self, start: datetime, end: datetime) -> List[Dict]:
        """按时间范围查询"""
        results = []
        for ep in self._episodes:
            ts = datetime.fromisoformat(ep["timestamp"])
            if start <= ts <= end:
                results.append(ep)
        return results
    
    def search(self, keywords: List[str]) -> List[Dict]:
        """关键词搜索"""
        results = []
        for ep in reversed(self._episodes):
            content = json.dumps(ep["data"]).lower()
            if any(kw.lower() in content for kw in keywords):
                results.append(ep)
        return results[:20]


class ProceduralMemory:
    """程序记忆 - 技能/流程存储"""
    
    def __init__(self):
        self._procedures: Dict[str, Dict] = {}
        
    def register(self, name: str, steps: List[Dict], metadata: Optional[Dict] = None):
        """注册程序"""
        self._procedures[name] = {
            "name": name,
            "steps": steps,
            "metadata": metadata or {},
            "created_at": datetime.now().isoformat(),
            "usage_count": 0
        }
        
    def get(self, name: str) -> Optional[Dict]:
        """获取程序"""
        if name in self._procedures:
            self._procedures[name]["usage_count"] += 1
        return self._procedures.get(name)
    
    def list_all(self) -> List[str]:
        """列出所有程序"""
        return list(self._procedures.keys())


class VectorStore:
    """向量存储 (简化版 - 实际项目可对接 FAISS/Milvus)"""
    
    def __init__(self, dimension: int = 768):
        self.dimension = dimension
        self._vectors: Dict[str, List[float]] = {}
        self._metadata: Dict[str, Dict] = {}
        
    def add(self, id: str, vector: List[float], metadata: Optional[Dict] = None):
        """添加向量"""
        self._vectors[id] = vector
        self._metadata[id] = metadata or {}
        
    def search(self, query_vector: List[float], top_k: int = 5) -> List[Dict]:
        """向量相似度搜索 (余弦相似度简化版)"""
        results = []
        for id, vec in self._vectors.items():
            similarity = self._cosine_similarity(query_vector, vec)
            results.append({"id": id, "score": similarity, "metadata": self._metadata[id]})
        results.sort(key=lambda x: x["score"], reverse=True)
        return results[:top_k]
    
    def _cosine_similarity(self, a: List[float], b: List[float]) -> float:
        """计算余弦相似度"""
        dot_product = sum(x * y for x, y in zip(a, b))
        norm_a = sum(x * x for x in a) ** 0.5
        norm_b = sum(x * x for x in b) ** 0.5
        if norm_a == 0 or norm_b == 0:
            return 0.0
        return dot_product / (norm_a * norm_b)
    
    def delete(self, id: str):
        """删除向量"""
        self._vectors.pop(id, None)
        self._metadata.pop(id, None)


class MemorySystem:
    """统一记忆系统"""
    
    def __init__(self):
        self.working = WorkingMemory()
        self.semantic = SemanticMemory()
        self.episodic = EpisodicMemory()
        self.procedural = ProceduralMemory()
        self.vector_store = VectorStore()
        
    async def remember(self, content: Any, memory_type: MemoryType, importance: MemoryImportance = MemoryImportance.NORMAL, tags: Optional[List[str]] = None, metadata: Optional[Dict] = None):
        """记忆存储"""
        memory = Memory(
            id=hashlib.md5(str(time.time()).encode()).hexdigest()[:8],
            type=memory_type,
            content=content,
            importance=importance,
            tags=tags or [],
            metadata=metadata or {}
        )
        
        # 根据类型分发存储
        if memory_type == MemoryType.WORKING:
            self.working.push(memory)
        elif memory_type == MemoryType.SEMANTIC:
            self.semantic.add_entity(memory.id, {"content": content, **metadata or {}})
        elif memory_type == MemoryType.EPISODIC:
            self.episodic.add_episode({"content": content, **metadata or {}})
        elif memory_type == MemoryType.PROCEDURAL:
            self.procedural.register(memory.id, content if isinstance(content, list) else [content])
            
        return memory
    
    async def recall(self, query: str, memory_type: Optional[MemoryType] = None) -> List[Memory]:
        """记忆检索"""
        if memory_type == MemoryType.WORKING:
            return self.working.search(query)
        elif memory_type == MemoryType.EPISODIC:
            return self.episodic.search([query])
        # 其他类型略
        return []
    
    def get_context(self, max_items: int = 5) -> Dict:
        """获取当前上下文"""
        return {
            "working_memory": [
                {"id": m.id, "content": m.content[:100] if isinstance(m.content, str) else str(m.content)[:100]}
                for m in self.working.get_recent(max_items)
            ],
            "recent_episodes": self.episodic.get_recent(max_items),
            "procedures": self.procedural.list_all()[:5]
        }
