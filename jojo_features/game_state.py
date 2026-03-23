"""
定义GameState类，表示游戏状态，供技能类使用。
"""
from typing import List, Dict, Any, Optional
from .skill import TriggerPoint


class GameState:
    """
    游戏状态类，表示当前游戏的状态，供技能类使用。
    简化版的Game状态表示，避免循环导入。
    
    属性:
        players: 游戏中的玩家列表
        active_players: 当前活跃的玩家列表
        community_cards: 公共牌
        pot: 底池
        current_bet: 当前最高下注
        current_round: 当前游戏轮次
        current_stage: 当前游戏阶段（翻牌前、翻牌、转牌、河牌）
        current_trigger: 当前触发点
    """
    
    def __init__(self):
        """初始化游戏状态"""
        self.game = None
        self.players = []
        self.active_players = []
        self.community_cards = []
        self.pot = 0
        self.current_bet = 0
        self.current_round = 0
        self.current_stage = "preflop"  # preflop, flop, turn, river, showdown
        self.current_trigger = TriggerPoint.ROUND_START
        self.event_history = []
    
    def update_from_game(self, game: 'Game') -> None:
        """
        从Game对象更新GameState
        
        参数:
            game: Game对象
        """
        # 从game对象中提取状态
        self.game = game
        self.players = game.table.players
        self.active_players = [p for p in self.players if p.is_active]
        self.community_cards = game.table.community_cards
        self.pot = game.table.pot
        self.current_bet = game.table.current_bet
    
    def record_event(self, event_type: str, data: Dict[str, Any]) -> None:
        """
        记录游戏事件
        
        参数:
            event_type: 事件类型
            data: 事件数据
        """
        event = {
            "type": event_type,
            "data": data,
            "round": self.current_round,
            "stage": self.current_stage
        }
        self.event_history.append(event)
    
    def set_trigger(self, trigger: TriggerPoint) -> None:
        """
        设置当前触发点
        
        参数:
            trigger: 触发点
        """
        self.current_trigger = trigger 
