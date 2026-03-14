"""
Agent 通信模块
支持 Agent 间的同步/异步通信、消息队列、RPC 调用
"""

import asyncio
import json
from typing import Any, Dict, Optional, Callable
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum

from . import Message, MessageType, MessageBus, Agent


class Protocol(Enum):
    """通信协议"""
    SYNC = "sync"
    ASYNC = "async"
    STREAM = "stream"
    RPC = "rpc"


class Priority(Enum):
    """消息优先级"""
    LOW = 0
    NORMAL = 1
    HIGH = 2
    URGENT = 3


@dataclass
class Envelope:
    """消息信封"""
    message: Message
    priority: Priority = Priority.NORMAL
    retry: int = 0
    max_retries: int = 3
    timeout: float = 30.0
    
    
class AgentRegistry:
    """Agent 注册中心"""
    
    def __init__(self):
        self._agents: Dict[str, Agent] = {}
        self._metadata: Dict[str, Dict[str, Any]] = {}
        
    def register(self, agent: Agent, metadata: Optional[Dict] = None):
        """注册 Agent"""
        self._agents[agent.name] = agent
        self._metadata[agent.name] = metadata or {}
        
    def unregister(self, name: str):
        """注销 Agent"""
        self._agents.pop(name, None)
        self._metadata.pop(name, None)
        
    def get(self, name: str) -> Optional[Agent]:
        """获取 Agent"""
        return self._agents.get(name)
    
    def list_agents(self) -> list:
        """列出所有 Agent"""
        return list(self._agents.keys())
    
    def find_by_capability(self, capability: str) -> list:
        """按能力查找 Agent"""
        return [
            name for name, meta in self._metadata.items()
            if capability in meta.get("capabilities", [])
        ]


class CommunicationChannel:
    """通信通道"""
    
    def __init__(self, bus: MessageBus, registry: AgentRegistry):
        self.bus = bus
        self.registry = registry
        self._pending: Dict[str, asyncio.Future] = {}
        
    async def send_and_wait(
        self, 
        sender: str, 
        receiver: str, 
        content: Any,
        timeout: float = 30.0
    ) -> Message:
        """发送并等待响应 (RPC 模式)"""
        msg = Message(
            type=MessageType.REQUEST,
            sender=sender,
            receiver=receiver,
            content=content,
            metadata={"protocol": Protocol.RPC.value}
        )
        
        future = asyncio.Future()
        self._pending[msg.id] = future
        
        await self.bus.publish(msg)
        
        try:
            return await asyncio.wait_for(future, timeout=timeout)
        except asyncio.TimeoutError:
            self._pending.pop(msg.id, None)
            raise TimeoutError(f"Request to {receiver} timed out")
        finally:
            self._pending.pop(msg.id, None)
            
    def reply(self, original_msg: Message, content: Any):
        """回复消息"""
        response = Message(
            type=MessageType.RESPONSE,
            sender=original_msg.receiver,
            receiver=original_msg.sender,
            content=content,
            reply_to=original_msg.id
        )
        asyncio.create_task(self.bus.publish(response))
        
    async def handle_response(self, message: Message):
        """处理响应"""
        if message.reply_to and message.reply_to in self._pending:
            future = self._pending[message.reply_to]
            if not future.done():
                future.set_result(message)


class StreamChannel:
    """流式通信通道"""
    
    def __init__(self, bus: MessageBus):
        self.bus = bus
        self._streams: Dict[str, asyncio.Queue] = {}
        
    async def create_stream(self, stream_id: str) -> asyncio.Queue:
        """创建流"""
        queue = asyncio.Queue()
        self._streams[stream_id] = queue
        return queue
    
    async def send_chunk(self, stream_id: str, chunk: Any):
        """发送数据块"""
        if stream_id in self._streams:
            await self._streams[stream_id].put({"type": "chunk", "data": chunk})
            
    async def close_stream(self, stream_id: str):
        """关闭流"""
        if stream_id in self._streams:
            await self._streams[stream_id].put({"type": "close"})
            del self._streams[stream_id]
            
    async def consume(self, stream_id: str):
        """消费流"""
        if stream_id in self._streams:
            while True:
                item = await self._streams[stream_id].get()
                if item.get("type") == "close":
                    break
                yield item.get("data")


class AgentNetwork:
    """Agent 网络 - 高级通信抽象"""
    
    def __init__(self):
        self.bus = MessageBus()
        self.registry = AgentRegistry()
        self.channel = CommunicationChannel(self.bus, self.registry)
        self.stream = StreamChannel(self.bus)
        
    def add_agent(self, agent: Agent, capabilities: Optional[list] = None):
        """添加 Agent 到网络"""
        self.registry.register(agent, {"capabilities": capabilities or []})
        self.bus.subscribe(agent.name, agent.process)
        
    async def call(self, caller: str, callee: str, payload: Any, timeout: float = 30.0) -> Message:
        """RPC 调用"""
        return await self.channel.send_and_wait(caller, callee, payload, timeout)
    
    async def broadcast(self, sender: str, payload: Any):
        """广播"""
        msg = Message(
            type=MessageType.BROADCAST,
            sender=sender,
            content=payload
        )
        await self.bus.publish(msg)
        
    async def start(self):
        """启动网络"""
        asyncio.create_task(self.bus.start())
        
    def stop(self):
        """停止网络"""
        self.bus.stop()
