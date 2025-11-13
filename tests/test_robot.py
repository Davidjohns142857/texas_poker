#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
测试机器人玩家类
"""

import sys
import os
import random

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from robot.robot_player import RobotPlayer
from jojo_features.game_state import GameState
from pokergame.card import Card, Suit, Rank

def create_mock_game_state():
    """创建模拟的游戏状态对象用于测试"""
    game_state = GameState()
    game_state.pot = 100
    game_state.current_bet = 20
    game_state.current_stage = 'flop'
    
    # 添加一些公共牌
    game_state.community_cards = [
        Card(suit=Suit.HEARTS, rank=Rank.TEN),
        Card(suit=Suit.DIAMONDS, rank=Rank.FIVE),
        Card(suit=Suit.SPADES, rank=Rank.TWO)
    ]
    
    return game_state

def test_robot_decision_making():
    """测试机器人决策逻辑"""
    print("创建机器人玩家...")
    robot = RobotPlayer("机器人-A", chips=1000, position=1, strategy="basic")
    
    # 添加手牌
    robot.hand.add_cards([
        Card(suit=Suit.HEARTS, rank=Rank.ACE),
        Card(suit=Suit.SPADES, rank=Rank.ACE)
    ])
    
    print(f"机器人玩家: {robot.name}, 筹码: {robot.chips}")
    print(f"手牌: {robot.hand}")
    
    # 创建游戏状态
    game_state = create_mock_game_state()
    print(f"当前游戏状态: 底池 {game_state.pot}, 当前下注 {game_state.current_bet}")
    print(f"公共牌: {' '.join(str(card) for card in game_state.community_cards)}")
    
    # 测试不同场景下的决策
    valid_actions = ["fold", "call", "raise"]
    action, amount = robot.get_action(game_state, valid_actions)
    print(f"有效行动: {valid_actions}")
    print(f"机器人决策: {action}, 金额: {amount}")
    
    # 评估手牌强度
    strength = robot.evaluate_hand_strength(game_state)
    print(f"手牌强度评估: {strength:.2f}")
    
    # 模拟多次决策测试稳定性
    print("\n模拟10次决策:")
    for i in range(10):
        action, amount = robot.get_action(game_state, valid_actions)
        print(f"#{i+1}: {action}, 金额: {amount}")
    
    # 测试不同手牌
    print("\n测试不同手牌强度:")
    hand_types = [
        # 对子
        [Card(suit=Suit.HEARTS, rank=Rank.TEN), Card(suit=Suit.DIAMONDS, rank=Rank.TEN)],
        # 高牌
        [Card(suit=Suit.SPADES, rank=Rank.ACE), Card(suit=Suit.HEARTS, rank=Rank.KING)],
        # 同花可能
        [Card(suit=Suit.CLUBS, rank=Rank.SEVEN), Card(suit=Suit.CLUBS, rank=Rank.EIGHT)],
        # 低牌
        [Card(suit=Suit.DIAMONDS, rank=Rank.TWO), Card(suit=Suit.HEARTS, rank=Rank.SEVEN)]
    ]
    
    for i, cards in enumerate(hand_types):
        robot.hand.clear()
        robot.hand.add_cards(cards)
        strength = robot.evaluate_hand_strength(game_state)
        print(f"手牌 {i+1}: {robot.hand}, 强度: {strength:.2f}")
        action, amount = robot.get_action(game_state, valid_actions)
        print(f"决策: {action}, 金额: {amount}")

def test_robot_strategies():
    """测试不同的机器人策略"""
    # 创建不同类型的机器人
    basic_robot = RobotPlayer("基础机器人", chips=1000, position=1, strategy="basic")
    advanced_robot = RobotPlayer("高级机器人", chips=1000, position=1, strategy="advanced")
    
    # 添加相同的手牌以便比较
    cards = [
        Card(suit=Suit.SPADES, rank=Rank.ACE),
        Card(suit=Suit.HEARTS, rank=Rank.ACE)
    ]
    
    basic_robot.hand.add_cards(cards)
    advanced_robot.hand.add_cards(cards)
    
    # 创建不同阶段的游戏状态
    stages = ['preflop', 'flop', 'turn', 'river']
    
    print("\n测试不同策略与游戏阶段的决策差异:")
    for stage in stages:
        game_state = create_mock_game_state()
        game_state.current_stage = stage
        
        valid_actions = ["fold", "call", "raise"]
        
        basic_action, basic_amount = basic_robot.get_action(game_state, valid_actions)
        advanced_action, advanced_amount = advanced_robot.get_action(game_state, valid_actions)
        
        print(f"\n游戏阶段: {stage}")
        print(f"基础机器人决策: {basic_action}, 金额: {basic_amount}")
        print(f"高级机器人决策: {advanced_action}, 金额: {advanced_amount}")

if __name__ == "__main__":
    test_robot_decision_making()
    test_robot_strategies() 