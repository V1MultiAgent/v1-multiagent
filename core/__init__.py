"""
V1-MultiAgent 核心基础模块
提供 Agent 基类、消息总线、事件系统等基础能力
"""

import asyncio
import uuid
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Callable, Dict, List, Optional
from datetime import datetime


class MessageType(Enum):
    """消息类型枚举"""
    REQUEST = "request"
    RESPONSE = "response"
    BROADCAST = "broadcast"
    EVENT = "event"


@dataclass
class Message:
    """消息基类"""
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    type: MessageType = MessageType.REQUEST
    sender: str = ""
    receiver: str = ""
    content: Any = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    timestamp: datetime = field(default_factory=datetime.now)
    reply_to: Optional[str] = None


class Agent(ABC):
    """Agent 基类"""
    
    def __init__(self, name: str, bus: Optional['MessageBus'] = None):
        self.id = str(uuid.uuid4())[:8]
        self.name = name
        self.bus = bus
        self._handlers: Dict[str, Callable] = {}
        self._state: Dict[str, Any] = {}
        
    @abstractmethod
    async def process(self, message: Message) -> Message:
        """处理消息"""
        pass
    
    async def send(self, receiver: str, content: Any, msg_type: MessageType = MessageType.REQUEST) -> Message:
        """发送消息"""
        msg = Message(
            type=msg_type,
            sender=self.name,
            receiver=receiver,
            content=content
        )
        if self.bus:
            await self.bus.publish(msg)
        return msg
    
    async def broadcast(self, content: Any) -> Message:
        """广播消息"""
        return await self.send("", content, MessageType.BROADCAST)
    
    def handle(self, event_type: str):
        """注册事件处理器"""
        def decorator(func):
            self._handlers[event_type] = func
            return func
        return decorator
    
    async def emit(self, event_type: str, data: Any):
        """触发事件"""
        if event_type in self._handlers:
            await self._handlers[event_type](data)


class MessageBus:
    """消息总线"""
    
    def __init__(self):
        self._subscribers: Dict[str, List[Callable]] = {}
        self._queue: asyncio.Queue = asyncio.Queue()
        self._running = False
        
    def subscribe(self, agent_name: str, handler: Callable):
        """订阅消息"""
        if agent_name not in self._subscribers:
            self._subscribers[agent_name] = []
        self._subscribers[agent_name].append(handler)
        
    def unsubscribe(self, agent_name: str):
        """取消订阅"""
        self._subscribers.pop(agent_name, None)
        
    async def publish(self, message: Message):
        """发布消息"""
        await self._queue.put(message)
        
    async def start(self):
        """启动消息处理循环"""
        self._running = True
        while self._running:
            msg = await self._queue.get()
            await self._dispatch(msg)
            
    def stop(self):
        """停止消息处理"""
        self._running = False
        
    async def _dispatch(self, message: Message):
        """分发消息"""
        if message.receiver and message.receiver in self._subscribers:
            for handler in self._subscribers[message.receiver]:
                asyncio.create_task(handler(message))
        elif message.type == MessageType.BROADCAST:
            for handlers in self._subscribers.values():
                for handler in handlers:
                    asyncio.create_task(handler(message))


class EventEmitter:
    """事件发射器"""
    
    def __init__(self):
        self._events: Dict[str, List[Callable]] = {}
        
    def on(self, event: str, handler: Callable):
        """注册事件监听"""
        if event not in self._events:
            self._events[event] = []
        self._events[event].append(handler)
        
    def off(self, event: str, handler: Callable = None):
        """移除事件监听"""
        if handler:
            self._events[event] = [h for h in self._events.get(event, []) if h != handler]
        else:
            self._events.pop(event, None)
            
    async def emit(self, event: str, *args, **kwargs):
        """发射事件"""
        for handler in self._events.get(event, []):
            if asyncio.iscoroutinefunction(handler):
                await handler(*args, **kwargs)
            else:
                handler(*args, **kwargs)
