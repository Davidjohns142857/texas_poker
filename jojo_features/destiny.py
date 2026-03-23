"""
定义命运牌（Destiny Card）系统，用于处理命运牌的触发和效果。
"""
from typing import List, Dict, Any, Optional

from pokergame.card import Card
from pokergame.player import Player
from pokergame.card import Suit, Rank


class DestinyCardManager:
    """
    命运牌管理器，负责检查和处理命运牌的触发。
    
    属性:
        effect_handlers: 命运牌效果处理函数字典
        triggered_effects: 已触发的命运牌效果
    """
    
    def __init__(self):
        """初始化命运牌管理器"""
        # 已触发的命运牌效果
        self.triggered_effects = {}
    
    def check_destiny_cards(self, card, players, game):
        """
        检查一张牌是否触发了命运牌效果
        
        参数:
            card: 牌对象
            players: 玩家列表
            game: 游戏对象
            
        返回:
            None 或包含触发信息的字典
        """
        for player in players:
            if not hasattr(player, 'character') or player.character is None:
                continue
                
            character = player.character
            fate_card = character.destiny_card_repr
            raw_effect = getattr(character, "fate_effect_type", None) or character.destiny_card_effect
            effect_params = getattr(character, "fate_effect_params", {}) or {}
            
            # 检查是否匹配命运牌
            if self._is_matching_card(card, fate_card):
                # 处理命运牌效果
                effect_type, effect_param = self._normalize_effect(raw_effect, effect_params)
                result = self._apply_effect(effect_type, effect_param, player, players, game)
                if result:
                    return {
                        "player": player,
                        "character": character.name,
                        "fate_card": fate_card,
                        "fate_effect": effect_type,
                        "result": result
                    }
        
        return None
    
    def _is_matching_card(self, card, fate_card_str):
        """
        检查一张牌是否匹配命运牌描述

        参数:
            card: Card对象
            fate_card_str: 命运牌描述字符串，支持以下格式:
                - "黑桃A", "红桃A", "方片A", "梅花A" (中文格式)
                - "A♠", "A♥", "A♦", "A♣" (符号格式)
                - "黑桃/红桃J" (多个可能的匹配)

        返回:
            布尔值，表示是否匹配
        """
        if not fate_card_str:
            return False

        # 处理多个可能的命运牌情况（如 "黑桃/红桃J"）
        if '/' in fate_card_str:
            for part in fate_card_str.split('/'):
                if self._is_matching_card(card, part.strip()):
                    return True
            return False

        # 中文花色映射
        suit_map_chinese = {
            '黑桃': Suit.SPADES,
            '红桃': Suit.HEARTS,
            '方片': Suit.DIAMONDS,
            '梅花': Suit.CLUBS
        }

        # 符号花色映射
        suit_map_symbols = {
            '♠': Suit.SPADES,
            '♥': Suit.HEARTS,
            '♦': Suit.DIAMONDS,
            '♣': Suit.CLUBS
        }

        # 点数映射
        rank_map = {
            'A': Rank.ACE,
            'K': Rank.KING,
            'Q': Rank.QUEEN,
            'J': Rank.JACK,
            '10': Rank.TEN,
            '9': Rank.NINE,
            '8': Rank.EIGHT,
            '7': Rank.SEVEN,
            '6': Rank.SIX,
            '5': Rank.FIVE,
            '4': Rank.FOUR,
            '3': Rank.THREE,
            '2': Rank.TWO
        }

        # 尝试解析中文格式 (如 "黑桃A")
        for chinese_suit, suit_enum in suit_map_chinese.items():
            if fate_card_str.startswith(chinese_suit):
                rank_str = fate_card_str[len(chinese_suit):]
                if rank_str in rank_map:
                    return card.suit == suit_enum and card.rank == rank_map[rank_str]

        # 尝试解析符号格式 (如 "A♠")
        for i, char in enumerate(fate_card_str):
            if char in suit_map_symbols:
                rank_str = fate_card_str[:i]
                if rank_str in rank_map:
                    return card.rank == rank_map[rank_str] and card.suit == suit_map_symbols[char]

        # 如果无法解析，返回False
        return False
    
    def _normalize_effect(self, raw_effect: str, effect_params: Dict[str, Any]) -> (str, Optional[Any]):
        """
        将不同来源的效果描述统一为 (effect_type, effect_param)。
        """
        if not raw_effect:
            return "", None

        # 1) JSON 新路线：已经是标准类型码
        if raw_effect in {"immediate_fold", "gain_chips", "peek_card", "end_round", "permanent_big_blind", "double_bet"}:
            if raw_effect == "gain_chips":
                return raw_effect, effect_params or {"chips": 100}
            if raw_effect == "end_round":
                return raw_effect, effect_params or {}
            return raw_effect, effect_params or None

        # 2) 兼容 code:param 形式
        if ":" in raw_effect:
            parts = raw_effect.split(":", 1)
            return parts[0], parts[1]

        # 3) 兼容旧中文显示文案
        chinese_map = {
            "立即弃牌": ("immediate_fold", None),
            "获得100枚筹码": ("gain_chips", 100),
            "可以观看场上一位玩家的一张底牌": ("peek_card", None),
            "所有玩家拿回自己的筹码，并结束这一局": ("end_round", None),
            "直到下一次取胜前，永远是大盲注位": ("permanent_big_blind", None),
        }
        if raw_effect in chinese_map:
            return chinese_map[raw_effect]

        return raw_effect, None

    def _apply_effect(self, effect_type, effect_param, player, players, game):
        """
        应用命运牌效果
        
        参数:
            effect_type: 命运牌效果类型
            effect_param: 效果参数（可选）
            player: 拥有该命运牌的玩家
            players: 所有玩家列表
            game: 游戏对象
            
        返回:
            包含效果应用结果的字典
        """
        if not effect_type:
            return None
            
        # 记录此效果已经被触发
        self.triggered_effects[player.name] = effect_type
        
        # 处理不同类型的效果
        if effect_type == "immediate_fold":
            # 玩家必须立即弃牌
            player.fold()
            return {
                "success": True,
                "message": f"{player.name} 触发了命运牌效果，必须立即弃牌！"
            }
            
        elif effect_type == "gain_chips":
            # 玩家获得新筹码（JoJo特色规则：命运牌创造筹码）
            params = effect_param if isinstance(effect_param, dict) else {}
            amount = int(params.get("chips", params.get("chips_to_self", 100)))
            target_gain = int(params.get("chips_to_target", 0))

            created = 0
            if amount > 0:
                player.gain_chips(amount, count_as_task_event=True)
                created += amount

            target = None
            if target_gain > 0:
                candidates = [p for p in players if p != player]
                if candidates:
                    target = candidates[0]
                    target.gain_chips(target_gain, count_as_task_event=True)
                    created += target_gain

            message = f"{player.name} 触发了命运牌效果，获得了 {amount} 枚筹码！"
            if target is not None:
                message += f" 并使 {target.name} 获得了 {target_gain} 枚筹码！"
            return {
                "success": True,
                "message": message,
                "chips_created": created  # 标记创造了新筹码
            }
            
        elif effect_type == "end_round":
            params = effect_param if isinstance(effect_param, dict) else {}

            if params.get("reveal_remaining_cards"):
                if hasattr(game, "_force_reveal_remaining_community_cards"):
                    game._force_reveal_remaining_community_cards()
                game.force_showdown = True
                return {
                    "success": True,
                    "message": f"{player.name} 触发了命运牌效果，立即补齐公共牌并直接进入摊牌！",
                    "force_showdown": True,
                }

            # 结束当前回合，所有玩家拿回自己的筹码
            for p in players:
                refund = p.total_bet
                if refund > 0:
                    p.gain_chips(refund, count_as_task_event=False)
                p.current_bet = 0
                p.total_bet = 0
            game.table.pot = 0
            game.table.side_pots = []
            game.end_round = True
            return {
                "success": True,
                "message": f"{player.name} 触发了命运牌效果，本轮结束，所有玩家拿回自己的筹码！"
            }
            
        elif effect_type == "permanent_big_blind":
            # 玩家在下一次获胜之前，永远是大盲注位
            player.is_permanent_big_blind = True
            return {
                "success": True,
                "message": f"{player.name} 触发了命运牌效果，在下一次获胜之前将一直是大盲注位！"
            }
            
        elif effect_type == "peek_card":
            # 可以查看一位玩家的一张底牌
            for p in players:
                if p != player and p.hand and len(p.hand.cards) > 0:
                    card_to_peek = p.hand.cards[0]
                    return {
                        "success": True,
                        "message": f"{player.name} 触发了命运牌效果，可以查看 {p.name} 的一张底牌: {card_to_peek}！",
                        "extra_data": {
                            "peeked_player": p.name,
                            "peeked_card": str(card_to_peek)
                        }
                    }
            return {
                "success": False,
                "message": f"{player.name} 触发了命运牌效果，但没有可以查看的底牌！"
            }
            
        elif effect_type == "double_bet":
            # 玩家的下注翻倍
            player.current_bet *= 2
            return {
                "success": True,
                "message": f"{player.name} 触发了命运牌效果，当前下注金额翻倍！"
            }
            
        else:
            # 未知效果
            return {
                "success": False,
                "message": f"{player.name} 触发了未知的命运牌效果: {effect_type}"
            }
    
    def get_active_effects(self):
        """获取当前活跃的命运牌效果"""
        return self.triggered_effects.copy()
    
    def clear_effect(self, player_name):
        """清除指定玩家的命运牌效果"""
        if player_name in self.triggered_effects:
            del self.triggered_effects[player_name]
    
    def clear_all_effects(self):
        """清除所有命运牌效果"""
        self.triggered_effects.clear()
    
    def _handle_fold_effect(self, player: Player, game) -> Dict[str, Any]:
        """处理"立即弃牌"效果"""
        if player.is_active:
            player.fold()
            message = f"{player.name}的命运牌被触发，效果: 立即弃牌！"
            return {"success": True, "message": message, "action": "fold"}
        return {"success": False, "message": f"{player.name}已经不在局中，命运牌效果无效"}
    
    def _handle_chip_gain_effect(self, player: Player, game) -> Dict[str, Any]:
        """处理"获得100枚筹码"效果"""
        amount = 100
        player.gain_chips(amount, count_as_task_event=True)
        message = f"{player.name}的命运牌被触发，获得了{amount}枚筹码！"
        return {"success": True, "message": message, "action": "chip_gain", "amount": amount}
    
    def _handle_peek_card_effect(self, player: Player, game) -> Dict[str, Any]:
        """处理"可以观看场上一位玩家的一张底牌"效果"""
        # 在实际游戏中，这里需要让玩家选择要看谁的牌
        # 这里简化为随机选择一个其他活跃玩家
        active_players = [p for p in game.table.players if p.is_active and p != player]
        if not active_players:
            return {"success": False, "message": f"没有其他活跃玩家供{player.name}观看底牌"}
        
        import random
        target_player = random.choice(active_players)
        if not target_player.hand.cards:
            return {"success": False, "message": f"{target_player.name}没有底牌"}
        
        # 随机选择一张底牌
        card = random.choice(target_player.hand.cards)
        message = f"{player.name}的命运牌被触发，查看了{target_player.name}的底牌: {card}"
        
        # 实际游戏中，这里只向触发效果的玩家显示信息
        return {"success": True, "message": message, "action": "peek_card", "target": target_player.name, "card": str(card)}
    
    def _handle_end_round_effect(self, player: Player, game) -> Dict[str, Any]:
        """处理"所有玩家拿回自己的筹码，并结束这一局"效果"""
        # 将所有下注退回给玩家
        for p in game.table.players:
            refund = p.total_bet
            if refund > 0:
                p.gain_chips(refund, count_as_task_event=False)
            p.current_bet = 0
            p.total_bet = 0
        
        # 清空底池
        game.table.pot = 0
        
        # 标记所有玩家为非活跃，这样本轮就会结束
        for p in game.table.players:
            p.is_active = False
        
        message = f"{player.name}的命运牌被触发，所有玩家拿回筹码，本局结束！"
        return {"success": True, "message": message, "action": "end_round"}
    
    def _handle_big_blind_position_effect(self, player: Player, game) -> Dict[str, Any]:
        """处理"直到下一次取胜前，永远是大盲注位"效果"""
        # 标记玩家为永久大盲注
        player.is_permanent_big_blind = True
        
        message = f"{player.name}的命运牌被触发，将永远处于大盲注位直到下一次获胜！"
        return {"success": True, "message": message, "action": "permanent_big_blind"} 
