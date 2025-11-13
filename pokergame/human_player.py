"""
定义人类玩家（HumanPlayer）类，表示由真实用户控制的德州扑克玩家。
"""
from typing import Tuple, List, Optional, Any

from .player import Player
from ui.console_ui import get_player_action, display_player_hand, display_message


class HumanPlayer(Player):
    """
    人类玩家类，表示由真实用户控制的德州扑克玩家。
    
    继承自基础Player类，重写了get_action方法以接收用户输入。
    """
    
    def __init__(self, name: str, chips: int, position: int):
        """
        初始化一个人类玩家。
        
        参数:
            name: 玩家姓名
            chips: 初始筹码数量
            position: 玩家在桌子上的位置
        """
        super().__init__(name, chips, position)
    
    def get_action(self, game_state=None, valid_actions=None, required_bet=0) -> Tuple[str, int]:
        """
        获取玩家的行动决策，通过调用UI模块获取用户输入。
        
        参数:
            game_state: 当前游戏状态，可能包含GameState对象
            valid_actions: 可用的行动列表
            required_bet: 当前需要的最小下注金额
            
        返回:
            (action, amount): 行动类型和下注金额
        """
        # 如果没有提供有效行动，使用默认行动列表
        if valid_actions is None:
            valid_actions = []
            
            # 添加通用行动
            if self.is_active:
                valid_actions.append("fold")
                
                # 是否可以过牌 (当前下注与桌面下注相等)
                can_check = self.current_bet == (game_state.current_bet if game_state else 0)
                if can_check:
                    valid_actions.append("check")
                else:
                    valid_actions.append("call")
                
                # 如果有足够筹码，可以加注
                if self.chips > 0:
                    valid_actions.append("raise")
                    
                # 总是可以全押
                if self.chips > 0:
                    valid_actions.append("all-in")
        
        # 显示玩家手牌
        display_player_hand(self)
        
        # 获取玩家行动
        action, amount = get_player_action(self, valid_actions, required_bet)
        
        # 打印玩家行动信息
        action_names = {
            "fold": "弃牌",
            "check": "过牌",
            "call": "跟注",
            "raise": "加注",
            "all-in": "全押",
            "skill": "使用技能"
        }
        action_name = action_names.get(action, action)
        
        if action in ["raise", "call", "all-in"]:
            display_message(f"您选择了 {action_name} {amount}")
        else:
            display_message(f"您选择了 {action_name}")
        
        return action, amount 