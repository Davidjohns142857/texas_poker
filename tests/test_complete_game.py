#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
完整的德州扑克游戏测试脚本，测试游戏的基本流程及JoJo特性功能。
包括角色技能、替身任务和命运牌系统。
"""

import random
import sys
from typing import List, Dict

# 设置随机种子以保证测试的可重复性
RANDOM_SEED = 42
random.seed(RANDOM_SEED)

# 导入游戏核心组件
from pokergame.game import Game
from pokergame.player import Player
from pokergame.table import Table

# 导入JoJo相关特性
from jojo_features.character import Character
from jojo_features.stand import Stand
from jojo_features.skill import Skill, TriggerPoint
from data.data_loader import load_characters, load_stands


def setup_test_game(num_players: int = 4, initial_chips: int = 1000) -> Game:
    """
    创建一个用于测试的游戏实例。
    
    参数:
        num_players: 玩家数量
        initial_chips: 初始筹码数量
        
    返回:
        配置好的Game实例
    """
    # 创建测试玩家名称
    player_names = [f"玩家{i+1}" for i in range(num_players)]
    
    # 加载角色和替身数据
    try:
        characters = load_characters()
        stands = load_stands()
        print(f"成功加载 {len(characters)} 个角色和 {len(stands)} 个替身")
    except Exception as e:
        print(f"加载角色和替身数据时出错: {e}")
        characters = []
        stands = []
    
    # 创建游戏实例
    game = Game(
        player_names=player_names,
        initial_chips=initial_chips,
        small_blind=5,
        big_blind=10,
        max_rounds=10,  # 设置较少的轮数以便测试
        characters=characters,
        stands=stands
    )
    
    return game


def test_game_flow():
    """测试完整的游戏流程，包括JoJo特性。"""
    print("=" * 80)
    print("开始测试完整游戏流程")
    print("=" * 80)
    
    # 创建测试游戏
    game = setup_test_game(num_players=4)
    
    # 为玩家分配角色和替身（随机分配）
    game.assign_characters()
    game.assign_stands()
    
    # 打印初始状态
    print("\n初始状态:")
    for player in game.table.players:
        character_info = f", 角色: {player.character.name}" if player.character else ""
        stand_info = f", 替身: {player.stand.name}" if player.stand else ""
        skill_info = f", 技能: {player.skill.name}" if player.skill else ""
        print(f"{player.name}: {player.chips} 筹码{character_info}{stand_info}{skill_info}")
    
    # 运行完整的游戏
    print("\n开始游戏...")
    winner = game.play_game()
    
    # 打印最终结果
    print("\n游戏结束！")
    print(f"获胜者: {winner.name}, 剩余筹码: {winner.chips}")
    
    # 打印所有玩家的最终状态
    print("\n所有玩家最终状态:")
    for player in game.table.players:
        print(f"{player.name}: {player.chips} 筹码")
    
    # 打印任务完成情况
    print("\n任务完成情况:")
    completed_tasks = 0
    for player in game.table.players:
        if player.stand and player.stand.is_completed:
            print(f"{player.name} 完成的任务:")
            print(f"  - {player.stand.name}: {player.stand.reward_description}")
            completed_tasks += 1
    
    if completed_tasks == 0:
        print("没有玩家完成任何任务")
    
    # 打印命运牌触发情况
    print("\n命运牌触发情况:")
    print("测试过程中只能显示命运牌被触发时的信息，详细记录需查看游戏日志")
    
    print("=" * 80)
    return winner


def test_individual_components():
    """测试各个组件的功能是否正常"""
    print("=" * 80)
    print("开始测试各个组件")
    print("=" * 80)
    
    # 测试角色加载
    try:
        characters = load_characters()
        print(f"成功加载 {len(characters)} 个角色")
        for char in characters:
            print(f"  - {char}")
    except Exception as e:
        print(f"加载角色数据时出错: {e}")
    
    # 测试替身加载
    try:
        stands = load_stands()
        print(f"成功加载 {len(stands)} 个替身")
        for stand in stands:
            print(f"  - {stand}")
    except Exception as e:
        print(f"加载替身数据时出错: {e}")
    
    # 测试牌桌功能
    table = Table(small_blind=5, big_blind=10)
    table.add_player("测试玩家1", 1000)
    table.add_player("测试玩家2", 1000)
    
    print("\n牌桌测试:")
    print(f"玩家数量: {len(table.players)}")
    print(f"小盲注: {table.small_blind}")
    print(f"大盲注: {table.big_blind}")
    
    # 测试发牌
    table.reset_round()
    table.deal_hole_cards()
    
    print("\n发牌测试:")
    for player in table.players:
        print(f"{player.name}的手牌: {player.hand}")
    
    print("=" * 80)


if __name__ == "__main__":
    # 设置随机种子确保测试结果的可重现性
    random.seed(RANDOM_SEED)
    
    print(f"使用随机种子: {RANDOM_SEED}")
    
    try:
        # 测试各个组件
        test_individual_components()
        
        # 测试完整游戏流程
        winner = test_game_flow()
        
        print("\n所有测试完成！")
        sys.exit(0)
    except Exception as e:
        print(f"测试过程中出现错误: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1) 