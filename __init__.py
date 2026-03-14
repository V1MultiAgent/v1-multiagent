"""
V1-MultiAgent - 多Agent协作框架
支持 Agent 通信、DAG 任务编排、记忆系统
"""

from .core import Agent, Message, MessageType, MessageBus, EventEmitter
from .agents.communication import AgentNetwork, AgentRegistry, CommunicationChannel
from .dag.orchestrator import DAG, DAGExecutor, WorkflowBuilder, Task, TaskStatus
from .memory.system import MemorySystem, MemoryType, MemoryImportance

__version__ = "1.0.0"
__all__ = [
    # Core
    "Agent",
    "Message", 
    "MessageType",
    "MessageBus",
    "EventEmitter",
    # Communication
    "AgentNetwork",
    "AgentRegistry", 
    "CommunicationChannel",
    # DAG
    "DAG",
    "DAGExecutor",
    "WorkflowBuilder",
    "Task",
    "TaskStatus",
    # Memory
    "MemorySystem",
    "MemoryType",
    "MemoryImportance",
]
