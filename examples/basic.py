"""
V1-MultiAgent 示例代码
演示 Agent 通信、DAG 编排、记忆系统的基本用法
"""

import asyncio
from v1_multiagent import (
    Agent, Message, MessageType, MessageBus,
    AgentNetwork,
    DAG, DAGExecutor, WorkflowBuilder, Task, TaskStatus,
    MemorySystem, MemoryType, MemoryImportance
)


# ============== Agent 示例 ==============

class ResearchAgent(Agent):
    """研究 Agent"""
    
    async def process(self, message: Message) -> Message:
        print(f"[ResearchAgent] 收到消息: {message.content}")
        
        # 模拟研究工作
        result = f"研究完成: {message.content}"
        
        return Message(
            type=MessageType.RESPONSE,
            sender=self.name,
            receiver=message.sender,
            content=result
        )


class WriterAgent(Agent):
    """写作 Agent"""
    
    async def process(self, message: Message) -> Message:
        print(f"[WriterAgent] 收到消息: {message.content}")
        
        result = f"文章已生成: {message.content}"
        
        return Message(
            type=MessageType.RESPONSE,
            sender=self.name,
            receiver=message.sender,
            content=result
        )


async def agent_demo():
    """Agent 通信演示"""
    print("\n=== Agent 通信演示 ===")
    
    network = AgentNetwork()
    
    research_agent = ResearchAgent("researcher", network.bus)
    writer_agent = WriterAgent("writer", network.bus)
    
    network.add_agent(research_agent, capabilities=["research"])
    network.add_agent(writer_agent, capabilities=["writing"])
    
    await network.start()
    
    # RPC 调用
    response = await network.call("main", "researcher", "AI 发展趋势")
    print(f"响应: {response.content}")
    
    # 广播
    await network.broadcast("main", "有新任务发布")
    
    network.stop()


# ============== DAG 示例 ==============

async def task_fetch_data(context: dict) -> dict:
    """获取数据任务"""
    print("📥 获取数据中...")
    await asyncio.sleep(1)
    return {"data": [1, 2, 3, 4, 5]}


async def task_process_data(context: dict) -> dict:
    """处理数据任务"""
    print("⚙️ 处理数据中...")
    data = context["results"]["task1"]["data"]
    processed = [x * 2 for x in data]
    await asyncio.sleep(0.5)
    return {"processed": processed}


async def task_analyze(context: dict) -> dict:
    """分析任务"""
    print("📊 分析数据中...")
    data = context["results"]["task2"]["processed"]
    result = {"sum": sum(data), "avg": sum(data) / len(data)}
    await asyncio.sleep(0.5)
    return result


async def dag_demo():
    """DAG 编排演示"""
    print("\n=== DAG 编排演示 ===")
    
    # 使用 WorkflowBuilder 构建工作流
    workflow = (
        WorkflowBuilder("data_pipeline")
        .task("fetch", task_fetch_data)
        .task("process", task_process_data)
        .task("analyze", task_analyze)
        .build()
    )
    
    print(workflow.visualize())
    
    # 执行 DAG
    executor = DAGExecutor(max_parallel=2)
    result = await executor.execute(workflow)
    
    print(f"\n✅ DAG 执行完成: {result.status.value}")
    print(f"📊 结果: {result.results}")


# ============== Memory 示例 ==============

async def memory_demo():
    """记忆系统演示"""
    print("\n=== 记忆系统演示 ===")
    
    memory = MemorySystem()
    
    # 情景记忆
    await memory.remember(
        "用户询问 AI 发展趋势",
        MemoryType.EPISODIC,
        MemoryImportance.HIGH,
        tags=["inquiry", "AI"]
    )
    
    # 语义记忆
    await memory.remember(
        {"concept": "Agent", "definition": "智能代理"},
        MemoryType.SEMANTIC,
        MemoryImportance.NORMAL
    )
    
    # 工作记忆
    await memory.remember(
        "当前任务: 研究报告",
        MemoryType.WORKING,
        MemoryImportance.CRITICAL
    )
    
    # 检索
    results = await memory.recall("AI")
    print(f"🔍 检索 'AI' 找到 {len(results)} 条记忆")
    
    # 获取上下文
    context = memory.get_context()
    print(f"📋 当前上下文: {len(context['working_memory'])} 条工作记忆")


# ============== 主函数 ==============

async def main():
    """运行所有演示"""
    print("🚀 V1-MultiAgent 框架演示")
    print("=" * 50)
    
    await agent_demo()
    await dag_demo()
    await memory_demo()
    
    print("\n" + "=" * 50)
    print("✨ 所有演示完成!")


if __name__ == "__main__":
    asyncio.run(main())
