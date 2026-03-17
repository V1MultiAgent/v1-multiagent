"""
V1-MultiAgent 垂直场景示例：自媒体内容创作流水线

这个示例展示如何用 V1-MultiAgent 搭建内容创作系统：
- 选题 → 素材收集 → 撰写 → 审核 → 发布

场景：自动化生成技术文章
"""

import asyncio
from v1_multiagent import Agent, Message, MessageType, MessageBus, AgentNetwork


# ============== Agent 定义 ==============

class TopicSelector(Agent):
    """选题 Agent - 决定写什么"""
    
    TOPICS = [
        "Python异步编程实战",
        "AI Agent开发入门",
        "DAG任务编排原理",
        "多模型协作方案",
    ]
    
    async def process(self, message: Message) -> Message:
        # 简单轮流选择
        import time
        index = int(time.time()) % len(self.TOPICS)
        topic = self.TOPICS[index]
        
        return Message(
            type=MessageType.RESPONSE,
            sender=self.name,
            receiver="writer",
            content=topic
        )


class DataCollector(Agent):
    """素材收集 Agent - 收集相关资料"""
    
    async def process(self, message: Message) -> Message:
        topic = message.content
        
        # 模拟素材收集
        await asyncio.sleep(0.5)
        
        materials = f"""
## {topic} 相关资料

### 核心概念
- 异步编程是一种并发编程方式
- 可以提高IO密集型任务的效率

### 实践要点
1. 使用 async/await
2. 合理使用 asyncio.gather
3. 注意异常处理
"""
        
        return Message(
            type=MessageType.RESPONSE,
            sender=self.name,
            receiver="writer",
            content=materials
        )


class ArticleWriter(Agent):
    """写作 Agent - 生成文章内容"""
    
    async def process(self, message: Message) -> Message:
        topic = message.content
        
        # 模拟写作
        await asyncio.sleep(0.5)
        
        article = f"""# {topic}

## 引言

大家好，今天来聊聊{topic}。

## 什么是{topic}？

{topic}是现代软件开发中的重要技术。

## 实战代码

```python
import asyncio

async def main():
    print("Hello, {topic}!")
    await asyncio.sleep(1)

asyncio.run(main())
```

## 总结

{topic}是一个非常实用的技术，建议大家动手实践。

---

*本文由 AI Agent 自动生成*
"""
        
        return Message(
            type=MessageType.RESPONSE,
            sender=self.name,
            receiver="reviewer",
            content=article
        )


class Reviewer(Agent):
    """审核 Agent - 检查文章质量"""
    
    async def process(self, message: Message) -> Message:
        article = message.content
        
        # 简单审核
        issues = []
        
        if len(article) < 500:
            issues.append("文章太短")
        if "```" not in article:
            issues.append("缺少代码示例")
        if article.count("#") < 2:
            issues.append("结构不够清晰")
        
        if issues:
            feedback = f"需要修改：{', '.join(issues)}"
        else:
            feedback = "审核通过"
        
        return Message(
            type=MessageType.RESPONSE,
            sender=self.name,
            receiver="publisher",
            content=f"{feedback}|{article}"
        )


class Publisher(Agent):
    """发布 Agent - 输出最终内容"""
    
    async def process(self, message: Message) -> Message:
        feedback, article = message.content.split("|", 1)
        
        if "通过" in feedback:
            # 模拟发布
            await asyncio.sleep(0.3)
            
            return Message(
                type=MessageType.RESPONSE,
                sender=self.name,
                receiver="main",
                content=f"✅ 发布成功！\n\n{article[:200]}..."
            )
        else:
            return Message(
                type=MessageType.RESPONSE,
                sender=self.name,
                receiver="main",
                content=f"❌ {feedback}"
            )


# ============== DAG 编排 ==============

async def content_pipeline():
    """内容创作流水线"""
    print("\n📝 内容创作流水线 Demo")
    print("=" * 50)
    
    # 使用 DAG 编排
    from v1_multiagent import WorkflowBuilder, DAGExecutor
    
    async def select_topic(ctx):
        selector = TopicSelector("selector", None)
        result = await selector.process(Message(type=MessageType.REQUEST, sender="main", receiver="selector", content=""))
        return {"topic": result.content}
    
    async def collect(ctx):
        topic = ctx["results"]["topic"]["topic"]
        collector = DataCollector("collector", None)
        result = await collector.process(Message(type=MessageType.REQUEST, sender="main", receiver="collector", content=topic))
        return {"materials": result.content}
    
    async def write(ctx):
        topic = ctx["results"]["topic"]["topic"]
        writer = ArticleWriter("writer", None)
        result = await writer.process(Message(type=MessageType.REQUEST, sender="main", receiver="writer", content=topic))
        return {"article": result.content}
    
    async def review(ctx):
        article = ctx["results"]["write"]["article"]
        reviewer = Reviewer("reviewer", None)
        result = await reviewer.process(Message(type=MessageType.REQUEST, sender="main", receiver="reviewer", content=article))
        return {"feedback": result.content}
    
    async def publish(ctx):
        feedback = ctx["results"]["review"]["feedback"]
        article = ctx["results"]["write"]["article"]
        publisher = Publisher("publisher", None)
        result = await publisher.process(Message(type=MessageType.REQUEST, sender="main", receiver="publisher", content=f"{feedback}|{article}"))
        return {"result": result.content}
    
    # 构建工作流
    workflow = (
        WorkflowBuilder("content_pipeline")
        .task("topic", select_topic)
        .task("collect", collect, depends_on=["topic"])
        .task("write", write, depends_on=["topic"])
        .task("review", review, depends_on=["write"])
        .task("publish", publish, depends_on=["review"])
        .build()
    )
    
    # 执行
    executor = DAGExecutor(max_parallel=2)
    result = await executor.execute(workflow)
    
    # 输出
    if result.status.value == "success":
        print(result.results["publish"]["result"])
    
    print("=" * 50)


async def main():
    await content_pipeline()


if __name__ == "__main__":
    asyncio.run(main())
