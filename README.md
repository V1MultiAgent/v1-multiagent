# V1-MultiAgent 多Agent协作框架

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10+-blue.svg" alt="Python">
  <img src="https://img.shields.io/badge/Version-1.0.0-green.svg" alt="Version">
  <img src="https://img.shields.io/badge/License-MIT-yellow.svg" alt="License">
  <img src="https://img.shields.io/badge/AI-Agents-orange.svg" alt="AI Agents">
</p>

> 让多个AI Agent协同工作，就像指挥一个虚拟团队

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

### 场景：让AI Agent帮你完成复杂任务

想象一下，你需要让AI完成"查资料→分析→写报告"这个流程：

```python
import asyncio
from v1_multiagent import Agent, AgentNetwork, Message

class ResearchAgent(Agent):
    """研究Agent - 负责查资料"""
    async def process(self, message):
        content = message.content
        # 模拟查资料
        return Message(
            sender=self.name,
            receiver="analyzer", 
            content=f"查到的资料：{content}的相关信息..."
        )

class AnalyzerAgent(Agent):
    """分析Agent - 负责分析"""
    async def process(self, message):
        return Message(
            sender=self.name,
            receiver="writer",
            content=f"分析结论：{message.content[:50]}..."
        )

class WriterAgent(Agent):
    """写作Agent - 负责写报告"""
    async def process(self, message):
        return Message(
            sender=self.name,
            receiver="coordinator",
            content=f"# 分析报告\n\n{message.content}\n\n## 结论\n任务完成！"
        )

async def main():
    # 创建网络
    network = AgentNetwork()
    
    # 注册Agent
    network.add_agent(ResearchAgent("researcher", network.bus))
    network.add_agent(AnalyzerAgent("analyzer", network.bus))
    network.add_agent(WriterAgent("writer", network.bus))
    
    # 启动网络
    await network.start()
    
    # 发起任务
    response = await network.call(
        caller="coordinator",
        receiver="researcher",
        content="Python异步编程"
    )
    print(response.content)

asyncio.run(main())
```

### DAG 任务编排

处理有依赖关系的任务：

```python
import asyncio
from v1_multiagent import WorkflowBuilder, DAGExecutor

async def fetch_data(context):
    """任务1：获取数据"""
    await asyncio.sleep(1)
    return {"users": [{"id": 1, "name": "张三"}]}

async def process_data(context):
    """任务2：处理数据"""
    users = context["results"]["fetch_data"]["users"]
    return {"processed": len(users)}

async def save_data(context):
    """任务3：保存结果"""
    count = context["results"]["process_data"]["processed"]
    return {"saved": True, "count": count}

async def main():
    # 构建DAG
    workflow = (
        WorkflowBuilder("data_pipeline")
        .task("fetch_data", fetch_data)
        .task("process_data", process_data, depends_on=["fetch_data"])
        .task("save_data", save_data, depends_on=["process_data"])
        .build()
    )
    
    # 执行
    executor = DAGExecutor(max_parallel=3)
    result = await executor.execute(workflow)
    print(result)

asyncio.run(main())
```

### 记忆系统

让Agent记住上下文：

```python
import asyncio
from v1_multiagent import MemorySystem, MemoryType, MemoryImportance

async def main():
    memory = MemorySystem()
    
    # 记住重要信息
    await memory.remember(
        "用户喜欢Python",
        MemoryType.EPISODIC,  # 情景记忆
        MemoryImportance.HIGH
    )
    
    await memory.remember(
        "Python是一种高级语言",
        MemoryType.SEMANTIC,  # 语义记忆
        MemoryImportance.MEDIUM
    )
    
    # 检索相关记忆
    results = await memory.recall("用户")
    for r in results:
        print(r.content)

asyncio.run(main())
```

## 📁 项目结构

```
v1-multiagent/
├── v1_multiagent/
│   ├── __init__.py
│   ├── core/              # 核心基础 (Agent, Message, MessageBus)
│   ├── agents/            # Agent 通信模块
│   ├── dag/               # DAG 任务编排
│   ├── memory/            # 记忆系统
│   └── types.py           # 类型定义
├── examples/              # 示例代码
├── tests/                 # 测试用例
├── README.md
└── pyproject.toml
```

## 🔧 技术栈

- Python 3.10+
- asyncio (异步编程)
- 向量存储 (可对接 FAISS/Milvus/Chroma)

## 📄 许可证

MIT License

## 🌟 Star us!

如果这个项目对你有帮助，请给我们一个 Star！

[![Star History Chart](https://api.star-history.com/svg?repos=V1MultiAgent/v1-multiagent)](https://star-history.com/#V1MultiAgent/v1-multiagent)
