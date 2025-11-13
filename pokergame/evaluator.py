"""
定义牌力评估（Evaluator）模块，用于评估德州扑克手牌的牌力。
"""
from enum import IntEnum, auto
from typing import List, Tuple, Set, Dict, Optional
import itertools

from .card import Card, Rank, Suit


class HandRank(IntEnum):
    """
    扑克牌型枚举，从高到低依次排列。
    值越大，牌型越强。
    """
    HIGH_CARD = 1        # 高牌
    ONE_PAIR = 2         # 一对
    TWO_PAIR = 3         # 两对
    THREE_OF_A_KIND = 4  # 三条
    STRAIGHT = 5         # 顺子
    FLUSH = 6            # 同花
    FULL_HOUSE = 7       # 葫芦
    FOUR_OF_A_KIND = 8   # 四条
    STRAIGHT_FLUSH = 9   # 同花顺
    ROYAL_FLUSH = 10     # 皇家同花顺


class HandResult:
    """
    表示一副手牌的评估结果。
    
    属性:
        rank: 牌型等级（HandRank枚举）
        cards: 最佳的五张牌组合
        rank_value: 牌型的数值大小
        kickers: 用于在牌型相同时比较大小的关键牌（牌型相关），从大到小排序
    """
    
    def __init__(self, rank: HandRank, cards: List[Card]):
        """
        初始化一个手牌评估结果。
        
        参数:
            rank: 牌型等级
            cards: 最佳的五张牌组合，已按照优先级排序
        """
        self.rank = rank
        self.cards = cards
        # 排序手牌，方便显示和比较
        self.cards.sort(reverse=True)
        
        # 为牌型生成特征值
        self.rank_value = self._calculate_rank_value()
        # 生成比较用的kickers
        self.kickers = self._calculate_kickers()
    
    def _calculate_rank_value(self) -> int:
        """
        根据牌型计算牌力数值。
        
        返回:
            一个代表牌力大小的整数
        """
        # 在同一牌型内，根据关键牌的点数(rank.value)决定大小
        # 例如：对于一对，数值 = 对子的点数
        # 对于两对，数值 = 较大对子的点数 * 100 + 较小对子的点数
        # 具体计算方式因牌型而异
        
        # 映射牌点数到出现次数
        rank_count: Dict[Rank, int] = {}
        for card in self.cards:
            rank_count[card.rank] = rank_count.get(card.rank, 0) + 1
            
        # 根据不同牌型计算特征值
        if self.rank == HandRank.HIGH_CARD:
            # 高牌：使用最大牌的点数
            return max(card.rank.value for card in self.cards)
            
        elif self.rank == HandRank.ONE_PAIR:
            # 一对：对子的点数
            for rank, count in rank_count.items():
                if count == 2:
                    return rank.value
                    
        elif self.rank == HandRank.TWO_PAIR:
            # 两对：大对子点数 * 100 + 小对子点数
            pairs = [rank.value for rank, count in rank_count.items() if count == 2]
            pairs.sort(reverse=True)
            return pairs[0] * 100 + pairs[1]
            
        elif self.rank == HandRank.THREE_OF_A_KIND:
            # 三条：三条的点数
            for rank, count in rank_count.items():
                if count == 3:
                    return rank.value
                    
        elif self.rank == HandRank.STRAIGHT:
            # 顺子：最大牌的点数
            # 注意特殊情况：A-2-3-4-5，最大点数是5，而不是A
            if self._is_wheel():  # A-2-3-4-5
                return 5  # 以5为最大牌
            return max(card.rank.value for card in self.cards)
            
        elif self.rank == HandRank.FLUSH:
            # 同花：最大牌的点数
            return max(card.rank.value for card in self.cards)
            
        elif self.rank == HandRank.FULL_HOUSE:
            # 葫芦：三条的点数 * 100 + 对子的点数
            three_value = 0
            pair_value = 0
            for rank, count in rank_count.items():
                if count == 3:
                    three_value = rank.value
                elif count == 2:
                    pair_value = rank.value
            return three_value * 100 + pair_value
            
        elif self.rank == HandRank.FOUR_OF_A_KIND:
            # 四条：四条的点数
            for rank, count in rank_count.items():
                if count == 4:
                    return rank.value
                    
        elif self.rank == HandRank.STRAIGHT_FLUSH or self.rank == HandRank.ROYAL_FLUSH:
            # 同花顺和皇家同花顺：最大牌的点数
            # 注意特殊情况：A-2-3-4-5，最大点数是5，而不是A
            if self._is_wheel():  # A-2-3-4-5
                return 5  # 以5为最大牌
            return max(card.rank.value for card in self.cards)
        
        return 0  # 默认值，不应该达到这里
    
    def _is_wheel(self) -> bool:
        """
        检查是否是A-2-3-4-5的顺子。
        
        返回:
            如果是A-2-3-4-5，返回True；否则返回False
        """
        # 检查是否有A
        has_ace = any(card.rank == Rank.ACE for card in self.cards)
        # 检查是否有2到5
        has_2_to_5 = all(
            any(card.rank.value == value for card in self.cards)
            for value in range(2, 6)
        )
        return has_ace and has_2_to_5
    
    def _calculate_kickers(self) -> List[int]:
        """
        生成用于比较同牌型大小的kicker列表。
        
        返回:
            一个整数列表，代表kicker的点数，从大到小排序
        """
        if self.rank == HandRank.HIGH_CARD:
            # 高牌：所有牌的点数，从大到小
            return [card.rank.value for card in sorted(self.cards, reverse=True)]
            
        elif self.rank == HandRank.ONE_PAIR:
            # 一对：对子的点数，然后是其他三张牌的点数，从大到小
            pair_value = 0
            kickers = []
            for card in self.cards:
                if sum(1 for c in self.cards if c.rank == card.rank) == 2:
                    pair_value = card.rank.value
                    break
            
            # 添加除对子外的牌作为kicker
            for card in sorted(self.cards, reverse=True):
                if card.rank.value != pair_value:
                    kickers.append(card.rank.value)
                    
            return [pair_value] + kickers
            
        elif self.rank == HandRank.TWO_PAIR:
            # 两对：大对子点数，小对子点数，然后是第五张牌的点数
            pairs = []
            fifth_card = 0
            rank_count = {}
            
            for card in self.cards:
                rank_count[card.rank.value] = rank_count.get(card.rank.value, 0) + 1
                
            # 找出两对和单张
            for rank_value, count in rank_count.items():
                if count == 2:
                    pairs.append(rank_value)
                elif count == 1:
                    fifth_card = rank_value
                    
            pairs.sort(reverse=True)
            return pairs + [fifth_card]
            
        elif self.rank == HandRank.THREE_OF_A_KIND:
            # 三条：三条的点数，然后是其他两张牌的点数，从大到小
            trips_value = 0
            kickers = []
            for card in self.cards:
                if sum(1 for c in self.cards if c.rank == card.rank) == 3:
                    trips_value = card.rank.value
                    break
                    
            # 添加除三条外的牌作为kicker
            for card in sorted(self.cards, reverse=True):
                if card.rank.value != trips_value:
                    kickers.append(card.rank.value)
                    
            return [trips_value] + kickers
            
        elif self.rank == HandRank.STRAIGHT or self.rank == HandRank.STRAIGHT_FLUSH:
            # 顺子和同花顺：只需要最高牌的点数
            # 特殊处理A-2-3-4-5
            if self._is_wheel():
                return [5]  # A-2-3-4-5顺子以5作为最高牌
            return [max(card.rank.value for card in self.cards)]
            
        elif self.rank == HandRank.FLUSH:
            # 同花：所有牌的点数，从大到小
            return [card.rank.value for card in sorted(self.cards, reverse=True)]
            
        elif self.rank == HandRank.FULL_HOUSE:
            # 葫芦：三条的点数，然后是对子的点数
            three_value = 0
            pair_value = 0
            rank_count = {}
            
            for card in self.cards:
                rank_count[card.rank.value] = rank_count.get(card.rank.value, 0) + 1
                
            for rank_value, count in rank_count.items():
                if count == 3:
                    three_value = rank_value
                elif count == 2:
                    pair_value = rank_value
                    
            return [three_value, pair_value]
            
        elif self.rank == HandRank.FOUR_OF_A_KIND:
            # 四条：四条的点数，然后是第五张牌的点数
            quads_value = 0
            kicker = 0
            for card in self.cards:
                if sum(1 for c in self.cards if c.rank == card.rank) == 4:
                    quads_value = card.rank.value
                    break
                    
            # 找出第五张牌
            for card in self.cards:
                if card.rank.value != quads_value:
                    kicker = card.rank.value
                    break
                    
            return [quads_value, kicker]
            
        elif self.rank == HandRank.ROYAL_FLUSH:
            # 皇家同花顺：不需要kicker，因为皇家同花顺总是一样的
            return [14]  # A的点数
        
        return []  # 默认返回空列表
        
    def __lt__(self, other: 'HandResult') -> bool:
        """
        比较两个手牌结果的大小。
        
        参数:
            other: 另一个HandResult对象
            
        返回:
            如果本手牌小于other，返回True；否则返回False
        """
        # 首先比较牌型等级
        if self.rank != other.rank:
            return self.rank < other.rank
            
        # 牌型相同，比较kickers
        for i in range(min(len(self.kickers), len(other.kickers))):
            if self.kickers[i] != other.kickers[i]:
                return self.kickers[i] < other.kickers[i]
                
        # kickers相同长度且相等，或者一个kickers列表已耗尽
        return len(self.kickers) < len(other.kickers)
    
    def __eq__(self, other: object) -> bool:
        """
        比较两个手牌结果是否相等。
        
        参数:
            other: 另一个对象
            
        返回:
            如果本手牌等于other，返回True；否则返回False
        """
        if not isinstance(other, HandResult):
            return False
            
        # 首先比较牌型等级
        if self.rank != other.rank:
            return False
            
        # 比较kickers
        if len(self.kickers) != len(other.kickers):
            return False
            
        for i in range(len(self.kickers)):
            if self.kickers[i] != other.kickers[i]:
                return False
                
        return True
    
    def __str__(self) -> str:
        """
        返回手牌结果的字符串表示。
        
        返回:
            一个字符串，描述牌型和牌
        """
        rank_names = {
            HandRank.HIGH_CARD: "高牌",
            HandRank.ONE_PAIR: "一对",
            HandRank.TWO_PAIR: "两对",
            HandRank.THREE_OF_A_KIND: "三条",
            HandRank.STRAIGHT: "顺子",
            HandRank.FLUSH: "同花",
            HandRank.FULL_HOUSE: "葫芦",
            HandRank.FOUR_OF_A_KIND: "四条",
            HandRank.STRAIGHT_FLUSH: "同花顺",
            HandRank.ROYAL_FLUSH: "皇家同花顺"
        }
        
        cards_str = " ".join(str(card) for card in self.cards)
        return f"{rank_names[self.rank]}: {cards_str}"
    
    def __repr__(self) -> str:
        """
        返回手牌结果的详细表示，用于调试。
        
        返回:
            一个字符串，包含详细信息
        """
        return f"HandResult(rank={self.rank.name}, cards={self.cards}, kickers={self.kickers})"


class Evaluator:
    """
    牌力评估器，用于评估德州扑克手牌的牌力。
    """
    
    @staticmethod
    def evaluate(cards: List[Card]) -> HandResult:
        """
        评估给定的一组牌，找出最佳的五张牌组合和牌型。
        
        参数:
            cards: 要评估的牌的列表（通常是7张牌：2张手牌 + 5张公共牌）
            
        返回:
            一个HandResult对象，包含牌型和最佳的五张牌组合
        """
        if len(cards) < 5:
            raise ValueError("至少需要5张牌才能评估")
            
        # 尝试找出所有可能的五张牌组合中的最佳牌型
        best_result = None
        
        # 生成所有可能的五张牌组合
        for five_cards in itertools.combinations(cards, 5):
            # 评估这五张牌
            result = Evaluator._evaluate_five_cards(list(five_cards))
            
            # 更新最佳结果
            if best_result is None or result > best_result:
                best_result = result
                
        return best_result
    
    @staticmethod
    def _evaluate_five_cards(five_cards: List[Card]) -> HandResult:
        """
        评估一个正好有五张牌的组合。
        
        参数:
            five_cards: 包含正好五张牌的列表
            
        返回:
            一个HandResult对象，表示这五张牌的牌型
        """
        if len(five_cards) != 5:
            raise ValueError("必须提供正好五张牌")
            
        # 检查是否同花
        is_flush = Evaluator._is_flush(five_cards)
        
        # 检查是否顺子
        is_straight = Evaluator._is_straight(five_cards)
        
        # 根据牌型进行评估
        if is_flush and is_straight:
            # 是同花顺
            if Evaluator._is_royal(five_cards):
                # 是皇家同花顺
                return HandResult(HandRank.ROYAL_FLUSH, five_cards)
            else:
                # 是普通同花顺
                return HandResult(HandRank.STRAIGHT_FLUSH, five_cards)
        
        # 检查是否四条
        four_kind_cards = Evaluator._find_n_of_a_kind(five_cards, 4)
        if four_kind_cards:
            return HandResult(HandRank.FOUR_OF_A_KIND, five_cards)
        
        # 检查是否葫芦（三条+一对）
        if Evaluator._is_full_house(five_cards):
            return HandResult(HandRank.FULL_HOUSE, five_cards)
        
        # 检查是否同花
        if is_flush:
            return HandResult(HandRank.FLUSH, five_cards)
        
        # 检查是否顺子
        if is_straight:
            return HandResult(HandRank.STRAIGHT, five_cards)
        
        # 检查是否三条
        three_kind_cards = Evaluator._find_n_of_a_kind(five_cards, 3)
        if three_kind_cards:
            return HandResult(HandRank.THREE_OF_A_KIND, five_cards)
        
        # 检查是否两对
        if Evaluator._is_two_pair(five_cards):
            return HandResult(HandRank.TWO_PAIR, five_cards)
        
        # 检查是否一对
        pair_cards = Evaluator._find_n_of_a_kind(five_cards, 2)
        if pair_cards:
            return HandResult(HandRank.ONE_PAIR, five_cards)
        
        # 如果都不是，那就是高牌
        return HandResult(HandRank.HIGH_CARD, five_cards)
    
    @staticmethod
    def _is_flush(cards: List[Card]) -> bool:
        """
        检查是否同花（所有牌都是同一花色）。
        
        参数:
            cards: 要检查的牌的列表
            
        返回:
            如果是同花，返回True；否则返回False
        """
        if not cards:
            return False
            
        first_suit = cards[0].suit
        return all(card.suit == first_suit for card in cards)
    
    @staticmethod
    def _is_straight(cards: List[Card]) -> bool:
        """
        检查是否顺子（五张牌的点数连续）。
        
        参数:
            cards: 要检查的牌的列表
            
        返回:
            如果是顺子，返回True；否则返回False
        """
        if len(cards) != 5:
            return False
            
        # 特殊处理A-2-3-4-5的顺子
        # 检查是否包含A
        has_ace = any(card.rank == Rank.ACE for card in cards)
        # 检查是否包含2-5
        has_2_to_5 = all(
            any(card.rank.value == value for card in cards)
            for value in range(2, 6)
        )
        
        if has_ace and has_2_to_5:
            return True
            
        # 普通顺子
        # 获取所有牌的点数值并排序
        ranks = sorted(card.rank.value for card in cards)
        # 检查是否连续
        for i in range(1, len(ranks)):
            if ranks[i] != ranks[i-1] + 1:
                return False
                
        return True
    
    @staticmethod
    def _is_royal(cards: List[Card]) -> bool:
        """
        检查是否皇家（10-J-Q-K-A，同花顺中的特殊情况）。
        
        参数:
            cards: 要检查的牌的列表
            
        返回:
            如果是皇家，返回True；否则返回False
        """
        # 皇家要求包含10、J、Q、K、A
        required_ranks = {Rank.TEN, Rank.JACK, Rank.QUEEN, Rank.KING, Rank.ACE}
        card_ranks = {card.rank for card in cards}
        return required_ranks == card_ranks
    
    @staticmethod
    def _find_n_of_a_kind(cards: List[Card], n: int) -> List[Card]:
        """
        找出n条（n张相同点数的牌）。
        
        参数:
            cards: 要检查的牌的列表
            n: 要找的相同点数的牌的数量
            
        返回:
            如果找到，返回找到的n张牌；否则返回空列表
        """
        # 统计每个点数出现的次数
        rank_count: Dict[Rank, int] = {}
        for card in cards:
            rank_count[card.rank] = rank_count.get(card.rank, 0) + 1
            
        # 检查是否有任何点数出现了n次
        for rank, count in rank_count.items():
            if count == n:
                # 找出具有这个点数的牌
                result = [card for card in cards if card.rank == rank]
                return result
                
        return []
    
    @staticmethod
    def _is_full_house(cards: List[Card]) -> bool:
        """
        检查是否葫芦（三条+一对）。
        
        参数:
            cards: 要检查的牌的列表
            
        返回:
            如果是葫芦，返回True；否则返回False
        """
        if len(cards) != 5:
            return False
            
        # 统计每个点数出现的次数
        rank_count: Dict[Rank, int] = {}
        for card in cards:
            rank_count[card.rank] = rank_count.get(card.rank, 0) + 1
            
        # 葫芦要求有三条和一对
        has_three = any(count == 3 for count in rank_count.values())
        has_pair = any(count == 2 for count in rank_count.values())
        
        return has_three and has_pair
    
    @staticmethod
    def _is_two_pair(cards: List[Card]) -> bool:
        """
        检查是否两对。
        
        参数:
            cards: 要检查的牌的列表
            
        返回:
            如果是两对，返回True；否则返回False
        """
        if len(cards) != 5:
            return False
            
        # 统计每个点数出现的次数
        rank_count: Dict[Rank, int] = {}
        for card in cards:
            rank_count[card.rank] = rank_count.get(card.rank, 0) + 1
            
        # 计算对子的数量
        pair_count = sum(1 for count in rank_count.values() if count == 2)
        
        return pair_count == 2 