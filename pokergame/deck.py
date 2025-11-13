"""
定义牌堆（Deck）类，表示一副完整的扑克牌。
"""
import random
from typing import List, Optional, Union

from .card import Card, Suit, Rank


class Deck:
    """
    牌堆类，表示一副完整的扑克牌。
    
    属性:
        cards: 牌堆中的所有牌（Card对象列表）
    """
    
    def __init__(self):
        """
        初始化一副标准的52张扑克牌。
        """
        self.cards: List[Card] = []
        self._initialize_deck()
    
    def _initialize_deck(self):
        """
        创建一副标准的52张牌（不包括大小王）。
        """
        self.cards = []
        for suit in Suit:
            for rank in Rank:
                self.cards.append(Card(suit, rank))
    
    def shuffle(self):
        """
        洗牌，随机排列牌堆中的牌。
        """
        random.shuffle(self.cards)
    
    def deal(self, num_cards: int = 1) -> List[Card]:
        """
        从牌堆顶部发指定数量的牌。
        
        参数:
            num_cards: 要发的牌的数量，默认为1
            
        返回:
            一个包含被发牌的列表，如果牌堆已空或不足，则返回尽可能多的牌
        """
        if num_cards <= 0:
            return []
            
        # 检查牌堆是否有足够的牌
        num_to_deal = min(num_cards, len(self.cards))
        if num_to_deal == 0:
            return []
            
        # 从牌堆顶部（列表末尾）取牌
        dealt_cards = self.cards[-num_to_deal:]
        # 从牌堆中移除这些牌
        self.cards = self.cards[:-num_to_deal]
        
        return dealt_cards
    
    def __len__(self) -> int:
        """
        返回牌堆中剩余的牌数。
        """
        return len(self.cards)
    
    def __str__(self) -> str:
        """
        返回牌堆的字符串表示。
        """
        return f"Deck with {len(self.cards)} cards"
    
    def __repr__(self) -> str:
        """
        返回牌堆的详细表示，用于调试。
        """
        return f"Deck(cards={self.cards})" 