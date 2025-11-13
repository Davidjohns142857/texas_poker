"""
定义Stand类，表示JoJo世界中的替身及其任务与能力。
"""
from typing import Optional, Dict, Any, List, Set
from enum import Enum, auto

from data.models import StandData
from data.loader import load_stands as load_stands_data


class TaskType(Enum):
    """任务类型"""
    CHIP_GAIN = auto()    # 获得筹码
    PLAYER_FOLD = auto()  # 玩家弃牌
    CARD_MATCH = auto()   # 特定牌型匹配
    WIN_ROUNDS = auto()   # 赢取轮数
    CUSTOM = auto()       # 自定义任务


class Stand:
    """
    替身类，表示JoJo世界中的替身及其任务与能力。
    
    属性:
        name: 替身名称
        task_description: 任务描述
        reward_description: 奖励能力描述
        task_progress: 当前任务进度
        is_completed: 任务是否已完成
        owner: 当前持有该替身的玩家
        task_type: 任务类型
        task_params: 任务参数（如目标数量等）
    """
    
    def __init__(self, name: str, task_description: str, reward_description: str):
        """
        初始化一个替身。
        
        参数:
            name: 替身名称
            task_description: 任务描述
            reward_description: 奖励能力描述
        """
        self.name = name
        self.task_description = task_description
        self.reward_description = reward_description
        self.task_progress = 0
        self.is_completed = False
        self.owner = None
        
        # 分析任务类型和参数
        self.task_type, self.task_params = self._analyze_task(task_description)
        
        # 任务事件记录（防止重复计数）
        self._event_registry: Set[str] = set()
    
    @classmethod
    def from_data(cls, data: StandData) -> 'Stand':
        """
        从StandData对象创建Stand实例。
        
        参数:
            data: StandData对象
            
        返回:
            Stand实例
        """
        return cls(
            name=data.name,
            task_description=data.task,
            reward_description=data.reward
        )
    
    def _analyze_task(self, task_description: str) -> tuple[TaskType, Dict[str, Any]]:
        """
        分析任务描述，确定任务类型和参数。
        
        参数:
            task_description: 任务描述文本
            
        返回:
            (任务类型, 任务参数字典)
        """
        params = {}
        
        # 根据描述文本判断任务类型
        if "获得" in task_description and "筹码" in task_description:
            task_type = TaskType.CHIP_GAIN
            # 尝试提取目标数量
            import re
            match = re.search(r'(\d+)', task_description)
            if match:
                params['target_count'] = int(match.group(1))
            else:
                params['target_count'] = 30  # 默认值
        elif "弃牌" in task_description:
            task_type = TaskType.PLAYER_FOLD
            import re
            match = re.search(r'(\d+)', task_description)
            if match:
                params['target_count'] = int(match.group(1))
            else:
                params['target_count'] = 20  # 默认值
        else:
            task_type = TaskType.CUSTOM
            params['description'] = task_description
        
        return task_type, params
    
    def update_progress(self, game_event: Dict[str, Any]) -> bool:
        """
        根据游戏事件更新任务进度。
        
        参数:
            game_event: 游戏事件信息，包含事件类型和相关数据
            
        返回:
            任务进度是否有更新
        """
        # 防止重复计数的事件ID（如果事件有唯一标识）
        event_id = game_event.get('id', '')
        if event_id and event_id in self._event_registry:
            return False
            
        if self.is_completed:
            return False
        
        progress_updated = False
        
        # 根据任务类型处理不同的事件
        if self.task_type == TaskType.CHIP_GAIN and game_event.get('type') == 'chip_gain':
            self.task_progress += 1
            progress_updated = True
        elif self.task_type == TaskType.PLAYER_FOLD and game_event.get('type') == 'player_fold':
            self.task_progress += 1
            progress_updated = True
        
        # 如果事件有唯一ID，记录以防重复计数
        if event_id:
            self._event_registry.add(event_id)
        
        # 检查任务是否完成
        self.check_completion()
        
        return progress_updated
    
    def check_completion(self) -> bool:
        """
        检查任务是否完成。
        
        返回:
            任务是否完成
        """
        if self.is_completed:
            return True
            
        target_count = self.task_params.get('target_count', 0)
        
        if self.task_progress >= target_count:
            self.is_completed = True
            return True
            
        return False
    
    def assign_owner(self, player: 'Player') -> None:
        """
        将替身赋予玩家。
        
        参数:
            player: 获得替身的玩家
        """
        self.owner = player
    
    def apply_reward(self, player: 'Player') -> Dict[str, Any]:
        """
        将奖励能力赋予玩家。
        
        参数:
            player: 接收奖励的玩家
            
        返回:
            奖励效果的结果信息
        """
        # 这里只是一个接口，具体实现将由子类或管理器提供
        return {
            'success': False,
            'message': '未实现具体奖励效果'
        }
    
    def __str__(self) -> str:
        """返回替身的字符串表示"""
        owner_info = f"拥有者: {self.owner.name}" if self.owner else "未分配"
        completion_status = "已完成" if self.is_completed else f"进度: {self.task_progress}/{self.task_params.get('target_count', '?')}"
        
        return (f"替身: {self.name}\n"
                f"任务: {self.task_description} [{completion_status}]\n"
                f"奖励: {self.reward_description}\n"
                f"{owner_info}")
                
    def __repr__(self) -> str:
        """返回替身的详细表示"""
        return f"Stand(name='{self.name}', completed={self.is_completed}, progress={self.task_progress})"


def create_stand(data: StandData) -> Stand:
    """
    创建Stand实例。
    
    参数:
        data: StandData对象或类似结构
        
    返回:
        Stand实例
    """
    if isinstance(data, StandData):
        return Stand.from_data(data)
    else:
        # 尝试作为字典处理，适用于测试数据
        try:
            return Stand(
                name=data.get('name', '未知替身'),
                task_description=data.get('task', '未定义任务'),
                reward_description=data.get('reward', '未定义奖励')
            )
        except (AttributeError, TypeError):
            # 如果无法处理，创建一个默认的替身
            return Stand('默认替身', '完成任务', '获得奖励')


def load_stands_from_file(filepath: str) -> List[Stand]:
    """
    从文件加载替身列表。
    
    参数:
        filepath: 替身数据文件路径
        
    返回:
        Stand对象列表
    """
    try:
        # 使用data模块中的加载函数获取StandData列表
        stand_data_list = load_stands_data(filepath)
        
        # 转换为Stand对象
        return [Stand.from_data(data) for data in stand_data_list]
    except Exception as e:
        print(f"加载替身数据出错: {str(e)}")
        return [] 