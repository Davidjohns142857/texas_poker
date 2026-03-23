"""
任务管理系统（JSON 路线）

设计要点：
1. 任务定义来自 stands.json（Stand.task）
2. 任务进度由 Player 对象上的计数器提供
3. TaskManager 负责挑选活跃任务、判定完成、分配替身奖励
"""
from dataclasses import dataclass
from typing import List, Dict, Optional, Any
import random


@dataclass
class TaskDefinition:
    """任务定义数据类"""
    task_id: str
    name: str
    task_type: str
    target: int
    description: str
    display_description: str
    conditions: List[Dict[str, Any]] = None

    def __post_init__(self):
        if self.conditions is None:
            self.conditions = []


class TaskManager:
    """
    任务管理器

    关键字段:
    - active_tasks: 本局启用的任务定义
    - task_to_stand: task_id -> Stand，用于任务完成后发奖励
    - completed_tasks: task_id -> winner_name
    """

    def __init__(self, stands: Optional[List[Any]] = None):
        self.active_tasks: List[TaskDefinition] = []
        self.task_to_stand: Dict[str, 'Stand'] = {}
        self.completed_tasks: Dict[str, str] = {}
        self._active_stands: List['Stand'] = []

        if stands:
            first = stands[0]
            # 兼容：直接传 TaskDefinition 列表
            if isinstance(first, TaskDefinition):
                self.active_tasks = list(stands)
            else:
                self.initialize_tasks(stands, 3)

    @property
    def active_stands(self) -> List['Stand']:
        """
        兼容旧 UI 字段名。
        """
        return self._active_stands

    def initialize_tasks(self, stands: List['Stand'], num_tasks: int = 3):
        """
        从替身列表中随机启用任务。
        """
        self.completed_tasks = {}
        self.task_to_stand = {}
        self.active_tasks = []
        self._active_stands = []

        if not stands:
            return

        num = min(num_tasks, len(stands))
        selected_stands = random.sample(stands, num)

        for stand in selected_stands:
            self._active_stands.append(stand)
            self.task_to_stand[stand.task.task_id] = stand
            self.active_tasks.append(stand.task)

    def _check_conditions(self, task: TaskDefinition, player: 'Player') -> bool:
        if not task.conditions:
            return True

        for condition in task.conditions:
            if condition.get('type') == 'task_not_completed':
                other_task_id = condition.get('task_id')
                if other_task_id in self.completed_tasks:
                    return False

        return True

    def check_task_completion(self, players: Any) -> Optional[Dict[str, Any]]:
        """
        检查是否有玩家完成任务。

        参数兼容：
        - List[Player]
        - 单个 Player（旧调用）
        """
        if players is None:
            return None

        if not isinstance(players, list):
            players = [players]

        for task in self.active_tasks:
            if task.task_id in self.completed_tasks:
                continue

            for player in players:
                progress = player.get_task_progress(task.task_id)
                if progress >= task.target and self._check_conditions(task, player):
                    return {
                        'task': task,
                        'player': player,
                        'progress': progress
                    }
        return None

    def complete_task(self, task_id: str, player: 'Player', all_players: List['Player']):
        """
        完成任务并发放对应替身。
        """
        self.completed_tasks[task_id] = player.name

        for p in all_players:
            if p != player:
                p.lock_task(task_id)

        stand = self.task_to_stand.get(task_id)
        if stand:
            stand.assign_to_player(player)

    def try_complete_tasks(self, players: List['Player']) -> List[Dict[str, Any]]:
        """
        连续检查并完成任务（直到本次无新增完成）。
        """
        completions: List[Dict[str, Any]] = []
        while True:
            result = self.check_task_completion(players)
            if result is None:
                break

            task = result['task']
            winner = result['player']
            self.complete_task(task.task_id, winner, players)
            completions.append(result)

        return completions

    def update_all_tasks(self, event_type: str, event_data: Dict[str, Any], players: List['Player']):
        """
        兼容旧接口：当前实现中事件增量由 Player 自身追踪，
        这里仅在事件后尝试判定任务完成。
        """
        return self.try_complete_tasks(players)

    def get_active_tasks_info(self) -> List[Dict[str, Any]]:
        tasks_info = []
        for task in self.active_tasks:
            completed_by = self.completed_tasks.get(task.task_id)
            stand = self.task_to_stand.get(task.task_id)
            tasks_info.append({
                'id': task.task_id,
                'name': task.name,
                'description': task.display_description,
                'target': task.target,
                'type': task.task_type,
                'completed': completed_by is not None,
                'completed_by': completed_by,
                'stand_name': stand.name if stand else task.name,
                'reward_description': stand.reward.display_description if stand else ""
            })
        return tasks_info

    def get_active_stands_info(self) -> List[Dict[str, Any]]:
        """
        兼容旧接口：返回替身维度信息。
        """
        infos = []
        for stand in self._active_stands:
            task_id = stand.task.task_id
            owner_name = self.completed_tasks.get(task_id)
            infos.append({
                'id': stand.stand_id,
                'name': stand.name,
                'task': stand.task.display_description,
                'reward': stand.reward.display_description,
                'completed': owner_name is not None,
                'owner': owner_name,
                'progress': 0,
            })
        return infos

    def get_player_task_progress(self, player: 'Player') -> Dict[str, int]:
        return {task.task_id: player.get_task_progress(task.task_id) for task in self.active_tasks}

    def is_task_completed(self, task_id: str) -> bool:
        return task_id in self.completed_tasks
