#!/usr/bin/env python3
"""
V1-MultiAgent 商业场景Demo - 智能客服全流程
运行5个Agent全流程测试
"""
import asyncio
import os

# 获取当前脚本所在目录
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
# 切换到Demo目录（确保数据文件路径正确）
os.chdir(SCRIPT_DIR)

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