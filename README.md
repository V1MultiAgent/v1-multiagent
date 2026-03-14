# V1-MultiAgent 多Agent协作框架

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10+-blue.svg" alt="Python">
  <img src="https://img.shields.io/badge/Version-1.0.0-green.svg" alt="Version">
  <img src="https://img.shields.io/badge/License-MIT-yellow.svg" alt="License">
</p>

V1-MultiAgent 是一个轻量级的多 Agent 协作框架，支持 Agent 通信、DAG 任务编排和记忆系统。

## ✨ 特性

- **🤖 Agent 通信**: 支持同步/异步消息传递、RPC 调用、广播
- **📊 DAG 编排**: 任务依赖管理、并行执行、智能重试
- **🧠 记忆系统**: 短期/长期记忆、向量检索、情景/语义/程序记忆
- **🔌 可扩展**: 模块化设计，易于扩展

## 📦 安装

```bash
pip install v1-multiagent
```

## 🚀 快速开始

### Agent 通信

```python
import asyncio
from v1_multiagent import Agent, AgentNetwork, Message

class MyAgent(Agent):
    async def process(self, message):
        return Message(
            sender=self.name,
            receiver=message.sender,
            content=f"处理: {message.content}"
        )

async def main():
    network = AgentNetwork()
    agent = MyAgent("assistant", network.bus)
    network.add_agent(agent)
    await network.start()
    
    # RPC 调用
    response = await network.call("client", "assistant", "Hello")
    print(response.content)
```

### DAG 任务编排

```python
from v1_multiagent import WorkflowBuilder, DAGExecutor

async def task1(context): return {"data": [1, 2, 3]}
async def task2(context): return {"result": sum(context["results"]["task1"]["data"])}

workflow = (
    WorkflowBuilder("pipeline")
    .task("fetch", task1)
    .task("sum", task2)
    .build()
)

executor = DAGExecutor(max_parallel=2)
result = await executor.execute(workflow)
```

### 记忆系统

```python
from v1_multiagent import MemorySystem, MemoryType, MemoryImportance

memory = MemorySystem()

# 存储记忆
await memory.remember("用户问题", MemoryType.EPISODIC, MemoryImportance.HIGH)

# 检索记忆
results = await memory.recall("用户")
```

## 📁 项目结构

```
v1-multiagent/
├── core/              # 核心基础 (Agent, Message, MessageBus)
├── agents/            # Agent 通信模块
├── dag/               # DAG 任务编排
├── memory/            # 记忆系统
├── examples/          # 示例代码
└── README.md
```

## 🔧 技术栈

- Python 3.10+
- asyncio (异步编程)
- 向量存储 (可对接 FAISS/Milvus)

## 📄 许可证

MIT License

---

⭐ Star us on GitHub if you find this useful!
