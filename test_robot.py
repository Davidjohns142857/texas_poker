"""
测试机器人玩家模块的基本功能。
"""
from robot import RobotPlayer
from pokergame.card import Card, Suit, Rank


def test_robot_player():
    """测试机器人玩家的基本功能"""
    # 创建不同策略的机器人玩家
    basic_robot = RobotPlayer("基础机器人", 1000, "basic", 0.5)
    advanced_robot = RobotPlayer("高级机器人", 1000, "advanced", 0.7)
    
    # 分配手牌给机器人
    basic_robot.hand = [
        Card(Suit.SPADES, Rank.ACE),
        Card(Suit.SPADES, Rank.KING)
    ]
    
    advanced_robot.hand = [
        Card(Suit.HEARTS, Rank.SEVEN),
        Card(Suit.DIAMONDS, Rank.FIVE)
    ]
    
    # 测试翻牌前决策
    preflop_state = {
        'community_cards': [],
        'current_bet': 20,
        'my_bet': 10,
        'pot': 30,
        'min_raise': 20,
        'stage': 'preflop',
        'position': 'button'
    }
    
    basic_action = basic_robot.get_action(preflop_state)
    advanced_action = advanced_robot.get_action(preflop_state)
    
    print(f"基础机器人 ({basic_robot.hand[0]}, {basic_robot.hand[1]}) 翻牌前决策: {basic_action}")
    print(f"高级机器人 ({advanced_robot.hand[0]}, {advanced_robot.hand[1]}) 翻牌前决策: {advanced_action}")
    
    # 测试翻牌后决策
    flop_state = {
        'community_cards': [
            Card(Suit.SPADES, Rank.QUEEN),
            Card(Suit.SPADES, Rank.TEN),
            Card(Suit.HEARTS, Rank.TWO)
        ],
        'current_bet': 40,
        'my_bet': 0,
        'pot': 100,
        'min_raise': 40,
        'stage': 'flop',
        'position': 'early'
    }
    
    basic_action = basic_robot.get_action(flop_state)
    advanced_action = advanced_robot.get_action(flop_state)
    
    print(f"\n基础机器人翻牌后决策: {basic_action}")
    print(f"高级机器人翻牌后决策: {advanced_action}")
    
    # 测试转牌决策
    turn_state = {
        'community_cards': [
            Card(Suit.SPADES, Rank.QUEEN),
            Card(Suit.SPADES, Rank.TEN),
            Card(Suit.HEARTS, Rank.TWO),
            Card(Suit.SPADES, Rank.FIVE)
        ],
        'current_bet': 80,
        'my_bet': 40,
        'pot': 200,
        'min_raise': 80,
        'stage': 'turn',
        'position': 'middle'
    }
    
    basic_action = basic_robot.get_action(turn_state)
    advanced_action = advanced_robot.get_action(turn_state)
    
    print(f"\n基础机器人转牌决策: {basic_action}")
    print(f"高级机器人转牌决策: {advanced_action}")
    
    # 测试河牌决策
    river_state = {
        'community_cards': [
            Card(Suit.SPADES, Rank.QUEEN),
            Card(Suit.SPADES, Rank.TEN),
            Card(Suit.HEARTS, Rank.TWO),
            Card(Suit.SPADES, Rank.FIVE),
            Card(Suit.HEARTS, Rank.ACE)
        ],
        'current_bet': 0,
        'my_bet': 0,
        'pot': 400,
        'min_raise': 40,
        'stage': 'river',
        'position': 'late'
    }
    
    basic_action = basic_robot.get_action(river_state)
    advanced_action = advanced_robot.get_action(river_state)
    
    print(f"\n基础机器人河牌决策: {basic_action}")
    print(f"高级机器人河牌决策: {advanced_action}")


if __name__ == "__main__":
    print("===== 测试机器人玩家功能 =====")
    test_robot_player() 