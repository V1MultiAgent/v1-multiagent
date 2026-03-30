#!/usr/bin/env python3
"""
V1-MultiAgent 商业场景Demo - 智能客服全流程
运行5个Agent全流程测试
"""
import asyncio
import os

# 切换到项目目录
project_dir = "/root/.openclaw/workspace/agents/alex/workspace/v1-demo-business"
os.chdir(project_dir)

print("=" * 60)
print("V1-MultiAgent 商业场景Demo - 智能客服系统")
print("=" * 60)

# 导入工作流
from workflow.customer_service import CustomerServiceWorkflow

async def main():
    workflow = CustomerServiceWorkflow()
    await workflow.run_demo()

if __name__ == "__main__":
    asyncio.run(main())