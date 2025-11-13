"""
机器人玩家模块，提供具有自动决策能力的AI玩家。
"""
import random
from typing import Dict, Any, List, Optional, Tuple

from pokergame.player import Player
from pokergame.card import Card, Rank, Suit
from pokergame.evaluator import Evaluator


class RobotPlayer(Player):
    """
    机器人玩家类，继承自基础Player类，具有自动决策能力。
    
    属性:
        strategy: 策略模式 ('basic' 或 'advanced')
        aggression: 激进度 (0.0-1.0)，影响加注和诈唬频率
        name: 玩家名称
        chips: 玩家筹码
        hand: 玩家手牌
        evaluator: 用于评估牌力的评估器
    """
    
    def __init__(self, name: str, chips: int, strategy: str = 'basic', aggression: float = 0.5, position: int = 0):
        """
        初始化机器人玩家。
        
        参数:
            name: 玩家名称
            chips: 初始筹码
            strategy: 策略模式 ('basic' 或 'advanced')
            aggression: 激进度 (0.0-1.0)
            position: 玩家在桌子上的位置
        """
        super().__init__(name, chips, position)
        self.strategy = strategy
        self.aggression = min(1.0, max(0.0, aggression))  # 确保在0-1范围内
        self.evaluator = Evaluator()
        
    def get_action(self, game_state, valid_actions=None, required_bet=0) -> Tuple[str, int]:
        """
        根据游戏状态决定机器人的行动。
        
        参数:
            game_state: 包含当前游戏状态的对象或字典
            valid_actions: 可用的行动列表
            required_bet: 当前需要的最小下注金额
            
        返回:
            (action, amount): 行动类型和下注金额
        """
        # 获取游戏状态信息
        if hasattr(game_state, 'community_cards'):
            # GameState对象
            community_cards = game_state.community_cards
            current_bet = game_state.current_bet
            pot = game_state.pot
            stage = game_state.current_stage
        else:
            # 字典
            community_cards = game_state.get('community_cards', [])
            current_bet = game_state.get('current_bet', 0)
            pot = game_state.get('pot', 0)
            stage = game_state.get('stage', 'preflop')
        
        # 使用传入的required_bet
        call_amount = required_bet - self.current_bet if required_bet > self.current_bet else 0
        min_raise = call_amount + max(self.table.big_blind if hasattr(self, 'table') else 20, int(pot * 0.1))
        position = 'middle'  # 简化处理
        
        # 如果已经没有足够的筹码，直接全押
        if call_amount >= self.chips:
            return 'all-in', self.chips
        
        # 评估手牌强度
        hand_strength = self._evaluate_hand(community_cards, stage)
        
        # 根据策略做出决策
        if self.strategy == 'advanced':
            decision = self._make_advanced_decision(
                hand_strength, call_amount, pot, min_raise, stage, position
            )
        else:
            decision = self._make_basic_decision(
                hand_strength, call_amount, pot, min_raise
            )
        
        # 将决策转换为接口所需的格式
        action = decision.get('action', 'fold')
        amount = decision.get('amount', 0)
        
        # 映射行动名称
        action_map = {
            'fold': 'fold',
            'call': 'call' if call_amount > 0 else 'check',
            'raise': 'raise',
            'all_in': 'all-in'
        }
        
        # 检查行动是否在有效行动列表中
        if valid_actions and action_map.get(action) not in valid_actions:
            if 'call' in valid_actions:
                return 'call', call_amount
            elif 'check' in valid_actions:
                return 'check', 0
            else:
                return 'fold', 0
        
        # 返回最终决策
        return action_map.get(action, 'fold'), amount
    
    def _evaluate_hand(self, community_cards: List[Card], stage: str) -> float:
        """
        评估当前手牌的强度。
        
        参数:
            community_cards: 公共牌
            stage: 游戏阶段
            
        返回:
            手牌强度评分 (0.0-1.0)
        """
        if not hasattr(self, 'hand') or not self.hand or len(self.hand) == 0:
            return 0.0
            
        # 获取手牌列表（确保我们有cards属性）
        if hasattr(self.hand, 'cards'):
            hand_cards = self.hand.cards
        else:
            # 如果self.hand自身就是列表或类似列表的对象
            hand_cards = list(self.hand)
            
        if not hand_cards:
            return 0.0
            
        # 翻牌前只考虑手牌
        if stage == 'preflop':
            # 检查口袋对
            if len(hand_cards) == 2 and hasattr(hand_cards[0], 'rank') and hasattr(hand_cards[1], 'rank'):
                if hand_cards[0].rank == hand_cards[1].rank:
                    rank_value = hand_cards[0].rank.value
                    # 高对给予更高分数
                    if rank_value >= 10:  # 10, J, Q, K, A
                        return 0.8 + (rank_value - 10) * 0.04  # 0.8 - 1.0
                    else:
                        return 0.5 + (rank_value - 2) * 0.04  # 0.5 - 0.8
            
            # 检查高牌
            if all(hasattr(card, 'rank') for card in hand_cards):
                high_card = max(hand_cards, key=lambda card: card.rank.value)
                second_card = min(hand_cards, key=lambda card: card.rank.value)
                
                # 基础分数
                base_score = 0.2 + (high_card.rank.value - 2) * 0.05  # 0.2 - 0.7
                
                # 同花加分
                if hasattr(hand_cards[0], 'suit') and hasattr(hand_cards[1], 'suit'):
                    suited = hand_cards[0].suit == hand_cards[1].suit
                    if suited:
                        base_score += 0.1
                    
                # 连牌加分 (相差1-4的牌)
                if abs(high_card.rank.value - second_card.rank.value) <= 4:
                    base_score += 0.1 - 0.02 * (abs(high_card.rank.value - second_card.rank.value) - 1)
                    
                return min(1.0, base_score)
            else:
                return 0.4  # 默认中等强度，如果无法正确评估
        
        # 翻牌后使用Evaluator评估
        else:
            try:
                # 组合手牌和公共牌
                all_cards = hand_cards + community_cards
                
                # 如果牌不足5张，添加评估因子
                if len(all_cards) < 5:
                    try:
                        result = self.evaluator.evaluate(all_cards)
                        # 根据当前可用的牌做出基本评估
                        base_score = 0.3  # 基础分数
                        
                        # 检查是否有一对或更好
                        if result.rank.value <= 8:  # 一对或更好
                            base_score = 0.6
                            
                        # 根据牌的数量调整可信度
                        confidence = len(all_cards) / 7.0
                        return base_score * confidence
                    except Exception:
                        return 0.3  # 默认值，如果评估失败
                else:
                    # 有足够的牌进行完整评估
                    try:
                        result = self.evaluator.evaluate(all_cards)
                        
                        # 将牌型等级映射到0-1的分数
                        # 皇家同花顺(0)到高牌(9)
                        normalized_score = (9 - result.rank.value) / 9.0
                        
                        # 根据阶段调整可信度
                        confidence = {
                            'flop': 0.7,
                            'turn': 0.85,
                            'river': 1.0
                        }.get(stage, 0.7)
                        
                        return normalized_score * confidence
                    except Exception:
                        return 0.5  # 默认值，如果评估失败
            except Exception:
                # 如果出现任何错误，返回默认评分
                return 0.4
    
    def _make_basic_decision(self, hand_strength: float, call_amount: int, 
                           pot: int, min_raise: int) -> Dict[str, Any]:
        """
        使用基础策略做出决策。
        
        参数:
            hand_strength: 手牌强度 (0.0-1.0)
            call_amount: 需要跟注的金额
            pot: 当前底池大小
            min_raise: 最小加注金额
            
        返回:
            决策字典
        """
        # 计算底池赔率
        pot_odds = call_amount / (pot + call_amount) if pot + call_amount > 0 else 0
        
        # 轻微随机因素
        random_factor = random.uniform(-0.1, 0.1)
        hand_strength = min(1.0, max(0.0, hand_strength + random_factor))
        
        # 决策逻辑
        if hand_strength > 0.8:  # 非常强的牌
            # 有时加注，有时跟注
            if random.random() < self.aggression:
                raise_amount = min(
                    max(min_raise, int(pot * random.uniform(0.5, 1.0))),
                    self.chips
                )
                return {'action': 'raise', 'amount': raise_amount}
            else:
                return {'action': 'call'}
                
        elif hand_strength > 0.5:  # 中等强度的牌
            # 如果底池赔率好，通常跟注
            if hand_strength > pot_odds + 0.1:
                return {'action': 'call'}
            
            # 偶尔诈唬
            if random.random() < self.aggression * 0.3:
                raise_amount = min(min_raise, self.chips)
                return {'action': 'raise', 'amount': raise_amount}
                
            # 否则弃牌
            return {'action': 'fold'}
            
        else:  # 弱牌
            # 如果不需要跟注或跟注很少，可以过牌/跟注
            if call_amount == 0 or (call_amount < self.chips * 0.05 and pot > call_amount * 10):
                return {'action': 'call'}
                
            # 偶尔诈唬
            if random.random() < self.aggression * 0.15:
                raise_amount = min(min_raise, self.chips)
                return {'action': 'raise', 'amount': raise_amount}
                
            # 通常弃牌
            return {'action': 'fold'}
    
    def _make_advanced_decision(self, hand_strength: float, call_amount: int, 
                              pot: int, min_raise: int, stage: str, 
                              position: str) -> Dict[str, Any]:
        """
        使用高级策略做出决策。
        
        参数:
            hand_strength: 手牌强度 (0.0-1.0)
            call_amount: 需要跟注的金额
            pot: 当前底池大小
            min_raise: 最小加注金额
            stage: 游戏阶段
            position: 玩家位置
            
        返回:
            决策字典
        """
        # 计算底池赔率
        pot_odds = call_amount / (pot + call_amount) if pot + call_amount > 0 else 0
        
        # 根据位置调整策略
        position_factor = {
            'early': -0.1,   # 前位更保守
            'middle': 0.0,   # 中位适中
            'late': 0.1,     # 后位更激进
            'button': 0.15   # 庄家位最激进
        }.get(position, 0.0)
        
        # 根据游戏阶段调整策略
        stage_factor = {
            'preflop': 0.0,
            'flop': -0.05,    # 翻牌更保守
            'turn': 0.0,
            'river': 0.05     # 河牌更激进，因为已经有完整信息
        }.get(stage, 0.0)
        
        # 调整后的手牌强度
        adjusted_strength = min(1.0, max(0.0, hand_strength + position_factor + stage_factor))
        
        # 轻微随机因素
        random_factor = random.uniform(-0.1, 0.1)
        adjusted_strength = min(1.0, max(0.0, adjusted_strength + random_factor))
        
        # 翻牌前策略
        if stage == 'preflop':
            return self._preflop_strategy(adjusted_strength, call_amount, pot, min_raise, position)
        # 翻牌后策略
        else:
            return self._postflop_strategy(adjusted_strength, call_amount, pot, min_raise, stage)
    
    def _preflop_strategy(self, strength: float, call_amount: int, 
                         pot: int, min_raise: int, position: str) -> Dict[str, Any]:
        """翻牌前策略"""
        # 强牌
        if strength > 0.7:
            # 有时加注，有时跟注以掩饰牌力
            if random.random() < 0.7 + self.aggression * 0.2:
                raise_amount = min(
                    max(min_raise, int(pot * random.uniform(0.7, 1.2))),
                    self.chips
                )
                return {'action': 'raise', 'amount': raise_amount}
            else:
                return {'action': 'call'}
        
        # 中等牌
        elif strength > 0.4:
            # 后位更容易跟注或加注
            if position in ['late', 'button']:
                if call_amount < self.chips * 0.2:
                    return {'action': 'call'}
                elif random.random() < self.aggression * 0.4:
                    raise_amount = min(min_raise, self.chips)
                    return {'action': 'raise', 'amount': raise_amount}
            # 前位更保守
            else:
                if call_amount < self.chips * 0.1:
                    return {'action': 'call'}
                elif random.random() < self.aggression * 0.2:
                    raise_amount = min(min_raise, self.chips)
                    return {'action': 'raise', 'amount': raise_amount}
        
        # 弱牌
        else:
            # 即使牌弱，庄家位也可能偷盲
            if position == 'button' and call_amount < self.chips * 0.1:
                if random.random() < self.aggression * 0.5:
                    raise_amount = min(max(min_raise, int(pot * 0.6)), self.chips)
                    return {'action': 'raise', 'amount': raise_amount}
        
        # 默认情况下弃牌
        if call_amount == 0:
            return {'action': 'check'}
        return {'action': 'fold'}
    
    def _postflop_strategy(self, strength: float, call_amount: int, 
                          pot: int, min_raise: int, stage: str) -> Dict[str, Any]:
        """翻牌后策略"""
        # 计算底池赔率
        pot_odds = call_amount / (pot + call_amount) if pot + call_amount > 0 else 0
        
        # 强牌
        if strength > 0.7:
            # 河牌阶段，强牌通常加注以最大化价值
            if stage == 'river':
                raise_factor = random.uniform(0.7, 1.3)
                raise_amount = min(max(min_raise, int(pot * raise_factor)), self.chips)
                return {'action': 'raise', 'amount': raise_amount}
            # 其他阶段，可能慢玩
            elif random.random() < 0.3 and call_amount < pot * 0.3:
                return {'action': 'call'}
            else:
                raise_factor = random.uniform(0.5, 1.0)
                raise_amount = min(max(min_raise, int(pot * raise_factor)), self.chips)
                return {'action': 'raise', 'amount': raise_amount}
        
        # 中等牌
        elif strength > pot_odds + 0.1:
            # 中等牌通常跟注
            if call_amount < self.chips * 0.25:
                return {'action': 'call'}
            # 偶尔诈唬
            elif random.random() < self.aggression * 0.3:
                raise_amount = min(max(min_raise, int(pot * 0.5)), self.chips)
                return {'action': 'raise', 'amount': raise_amount}
        
        # 弱牌但有价值
        elif strength > pot_odds:
            if call_amount < self.chips * 0.15:
                return {'action': 'call'}
            
        # 无价值的牌，但可能诈唬
        elif call_amount == 0:
            return {'action': 'check'}
        elif random.random() < self.aggression * 0.2 and stage != 'river':
            raise_amount = min(max(min_raise, int(pot * 0.4)), self.chips)
            return {'action': 'raise', 'amount': raise_amount}
        
        # 默认情况下弃牌
        if call_amount == 0:
            return {'action': 'check'}
        return {'action': 'fold'} 