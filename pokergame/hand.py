"""
定义手牌（Hand）类，表示玩家持有的手牌。
"""
from typing import List, Optional

from .card import Card


class Hand:
    """
    手牌类，表示玩家持有的扑克牌。
    
    属性:
        cards: 手牌中的牌列表
    """
    
    def __init__(self):
        """
        初始化一个空的手牌。
        """
        self.cards: List[Card] = []
    
    def add_card(self, card: Card):
        """
        向手牌添加一张牌。
        
        参数:
            card: 要添加的Card对象
        """
        self.cards.append(card)
    
    def add_cards(self, cards: List[Card]):
        """
        向手牌添加多张牌。
        
        参数:
            cards: 要添加的Card对象列表
        """
        self.cards.extend(cards)
    
    def clear(self):
        """
        清空手牌。
        """
        self.cards = []
    
    def __len__(self) -> int:
        """
        返回手牌中的牌数。
        """
        return len(self.cards)
    
    def __getitem__(self, index) -> Card:
        """
        允许通过索引访问手牌中的牌。
        """
        return self.cards[index]
    
    def __str__(self) -> str:
        """
        返回手牌的字符串表示，例如 '♠A ♥K'。
        """
        if not self.cards:
            return "空手牌"
        return " ".join(str(card) for card in self.cards)
    
    def __repr__(self) -> str:
        """
        返回手牌的详细表示，用于调试。
        """
        return f"Hand(cards={self.cards})" 