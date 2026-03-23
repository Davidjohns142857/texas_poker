"""
测试扑克游戏基础对象的功能。
"""
from pokergame.card import Card, Suit, Rank
from pokergame.deck import Deck
from pokergame.hand import Hand


def test_card():
    """测试Card类的基本功能"""
    # 创建牌
    card1 = Card(Suit.SPADES, Rank.ACE)
    card2 = Card(Suit.HEARTS, Rank.KING)
    
    # 测试字符串表示
    print(f"卡牌1: {card1}")  # 应显示 ♠A
    print(f"卡牌2: {card2}")  # 应显示 ♥K
    
    # 测试比较
    print(f"{card1} > {card2}: {card1 > card2}")  # 应为 True，因为A大于K
    
    # 测试从字符串创建卡牌
    card3 = Card.from_string("♦Q")
    if card3:
        print(f"从字符串创建的卡牌: {card3}")  # 应显示 ♦Q


def test_deck():
    """测试Deck类的基本功能"""
    # 创建牌堆
    deck = Deck()
    print(f"新牌堆: {deck}")  # 应显示包含52张牌
    
    # 洗牌
    deck.shuffle()
    print("洗牌后，牌堆前5张:")
    for i in range(min(5, len(deck))):
        print(f"  {deck.cards[i]}")
    
    # 发牌
    hand_cards = deck.deal(2)
    print(f"发了2张牌: {' '.join(str(card) for card in hand_cards)}")
    print(f"牌堆还剩: {len(deck)}张牌")  # 应为50


def test_hand():
    """测试Hand类的基本功能"""
    # 创建手牌
    hand = Hand()
    print(f"初始手牌: {hand}")  # 应显示空手牌
    
    # 添加牌
    hand.add_card(Card(Suit.SPADES, Rank.ACE))
    hand.add_card(Card(Suit.HEARTS, Rank.KING))
    print(f"添加牌后的手牌: {hand}")  # 应显示 ♠A ♥K
    
    # 测试从Deck获取牌
    deck = Deck()
    deck.shuffle()
    dealt_cards = deck.deal(3)
    hand.add_cards(dealt_cards)
    print(f"从牌堆添加3张后的手牌: {hand}")  # 应显示5张牌
    
    # 测试清空
    hand.clear()
    print(f"清空后的手牌: {hand}")  # 应显示空手牌


if __name__ == "__main__":
    print("===== 测试 Card 类 =====")
    test_card()
    print("\n===== 测试 Deck 类 =====")
    test_deck()
    print("\n===== 测试 Hand 类 =====")
    test_hand() 