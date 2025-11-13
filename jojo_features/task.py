"""
定义任务（Task）系统，用于管理替身任务的进度和完成奖励。
"""
from typing import List, Dict, Any, Optional, Set
import random
import logging

from pokergame.player import Player
from jojo_features.stand import Stand


class TaskManager:
    """
    任务管理器，负责管理替身任务的进度和完成奖励。
    
    属性:
        available_stands: 所有可用的替身列表
        active_stands: 当前游戏中激活的替身列表
        completed_tasks: 已完成的任务ID集合
    """
    
    def __init__(self, available_stands: List[Stand] = None):
        """
        初始化任务管理器。
        
        参数:
            available_stands: 所有可用的替身列表
        """
        self.available_stands = available_stands or []
        self.active_stands: List[Stand] = []
        self.completed_tasks: Set[str] = set()
        
        # 初始化任务处理函数
        self.task_handlers = {
            "chip_gain": self._handle_chip_gain_event,
            "player_fold": self._handle_player_fold_event,
            "player_win": self._handle_player_win_event,
            "showdown": self._handle_showdown_event,
            "player_all_in": self._handle_player_all_in_event
        }
    
    def initialize_tasks(self, all_stands: List[Stand] = None, num_active: int = 3):
        """
        从所有替身中随机选择指定数量的替身作为本局游戏的活跃任务。
        
        参数:
            all_stands: 所有可用的替身列表，如果为None则使用初始化时提供的列表
            num_active: 要激活的替身数量
        """
        if all_stands:
            self.available_stands = all_stands
        
        # 确保有足够的替身可选
        if len(self.available_stands) < num_active:
            logging.warning(f"可用替身数量({len(self.available_stands)})少于要激活的数量({num_active})，使用所有可用替身")
            self.active_stands = self.available_stands.copy()
        else:
            # 随机选择指定数量的替身
            self.active_stands = random.sample(self.available_stands, num_active)
        
        # 重置所有激活替身的状态
        for stand in self.active_stands:
            stand.task_progress = 0
            stand.is_completed = False
            stand.owner = None
    
    def update_all_tasks(self, event_type: str, event_data: Dict[str, Any], players: List[Player]):
        """
        更新所有活跃任务的进度。
        
        参数:
            event_type: 事件类型
            event_data: 事件数据
            players: 玩家列表
        """
        # 查找对应的事件处理函数
        handler = self.task_handlers.get(event_type)
        if handler:
            # 调用事件处理函数
            handler(event_data, players)
        else:
            # 通用事件处理
            self._handle_generic_event(event_type, event_data, players)
    
    def check_task_completion(self, event_player: Player):
        """
        检查任务是否完成，并将完成的任务分配给触发完成事件的玩家。
        
        参数:
            event_player: 触发事件的玩家
        """
        if not event_player:
            return
        
        for stand in self.active_stands:
            # 跳过已完成或已分配的任务
            if stand.is_completed or stand.owner:
                continue
            
            # 检查任务是否完成
            if stand.check_completion():
                # 分配替身给玩家
                event_player.set_stand(stand)
                
                # 应用奖励
                self._apply_reward(stand, event_player)
                
                # 记录完成的任务
                task_id = f"{stand.name}_{id(stand)}"
                self.completed_tasks.add(task_id)
                
                # 输出任务完成信息
                message = f"{event_player.name}完成了任务「{stand.task_description}」，获得了替身「{stand.name}」！"
                print(message)
    
    def _apply_reward(self, stand: Stand, player: Player):
        """
        应用替身奖励效果。
        
        参数:
            stand: 替身对象
            player: 玩家对象
        """
        # 将奖励描述添加到玩家的活跃奖励列表中
        if not hasattr(player, "active_rewards"):
            player.active_rewards = []
        
        player.active_rewards.append(stand.reward_description)
        
        # 输出奖励信息
        message = f"{player.name}获得了奖励效果: {stand.reward_description}"
        print(message)
    
    def _handle_chip_gain_event(self, event_data: Dict[str, Any], players: List[Player]):
        """处理筹码获得事件"""
        # 更新"获得X筹码"类型的任务
        for stand in self.active_stands:
            if "获得" in stand.task_description and "筹码" in stand.task_description:
                # 更新任务进度
                stand.update_progress({"type": "chip_gain", "data": event_data})
    
    def _handle_player_fold_event(self, event_data: Dict[str, Any], players: List[Player]):
        """处理玩家弃牌事件"""
        # 更新"使X名玩家弃牌"类型的任务
        for stand in self.active_stands:
            if "弃牌" in stand.task_description:
                # 更新任务进度
                stand.update_progress({"type": "player_fold", "data": event_data})
    
    def _handle_player_win_event(self, event_data: Dict[str, Any], players: List[Player]):
        """处理玩家获胜事件"""
        # 更新"赢得X轮游戏"类型的任务
        for stand in self.active_stands:
            if "赢得" in stand.task_description and "轮游戏" in stand.task_description:
                # 更新任务进度
                stand.update_progress({"type": "player_win", "data": event_data})
    
    def _handle_showdown_event(self, event_data: Dict[str, Any], players: List[Player]):
        """处理摊牌事件"""
        # 更新"获得一次葫芦或更好的牌型"类型的任务
        for stand in self.active_stands:
            if "牌型" in stand.task_description:
                # 更新任务进度
                stand.update_progress({"type": "showdown", "data": event_data})
    
    def _handle_player_all_in_event(self, event_data: Dict[str, Any], players: List[Player]):
        """处理玩家全押事件"""
        # 根据需要添加逻辑
        pass
    
    def _handle_generic_event(self, event_type: str, event_data: Dict[str, Any], players: List[Player]):
        """处理通用事件，尝试更新所有任务"""
        # 尝试更新所有活跃任务
        for stand in self.active_stands:
            # 创建通用事件格式
            generic_event = {"type": event_type, "data": event_data}
            stand.update_progress(generic_event)
    
    def get_active_stands_info(self) -> List[Dict[str, Any]]:
        """
        获取所有活跃替身的信息。
        
        返回:
            替身信息列表
        """
        return [
            {
                "name": stand.name,
                "task": stand.task_description,
                "reward": stand.reward_description,
                "progress": stand.task_progress,
                "completed": stand.is_completed,
                "owner": stand.owner.name if stand.owner else None
            }
            for stand in self.active_stands
        ] 