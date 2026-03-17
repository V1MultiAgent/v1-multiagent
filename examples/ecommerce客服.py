"""
V1-MultiAgent 垂直场景示例：电商智能客服

这个示例展示如何用 V1-MultiAgent 快速搭建一个电商客服系统：
- 用户咨询 → 意图识别 → 商品查询 → 生成回答

场景：用户询问商品信息，Agent协同完成回复
"""

import asyncio
from v1_multiagent import Agent, Message, MessageType, MessageBus, AgentNetwork


# ============== 模拟数据 ==============

# 商品数据库（模拟）
PRODUCTS = {
    "手机": {"price": 2999, "stock": 50, "features": ["5G", "128GB", "拍照神器"]},
    "电脑": {"price": 5999, "stock": 20, "features": ["16GB", "512GB", "游戏本"]},
    "耳机": {"price": 299, "stock": 100, "features": ["降噪", "无线", "长续航"]},
}


# ============== Agent 定义 ==============

class IntentClassifier(Agent):
    """意图识别 Agent - 理解用户问题类型"""
    
    async def process(self, message: Message) -> Message:
        content = message.content.lower()
        
        # 简单意图识别
        if "价格" in content or "多少钱" in content:
            intent = "query_price"
        elif "有货" in content or "库存" in content:
            intent = "query_stock"
        elif "参数" in content or "配置" in content or "特点" in content:
            intent = "query_features"
        else:
            intent = "general"
        
        return Message(
            type=MessageType.RESPONSE,
            sender=self.name,
            receiver="router",
            content=f"{intent}|{message.content}"
        )


class ProductQuery(Agent):
    """商品查询 Agent - 检索商品信息"""
    
    async def process(self, message: Message) -> Message:
        # 解析消息
        intent, original = message.content.split("|", 1)
        
        # 提取商品关键词
        product_name = None
        for name in PRODUCTS:
            if name in original:
                product_name = name
                break
        
        if not product_name:
            result = "抱歉，您询问的商品不在我们的销售范围内。"
        else:
            product = PRODUCTS[product_name]
            
            if intent == "query_price":
                result = f"{product_name}的价格是 ¥{product['price']}。"
            elif intent == "query_stock":
                result = f"{product_name}库存还有 {product['stock']} 件。"
            elif intent == "query_features":
                features = "、".join(product['features'])
                result = f"{product_name}的特点：{features}。"
            else:
                result = f"{product_name}：¥{product['price']}，库存{product['stock']}件。"
        
        return Message(
            type=MessageType.RESPONSE,
            sender=self.name,
            receiver="replier",
            content=result
        )


class ResponseGenerator(Agent):
    """回复生成 Agent - 整理最终回复"""
    
    async def process(self, message: Message) -> Message:
        # 简单返回查询结果
        return Message(
            type=MessageType.RESPONSE,
            sender=self.name,
            receiver=message.sender,  # 直接返回给用户
            content=message.content
        )


class Router(Agent):
    """路由 Agent - 分发任务"""
    
    def __init__(self, name: str, bus: MessageBus):
        super().__init__(name, bus)
        self.intent_classifier = IntentClassifier("classifier", bus)
        self.product_query = ProductQuery("query", bus)
    
    async def process(self, message: Message) -> Message:
        # 先做意图识别
        intent_msg = await self.intent_classifier.process(message)
        
        # 根据意图分发
        intent = intent_msg.content.split("|")[0]
        
        if intent == "general":
            return Message(
                type=MessageType.RESPONSE,
                sender=self.name,
                receiver=message.sender,
                content="您好！请问有什么可以帮您？"
            )
        else:
            # 转发给商品查询
            query_msg = Message(
                type=MessageType.REQUEST,
                sender=self.name,
                receiver="query",
                content=intent_msg.content
            )
            result = await self.product_query.process(query_msg)
            
            # 返回结果
            return Message(
                type=MessageType.RESPONSE,
                sender=self.name,
                receiver=message.sender,
                content=result.content
            )


# ============== 运行示例 ==============

async def main():
    """运行电商客服示例"""
    print("🏪 电商智能客服系统 Demo")
    print("=" * 50)
    
    # 创建 Agent 网络
    network = AgentNetwork()
    
    # 注册 Agent
    router = Router("router", network.bus)
    classifier = IntentClassifier("classifier", network.bus)
    query = ProductQuery("query", network.bus)
    replier = ResponseGenerator("replier", network.bus)
    
    network.add_agent(router)
    network.add_agent(classifier)
    network.add_agent(query)
    network.add_agent(replier)
    
    # 启动
    await network.start()
    
    # 测试对话
    test_queries = [
        "这款手机多少钱？",
        "电脑有货吗？",
        "耳机有什么特点？",
        "你们卖什么？",
    ]
    
    print("\n📝 开始对话测试：\n")
    
    for query in test_queries:
        print(f"👤 用户: {query}")
        response = await network.call("user", "router", query)
        print(f"🤖 客服: {response.content}")
        print()
    
    network.stop()
    
    print("=" * 50)
    print("✨ Demo 结束！")


if __name__ == "__main__":
    asyncio.run(main())
