"""
定义Skill抽象基类和具体技能类，表示JoJo角色的技能。
"""
from abc import ABC, abstractmethod
from enum import Enum, auto
from typing import Any, Dict, Optional, List, Union, Tuple
import random


class TriggerPoint(Enum):
    """技能触发的时机"""
    ROUND_START = auto()      # 回合开始时
    BEFORE_BETTING = auto()   # 下注前
    AFTER_BETTING = auto()    # 下注后
    AFTER_CARD_REVEALED = auto()  # 牌被翻开后
    BEFORE_FLOP = auto()      # 翻牌前
    AFTER_FLOP = auto()       # 翻牌后
    BEFORE_TURN = auto()      # 转牌前
    AFTER_TURN = auto()       # 转牌后
    BEFORE_RIVER = auto()     # 河牌前
    AFTER_RIVER = auto()      # 河牌后
    BEFORE_SHOWDOWN = auto()  # 摊牌前
    PLAYER_FOLD = auto()      # 玩家弃牌时
    PLAYER_ALL_IN = auto()    # 玩家全押时
    ANY_TIME = auto()         # 任何时候（需要玩家主动选择使用）


class Skill(ABC):
    """
    技能抽象基类，定义了所有技能的基本结构和接口。
    
    属性:
        name: 技能名称
        description: 技能描述
        trigger_point: 技能触发的时机
        used_this_round: 本轮是否已使用
        used_count: 技能使用次数
        max_uses_per_round: 每轮最大使用次数
    """
    
    def __init__(self, name: str, description: str, trigger_point: TriggerPoint = TriggerPoint.ANY_TIME,
                 max_uses_per_round: int = 1):
        """
        初始化一个技能。
        
        参数:
            name: 技能名称
            description: 技能描述
            trigger_point: 技能触发的时机
            max_uses_per_round: 每轮最大使用次数
        """
        self.name = name
        self.description = description
        self.trigger_point = trigger_point
        self.used_this_round = False
        self.used_count = 0
        self.max_uses_per_round = max_uses_per_round
    
    @abstractmethod
    def can_activate(self, game_state: 'GameState', player: 'Player') -> bool:
        """
        判断在当前游戏状态下，该玩家是否可以发动此技能。
        
        参数:
            game_state: 当前游戏状态
            player: 要判断的玩家
            
        返回:
            是否可以发动技能
        """
        # 基本检查：本轮是否已用完次数
        if self.used_this_round and self.used_count >= self.max_uses_per_round:
            return False
        return True
    
    @abstractmethod
    def activate(self, game_state: 'GameState', player: 'Player') -> Dict[str, Any]:
        """
        执行技能效果，修改游戏状态或玩家属性。
        
        参数:
            game_state: 当前游戏状态
            player: 发动技能的玩家
            
        返回:
            技能效果的结果信息
        """
        # 记录使用次数
        self.used_this_round = True
        self.used_count += 1
        return {"success": True, "message": f"{player.name}使用了技能「{self.name}」"}
    
    def reset_for_new_round(self):
        """重置技能状态，准备新的一轮"""
        self.used_this_round = False
    
    def __str__(self) -> str:
        """返回技能的字符串表示"""
        return f"{self.name}: {self.description} [触发: {self.trigger_point.name}]"


class OraOraSkill(Skill):
    """
    空条承太郎的「欧拉！」技能
    每当场上有一张牌被翻开（开牌、发出公共牌），获得5枚筹码。
    """
    
    def __init__(self):
        super().__init__(
            name="欧拉！",
            description="每当场上有一张牌被翻开（开牌、发出公共牌），获得5枚筹码。",
            trigger_point=TriggerPoint.AFTER_CARD_REVEALED,
            max_uses_per_round=999  # 无使用次数限制
        )
        self.chip_gain = 5  # 每次获得的筹码数
    
    def can_activate(self, game_state: 'GameState', player: 'Player') -> bool:
        # 只要有牌被翻开就可以触发
        return True
    
    def activate(self, game_state: 'GameState', player: 'Player') -> Dict[str, Any]:
        # 直接获得新筹码（JoJo特色规则：技能创造筹码）
        player.chips += self.chip_gain

        result = super().activate(game_state, player)
        result["message"] = f"{player.name}使用了技能「{self.name}」，获得了{self.chip_gain}枚筹码！"
        result["chip_gain"] = self.chip_gain
        result["chips_created"] = self.chip_gain  # 标记创造了新筹码

        return result


class MudaSkill(Skill):
    """
    迪奥的「木大！」技能
    每当一位玩家弃牌，获得5枚筹码；当有人开牌时，失去10枚筹码
    """
    
    def __init__(self):
        super().__init__(
            name="木大！",
            description="每当一位玩家弃牌，获得5枚筹码；当有人开牌时，失去10枚筹码",
            trigger_point=TriggerPoint.PLAYER_FOLD,
            max_uses_per_round=999  # 无使用次数限制
        )
        self.fold_chip_gain = 5  # 玩家弃牌时获得的筹码
        self.showdown_chip_loss = 10  # 开牌时失去的筹码
    
    def can_activate(self, game_state: 'GameState', player: 'Player') -> bool:
        # 根据触发点不同有不同的激活条件
        if game_state.current_trigger == TriggerPoint.PLAYER_FOLD:
            return True
        elif game_state.current_trigger == TriggerPoint.BEFORE_SHOWDOWN:
            return True
        return False
    
    def activate(self, game_state: 'GameState', player: 'Player') -> Dict[str, Any]:
        result = super().activate(game_state, player)

        if game_state.current_trigger == TriggerPoint.PLAYER_FOLD:
            # 玩家弃牌时，直接获得新筹码（JoJo特色规则）
            player.chips += self.fold_chip_gain
            result["message"] = f"{player.name}使用了技能「{self.name}」，获得了{self.fold_chip_gain}枚筹码！"
            result["chip_gain"] = self.fold_chip_gain
            result["chips_created"] = self.fold_chip_gain  # 标记创造了新筹码

        elif game_state.current_trigger == TriggerPoint.BEFORE_SHOWDOWN:
            # 开牌时，失去筹码（筹码消失，JoJo特色规则）
            loss = min(player.chips, self.showdown_chip_loss)  # 防止负筹码
            player.chips -= loss
            result["message"] = f"{player.name}的技能「{self.name}」被触发，失去了{loss}枚筹码！"
            result["chip_loss"] = loss
            result["chips_destroyed"] = loss  # 标记销毁了筹码

        return result


class RunAwaySkill(Skill):
    """
    乔瑟夫乔斯达的「逃跑」技能
    当筹码数最少时，弃牌可以收回已押注筹码的一半
    """

    def __init__(self):
        super().__init__(
            name="逃跑",
            description="当筹码数最少时，弃牌可以收回已押注筹码的一半",
            trigger_point=TriggerPoint.BEFORE_BETTING,
            max_uses_per_round=1
        )

    def can_activate(self, game_state: 'GameState', player: 'Player') -> bool:
        if not super().can_activate(game_state, player):
            return False

        # 检查是否是筹码最少的玩家
        active_players = [p for p in game_state.players if p.is_active]
        if not active_players:
            return False

        min_chips = min(p.chips for p in active_players)
        if player.chips != min_chips:
            return False

        # 只有在已经押注的情况下才能使用技能
        # （至少要有盲注或已经下注了）
        return player.current_bet > 0

    def activate(self, game_state: 'GameState', player: 'Player') -> Dict[str, Any]:
        result = super().activate(game_state, player)

        # 计算已押注的筹码
        current_bet = player.current_bet

        # 收回一半的押注
        refund_amount = current_bet // 2

        # 归还筹码
        player.chips += refund_amount

        # 剩余的押注保留在current_bet中（会被collect_bets收走）
        # 实际损失 = current_bet - refund_amount

        # 弃牌
        player.fold()

        actual_loss = current_bet - refund_amount
        result["message"] = f"{player.name}使用了技能「{self.name}」，收回了{refund_amount}枚筹码（已押注{current_bet}），实际只损失{actual_loss}枚！"
        result["chips_refunded"] = refund_amount
        result["chips_created"] = refund_amount  # 技能创造了筹码（收回的部分）

        return result


class GoldExperienceSkill(Skill):
    """
    乔鲁诺乔巴拿的「秧歌star」技能
    在开牌前，可以支付20枚筹码，让自己的一张底牌点数+1（花色不变）
    """
    
    def __init__(self):
        super().__init__(
            name="秧歌star",
            description="在开牌前，可以支付20枚筹码，让自己的一张底牌点数+1（花色不变）",
            trigger_point=TriggerPoint.BEFORE_SHOWDOWN,
            max_uses_per_round=1
        )
        self.cost = 20  # 使用技能的筹码成本
    
    def can_activate(self, game_state: 'GameState', player: 'Player') -> bool:
        if not super().can_activate(game_state, player):
            return False
        
        # 检查玩家是否有足够的筹码
        if player.chips < self.cost:
            return False
        
        # 检查玩家是否有手牌
        if not player.hand or len(player.hand.cards) == 0:
            return False
        
        # 检查是否至少有一张牌可以提升点数（A不能再提升）
        from pokergame.card import Card, Rank
        
        # 确保每个元素都是Card对象而不是列表
        upgradable_cards = []
        for item in player.hand.cards:
            if isinstance(item, Card) and item.rank != Rank.ACE:
                upgradable_cards.append(item)
        
        return len(upgradable_cards) > 0
    
    def activate(self, game_state: 'GameState', player: 'Player') -> Dict[str, Any]:
        from pokergame.card import Card, Rank

        # 支付成本到底池（保持筹码守恒）
        player.chips -= self.cost

        # 找出可以提升的牌
        upgradable_cards = []
        for item in player.hand.cards:
            if isinstance(item, Card) and item.rank != Rank.ACE:
                upgradable_cards.append(item)

        if not upgradable_cards:
            # 如果没有可提升的牌，退还筹码
            player.chips += self.cost
            return {
                "success": False,
                "message": f"{player.name}尝试使用技能「{self.name}」失败，没有可以提升的牌！"
            }

        # 选择要提升的牌（这里简单地选第一张）
        card_to_upgrade = upgradable_cards[0]

        # 获取当前牌的花色和点数
        suit = card_to_upgrade.suit
        current_rank = card_to_upgrade.rank

        # 计算新的点数（当前点数+1）
        next_rank_value = current_rank.value + 1
        next_rank = None
        for rank in Rank:
            if rank.value == next_rank_value:
                next_rank = rank
                break

        if next_rank:
            # 创建新牌替换原有的牌
            new_card = Card(suit, next_rank)

            # 在手牌中替换
            idx = player.hand.cards.index(card_to_upgrade)
            player.hand.cards[idx] = new_card

            result = super().activate(game_state, player)
            result["message"] = f"{player.name}使用了技能「{self.name}」，支付了{self.cost}枚筹码，将{card_to_upgrade}提升为{new_card}！"
            result["old_card"] = str(card_to_upgrade)
            result["new_card"] = str(new_card)
            result["pot_addition"] = self.cost  # 标记需要加到底池（保持筹码守恒）
            return result
        else:
            # 如果出现错误，退还筹码
            player.chips += self.cost
            return {
                "success": False,
                "message": f"{player.name}尝试使用技能「{self.name}」失败！"
            }


class KingCrimsonSkill(Skill):
    """
    迪亚波罗的「黑帮老大」技能
    在河牌被派发前，可以改变自己的一张底牌的花色（点数不变）
    """
    
    def __init__(self):
        super().__init__(
            name="黑帮老大",
            description="在河牌被派发前，可以改变自己的一张底牌的花色（点数不变）",
            trigger_point=TriggerPoint.BEFORE_RIVER,
            max_uses_per_round=1
        )
    
    def can_activate(self, game_state: 'GameState', player: 'Player') -> bool:
        if not super().can_activate(game_state, player):
            return False
        
        # 检查玩家是否有手牌
        if not player.hand or len(player.hand.cards) == 0:
            return False
        
        return True
    
    def activate(self, game_state: 'GameState', player: 'Player') -> Dict[str, Any]:
        from pokergame.card import Card, Suit
        
        # 选择要改变花色的牌
        valid_cards = []
        for item in player.hand.cards:
            if isinstance(item, Card):
                valid_cards.append(item)
        
        if not valid_cards:
            return {
                "success": False,
                "message": f"{player.name}尝试使用技能「{self.name}」失败，手牌中没有有效的牌！"
            }
        
        # 选择第一张有效的牌
        card_to_change = valid_cards[0]
        
        # 获取当前牌的花色和点数
        current_suit = card_to_change.suit
        rank = card_to_change.rank
        
        # 随机选择一个不同的花色
        suits = list(Suit)
        suits.remove(current_suit)
        new_suit = random.choice(suits)
        
        # 创建新牌替换原有的牌
        new_card = Card(new_suit, rank)
        
        # 在手牌中替换
        idx = player.hand.cards.index(card_to_change)
        player.hand.cards[idx] = new_card
        
        result = super().activate(game_state, player)
        result["message"] = f"{player.name}使用了技能「{self.name}」，将{card_to_change}的花色改变为{new_card}！"
        result["old_card"] = str(card_to_change)
        result["new_card"] = str(new_card)
        
        return result


# 技能工厂，用于根据技能名称创建技能实例
def create_skill(skill_name: str) -> Optional[Skill]:
    """
    根据技能名称创建对应的技能实例。
    
    参数:
        skill_name: 技能名称
        
    返回:
        技能实例，如果技能名称未知则返回None
    """
    skill_map = {
        "欧拉！": OraOraSkill,
        "木大！": MudaSkill,
        "逃跑": RunAwaySkill,
        "秧歌star": GoldExperienceSkill,
        "黑帮老大": KingCrimsonSkill
    }
    
    skill_class = skill_map.get(skill_name)
    if skill_class:
        return skill_class()
    
    return None 