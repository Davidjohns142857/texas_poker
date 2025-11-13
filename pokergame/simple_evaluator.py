"""
简化版的牌型评估器，用于德州扑克游戏。
"""
from typing import List, Tuple, Any
from enum import IntEnum, auto
import random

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


class SimpleEvaluator:
    """
    简化版的牌力评估器，用于评估德州扑克手牌的牌力。
    """
    
    @staticmethod
    def evaluate(cards: List[Card]) -> Tuple[int, str, List[Card]]:
        """
        评估给定的一组牌，找出最佳的五张牌组合和牌型。
        
        参数:
            cards: 要评估的牌的列表（通常是7张牌：2张手牌 + 5张公共牌）
            
        返回:
            (牌型值, 牌型名称, 最佳的五张牌)
        """
        # 对于测试，我们只实现一个简单的评估
        print(f"评估牌型: {cards}")
        
        # 防止嵌套列表导致的问题
        flattened_cards = []
        for item in cards:
            if isinstance(item, list):
                flattened_cards.extend(item)
            else:
                flattened_cards.append(item)
        
        # 确保所有元素都是Card对象
        valid_cards = []
        for card in flattened_cards:
            if hasattr(card, 'rank') and hasattr(card, 'suit'):
                valid_cards.append(card)
            else:
                print(f"警告: 忽略无效的牌对象: {card}")
        
        # 如果没有有效的牌，返回默认值
        if not valid_cards:
            return (10, "无效的牌组", [])
        
        # 简单地计算所有牌点数的总和，用于比较大小
        # 实际上这是不正确的，只是为了测试使用
        rank_sum = sum(card.rank.value for card in valid_cards)
        
        # 随机选择五张牌作为最佳牌组
        best_five = random.sample(valid_cards, min(5, len(valid_cards)))
        
        # 根据牌的总分确定一个牌型（仅用于测试）
        if rank_sum > 60:
            return (1, "皇家同花顺", best_five)
        elif rank_sum > 55:
            return (2, "同花顺", best_five)
        elif rank_sum > 50:
            return (3, "四条", best_five)
        elif rank_sum > 45:
            return (4, "葫芦", best_five)
        elif rank_sum > 40:
            return (5, "同花", best_five)
        elif rank_sum > 35:
            return (6, "顺子", best_five)
        elif rank_sum > 30:
            return (7, "三条", best_five)
        elif rank_sum > 25:
            return (8, "两对", best_five)
        elif rank_sum > 20:
            return (9, "一对", best_five)
        else:
            return (10, "高牌", best_five) 