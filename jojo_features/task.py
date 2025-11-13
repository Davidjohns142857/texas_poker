"""
任务管理系统（Task Management System）

新的设计原则：
1. 任务进度存储在每个玩家的 Player 对象中
2. TaskManager 只负责检查所有玩家的进度并确定完成者
3. 当有人完成任务时，锁定所有其他玩家的该任务进度
"""
from typing import List, Dict, Optional, Any
from dataclasses import dataclass


@dataclass
class TaskDefinition:
    """任务定义数据类"""
    task_id: str  # 任务ID，如 'the_world'
    name: str  # 任务名称，如 '世界'
    task_type: str  # 任务类型，如 'chip_gain_count'
    target: int  # 目标值
    description: str  # 任务描述
    display_description: str  # 显示描述（中文）
    conditions: List[Dict[str, Any]] = None  # 额外条件（如白金之星的依赖）

    def __post_init__(self):
        if self.conditions is None:
            self.conditions = []


class TaskManager:
    """
    任务管理器

    职责：
    1. 维护活跃的任务列表（游戏开始时从所有替身中随机选3个）
    2. 检查所有玩家的任务进度，确定是否有人完成
    3. 当任务完成时，锁定所有其他玩家的该任务
    """

    def __init__(self, active_tasks: List[TaskDefinition]):
        """
        初始化任务管理器

        参数:
            active_tasks: 本局游戏的活跃任务列表（3个）
        """
        self.active_tasks = active_tasks  # 本局的活跃任务
        self.completed_tasks = {}  # {task_id: player_name} 记录完成情况

    def check_task_completion(self, players: List['Player']) -> Optional[Dict[str, Any]]:
        """
        检查所有玩家的任务进度，确定是否有人完成了任务

        参数:
            players: 所有玩家列表

        返回:
            如果有人完成任务，返回 {
                'task': TaskDefinition,
                'player': Player,
                'progress': int
            }
            否则返回 None
        """
        for task in self.active_tasks:
            # 跳过已完成的任务
            if task.task_id in self.completed_tasks:
                continue

            # 检查每个玩家的进度
            for player in players:
                progress = player.get_task_progress(task.task_id)

                # 检查是否达到目标
                if progress >= task.target:
                    # 检查额外条件（如白金之星的"世界未完成"条件）
                    if self._check_conditions(task, player):
                        return {
                            'task': task,
                            'player': player,
                            'progress': progress
                        }

        return None

    def _check_conditions(self, task: TaskDefinition, player: 'Player') -> bool:
        """
        检查任务的额外条件

        参数:
            task: 任务定义
            player: 玩家

        返回:
            条件是否满足
        """
        if not task.conditions:
            return True

        for condition in task.conditions:
            if condition['type'] == 'task_not_completed':
                # 检查指定任务是否未完成
                other_task_id = condition['task_id']
                if other_task_id in self.completed_tasks:
                    return False  # 其他任务已完成，条件不满足

        return True

    def complete_task(self, task_id: str, player: 'Player', all_players: List['Player']):
        """
        标记任务为完成状态，并锁定所有其他玩家的该任务

        参数:
            task_id: 任务ID
            player: 完成任务的玩家
            all_players: 所有玩家列表
        """
        # 记录完成情况
        self.completed_tasks[task_id] = player.name

        # 锁定所有其他玩家的该任务
        for p in all_players:
            if p != player:
                p.lock_task(task_id)

    def get_active_tasks_info(self) -> List[Dict[str, Any]]:
        """
        获取活跃任务的信息（用于UI显示）

        返回:
            任务信息列表
        """
        tasks_info = []
        for task in self.active_tasks:
            completed_by = self.completed_tasks.get(task.task_id, None)
            tasks_info.append({
                'id': task.task_id,
                'name': task.name,
                'description': task.display_description,
                'target': task.target,
                'type': task.task_type,
                'completed': completed_by is not None,
                'completed_by': completed_by
            })
        return tasks_info

    def get_player_task_progress(self, player: 'Player') -> Dict[str, int]:
        """
        获取玩家在所有活跃任务上的进度

        参数:
            player: 玩家

        返回:
            {task_id: progress} 字典
        """
        progress = {}
        for task in self.active_tasks:
            progress[task.task_id] = player.get_task_progress(task.task_id)
        return progress

    def is_task_completed(self, task_id: str) -> bool:
        """
        检查指定任务是否已完成

        参数:
            task_id: 任务ID

        返回:
            是否已完成
        """
        return task_id in self.completed_tasks
