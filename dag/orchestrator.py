"""
DAG 任务编排模块
支持任务依赖管理、并行执行、错误处理、工作流调度
"""

import asyncio
from typing import Any, Callable, Dict, List, Optional, Set
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime
import uuid


class TaskStatus(Enum):
    """任务状态"""
    PENDING = "pending"
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"
    CANCELLED = "cancelled"
    SKIPPED = "skipped"


class RetryPolicy(Enum):
    """重试策略"""
    NONE = "none"
    LINEAR = "linear"
    EXPONENTIAL = "exponential"
    FIXED = "fixed"


@dataclass
class Task:
    """任务定义"""
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    name: str = ""
    func: Optional[Callable] = None
    args: tuple = ()
    kwargs: Dict[str, Any] = field(default_factory=dict)
    depends_on: List[str] = field(default_factory=list)
    timeout: float = 300.0
    retry: int = 0
    retry_policy: RetryPolicy = RetryPolicy.NONE
    retry_delay: float = 1.0
    priority: int = 0
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    # 运行时状态
    status: TaskStatus = TaskStatus.PENDING
    result: Any = None
    error: Optional[Exception] = None
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    attempts: int = 0
    
    
@dataclass
class DAGRun:
    """DAG 运行实例"""
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    tasks: Dict[str, Task] = field(default_factory=dict)
    status: TaskStatus = TaskStatus.PENDING
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    results: Dict[str, Any] = field(default_factory=dict)


class DAG:
    """有向无环图 (DAG) 任务编排器"""
    
    def __init__(self, name: str = "dag"):
        self.name = name
        self._tasks: Dict[str, Task] = {}
        self._graph: Dict[str, Set[str]] = {}  # task_id -> set of dependent task_ids
        self._reverse_graph: Dict[str, Set[str]] = {}  # task_id -> set of prerequisite task_ids
        
    def add_task(self, task: Task) -> 'DAG':
        """添加任务"""
        self._tasks[task.id] = task
        self._graph[task.id] = set()
        self._reverse_graph[task.id] = set(task.depends_on)
        for dep in task.depends_on:
            if dep in self._graph:
                self._graph[dep].add(task.id)
        return self
    
    def add_edge(self, from_id: str, to_id: str):
        """添加边 (from 完成后执行 to)"""
        if from_id in self._tasks and to_id in self._tasks:
            self._tasks[to_id].depends_on.append(from_id)
            self._graph[from_id].add(to_id)
            self._reverse_graph[to_id].add(from_id)
            
    def remove_task(self, task_id: str):
        """移除任务"""
        if task_id in self._tasks:
            del self._tasks[task_id]
        self._graph.pop(task_id, None)
        self._reverse_graph.pop(task_id, None)
        for deps in self._graph.values():
            deps.discard(task_id)
            
    def get_ready_tasks(self, completed: Set[str]) -> List[Task]:
        """获取就绪任务 (所有依赖都已完成)"""
        ready = []
        for task_id, task in self._tasks.items():
            if task.status == TaskStatus.PENDING:
                if all(dep in completed for dep in task.depends_on):
                    ready.append(task)
        return sorted(ready, key=lambda t: t.priority, reverse=True)
    
    def topological_sort(self) -> List[Task]:
        """拓扑排序"""
        in_degree = {tid: len(self._reverse_graph.get(tid, [])) for tid in self._tasks}
        queue = [tid for tid, degree in in_degree.items() if degree == 0]
        result = []
        
        while queue:
            task_id = queue.pop(0)
            result.append(self._tasks[task_id])
            for next_id in self._graph.get(task_id, []):
                in_degree[next_id] -= 1
                if in_degree[next_id] == 0:
                    queue.append(next_id)
                    
        if len(result) != len(self._tasks):
            raise ValueError("Cycle detected in DAG")
        return result
    
    def validate(self) -> bool:
        """验证 DAG 无环"""
        try:
            self.topological_sort()
            return True
        except ValueError:
            return False
    
    def visualize(self) -> str:
        """可视化 DAG"""
        lines = [f"DAG: {self.name}"]
        for task_id, task in self._tasks.items():
            deps = ", ".join(task.depends_on) or "none"
            lines.append(f"  {task_id} ({task.name}) -> depends: [{deps}]")
        return "\n".join(lines)


class DAGExecutor:
    """DAG 执行器"""
    
    def __init__(self, max_parallel: int = 4):
        self.max_parallel = max_parallel
        self._running: Set[str] = set()
        
    async def execute(self, dag: DAG, context: Optional[Dict] = None) -> DAGRun:
        """执行 DAG"""
        context = context or {}
        run = DAGRun(tasks={t.id: t for t in dag._tasks.values()})
        run.start_time = datetime.now()
        
        completed: Set[str] = set()
        failed: Set[str] = set()
        
        while True:
            # 获取就绪任务
            ready = dag.get_ready_tasks(completed)
            if not ready:
                break
                
            # 限制并行数
            available_slots = self.max_parallel - len(self._running)
            to_run = ready[:available_slots]
            
            if not to_run and len(completed) + len(failed) < len(dag._tasks):
                # 有任务在运行但没有就绪任务，等待
                await asyncio.sleep(0.1)
                continue
                
            # 执行任务
            for task in to_run:
                asyncio.create_task(
                    self._run_task(task, run, completed, failed, context)
                )
                
            if len(completed) + len(failed) >= len(dag._tasks):
                break
                
            await asyncio.sleep(0.1)
            
        run.end_time = datetime.now()
        run.status = TaskStatus.SUCCESS if not failed else TaskStatus.FAILED
        return run
    
    async def _run_task(
        self, 
        task: Task, 
        run: DAGRun,
        completed: Set[str],
        failed: Set[str],
        context: Dict
    ):
        """运行单个任务"""
        self._running.add(task.id)
        task.status = TaskStatus.RUNNING
        task.start_time = datetime.now()
        
        while task.attempts <= task.retry:
            try:
                task.attempts += 1
                
                # 准备执行上下文
                exec_context = {
                    **context,
                    "results": run.results,
                    "task_id": task.id
                }
                
                # 执行任务函数
                if asyncio.iscoroutinefunction(task.func):
                    result = await asyncio.wait_for(
                        task.func(*task.args, **task.kwargs, context=exec_context),
                        timeout=task.timeout
                    )
                else:
                    result = await asyncio.wait_for(
                        asyncio.to_thread(task.func, *task.args, **task.kwargs, context=exec_context),
                        timeout=task.timeout
                    )
                    
                task.result = result
                task.status = TaskStatus.SUCCESS
                run.results[task.id] = result
                completed.add(task.id)
                break
                
            except asyncio.TimeoutError:
                task.error = TimeoutError(f"Task {task.id} timed out")
                if task.attempts > task.retry:
                    task.status = TaskStatus.FAILED
                    failed.add(task.id)
                    
            except Exception as e:
                task.error = e
                if task.attempts > task.retry:
                    task.status = TaskStatus.FAILED
                    failed.add(task.id)
                else:
                    # 重试
                    delay = self._calculate_delay(task)
                    await asyncio.sleep(delay)
                    
        task.end_time = datetime.now()
        self._running.discard(task.id)
        
    def _calculate_delay(self, task: Task) -> float:
        """计算重试延迟"""
        if task.retry_policy == RetryPolicy.LINEAR:
            return task.retry_delay * task.attempts
        elif task.retry_policy == RetryPolicy.EXPONENTIAL:
            return task.retry_delay ** task.attempts
        return task.retry_delay


class WorkflowBuilder:
    """工作流构建器 - 链式 API"""
    
    def __init__(self, name: str = "workflow"):
        self.dag = DAG(name)
        self._last_task: Optional[Task] = None
        
    def task(
        self, 
        name: str, 
        func: Callable,
        *args, 
        timeout: float = 300,
        retry: int = 0,
        **kwargs
    ) -> 'WorkflowBuilder':
        """添加任务"""
        task = Task(name=name, func=func, args=args, kwargs=kwargs, timeout=timeout, retry=retry)
        
        if self._last_task:
            task.depends_on = [self._last_task.id]
            
        self.dag.add_task(task)
        self._last_task = task
        return self
        
    def parallel(self, *tasks: Task) -> 'WorkflowBuilder':
        """并行任务"""
        for task in tasks:
            if self._last_task:
                task.depends_on = [self._last_task.id]
            self.dag.add_task(task)
        return self
        
    def build(self) -> DAG:
        """构建 DAG"""
        return self.dag
