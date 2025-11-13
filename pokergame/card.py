"""
定义扑克牌（Card）类，用于表示一张标准扑克牌。
"""
from enum import Enum, auto
from typing import Optional


class Suit(Enum):
    """扑克牌花色枚举"""
    CLUBS = auto()     # 梅花 ♣
    DIAMONDS = auto()  # 方块 ♦
    HEARTS = auto()    # 红桃 ♥
    SPADES = auto()    # 黑桃 ♠

    def __str__(self) -> str:
        """返回花色的Unicode符号"""
        if self == Suit.CLUBS:
            return "♣"
        elif self == Suit.DIAMONDS:
            return "♦"
        elif self == Suit.HEARTS:
            return "♥"
        elif self == Suit.SPADES:
            return "♠"
        return ""


class Rank(Enum):
    """扑克牌点数枚举"""
    TWO = 2
    THREE = 3
    FOUR = 4
    FIVE = 5
    SIX = 6
    SEVEN = 7
    EIGHT = 8
    NINE = 9
    TEN = 10
    JACK = 11
    QUEEN = 12
    KING = 13
    ACE = 14  # A最大

    def __str__(self) -> str:
        """返回点数的字符表示"""
        if self.value <= 10:
            return str(self.value)
        elif self == Rank.JACK:
            return "J"
        elif self == Rank.QUEEN:
            return "Q"
        elif self == Rank.KING:
            return "K"
        elif self == Rank.ACE:
            return "A"
        return ""


class Card:
    """
    扑克牌类，表示一张标准扑克牌。
    
    属性:
        suit: 花色 (Suit枚举)
        rank: 点数 (Rank枚举)
    """
    
    def __init__(self, suit: Suit, rank: Rank):
        """
        初始化一张扑克牌
        
        参数:
            suit: 花色 (Suit枚举)
            rank: 点数 (Rank枚举)
        """
        self.suit = suit
        self.rank = rank
    
    def __str__(self) -> str:
        """返回牌面的可读字符串表示，例如 '♠A', '♥K'"""
        return f"{self.suit}{self.rank}"
    
    def __repr__(self) -> str:
        """返回对象的详细表示，用于调试"""
        return f"Card({self.suit.name}, {self.rank.name})"
    
    def __eq__(self, other: object) -> bool:
        """比较两张牌是否相等（花色和点数都相同）"""
        if not isinstance(other, Card):
            return False
        return self.suit == other.suit and self.rank == other.rank
    
    def __lt__(self, other: 'Card') -> bool:
        """比较两张牌的大小，只比较点数（A最大，2最小）"""
        if not isinstance(other, Card):
            raise TypeError("只能与另一张牌比较")
        return self.rank.value < other.rank.value
    
    @classmethod
    def from_string(cls, card_str: str) -> Optional['Card']:
        """
        从字符串创建一张牌，例如 '♠A', '♥K'。
        
        参数:
            card_str: 表示牌的字符串

        返回:
            Card对象，如果解析失败则返回None
        """
        if len(card_str) < 2:
            return None
        
        # 解析花色
        suit_char = card_str[0]
        if suit_char == '♣':
            suit = Suit.CLUBS
        elif suit_char == '♦':
            suit = Suit.DIAMONDS
        elif suit_char == '♥':
            suit = Suit.HEARTS
        elif suit_char == '♠':
            suit = Suit.SPADES
        else:
            return None
        
        # 解析点数
        rank_char = card_str[1:]
        try:
            if rank_char.isdigit():
                rank_value = int(rank_char)
                if 2 <= rank_value <= 10:
                    rank = Rank(rank_value)
                else:
                    return None
            elif rank_char == 'J':
                rank = Rank.JACK
            elif rank_char == 'Q':
                rank = Rank.QUEEN
            elif rank_char == 'K':
                rank = Rank.KING
            elif rank_char == 'A':
                rank = Rank.ACE
            else:
                return None
        except ValueError:
            return None
            
        return cls(suit, rank) 