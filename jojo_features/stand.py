"""
替身（Stand）系统

替身包含任务和奖励信息。
完成任务的玩家获得替身，可以使用其奖励能力。
"""
from typing import Dict, Any, Optional
from dataclasses import dataclass, field


@dataclass
class StandReward:
    """替身奖励数据类"""
    reward_type: str  # 奖励类型，如 'extra_betting_round', 'disable_raise', 'replace_hole_cards'
    description: str  # 技术描述（英文，用于开发）
    display_description: str  # 显示描述（中文，用于玩家）
    max_uses_per_round: int  # 每轮最大使用次数
    activation_point: str  # 激活时机
    implementation_location: str  # 实现位置说明
    effect_params: Dict[str, Any] = field(default_factory=dict)  # 效果参数


@dataclass
class Stand:
    """
    替身类

    属性:
        stand_id: 替身ID
        name: 替身名称
        task: 关联的任务定义（从 task.py 导入的 TaskDefinition）
        reward: 奖励定义
        owner: 拥有此替身的玩家（完成任务后设置）
    """
    stand_id: str
    name: str
    task: 'TaskDefinition'  # 从 task.py 导入
    reward: StandReward
    owner: Optional['Player'] = None

    def assign_to_player(self, player: 'Player'):
        """
        将替身分配给玩家

        参数:
            player: 完成任务的玩家
        """
        self.owner = player
        player.stand = self
        # 将奖励添加到玩家的活跃奖励列表
        if self.reward.reward_type not in player.active_rewards:
            player.active_rewards.append(self.reward.reward_type)

    def assign_owner(self, player: 'Player'):
        """
        兼容旧接口：等同于 assign_to_player。
        """
        self.assign_to_player(player)

    def can_use_reward(self, player: 'Player') -> bool:
        """
        检查玩家是否可以使用此替身的奖励

        参数:
            player: 玩家

        返回:
            是否可以使用
        """
        if self.owner != player:
            return False

        return player.can_use_reward(
            self.reward.reward_type,
            self.reward.max_uses_per_round
        )

    def use_reward(self, player: 'Player'):
        """
        使用替身奖励（标记已使用）

        参数:
            player: 玩家
        """
        if not self.can_use_reward(player):
            return False

        player.use_reward(self.reward.reward_type)
        return True

    def __str__(self) -> str:
        """字符串表示"""
        owner_name = self.owner.name if self.owner else "未分配"
        return f"替身【{self.name}】- 任务：{self.task.display_description} - 拥有者：{owner_name}"


def load_stands_from_json(stands_data: list) -> list:
    """
    从 JSON 数据创建替身对象列表

    参数:
        stands_data: stands.json 中的 stands 列表

    返回:
        Stand 对象列表
    """
    from jojo_features.task import TaskDefinition

    stands = []
    for data in stands_data:
        # 创建任务定义
        task_data = data['task']
        task = TaskDefinition(
            task_id=data['id'],
            name=data['name'],
            task_type=task_data['type'],
            target=task_data['target'],
            description=task_data['description'],
            display_description=task_data['display_description'],
            conditions=task_data.get('conditions', [])
        )

        # 创建奖励定义
        reward_data = data['reward']
        reward = StandReward(
            reward_type=reward_data['type'],
            description=reward_data['description'],
            display_description=reward_data['display_description'],
            max_uses_per_round=reward_data.get('max_uses_per_round', 1),
            activation_point=reward_data['activation_point'],
            implementation_location=reward_data['implementation_location'],
            effect_params=reward_data.get('effect_params', {})
        )

        # 创建替身
        stand = Stand(
            stand_id=data['id'],
            name=data['name'],
            task=task,
            reward=reward
        )
        stands.append(stand)

    return stands
