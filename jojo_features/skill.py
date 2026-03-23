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
    AFTER_SHOWDOWN = auto()   # 摊牌后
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
        self.extra_trigger_points: List[TriggerPoint] = []
        self.optional_trigger_points: List[TriggerPoint] = []
        self.allow_inactive_triggers: List[TriggerPoint] = []
    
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

    def is_optional_at(self, trigger_point: TriggerPoint) -> bool:
        """当前触发点是否属于“可选择发动”"""
        return trigger_point in self.optional_trigger_points

    @staticmethod
    def _skill_params(player: 'Player') -> Dict[str, Any]:
        """从角色JSON元数据中读取 skill.effect_params。"""
        character = getattr(player, "character", None)
        if not character:
            return {}
        params = getattr(character, "skill_effect_params", {}) or {}
        if not isinstance(params, dict):
            return {}
        return params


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
        player.gain_chips(self.chip_gain, count_as_task_event=True)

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
        self.extra_trigger_points = [TriggerPoint.BEFORE_SHOWDOWN]
    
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
            player.gain_chips(self.fold_chip_gain, count_as_task_event=True)
            result["message"] = f"{player.name}使用了技能「{self.name}」，获得了{self.fold_chip_gain}枚筹码！"
            result["chip_gain"] = self.fold_chip_gain
            result["chips_created"] = self.fold_chip_gain  # 标记创造了新筹码

        elif game_state.current_trigger == TriggerPoint.BEFORE_SHOWDOWN:
            # 开牌时，场上每有一位开牌玩家（包含自己）都触发一次扣减
            # 若迪奥参与开牌，标准摊牌至少2人，因此至少扣减20
            reveal_count = len([p for p in game_state.players if p.is_active])
            reveal_count = max(1, reveal_count)
            loss = player.lose_chips(self.showdown_chip_loss * reveal_count)
            result["message"] = (
                f"{player.name}的技能「{self.name}」在开牌时被触发{reveal_count}次，"
                f"共失去了{loss}枚筹码！"
            )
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
        self.optional_trigger_points = [TriggerPoint.BEFORE_BETTING]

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

        # 从当前下注中收回一半
        refund_amount = player.refund_bet(current_bet // 2)

        # 弃牌
        player.fold()

        actual_loss = current_bet - refund_amount
        result["message"] = f"{player.name}使用了技能「{self.name}」，收回了{refund_amount}枚筹码（已押注{current_bet}），实际只损失{actual_loss}枚！"
        result["chips_refunded"] = refund_amount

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
        self.optional_trigger_points = [TriggerPoint.BEFORE_SHOWDOWN]
    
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
        player.lose_chips(self.cost)

        # 找出可以提升的牌
        upgradable_cards = []
        for item in player.hand.cards:
            if isinstance(item, Card) and item.rank != Rank.ACE:
                upgradable_cards.append(item)

        if not upgradable_cards:
            # 如果没有可提升的牌，退还筹码
            player.gain_chips(self.cost, count_as_task_event=False)
            return {
                "success": False,
                "message": f"{player.name}尝试使用技能「{self.name}」失败，没有可以提升的牌！"
            }

        # 随机选择一张可提升的底牌
        card_to_upgrade = random.choice(upgradable_cards)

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
            player.gain_chips(self.cost, count_as_task_event=False)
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
        self.optional_trigger_points = [TriggerPoint.BEFORE_RIVER]
    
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
        
        # 随机选择一张有效的底牌
        card_to_change = random.choice(valid_cards)
        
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


class JolynePeekSkill(Skill):
    """
    空条徐伦的「乔家之女」技能
    在发出公共牌前可支付筹码查看下一张公共牌（每局一次）。
    """

    def __init__(self):
        super().__init__(
            name="乔家之女",
            description="在翻牌前/发公共牌前支付筹码查看下一张公共牌，每局限1次",
            trigger_point=TriggerPoint.BEFORE_FLOP,
            max_uses_per_round=1,
        )
        self.extra_trigger_points = [TriggerPoint.BEFORE_TURN, TriggerPoint.BEFORE_RIVER]
        self.optional_trigger_points = [TriggerPoint.BEFORE_FLOP, TriggerPoint.BEFORE_TURN, TriggerPoint.BEFORE_RIVER]

    def _get_cost(self, game_state: 'GameState', player: 'Player') -> int:
        params = self._skill_params(player)
        base_cost = int(params.get("cost", 15))
        reduction_cfg = params.get("cost_reduction_if", {}) or {}
        ally_id = reduction_cfg.get("ally_id", "jotaro")
        reduction = int(reduction_cfg.get("reduction", 0))

        for p in game_state.players:
            if p == player or not p.is_active:
                continue
            character = getattr(p, "character", None)
            if character and getattr(character, "id", None) == ally_id:
                return max(0, base_cost - reduction)
        return max(0, base_cost)

    def can_activate(self, game_state: 'GameState', player: 'Player') -> bool:
        if not super().can_activate(game_state, player):
            return False

        game = getattr(game_state, "game", None)
        if not game:
            return False
        if not game.table.deck.cards:
            return False

        return player.chips >= self._get_cost(game_state, player)

    def activate(self, game_state: 'GameState', player: 'Player') -> Dict[str, Any]:
        game = getattr(game_state, "game", None)
        if not game or not game.table.deck.cards:
            return {"success": False, "message": f"{player.name}尝试使用技能「{self.name}」失败，牌堆为空。"}

        cost = self._get_cost(game_state, player)
        paid = player.lose_chips(cost)
        next_card = game.table.deck.cards[-1]

        result = super().activate(game_state, player)
        result["message"] = f"{player.name}使用了技能「{self.name}」，支付{paid}筹码并查看了下一张公共牌：{next_card}"
        result["peeked_card"] = str(next_card)
        result["chip_loss"] = paid
        result["chips_destroyed"] = paid
        return result


class KiraBombCardSkill(Skill):
    """
    吉良吉影的「留了一手」技能
    翻牌前标记一张底牌为炸弹；若该牌进入最终组合，摊牌时令其他开牌玩家失去筹码并转移给自己。
    """

    def __init__(self):
        super().__init__(
            name="留了一手",
            description="翻牌前将一张底牌标记为炸弹；若该牌用于最终组合，其他玩家失去筹码归自己",
            trigger_point=TriggerPoint.BEFORE_FLOP,
            max_uses_per_round=999,
        )
        self.optional_trigger_points = [TriggerPoint.BEFORE_FLOP]
        self.extra_trigger_points = [TriggerPoint.BEFORE_SHOWDOWN]
        self._bomb_card: Optional['Card'] = None
        self._bomb_marked = False
        self._bomb_resolved = False

    def reset_for_new_round(self):
        super().reset_for_new_round()
        self._bomb_card = None
        self._bomb_marked = False
        self._bomb_resolved = False

    def _choose_card_index(self, game_state: 'GameState', player: 'Player') -> int:
        cards = list(getattr(player.hand, "cards", []))
        if len(cards) <= 1:
            return 0

        game = getattr(game_state, "game", None)
        if not game:
            return random.randrange(len(cards))

        options = list(range(1, len(cards) + 1))
        chosen = game._choose_int_from_options(
            player=player,
            options=options,
            prompt=f"请选择要标记为炸弹的底牌序号(1-{len(cards)}): ",
            decision_key=f"skill:{self.name}:bomb_card_index",
            trigger_point=game_state.current_trigger,
            metadata={"skill_name": self.name},
        )
        return max(0, min(len(cards) - 1, int(chosen) - 1))

    def can_activate(self, game_state: 'GameState', player: 'Player') -> bool:
        cards = list(getattr(player.hand, "cards", []))
        if game_state.current_trigger == TriggerPoint.BEFORE_FLOP:
            return bool(cards) and not self._bomb_marked
        if game_state.current_trigger == TriggerPoint.BEFORE_SHOWDOWN:
            return self._bomb_marked and not self._bomb_resolved and self._bomb_card is not None
        return False

    def activate(self, game_state: 'GameState', player: 'Player') -> Dict[str, Any]:
        from pokergame.evaluator import Evaluator

        if game_state.current_trigger == TriggerPoint.BEFORE_FLOP:
            cards = list(getattr(player.hand, "cards", []))
            if not cards:
                return {"success": False, "message": f"{player.name}没有可标记的底牌。"}

            selected_idx = self._choose_card_index(game_state, player)
            self._bomb_card = cards[selected_idx]
            self._bomb_marked = True

            result = super().activate(game_state, player)
            result["message"] = f"{player.name}使用了技能「{self.name}」，将{self._bomb_card}标记为炸弹牌。"
            result["bomb_card"] = str(self._bomb_card)
            return result

        if game_state.current_trigger != TriggerPoint.BEFORE_SHOWDOWN:
            return {"success": False, "message": f"{player.name}当前无法发动技能「{self.name}」。"}

        self._bomb_resolved = True
        evaluator = Evaluator()
        all_cards = list(player.hand.cards) + list(game_state.community_cards)
        if len(all_cards) < 5 or self._bomb_card is None:
            return {"success": True, "message": f"{player.name}的炸弹牌未触发。"}

        result_hand = evaluator.evaluate(all_cards)
        if self._bomb_card not in result_hand.cards:
            return {"success": True, "message": f"{player.name}的炸弹牌未进入最终组合，效果未触发。"}

        params = self._skill_params(player)
        chips_lost = int(params.get("chips_lost_per_opponent", 20))
        opponents = [p for p in game_state.players if p != player and p.is_active]

        total_gain = 0
        for opp in opponents:
            loss = opp.lose_chips(chips_lost)
            total_gain += loss

        if total_gain > 0:
            player.gain_chips(total_gain, count_as_task_event=True)
        return {
            "success": True,
            "message": f"{player.name}的炸弹牌生效，夺取了{total_gain}筹码。",
            "chip_gain": total_gain,
            "affected_opponents": [p.name for p in opponents],
        }


class PolnareffRevealSkill(Skill):
    """
    波鲁那雷夫的「骑士精神」技能
    下注前可公开一张底牌并获得筹码奖励（每局一次）。
    """

    def __init__(self):
        super().__init__(
            name="骑士精神",
            description="下注前可公开一张底牌获得筹码，若承太郎或乔瑟夫在场则额外加成",
            trigger_point=TriggerPoint.BEFORE_BETTING,
            max_uses_per_round=1,
        )
        self.optional_trigger_points = [TriggerPoint.BEFORE_BETTING]

    def _choose_card_index(self, game_state: 'GameState', player: 'Player') -> int:
        cards = list(getattr(player.hand, "cards", []))
        if len(cards) <= 1:
            return 0
        game = getattr(game_state, "game", None)
        if not game:
            return random.randrange(len(cards))

        options = list(range(1, len(cards) + 1))
        chosen = game._choose_int_from_options(
            player=player,
            options=options,
            prompt=f"请选择要公开的底牌序号(1-{len(cards)}): ",
            decision_key=f"skill:{self.name}:reveal_card_index",
            trigger_point=game_state.current_trigger,
            metadata={"skill_name": self.name},
        )
        return max(0, min(len(cards) - 1, int(chosen) - 1))

    def can_activate(self, game_state: 'GameState', player: 'Player') -> bool:
        if not super().can_activate(game_state, player):
            return False
        return len(getattr(player.hand, "cards", [])) > 0

    def activate(self, game_state: 'GameState', player: 'Player') -> Dict[str, Any]:
        cards = list(getattr(player.hand, "cards", []))
        if not cards:
            return {"success": False, "message": f"{player.name}没有可公开的底牌。"}

        params = self._skill_params(player)
        base_gain = int(params.get("chips_on_reveal", 15))
        bonus_cfg = params.get("bonus_chips_if_allies", {}) or {}

        has_bonus_ally = False
        for ally_id in bonus_cfg.keys():
            for p in game_state.players:
                if p == player or not p.is_active:
                    continue
                character = getattr(p, "character", None)
                if character and getattr(character, "id", None) == ally_id:
                    has_bonus_ally = True
                    break
            if has_bonus_ally:
                break

        bonus_gain = 0
        if has_bonus_ally:
            bonus_gain = max(int(v) for v in bonus_cfg.values()) if bonus_cfg else 0

        chosen_idx = self._choose_card_index(game_state, player)
        revealed = cards[chosen_idx]
        total_gain = base_gain + bonus_gain
        player.gain_chips(total_gain, count_as_task_event=True)

        result = super().activate(game_state, player)
        result["message"] = f"{player.name}公开了底牌{revealed}，通过「{self.name}」获得{total_gain}筹码。"
        result["revealed_card"] = str(revealed)
        result["chip_gain"] = total_gain
        result["chips_created"] = total_gain
        return result


class JosukeRefundSkill(Skill):
    """
    东方仗助的「修复之心」技能
    摊牌后可支付筹码，返还一名本局亏损玩家的一半损失（每局一次）。
    """

    def __init__(self):
        super().__init__(
            name="修复之心",
            description="摊牌后支付筹码，返还任意一名玩家本局损失的一半",
            trigger_point=TriggerPoint.AFTER_SHOWDOWN,
            max_uses_per_round=1,
        )
        self.optional_trigger_points = [TriggerPoint.AFTER_SHOWDOWN]

    def _get_cost(self, game_state: 'GameState', player: 'Player') -> int:
        params = self._skill_params(player)
        base_cost = int(params.get("cost", 20))
        reduction_cfg = params.get("cost_reduction_if", {}) or {}
        ally_id = reduction_cfg.get("ally_id", "jotaro")
        reduction = int(reduction_cfg.get("reduction", 0))

        for p in game_state.players:
            if p == player:
                continue
            character = getattr(p, "character", None)
            if character and getattr(character, "id", None) == ally_id:
                return max(0, base_cost - reduction)
        return max(0, base_cost)

    @staticmethod
    def _round_losses(game_state: 'GameState', player: 'Player') -> Dict['Player', int]:
        game = getattr(game_state, "game", None)
        if not game:
            return {}

        start_snapshot = getattr(game, "round_start_chips", {}) or {}
        losses: Dict['Player', int] = {}
        for p in game_state.players:
            if p == player:
                continue
            start_chips = start_snapshot.get(p.name)
            if start_chips is None:
                continue
            loss = int(start_chips) - int(p.chips)
            if loss > 0:
                losses[p] = loss
        return losses

    def can_activate(self, game_state: 'GameState', player: 'Player') -> bool:
        if not super().can_activate(game_state, player):
            return False

        if player.chips < self._get_cost(game_state, player):
            return False

        losses = self._round_losses(game_state, player)
        return len(losses) > 0

    def activate(self, game_state: 'GameState', player: 'Player') -> Dict[str, Any]:
        params = self._skill_params(player)
        ratio = float(params.get("refund_ratio", 0.5))
        losses = self._round_losses(game_state, player)
        if not losses:
            return {"success": False, "message": f"{player.name}尝试使用技能「{self.name}」失败，没有可修复目标。"}

        targets = list(losses.keys())
        game = getattr(game_state, "game", None)
        if game:
            options = list(range(1, len(targets) + 1))
            chosen = game._choose_int_from_options(
                player=player,
                options=options,
                prompt=f"请选择修复目标(1-{len(targets)}): ",
                decision_key=f"skill:{self.name}:target_player",
                trigger_point=game_state.current_trigger,
                metadata={"skill_name": self.name, "targets": [p.name for p in targets]},
            )
            target = targets[max(0, min(len(targets) - 1, int(chosen) - 1))]
        else:
            target = random.choice(targets)

        cost = self._get_cost(game_state, player)
        paid = player.lose_chips(cost)
        refund_amount = int(losses[target] * ratio)
        gained = target.gain_chips(refund_amount, count_as_task_event=True)

        result = super().activate(game_state, player)
        result["message"] = (
            f"{player.name}使用了技能「{self.name}」，支付{paid}筹码，返还{target.name} {gained}筹码。"
        )
        result["target_player"] = target.name
        result["chip_loss"] = paid
        result["chip_refund"] = gained
        result["chips_destroyed"] = paid
        result["chips_created"] = gained
        return result


class PucciStealSkill(Skill):
    """
    普奇的「记忆窃取者」技能
    在本局首个下注轮前封禁一名对手技能，获得其技能直至该目标弃牌；
    若为特定目标还会额外偷取筹码（每局一次）。
    """

    def __init__(self):
        super().__init__(
            name="记忆窃取者",
            description="本局首个下注轮前支付筹码夺取某玩家技能并封禁其技能，直至该目标弃牌",
            trigger_point=TriggerPoint.BEFORE_BETTING,
            max_uses_per_round=1,
        )
        self.optional_trigger_points = [TriggerPoint.BEFORE_BETTING]
        self._stolen_skill: Optional[Skill] = None
        self._stolen_params: Dict[str, Any] = {}
        self._stolen_target_name: Optional[str] = None
        self._stolen_target_ref: Optional['Player'] = None
        self.extra_trigger_points = [TriggerPoint.PLAYER_FOLD]

    def reset_for_new_round(self):
        super().reset_for_new_round()
        self._clear_stolen_state(unlock_target=True)
        self.extra_trigger_points = [TriggerPoint.PLAYER_FOLD]

    def _sync_extra_triggers(self):
        triggers = {TriggerPoint.PLAYER_FOLD}
        if self._stolen_skill:
            triggers.add(self._stolen_skill.trigger_point)
            for t in getattr(self._stolen_skill, "extra_trigger_points", []):
                triggers.add(t)
        # 主触发点由 Game 自动加入，不必重复添加
        triggers.discard(self.trigger_point)
        self.extra_trigger_points = list(triggers)

    def _clear_stolen_state(self, unlock_target: bool):
        if unlock_target and self._stolen_target_ref is not None:
            self._stolen_target_ref.is_skill_suppressed = False
        self._stolen_skill = None
        self._stolen_params = {}
        self._stolen_target_name = None
        self._stolen_target_ref = None
        self._sync_extra_triggers()

    def _last_folded_player_name(self, game_state: 'GameState') -> Optional[str]:
        for event in reversed(getattr(game_state, "event_history", [])):
            if event.get("type") == "player_fold":
                data = event.get("data", {}) or {}
                return data.get("player")
        return None

    def _eligible_targets(self, game_state: 'GameState', player: 'Player') -> List['Player']:
        targets: List['Player'] = []
        for p in game_state.players:
            if p == player or not p.is_active:
                continue
            if not getattr(p, "skill", None):
                continue
            if getattr(p, "is_skill_suppressed", False):
                continue
            targets.append(p)
        return targets

    def _can_activate_own_steal(self, game_state: 'GameState', player: 'Player') -> bool:
        if game_state.current_trigger != TriggerPoint.BEFORE_BETTING:
            return False
        if game_state.current_stage != "preflop":
            return False
        if not super().can_activate(game_state, player):
            return False
        params = self._skill_params(player)
        cost = int(params.get("cost", 20))
        if player.chips < cost:
            return False
        return len(self._eligible_targets(game_state, player)) > 0

    def _can_activate_borrowed(self, game_state: 'GameState', player: 'Player') -> bool:
        if not self._stolen_skill or not self._stolen_target_name:
            return False
        target = self._stolen_target_ref
        if target is None or not target.is_active:
            self._clear_stolen_state(unlock_target=True)
            return False

        stolen_triggers = [self._stolen_skill.trigger_point] + list(getattr(self._stolen_skill, "extra_trigger_points", []))
        if game_state.current_trigger not in stolen_triggers:
            return False

        # 借用技能时，临时使用目标角色参数，确保按被夺取技能原参数执行
        character = getattr(player, "character", None)
        if character is None:
            return self._stolen_skill.can_activate(game_state, player)
        old_params = getattr(character, "skill_effect_params", {})
        try:
            character.skill_effect_params = dict(self._stolen_params)
            return self._stolen_skill.can_activate(game_state, player)
        finally:
            character.skill_effect_params = old_params

    def is_optional_at(self, trigger_point: TriggerPoint) -> bool:
        if self._stolen_skill:
            stolen_triggers = [self._stolen_skill.trigger_point] + list(getattr(self._stolen_skill, "extra_trigger_points", []))
            if trigger_point in stolen_triggers:
                return self._stolen_skill.is_optional_at(trigger_point)
        return trigger_point in self.optional_trigger_points

    def can_activate(self, game_state: 'GameState', player: 'Player') -> bool:
        if game_state.current_trigger == TriggerPoint.PLAYER_FOLD:
            return self._stolen_target_name is not None and self._last_folded_player_name(game_state) == self._stolen_target_name

        if self._can_activate_own_steal(game_state, player):
            return True
        return self._can_activate_borrowed(game_state, player)

    def activate(self, game_state: 'GameState', player: 'Player') -> Dict[str, Any]:
        if game_state.current_trigger == TriggerPoint.PLAYER_FOLD:
            folded_name = self._last_folded_player_name(game_state)
            if self._stolen_target_name and folded_name == self._stolen_target_name:
                self._clear_stolen_state(unlock_target=True)
                return {
                    "success": True,
                    "message": f"{player.name}借来的技能因目标{folded_name}弃牌而失效。"
                }
            return {"success": False, "message": f"{player.name}当前没有需要失效的借用技能。"}

        if self._can_activate_own_steal(game_state, player):
            return self._activate_own_steal(game_state, player)
        if self._can_activate_borrowed(game_state, player):
            return self._activate_borrowed(game_state, player)
        return {"success": False, "message": f"{player.name}当前无法发动技能「{self.name}」。"}

    def _activate_own_steal(self, game_state: 'GameState', player: 'Player') -> Dict[str, Any]:
        params = self._skill_params(player)
        cost = int(params.get("cost", 20))
        bonus_cfg = params.get("bonus_vs_targets", {}) or {}
        targets = self._eligible_targets(game_state, player)
        if not targets:
            return {"success": False, "message": f"{player.name}尝试使用技能「{self.name}」失败，没有可选目标。"}

        game = getattr(game_state, "game", None)
        if game:
            options = list(range(1, len(targets) + 1))
            chosen = game._choose_int_from_options(
                player=player,
                options=options,
                prompt=f"请选择夺取目标(1-{len(targets)}): ",
                decision_key=f"skill:{self.name}:target_player",
                trigger_point=game_state.current_trigger,
                metadata={"skill_name": self.name, "targets": [p.name for p in targets]},
            )
            target = targets[max(0, min(len(targets) - 1, int(chosen) - 1))]
        else:
            target = random.choice(targets)

        paid = player.lose_chips(cost)
        target.is_skill_suppressed = True
        self._stolen_target_name = target.name
        self._stolen_target_ref = target
        self._stolen_params = dict(getattr(getattr(target, "character", None), "skill_effect_params", {}) or {})
        self._stolen_skill = create_skill(target.skill.name) if getattr(target, "skill", None) else None
        self._sync_extra_triggers()

        character = getattr(target, "character", None)
        target_id = getattr(character, "id", None) if character else None
        bonus = int(bonus_cfg.get(target_id, 0)) if target_id else 0
        stolen = 0
        if bonus > 0:
            stolen = target.lose_chips(bonus)
            player.gain_chips(stolen, count_as_task_event=True)

        result = super().activate(game_state, player)
        stolen_skill_name = self._stolen_skill.name if self._stolen_skill else "无可借用技能"
        result["message"] = (
            f"{player.name}使用了技能「{self.name}」，封禁了{target.name}的技能并借用了「{stolen_skill_name}」"
            f"{'，并额外夺取了' + str(stolen) + '筹码' if stolen > 0 else ''}。"
        )
        result["target_player"] = target.name
        result["stolen_skill"] = stolen_skill_name
        result["chip_loss"] = paid
        result["chip_gain"] = stolen
        result["chips_destroyed"] = paid
        return result

    def _activate_borrowed(self, game_state: 'GameState', player: 'Player') -> Dict[str, Any]:
        if not self._stolen_skill:
            return {"success": False, "message": f"{player.name}当前没有可借用技能。"}

        character = getattr(player, "character", None)
        if character is None:
            result = self._stolen_skill.activate(game_state, player)
        else:
            old_params = getattr(character, "skill_effect_params", {})
            try:
                character.skill_effect_params = dict(self._stolen_params)
                result = self._stolen_skill.activate(game_state, player)
            finally:
                character.skill_effect_params = old_params

        if result.get("success"):
            original_message = result.get("message", "")
            if original_message:
                result["message"] = f"{player.name}通过「{self.name}」借用技能：{original_message}"
        return result


class RohanCallWaiverSkill(Skill):
    """
    岸边露伴「但是我拒绝」
    下注轮开始前可将“本轮当前需要补齐的跟注差额”直接豁免（一次/局）。
    """

    def __init__(self):
        super().__init__(
            name="但是我拒绝",
            description="在下注前若需要跟注，可选择以0筹码完成本轮当前跟注",
            trigger_point=TriggerPoint.BEFORE_BETTING,
            max_uses_per_round=1,
        )
        self.optional_trigger_points = [TriggerPoint.BEFORE_BETTING]

    def _penalty_cost(self, game_state: 'GameState', player: 'Player') -> int:
        params = self._skill_params(player)
        cfg = params.get("penalty_if", {}) or {}
        ally_id = cfg.get("ally_id", "josuke")
        penalty = int(cfg.get("penalty_chips", 10))
        for p in game_state.players:
            if p == player:
                continue
            character = getattr(p, "character", None)
            if character and getattr(character, "id", None) == ally_id:
                return max(0, penalty)
        return 0

    def can_activate(self, game_state: 'GameState', player: 'Player') -> bool:
        if not super().can_activate(game_state, player):
            return False
        if game_state.current_trigger != TriggerPoint.BEFORE_BETTING:
            return False

        to_call = max(0, game_state.current_bet - player.current_bet)
        if to_call <= 0:
            return False

        return player.chips >= self._penalty_cost(game_state, player)

    def activate(self, game_state: 'GameState', player: 'Player') -> Dict[str, Any]:
        to_call = max(0, game_state.current_bet - player.current_bet)
        if to_call <= 0:
            return {"success": False, "message": f"{player.name}当前无需跟注，无法发动技能「{self.name}」。"}

        penalty = self._penalty_cost(game_state, player)
        paid = player.lose_chips(penalty)
        player.current_bet += to_call
        player.waived_current_bet += to_call

        result = super().activate(game_state, player)
        result["message"] = (
            f"{player.name}使用了技能「{self.name}」，本轮当前跟注差额{to_call}被豁免"
            f"{'，并支付了' + str(paid) + '筹码惩罚' if paid > 0 else ''}。"
        )
        result["waived_call_amount"] = to_call
        if paid > 0:
            result["chip_loss"] = paid
            result["chips_destroyed"] = paid
        return result


class KakyoinRevealSuitSkill(Skill):
    """
    花京院典明「迪奥的替身是…」
    首个下注轮前支付筹码，公开一名对手一张底牌的花色（一次/局）。
    """

    def __init__(self):
        super().__init__(
            name="迪奥的替身是…",
            description="首个下注轮前公开一名对手一张底牌花色",
            trigger_point=TriggerPoint.BEFORE_BETTING,
            max_uses_per_round=1,
        )
        self.optional_trigger_points = [TriggerPoint.BEFORE_BETTING]

    def _cost(self, game_state: 'GameState', player: 'Player') -> int:
        params = self._skill_params(player)
        base = int(params.get("cost", 15))
        reduction_cfg = params.get("cost_reduction_if", {}) or {}
        ally_id = reduction_cfg.get("ally_id", "jotaro")
        reduction = int(reduction_cfg.get("reduction", 0))
        for p in game_state.players:
            if p == player:
                continue
            character = getattr(p, "character", None)
            if character and getattr(character, "id", None) == ally_id:
                return max(0, base - reduction)
        return max(0, base)

    def _targets(self, game_state: 'GameState', player: 'Player') -> List['Player']:
        return [
            p for p in game_state.players
            if p != player and p.is_active and getattr(p.hand, "cards", [])
        ]

    def can_activate(self, game_state: 'GameState', player: 'Player') -> bool:
        if not super().can_activate(game_state, player):
            return False
        if game_state.current_trigger != TriggerPoint.BEFORE_BETTING:
            return False
        if game_state.current_stage != "preflop":
            return False
        if not self._targets(game_state, player):
            return False
        return player.chips >= self._cost(game_state, player)

    def activate(self, game_state: 'GameState', player: 'Player') -> Dict[str, Any]:
        game = getattr(game_state, "game", None)
        targets = self._targets(game_state, player)
        if not targets:
            return {"success": False, "message": f"{player.name}尝试使用技能「{self.name}」失败，没有可选目标。"}

        if game:
            target_idx = game._choose_int_from_options(
                player=player,
                options=list(range(1, len(targets) + 1)),
                prompt=f"请选择目标玩家(1-{len(targets)}): ",
                decision_key=f"skill:{self.name}:target_player",
                trigger_point=game_state.current_trigger,
                metadata={"skill_name": self.name, "targets": [p.name for p in targets]},
            )
            target = targets[max(0, min(len(targets) - 1, int(target_idx) - 1))]
        else:
            target = random.choice(targets)

        cards = list(target.hand.cards)
        if game:
            card_idx = game._choose_int_from_options(
                player=player,
                options=list(range(1, len(cards) + 1)),
                prompt=f"请选择要公开花色的底牌序号(1-{len(cards)}): ",
                decision_key=f"skill:{self.name}:target_card_index",
                trigger_point=game_state.current_trigger,
                metadata={"skill_name": self.name, "target_player": target.name},
            )
            chosen_card = cards[max(0, min(len(cards) - 1, int(card_idx) - 1))]
        else:
            chosen_card = random.choice(cards)

        cost = self._cost(game_state, player)
        paid = player.lose_chips(cost)
        result = super().activate(game_state, player)
        result["message"] = (
            f"{player.name}使用了技能「{self.name}」，支付{paid}筹码，公开了{target.name}一张底牌的花色：{chosen_card.suit}"
        )
        result["target_player"] = target.name
        result["revealed_property"] = "suit"
        result["revealed_value"] = str(chosen_card.suit)
        result["chip_loss"] = paid
        result["chips_destroyed"] = paid
        return result


class EmporioDepositSkill(Skill):
    """
    安波利欧「存款小屋」
    BEFORE_SHOWDOWN 收存款，AFTER_SHOWDOWN 返还并收取保管费。
    """

    def __init__(self):
        super().__init__(
            name="存款小屋",
            description="开牌前其他活跃玩家可存筹码，开牌后返还；每存一人获得保管费",
            trigger_point=TriggerPoint.BEFORE_SHOWDOWN,
            max_uses_per_round=1,
        )
        self.optional_trigger_points = [TriggerPoint.BEFORE_SHOWDOWN]
        self.extra_trigger_points = [TriggerPoint.AFTER_SHOWDOWN]
        self.allow_inactive_triggers = [TriggerPoint.AFTER_SHOWDOWN]
        self._vault: Dict[str, int] = {}
        self._returned = False

    def reset_for_new_round(self):
        super().reset_for_new_round()
        self._vault = {}
        self._returned = False

    def can_activate(self, game_state: 'GameState', player: 'Player') -> bool:
        if game_state.current_trigger == TriggerPoint.BEFORE_SHOWDOWN:
            if not super().can_activate(game_state, player):
                return False
            others = [p for p in game_state.players if p != player and p.is_active and p.chips > 0]
            return len(others) > 0 and not self._vault

        if game_state.current_trigger == TriggerPoint.AFTER_SHOWDOWN:
            return bool(self._vault) and not self._returned

        return False

    def activate(self, game_state: 'GameState', player: 'Player') -> Dict[str, Any]:
        params = self._skill_params(player)
        max_deposit = int(params.get("max_deposit", 20))
        fee_per_player = int(params.get("fee_per_player", 2))
        game = getattr(game_state, "game", None)

        if game_state.current_trigger == TriggerPoint.BEFORE_SHOWDOWN:
            self._vault = {}
            depositors = []
            for depositor in [p for p in game_state.players if p != player and p.is_active and p.chips > 0]:
                do_deposit = True
                if game:
                    do_deposit = game._choose_yes_no(
                        depositor,
                        f"是否向{player.name}存入筹码？(y/n): ",
                        decision_key=f"skill:{self.name}:deposit_yes:{player.name}",
                        trigger_point=game_state.current_trigger,
                        metadata={"skill_name": self.name, "vault_owner": player.name},
                    )
                if not do_deposit:
                    continue

                upper = min(max_deposit, depositor.chips)
                if upper <= 0:
                    continue
                amount = upper
                if game and upper > 1:
                    amount = game._choose_int_from_options(
                        depositor,
                        list(range(1, upper + 1)),
                        f"请输入存入筹码数量(1-{upper}): ",
                        decision_key=f"skill:{self.name}:deposit_amount:{depositor.name}",
                        trigger_point=game_state.current_trigger,
                        metadata={"skill_name": self.name, "vault_owner": player.name},
                    )
                paid = depositor.lose_chips(int(amount))
                if paid <= 0:
                    continue
                self._vault[depositor.name] = self._vault.get(depositor.name, 0) + paid
                depositors.append(depositor.name)

            fee_gain = fee_per_player * len(depositors)
            if fee_gain > 0:
                player.gain_chips(fee_gain, count_as_task_event=True)

            result = super().activate(game_state, player)
            result["message"] = f"{player.name}使用了技能「{self.name}」，已存入{len(depositors)}人筹码，获得保管费{fee_gain}。"
            result["depositors"] = depositors
            result["vault_total"] = sum(self._vault.values())
            if fee_gain > 0:
                result["chips_created"] = fee_gain
            return result

        if game_state.current_trigger == TriggerPoint.AFTER_SHOWDOWN:
            returned_total = 0
            for owner_name, amount in list(self._vault.items()):
                if amount <= 0:
                    continue
                owner = next((p for p in game_state.players if p.name == owner_name), None)
                if owner:
                    owner.gain_chips(amount, count_as_task_event=False)
                    returned_total += amount
            self._vault = {}
            self._returned = True
            return {
                "success": True,
                "message": f"{player.name}的小屋返还了{returned_total}枚存款筹码。",
                "returned_total": returned_total,
            }

        return {"success": False, "message": f"{player.name}当前无法发动技能「{self.name}」。"}


class BucciaratiBetOnLoserSkill(Skill):
    """
    布加拉提「反叛的觉悟」
    弃牌时可下注一名活跃对手“本局不获胜”，AFTER_SHOWDOWN 结算。
    """

    def __init__(self):
        super().__init__(
            name="反叛的觉悟",
            description="弃牌时可押注一名活跃玩家本局不获胜，摊牌后结算",
            trigger_point=TriggerPoint.PLAYER_FOLD,
            max_uses_per_round=1,
        )
        self.optional_trigger_points = [TriggerPoint.PLAYER_FOLD]
        self.extra_trigger_points = [TriggerPoint.AFTER_SHOWDOWN]
        self.allow_inactive_triggers = [TriggerPoint.PLAYER_FOLD, TriggerPoint.AFTER_SHOWDOWN]
        self._target_name: Optional[str] = None
        self._wager = 0
        self._resolved = False

    def reset_for_new_round(self):
        super().reset_for_new_round()
        self._target_name = None
        self._wager = 0
        self._resolved = False

    @staticmethod
    def _last_folded_player_name(game_state: 'GameState') -> Optional[str]:
        for event in reversed(getattr(game_state, "event_history", [])):
            if event.get("type") == "player_fold":
                data = event.get("data", {}) or {}
                return data.get("player")
        return None

    def can_activate(self, game_state: 'GameState', player: 'Player') -> bool:
        if game_state.current_trigger == TriggerPoint.PLAYER_FOLD:
            if not super().can_activate(game_state, player):
                return False
            if self._last_folded_player_name(game_state) != player.name:
                return False
            if player.chips <= 0:
                return False
            active_others = [p for p in game_state.players if p.name != player.name and p.is_active]
            return len(active_others) > 0

        if game_state.current_trigger == TriggerPoint.AFTER_SHOWDOWN:
            return self._wager > 0 and not self._resolved and self._target_name is not None

        return False

    def activate(self, game_state: 'GameState', player: 'Player') -> Dict[str, Any]:
        params = self._skill_params(player)
        max_bet = int(params.get("max_bet", 50))
        multiplier = int(params.get("payout_multiplier", 2))
        game = getattr(game_state, "game", None)

        if game_state.current_trigger == TriggerPoint.PLAYER_FOLD:
            candidates = [p for p in game_state.players if p.name != player.name and p.is_active]
            if not candidates:
                return {"success": False, "message": f"{player.name}弃牌后没有可押注目标。"}

            if game:
                target_idx = game._choose_int_from_options(
                    player=player,
                    options=list(range(1, len(candidates) + 1)),
                    prompt=f"请选择押注目标(1-{len(candidates)}): ",
                    decision_key=f"skill:{self.name}:target_player",
                    trigger_point=game_state.current_trigger,
                    metadata={"skill_name": self.name, "targets": [p.name for p in candidates]},
                )
                target = candidates[max(0, min(len(candidates) - 1, int(target_idx) - 1))]
            else:
                target = random.choice(candidates)

            upper = min(max_bet, player.chips)
            if upper <= 0:
                return {"success": False, "message": f"{player.name}筹码不足，无法押注。"}
            wager = upper
            if game and upper > 1:
                wager = game._choose_int_from_options(
                    player=player,
                    options=list(range(1, upper + 1)),
                    prompt=f"请输入押注金额(1-{upper}): ",
                    decision_key=f"skill:{self.name}:wager_amount",
                    trigger_point=game_state.current_trigger,
                    metadata={"skill_name": self.name, "target_player": target.name},
                )

            paid = player.lose_chips(int(wager))
            self._target_name = target.name
            self._wager = paid
            self._resolved = False

            result = super().activate(game_state, player)
            result["message"] = f"{player.name}使用了技能「{self.name}」，押注{paid}筹码赌{target.name}本局不获胜。"
            result["target_player"] = target.name
            result["wager"] = paid
            return result

        if game_state.current_trigger == TriggerPoint.AFTER_SHOWDOWN:
            winners = set(getattr(game, "last_showdown_winners", set())) if game else set()
            target_won = self._target_name in winners
            payout = 0
            if not target_won and self._wager > 0:
                payout = self._wager * multiplier
                player.gain_chips(payout, count_as_task_event=True)

            self._resolved = True
            result = {
                "success": True,
                "message": (
                    f"{player.name}的「{self.name}」结算：目标{self._target_name}"
                    f"{'获胜，押注失败' if target_won else '未获胜，押注成功'}。"
                ),
                "target_player": self._target_name,
                "wager": self._wager,
                "payout": payout,
            }
            if payout > 0:
                result["chips_created"] = payout
            return result

        return {"success": False, "message": f"{player.name}当前无法发动技能「{self.name}」。"}


class AnasuiCopyByParitySkill(Skill):
    """
    安娜苏「求婚狂」
    根据底牌点数和奇偶复制技能（奇：徐伦；偶：安波利欧），当局可用一次。
    """

    def __init__(self):
        super().__init__(
            name="求婚狂",
            description="根据底牌点数和奇偶复制技能（奇=徐伦，偶=安波利欧）",
            trigger_point=TriggerPoint.ROUND_START,
            max_uses_per_round=999,
        )
        # ROUND_START 在当前流程早于发底牌，补一个 BEFORE_FLOP 兜底初始化时机
        self.extra_trigger_points = [TriggerPoint.BEFORE_FLOP]
        self._borrowed_skill: Optional[Skill] = None
        self._borrowed_params: Dict[str, Any] = {}
        self._borrowed_source = ""
        self._borrowed_used = False

    def reset_for_new_round(self):
        super().reset_for_new_round()
        self._borrowed_skill = None
        self._borrowed_params = {}
        self._borrowed_source = ""
        self._borrowed_used = False
        self._sync_extra_triggers()

    def _sync_extra_triggers(self):
        triggers = {TriggerPoint.BEFORE_FLOP}
        if self._borrowed_skill:
            triggers.add(self._borrowed_skill.trigger_point)
            for t in getattr(self._borrowed_skill, "extra_trigger_points", []):
                triggers.add(t)
        triggers.discard(self.trigger_point)
        self.extra_trigger_points = list(triggers)

    @staticmethod
    def _rank_value_for_parity(card: 'Card') -> int:
        from pokergame.card import Rank
        if card.rank == Rank.ACE:
            return 1
        if card.rank == Rank.JACK:
            return 11
        if card.rank == Rank.QUEEN:
            return 12
        if card.rank == Rank.KING:
            return 13
        return int(card.rank.value)

    def _can_initialize(self, game_state: 'GameState', player: 'Player') -> bool:
        if self._borrowed_skill is not None:
            return False
        if game_state.current_trigger not in {TriggerPoint.ROUND_START, TriggerPoint.BEFORE_FLOP}:
            return False
        return len(getattr(player.hand, "cards", [])) >= 2

    def _can_activate_borrowed(self, game_state: 'GameState', player: 'Player') -> bool:
        if not self._borrowed_skill or self._borrowed_used:
            return False
        triggers = [self._borrowed_skill.trigger_point] + list(getattr(self._borrowed_skill, "extra_trigger_points", []))
        if game_state.current_trigger not in triggers:
            return False

        character = getattr(player, "character", None)
        if character is None:
            return self._borrowed_skill.can_activate(game_state, player)
        old_params = getattr(character, "skill_effect_params", {})
        try:
            character.skill_effect_params = dict(self._borrowed_params)
            return self._borrowed_skill.can_activate(game_state, player)
        finally:
            character.skill_effect_params = old_params

    def is_optional_at(self, trigger_point: TriggerPoint) -> bool:
        if self._borrowed_skill:
            triggers = [self._borrowed_skill.trigger_point] + list(getattr(self._borrowed_skill, "extra_trigger_points", []))
            if trigger_point in triggers:
                return self._borrowed_skill.is_optional_at(trigger_point)
        return False

    def can_activate(self, game_state: 'GameState', player: 'Player') -> bool:
        if self._can_initialize(game_state, player):
            return True
        return self._can_activate_borrowed(game_state, player)

    def activate(self, game_state: 'GameState', player: 'Player') -> Dict[str, Any]:
        if self._can_initialize(game_state, player):
            return self._initialize_borrowed_skill(game_state, player)
        if self._can_activate_borrowed(game_state, player):
            return self._activate_borrowed(game_state, player)
        return {"success": False, "message": f"{player.name}当前无法发动技能「{self.name}」。"}

    def _initialize_borrowed_skill(self, game_state: 'GameState', player: 'Player') -> Dict[str, Any]:
        params = self._skill_params(player)
        odd_target = params.get("target_if_odd", "jolyne")
        even_target = params.get("target_if_even", "emporio")
        cards = list(player.hand.cards)[:2]
        total = sum(self._rank_value_for_parity(card) for card in cards)
        target_id = odd_target if total % 2 == 1 else even_target

        game = getattr(game_state, "game", None)
        if not game:
            return {"success": False, "message": f"{player.name}无法初始化技能复制，缺少游戏上下文。"}

        target_character = next((c for c in game.characters if getattr(c, "id", None) == target_id), None)
        if not target_character:
            return {"success": False, "message": f"{player.name}尝试复制技能失败，未找到目标角色。"}

        borrowed_skill = create_skill(target_character.skill_name)
        if not borrowed_skill:
            return {"success": False, "message": f"{player.name}尝试复制技能失败，目标技能未实现。"}

        self._borrowed_skill = borrowed_skill
        self._borrowed_params = dict(getattr(target_character, "skill_effect_params", {}) or {})
        self._borrowed_source = target_character.name
        self._borrowed_used = False
        self._sync_extra_triggers()
        return {
            "success": True,
            "message": f"{player.name}通过「{self.name}」复制了{target_character.name}的技能「{borrowed_skill.name}」。",
            "borrowed_skill": borrowed_skill.name,
            "borrowed_from": target_character.name,
            "card_sum": total,
        }

    def _activate_borrowed(self, game_state: 'GameState', player: 'Player') -> Dict[str, Any]:
        if not self._borrowed_skill:
            return {"success": False, "message": f"{player.name}当前没有可用复制技能。"}

        character = getattr(player, "character", None)
        if character is None:
            result = self._borrowed_skill.activate(game_state, player)
        else:
            old_params = getattr(character, "skill_effect_params", {})
            try:
                character.skill_effect_params = dict(self._borrowed_params)
                result = self._borrowed_skill.activate(game_state, player)
            finally:
                character.skill_effect_params = old_params

        if result.get("success"):
            self._borrowed_used = True
            original_message = result.get("message", "")
            if original_message:
                result["message"] = f"{player.name}通过「{self.name}」发动复制技能：{original_message}"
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
        "黑帮老大": KingCrimsonSkill,
        "乔家之女": JolynePeekSkill,
        "留了一手": KiraBombCardSkill,
        "骑士精神": PolnareffRevealSkill,
        "修复之心": JosukeRefundSkill,
        "记忆窃取者": PucciStealSkill,
        "但是我拒绝": RohanCallWaiverSkill,
        "迪奥的替身是…": KakyoinRevealSuitSkill,
        "存款小屋": EmporioDepositSkill,
        "反叛的觉悟": BucciaratiBetOnLoserSkill,
        "求婚狂": AnasuiCopyByParitySkill,
    }
    
    skill_class = skill_map.get(skill_name)
    if skill_class:
        return skill_class()
    
    return None 
