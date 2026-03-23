"""
机器人玩家模块，提供具有自动决策能力的AI玩家。

基于完整的德州扑克策略理论实现，包括：
- 陈氏公式起手牌评估
- 蒙特卡洛胜率模拟
- 底池赔率和隐含赔率
- 期望值（EV）计算
- 位置策略
- 诈唬策略
"""
import random
from typing import Dict, Any, List, Optional, Tuple
from collections import Counter

from pokergame.player import Player
from pokergame.card import Card, Rank, Suit
from pokergame.evaluator import Evaluator
from pokergame.deck import Deck


class RobotPlayer(Player):
    """
    机器人玩家类，继承自基础Player类，具有自动决策能力。

    属性:
        strategy: 策略模式
            - 'basic': 基础策略（牌力+底池赔率）
            - 'chen_formula': 陈氏公式策略
            - 'monte_carlo': 蒙特卡洛模拟策略
            - 'advanced': 高级策略（位置+阶段+对手类型）
        aggression: 激进度 (0.0-1.0)，影响加注和诈唬频率
            - 0.0-0.3: 保守型
            - 0.4-0.6: 平衡型
            - 0.7-1.0: 激进型
        bluff_frequency: 诈唬频率 (0.05-0.30)
        vpip_target: 目标主动入池率 (0.20-0.35)
    """

    def __init__(
        self,
        name: str,
        chips: int,
        strategy: str = 'chen_formula',
        aggression: float = 0.5,
        position: int = 0
    ):
        """
        初始化机器人玩家。

        参数:
            name: 玩家名称
            chips: 初始筹码
            strategy: 策略模式
            aggression: 激进度 (0.0-1.0)
            position: 玩家在桌子上的位置
        """
        super().__init__(name, chips, position)
        self.strategy = strategy
        self.aggression = min(1.0, max(0.0, aggression))  # 确保在0-1范围内
        self.evaluator = Evaluator()

        # 根据激进度调整诈唬频率
        self.bluff_frequency = 0.05 + self.aggression * 0.25  # 5%-30%

        # 根据激进度调整VPIP目标
        self.vpip_target = 0.20 + self.aggression * 0.15  # 20%-35%

        # 统计数据
        self.hands_played = 0
        self.hands_entered = 0  # VPIP计数

    def get_action(
        self,
        game_state,
        valid_actions: List[str] = None,
        required_bet: int = 0
    ) -> Tuple[str, int]:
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

        # 计算大盲注
        big_blind = 20  # 默认值
        if hasattr(game_state, 'big_blind'):
            big_blind = game_state.big_blind
        elif isinstance(game_state, dict):
            big_blind = game_state.get('big_blind', 20)

        # 最小加注金额
        min_raise = call_amount + big_blind

        # 确定位置
        player_position = self._determine_position(game_state)

        # 如果已经没有足够的筹码，直接全押
        if call_amount >= self.chips:
            return 'all-in', self.chips

        # 根据策略做出决策
        if self.strategy == 'chen_formula':
            decision = self._chen_formula_strategy(
                community_cards, call_amount, pot, min_raise, stage, player_position, big_blind
            )
        elif self.strategy == 'monte_carlo':
            decision = self._monte_carlo_strategy(
                community_cards, call_amount, pot, min_raise, stage, player_position, big_blind, game_state
            )
        elif self.strategy == 'advanced':
            decision = self._advanced_strategy(
                community_cards, call_amount, pot, min_raise, stage, player_position, big_blind
            )
        else:  # basic
            decision = self._basic_strategy(
                community_cards, call_amount, pot, min_raise, stage
            )

        # 提取行动和金额
        action = decision.get('action', 'fold')
        amount = decision.get('amount', 0)

        # 映射行动名称
        action_map = {
            'fold': 'fold',
            'check': 'check',
            'call': 'call',
            'raise': 'raise',
            'all-in': 'all-in'
        }

        final_action = action_map.get(action, 'fold')

        # 检查行动是否在有效行动列表中
        if valid_actions and final_action not in valid_actions:
            # 如果不能check，尝试call
            if final_action == 'check' and 'call' in valid_actions:
                final_action = 'call'
                amount = call_amount
            # 如果不能call，尝试check
            elif final_action == 'call' and 'check' in valid_actions:
                final_action = 'check'
                amount = 0
            # 如果都不行，fold
            elif 'fold' in valid_actions:
                final_action = 'fold'
                amount = 0

        # 统计VPIP
        if stage == 'preflop' and final_action in ['call', 'raise', 'all-in']:
            self.hands_entered += 1
        if stage == 'preflop':
            self.hands_played += 1

        return final_action, amount

    # ==================== 陈氏公式策略 ====================

    def _chen_formula_strategy(
        self,
        community_cards: List[Card],
        call_amount: int,
        pot: int,
        min_raise: int,
        stage: str,
        position: str,
        big_blind: int
    ) -> Dict[str, Any]:
        """
        使用陈氏公式评估起手牌的策略。

        翻牌前使用陈氏公式，翻牌后使用标准牌力评估。
        """
        if stage == 'preflop':
            # 使用陈氏公式评估起手牌
            chen_score = self._calculate_chen_formula()

            # 根据陈氏评分和位置决定行动
            return self._preflop_decision_chen(
                chen_score, call_amount, pot, min_raise, position, big_blind
            )
        else:
            # 翻牌后使用标准策略
            return self._postflop_decision_potodds(
                community_cards, call_amount, pot, min_raise, stage
            )

    def _calculate_chen_formula(self) -> float:
        """
        计算陈氏公式评分。

        返回:
            起手牌评分 (0-20)
        """
        if not hasattr(self, 'hand') or not self.hand:
            return 0.0

        # 获取手牌
        hand_cards = self.hand.cards if hasattr(self.hand, 'cards') else list(self.hand)
        if len(hand_cards) < 2:
            return 0.0

        card1, card2 = hand_cards[0], hand_cards[1]

        # 步骤1：最高牌价值
        high_card = max(card1.rank.value, card2.rank.value)
        low_card = min(card1.rank.value, card2.rank.value)

        # A=10分, K=8分, Q=7分, J=6分, 10-2按点数
        if high_card == 14:  # A
            score = 10
        elif high_card == 13:  # K
            score = 8
        elif high_card == 12:  # Q
            score = 7
        elif high_card == 11:  # J
            score = 6
        else:
            score = high_card / 2.0

        # 步骤2：对子加成
        if card1.rank == card2.rank:
            score = max(score * 2, 5)  # 至少5分

        # 步骤3：同花加成
        if card1.suit == card2.suit:
            score += 2

        # 步骤4：连牌加成/惩罚
        gap = abs(high_card - low_card)
        if gap == 0:  # 对子，已经处理
            pass
        elif gap == 1:  # 连牌
            score += 1
        elif gap == 2:  # 一张间隔
            score -= 1
        elif gap == 3:  # 两张间隔
            score -= 2
        elif gap >= 4:  # 三张及以上间隔
            score -= 4

        # 步骤5：特殊加成 - A-K
        if (high_card == 14 and low_card == 13):
            score += 1

        return max(0, score)

    def _preflop_decision_chen(
        self,
        chen_score: float,
        call_amount: int,
        pot: int,
        min_raise: int,
        position: str,
        big_blind: int
    ) -> Dict[str, Any]:
        """
        基于陈氏评分和位置的翻牌前决策。

        陈氏评分等级：
        - 顶级(20): 总是大幅加注
        - 优质(16-19): 大多数情况加注
        - 强牌(13-15): 根据位置加注/跟注
        - 中等(10-12): 后位进池，前位弃牌
        - 边缘(7-9): 有利位置跟注
        - 弱牌(0-6): 通常弃牌
        """
        # 位置因子
        position_factors = {
            'small_blind': -0.1,
            'big_blind': -0.05,
            'early': 0.0,
            'middle': 0.05,
            'late': 0.1,
            'button': 0.15
        }
        position_factor = position_factors.get(position, 0.0)

        # 调整后的评分
        adjusted_score = chen_score + position_factor * 10

        # 顶级(20+)
        if adjusted_score >= 20:
            raise_amount = min(max(min_raise, big_blind * 4), self.chips)
            return {'action': 'raise', 'amount': raise_amount}

        # 优质(16-19)
        elif adjusted_score >= 16:
            if random.random() < 0.8:
                raise_amount = min(max(min_raise, big_blind * 3), self.chips)
                return {'action': 'raise', 'amount': raise_amount}
            else:
                if call_amount == 0:
                    return {'action': 'check'}
                return {'action': 'call', 'amount': call_amount}

        # 强牌(13-15)
        elif adjusted_score >= 13:
            if position in ['late', 'button', 'middle']:
                if random.random() < 0.6:
                    raise_amount = min(max(min_raise, big_blind * 3), self.chips)
                    return {'action': 'raise', 'amount': raise_amount}
                else:
                    if call_amount == 0:
                        return {'action': 'check'}
                    return {'action': 'call', 'amount': call_amount}
            else:
                if call_amount <= big_blind * 2:
                    return {'action': 'call', 'amount': call_amount}
                return {'action': 'fold'}

        # 中等(10-12)
        elif adjusted_score >= 10:
            if position in ['late', 'button']:
                if call_amount <= big_blind * 2:
                    return {'action': 'call', 'amount': call_amount}
            if call_amount == 0:
                return {'action': 'check'}
            return {'action': 'fold'}

        # 边缘(7-9)
        elif adjusted_score >= 7:
            if position in ['late', 'button'] and call_amount <= big_blind:
                return {'action': 'call', 'amount': call_amount}
            if call_amount == 0:
                return {'action': 'check'}
            return {'action': 'fold'}

        # 弱牌(0-6)
        else:
            # 大盲位免费看牌
            if call_amount == 0:
                return {'action': 'check'}
            return {'action': 'fold'}

    # ==================== 蒙特卡洛策略 ====================

    def _monte_carlo_strategy(
        self,
        community_cards: List[Card],
        call_amount: int,
        pot: int,
        min_raise: int,
        stage: str,
        position: str,
        big_blind: int,
        game_state
    ) -> Dict[str, Any]:
        """
        使用蒙特卡洛模拟计算胜率的策略。
        """
        if stage == 'preflop':
            # 翻牌前使用陈氏公式（更快）
            return self._chen_formula_strategy(
                community_cards, call_amount, pot, min_raise, stage, position, big_blind
            )
        else:
            # 翻牌后使用蒙特卡洛模拟
            # 估算对手数量
            num_opponents = self._estimate_opponents(game_state)

            # 蒙特卡洛模拟
            win_rate = self._monte_carlo_simulation(
                community_cards, stage, num_opponents, num_simulations=500
            )

            # 基于胜率做决策
            return self._decision_by_win_rate(
                win_rate, call_amount, pot, min_raise, stage
            )

    def _monte_carlo_simulation(
        self,
        community_cards: List[Card],
        stage: str,
        num_opponents: int,
        num_simulations: int = 500
    ) -> float:
        """
        蒙特卡洛模拟计算胜率。

        参数:
            community_cards: 公共牌
            stage: 游戏阶段
            num_opponents: 对手数量
            num_simulations: 模拟次数

        返回:
            胜率 (0.0-1.0)
        """
        if not hasattr(self, 'hand') or not self.hand:
            return 0.0

        hand_cards = self.hand.cards if hasattr(self.hand, 'cards') else list(self.hand)
        if len(hand_cards) < 2:
            return 0.0

        wins = 0

        # 创建一副牌（排除已知牌）
        known_cards = hand_cards + community_cards
        deck = Deck()
        remaining_cards = [c for c in deck.cards if c not in known_cards]

        # 确定还需要发多少张公共牌
        cards_to_deal = 5 - len(community_cards)

        for _ in range(num_simulations):
            # 随机洗牌
            random.shuffle(remaining_cards)

            # 发出剩余公共牌
            sim_community = community_cards + remaining_cards[:cards_to_deal]

            # 为对手随机发牌
            opponent_hands = []
            cards_used = cards_to_deal
            for _ in range(num_opponents):
                if cards_used + 2 <= len(remaining_cards):
                    opp_hand = remaining_cards[cards_used:cards_used + 2]
                    opponent_hands.append(opp_hand)
                    cards_used += 2

            # 评估我的牌
            my_cards = hand_cards + sim_community
            try:
                my_result = self.evaluator.evaluate(my_cards)
            except Exception:
                my_result = None

            # 评估所有对手的牌
            best_opponent_result = None
            for opp_hand in opponent_hands:
                opp_cards = opp_hand + sim_community
                try:
                    opp_result = self.evaluator.evaluate(opp_cards)
                    if best_opponent_result is None or opp_result > best_opponent_result:
                        best_opponent_result = opp_result
                except Exception:
                    pass

            if my_result is None:
                continue

            # 比较（HandResult 支持大小比较）
            if best_opponent_result is None or my_result > best_opponent_result:
                wins += 1
            elif my_result == best_opponent_result:
                wins += 0.5

        return wins / max(1, num_simulations)

    def _decision_by_win_rate(
        self,
        win_rate: float,
        call_amount: int,
        pot: int,
        min_raise: int,
        stage: str
    ) -> Dict[str, Any]:
        """
        根据胜率做出决策。
        """
        # 计算底池赔率
        pot_odds = call_amount / (pot + call_amount) if (pot + call_amount) > 0 else 0

        # 安全边际
        safety_margin = 0.05 + (1 - self.aggression) * 0.10  # 5%-15%

        # 强牌(胜率 > 70%)
        if win_rate > 0.70:
            # 价值下注
            raise_factor = 0.75 + random.uniform(-0.15, 0.15)
            raise_amount = min(max(min_raise, int(pot * raise_factor)), self.chips)
            return {'action': 'raise', 'amount': raise_amount}

        # 中等牌(胜率 50%-70%)
        elif win_rate > 0.50:
            # 如果底池赔率合适，跟注
            if win_rate > pot_odds + safety_margin:
                if call_amount < self.chips * 0.3:
                    return {'action': 'call', 'amount': call_amount}
                else:
                    # 中等下注
                    raise_amount = min(max(min_raise, int(pot * 0.5)), self.chips)
                    return {'action': 'raise', 'amount': raise_amount}
            else:
                if call_amount == 0:
                    return {'action': 'check'}
                return {'action': 'fold'}

        # 听牌区间(胜率 30%-50%)
        elif win_rate > 0.30:
            # 底池赔率决策
            if win_rate > pot_odds + safety_margin:
                return {'action': 'call', 'amount': call_amount}
            # 半诈唬机会
            elif stage != 'river' and random.random() < self.aggression * 0.4:
                raise_amount = min(max(min_raise, int(pot * 0.5)), self.chips)
                return {'action': 'raise', 'amount': raise_amount}
            else:
                if call_amount == 0:
                    return {'action': 'check'}
                return {'action': 'fold'}

        # 弱牌(胜率 < 30%)
        else:
            if call_amount == 0:
                return {'action': 'check'}
            # 纯诈唬
            elif random.random() < self.bluff_frequency and stage != 'river':
                raise_amount = min(max(min_raise, int(pot * 0.6)), self.chips)
                return {'action': 'raise', 'amount': raise_amount}
            else:
                return {'action': 'fold'}

    # ==================== 基础策略 ====================

    def _basic_strategy(
        self,
        community_cards: List[Card],
        call_amount: int,
        pot: int,
        min_raise: int,
        stage: str
    ) -> Dict[str, Any]:
        """
        基础策略：简单的牌力+底池赔率。
        """
        hand_strength = self._evaluate_hand_strength(community_cards, stage)
        pot_odds = call_amount / (pot + call_amount) if (pot + call_amount) > 0 else 0

        # 强牌
        if hand_strength > 0.7:
            if random.random() < 0.7:
                raise_amount = min(max(min_raise, int(pot * 0.75)), self.chips)
                return {'action': 'raise', 'amount': raise_amount}
            else:
                if call_amount == 0:
                    return {'action': 'check'}
                return {'action': 'call', 'amount': call_amount}

        # 中等牌
        elif hand_strength > pot_odds + 0.1:
            if call_amount < self.chips * 0.2:
                return {'action': 'call', 'amount': call_amount}
            return {'action': 'fold'}

        # 弱牌
        else:
            if call_amount == 0:
                return {'action': 'check'}
            return {'action': 'fold'}

    def _postflop_decision_potodds(
        self,
        community_cards: List[Card],
        call_amount: int,
        pot: int,
        min_raise: int,
        stage: str
    ) -> Dict[str, Any]:
        """
        翻牌后基于底池赔率的决策。
        """
        hand_strength = self._evaluate_hand_strength(community_cards, stage)
        pot_odds = call_amount / (pot + call_amount) if (pot + call_amount) > 0 else 0

        # 评估听牌潜力
        draw_potential = self._evaluate_draw_potential(community_cards, stage)

        # 综合强度
        total_strength = hand_strength + draw_potential * 0.5

        # 强牌策略
        if total_strength > 0.70:
            # 价值下注
            raise_factor = 0.60 + self.aggression * 0.3
            raise_amount = min(max(min_raise, int(pot * raise_factor)), self.chips)
            return {'action': 'raise', 'amount': raise_amount}

        # 中等牌策略
        elif total_strength > pot_odds + 0.1:
            if call_amount < self.chips * 0.25:
                return {'action': 'call', 'amount': call_amount}
            # 偶尔诈唬
            elif random.random() < self.aggression * 0.3:
                raise_amount = min(max(min_raise, int(pot * 0.5)), self.chips)
                return {'action': 'raise', 'amount': raise_amount}
            else:
                return {'action': 'fold'}

        # 听牌策略
        elif draw_potential > 0.3:
            # 检查底池赔率+隐含赔率
            implied_pot = pot + pot * 0.5  # 估算隐含奖池
            implied_odds = call_amount / (implied_pot + call_amount) if (implied_pot + call_amount) > 0 else 0

            if draw_potential > implied_odds:
                return {'action': 'call', 'amount': call_amount}
            # 半诈唬
            elif stage != 'river' and random.random() < self.aggression * 0.4:
                raise_amount = min(max(min_raise, int(pot * 0.5)), self.chips)
                return {'action': 'raise', 'amount': raise_amount}

        # 弱牌
        if call_amount == 0:
            return {'action': 'check'}
        return {'action': 'fold'}

    # ==================== 高级策略 ====================

    def _advanced_strategy(
        self,
        community_cards: List[Card],
        call_amount: int,
        pot: int,
        min_raise: int,
        stage: str,
        position: str,
        big_blind: int
    ) -> Dict[str, Any]:
        """
        高级策略：综合位置、阶段、对手类型。
        """
        if stage == 'preflop':
            chen_score = self._calculate_chen_formula()
            return self._preflop_decision_chen(
                chen_score, call_amount, pot, min_raise, position, big_blind
            )
        else:
            return self._postflop_decision_potodds(
                community_cards, call_amount, pot, min_raise, stage
            )

    # ==================== 辅助函数 ====================

    def _evaluate_hand_strength(self, community_cards: List[Card], stage: str) -> float:
        """
        评估手牌强度 (0.0-1.0)
        """
        if not hasattr(self, 'hand') or not self.hand:
            return 0.0

        hand_cards = self.hand.cards if hasattr(self.hand, 'cards') else list(self.hand)
        if not hand_cards:
            return 0.0

        if stage == 'preflop':
            # 使用陈氏公式归一化
            chen_score = self._calculate_chen_formula()
            return min(1.0, chen_score / 20.0)

        # 翻牌后
        all_cards = hand_cards + community_cards
        if len(all_cards) < 5:
            return 0.3

        try:
            result = self.evaluator.evaluate(all_cards)
            # 归一化 (1=最弱, 10=最强)
            return (result.rank.value - 1) / 9.0
        except Exception:
            return 0.4

    def evaluate_hand_strength(self, game_state) -> float:
        """
        对外暴露的手牌强度评估接口（供测试/调试使用）。
        """
        if hasattr(game_state, "community_cards"):
            community_cards = game_state.community_cards
            stage = game_state.current_stage
        else:
            community_cards = game_state.get("community_cards", [])
            stage = game_state.get("stage", "preflop")
        return self._evaluate_hand_strength(community_cards, stage)

    def _evaluate_draw_potential(self, community_cards: List[Card], stage: str) -> float:
        """
        评估听牌潜力 (0.0-1.0)

        基于"出牌"(outs)数量。
        """
        if stage == 'river' or not community_cards:
            return 0.0

        if not hasattr(self, 'hand') or not self.hand:
            return 0.0

        hand_cards = self.hand.cards if hasattr(self.hand, 'cards') else list(self.hand)
        if not hand_cards:
            return 0.0

        all_cards = hand_cards + community_cards

        # 简化：检查同花听牌和顺子听牌
        outs = 0

        # 检查同花听牌
        suit_counts = Counter([c.suit for c in all_cards])
        max_suit_count = max(suit_counts.values()) if suit_counts else 0
        if max_suit_count == 4:  # 同花听牌
            outs += 9

        # 检查顺子听牌（简化版）
        ranks = sorted([c.rank.value for c in all_cards])
        unique_ranks = sorted(set(ranks))

        # 检查是否有4张连续牌
        for i in range(len(unique_ranks) - 3):
            if unique_ranks[i+3] - unique_ranks[i] == 3:  # 4张连续
                outs += 8  # 两端顺子听牌
                break
            elif unique_ranks[i+3] - unique_ranks[i] == 4 and (i+4 < len(unique_ranks) and unique_ranks[i+4] - unique_ranks[i] > 4):  # 卡顺
                outs += 4
                break

        # 使用2-4法则估算成牌率
        if stage == 'flop':
            # 翻牌到河牌，看两张牌
            win_rate = min(outs * 4, 100) / 100.0
        else:  # turn
            # 转牌到河牌，看一张牌
            win_rate = min(outs * 2, 100) / 100.0

        return win_rate

    def _determine_position(self, game_state) -> str:
        """
        确定玩家位置。

        返回: 'small_blind', 'big_blind', 'early', 'middle', 'late', 'button'
        """
        # 简化处理：根据position属性估算
        # 实际项目中应根据dealer_position和当前玩家position计算
        if hasattr(self, 'position'):
            pos = self.position
            # 假设6人桌
            if pos == 0:
                return 'small_blind'
            elif pos == 1:
                return 'big_blind'
            elif pos == 2:
                return 'early'
            elif pos == 3:
                return 'middle'
            elif pos == 4:
                return 'late'
            else:
                return 'button'
        return 'middle'

    def _estimate_opponents(self, game_state) -> int:
        """
        估算活跃对手数量。
        """
        if hasattr(game_state, 'active_players'):
            return max(1, len(game_state.active_players) - 1)
        elif isinstance(game_state, dict):
            return max(1, game_state.get('active_players_count', 2) - 1)
        return 2  # 默认2个对手
