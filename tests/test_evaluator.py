"""
测试扑克牌力评估逻辑。
"""
from pokergame.card import Card, Suit, Rank
from pokergame.evaluator import Evaluator, HandRank, HandResult


def create_royal_flush():
    """创建皇家同花顺"""
    return [
        Card(Suit.SPADES, Rank.ACE),
        Card(Suit.SPADES, Rank.KING),
        Card(Suit.SPADES, Rank.QUEEN),
        Card(Suit.SPADES, Rank.JACK),
        Card(Suit.SPADES, Rank.TEN)
    ]


def create_straight_flush():
    """创建同花顺"""
    return [
        Card(Suit.HEARTS, Rank.NINE),
        Card(Suit.HEARTS, Rank.EIGHT),
        Card(Suit.HEARTS, Rank.SEVEN),
        Card(Suit.HEARTS, Rank.SIX),
        Card(Suit.HEARTS, Rank.FIVE)
    ]


def create_four_of_a_kind():
    """创建四条"""
    return [
        Card(Suit.CLUBS, Rank.ACE),
        Card(Suit.DIAMONDS, Rank.ACE),
        Card(Suit.HEARTS, Rank.ACE),
        Card(Suit.SPADES, Rank.ACE),
        Card(Suit.CLUBS, Rank.KING)  # kicker
    ]


def create_full_house():
    """创建葫芦"""
    return [
        Card(Suit.CLUBS, Rank.KING),
        Card(Suit.DIAMONDS, Rank.KING),
        Card(Suit.HEARTS, Rank.KING),
        Card(Suit.CLUBS, Rank.QUEEN),
        Card(Suit.DIAMONDS, Rank.QUEEN)
    ]


def create_flush():
    """创建同花"""
    return [
        Card(Suit.DIAMONDS, Rank.ACE),
        Card(Suit.DIAMONDS, Rank.QUEEN),
        Card(Suit.DIAMONDS, Rank.TEN),
        Card(Suit.DIAMONDS, Rank.SEVEN),
        Card(Suit.DIAMONDS, Rank.THREE)
    ]


def create_straight():
    """创建顺子"""
    return [
        Card(Suit.CLUBS, Rank.NINE),
        Card(Suit.DIAMONDS, Rank.EIGHT),
        Card(Suit.HEARTS, Rank.SEVEN),
        Card(Suit.SPADES, Rank.SIX),
        Card(Suit.CLUBS, Rank.FIVE)
    ]


def create_wheel_straight():
    """创建A-2-3-4-5顺子"""
    return [
        Card(Suit.CLUBS, Rank.FIVE),
        Card(Suit.DIAMONDS, Rank.FOUR),
        Card(Suit.HEARTS, Rank.THREE),
        Card(Suit.SPADES, Rank.TWO),
        Card(Suit.CLUBS, Rank.ACE)
    ]


def create_three_of_a_kind():
    """创建三条"""
    return [
        Card(Suit.CLUBS, Rank.JACK),
        Card(Suit.DIAMONDS, Rank.JACK),
        Card(Suit.HEARTS, Rank.JACK),
        Card(Suit.CLUBS, Rank.NINE),
        Card(Suit.DIAMONDS, Rank.SIX)
    ]


def create_two_pair():
    """创建两对"""
    return [
        Card(Suit.CLUBS, Rank.QUEEN),
        Card(Suit.DIAMONDS, Rank.QUEEN),
        Card(Suit.CLUBS, Rank.EIGHT),
        Card(Suit.DIAMONDS, Rank.EIGHT),
        Card(Suit.HEARTS, Rank.ACE)  # kicker
    ]


def create_one_pair():
    """创建一对"""
    return [
        Card(Suit.CLUBS, Rank.TEN),
        Card(Suit.DIAMONDS, Rank.TEN),
        Card(Suit.CLUBS, Rank.KING),
        Card(Suit.HEARTS, Rank.SEVEN),
        Card(Suit.SPADES, Rank.THREE)
    ]


def create_high_card():
    """创建高牌"""
    return [
        Card(Suit.CLUBS, Rank.ACE),
        Card(Suit.DIAMONDS, Rank.JACK),
        Card(Suit.HEARTS, Rank.NINE),
        Card(Suit.SPADES, Rank.SEVEN),
        Card(Suit.CLUBS, Rank.FOUR)
    ]


def test_hand_detection():
    """测试各种牌型的检测"""
    print("\n各种牌型检测测试:")
    
    # 测试皇家同花顺
    royal_flush = create_royal_flush()
    result = Evaluator._evaluate_five_cards(royal_flush)
    print(f"皇家同花顺检测: {result} ({result.rank == HandRank.ROYAL_FLUSH})")
    
    # 测试同花顺
    straight_flush = create_straight_flush()
    result = Evaluator._evaluate_five_cards(straight_flush)
    print(f"同花顺检测: {result} ({result.rank == HandRank.STRAIGHT_FLUSH})")
    
    # 测试四条
    four_of_a_kind = create_four_of_a_kind()
    result = Evaluator._evaluate_five_cards(four_of_a_kind)
    print(f"四条检测: {result} ({result.rank == HandRank.FOUR_OF_A_KIND})")
    
    # 测试葫芦
    full_house = create_full_house()
    result = Evaluator._evaluate_five_cards(full_house)
    print(f"葫芦检测: {result} ({result.rank == HandRank.FULL_HOUSE})")
    
    # 测试同花
    flush = create_flush()
    result = Evaluator._evaluate_five_cards(flush)
    print(f"同花检测: {result} ({result.rank == HandRank.FLUSH})")
    
    # 测试顺子
    straight = create_straight()
    result = Evaluator._evaluate_five_cards(straight)
    print(f"顺子检测: {result} ({result.rank == HandRank.STRAIGHT})")
    
    # 测试特殊顺子: A-2-3-4-5
    wheel = create_wheel_straight()
    result = Evaluator._evaluate_five_cards(wheel)
    print(f"A-2-3-4-5顺子检测: {result} ({result.rank == HandRank.STRAIGHT})")
    
    # 测试三条
    three_of_a_kind = create_three_of_a_kind()
    result = Evaluator._evaluate_five_cards(three_of_a_kind)
    print(f"三条检测: {result} ({result.rank == HandRank.THREE_OF_A_KIND})")
    
    # 测试两对
    two_pair = create_two_pair()
    result = Evaluator._evaluate_five_cards(two_pair)
    print(f"两对检测: {result} ({result.rank == HandRank.TWO_PAIR})")
    
    # 测试一对
    one_pair = create_one_pair()
    result = Evaluator._evaluate_five_cards(one_pair)
    print(f"一对检测: {result} ({result.rank == HandRank.ONE_PAIR})")
    
    # 测试高牌
    high_card = create_high_card()
    result = Evaluator._evaluate_five_cards(high_card)
    print(f"高牌检测: {result} ({result.rank == HandRank.HIGH_CARD})")


def test_evaluator_with_seven_cards():
    """测试从7张牌中找出最佳5张牌组合"""
    print("\n从7张牌中找出最佳5张牌组合测试:")
    
    # 创建7张牌: 从中可以组成同花
    seven_cards = [
        Card(Suit.HEARTS, Rank.ACE),
        Card(Suit.HEARTS, Rank.KING),
        Card(Suit.HEARTS, Rank.JACK),
        Card(Suit.HEARTS, Rank.NINE),
        Card(Suit.HEARTS, Rank.FIVE),  # 这5张构成同花
        Card(Suit.SPADES, Rank.ACE),   # 不属于同花的牌
        Card(Suit.CLUBS, Rank.ACE)     # 不属于同花的牌
    ]
    
    result = Evaluator.evaluate(seven_cards)
    print(f"7张牌评估结果: {result}")
    print(f"是否是同花: {result.rank == HandRank.FLUSH}")
    
    # 创建7张牌: 从中可以组成葫芦
    seven_cards = [
        Card(Suit.HEARTS, Rank.KING),
        Card(Suit.DIAMONDS, Rank.KING),
        Card(Suit.CLUBS, Rank.KING),   # 三条K
        Card(Suit.HEARTS, Rank.QUEEN),
        Card(Suit.SPADES, Rank.QUEEN), # 一对Q，与三条K组成葫芦
        Card(Suit.DIAMONDS, Rank.ACE), # 不属于葫芦的牌
        Card(Suit.CLUBS, Rank.TWO)     # 不属于葫芦的牌
    ]
    
    result = Evaluator.evaluate(seven_cards)
    print(f"7张牌评估结果: {result}")
    print(f"是否是葫芦: {result.rank == HandRank.FULL_HOUSE}")


def test_hand_comparison():
    """测试手牌大小比较"""
    print("\n手牌大小比较测试:")
    
    # 比较不同牌型
    royal_flush = Evaluator._evaluate_five_cards(create_royal_flush())
    straight_flush = Evaluator._evaluate_five_cards(create_straight_flush())
    print(f"皇家同花顺 > 同花顺: {royal_flush > straight_flush}")
    
    # 比较相同牌型但强度不同的手牌
    
    # 两个不同的一对
    pair_aces = Evaluator._evaluate_five_cards([
        Card(Suit.CLUBS, Rank.ACE),
        Card(Suit.DIAMONDS, Rank.ACE),
        Card(Suit.CLUBS, Rank.KING),
        Card(Suit.HEARTS, Rank.SEVEN),
        Card(Suit.SPADES, Rank.THREE)
    ])
    
    pair_kings = Evaluator._evaluate_five_cards([
        Card(Suit.CLUBS, Rank.KING),
        Card(Suit.DIAMONDS, Rank.KING),
        Card(Suit.CLUBS, Rank.QUEEN),
        Card(Suit.HEARTS, Rank.SEVEN),
        Card(Suit.SPADES, Rank.THREE)
    ])
    
    print(f"一对A > 一对K: {pair_aces > pair_kings}")
    
    # 相同的一对，不同的kicker
    pair_aces_better_kicker = Evaluator._evaluate_five_cards([
        Card(Suit.CLUBS, Rank.ACE),
        Card(Suit.DIAMONDS, Rank.ACE),
        Card(Suit.CLUBS, Rank.KING),
        Card(Suit.HEARTS, Rank.QUEEN),
        Card(Suit.SPADES, Rank.THREE)
    ])
    
    print(f"一对A+KQ3 > 一对A+K73: {pair_aces_better_kicker > pair_aces}")


if __name__ == "__main__":
    print("===== 扑克牌力评估测试 =====")
    test_hand_detection()
    test_evaluator_with_seven_cards()
    test_hand_comparison() 