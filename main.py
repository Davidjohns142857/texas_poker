#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
JOJO主题德州扑克游戏主程序
"""

import sys
import random
from typing import List, Dict, Any

# 导入游戏核心组件
from pokergame.game import Game
from pokergame.human_player import HumanPlayer
from pokergame.decision_strategy import PlayerMethodBettingStrategy
from robot.robot_player import RobotPlayer

# 导入数据加载和特色功能组件
from jojo_features import Character
from data.json_loader import load_all_game_data

# 导入UI组件
from ui.console_ui import (
    clear_screen, 
    display_game_state, 
    display_player_hand, 
    display_tasks, 
    get_character_selection,
)


def load_game_data() -> Dict[str, List[Any]]:
    """
    加载游戏数据文件

    返回:
        包含角色和替身数据的字典
    """
    try:
        # 使用JSON加载器加载数据
        data = load_all_game_data(
            characters_path="data/characters.json",
            stands_path="data/stands.json"
        )

        characters = data.get('characters', [])
        stands = data.get('stands', [])

        if not characters:
            print("警告: 未能加载角色数据")
        if not stands:
            print("警告: 未能加载替身数据")

        return {
            "characters": characters,
            "stands": stands
        }
    except Exception as e:
        print(f"加载游戏数据时出错: {e}")
        import traceback
        traceback.print_exc()
        return {
            "characters": [],
            "stands": []
        }


def create_players(human_count: int, robot_count: int, initial_chips: int) -> List[str]:
    """
    创建玩家列表
    
    参数:
        human_count: 人类玩家数量
        robot_count: 机器人玩家数量
        initial_chips: 初始筹码数量
        
    返回:
        玩家名称列表
    """
    player_names = []
    
    # 创建人类玩家
    for i in range(human_count):
        if i == 0:
            name = input("请输入您的名字: ")
            if not name.strip():
                name = "玩家1"
        else:
            name = f"玩家{i+1}"
        player_names.append(name)
    
    # 创建机器人玩家
    for i in range(robot_count):
        player_names.append(f"机器人{i+1}")
    
    return player_names


def create_custom_player_factory(human_player_names: List[str]):
    """
    创建自定义玩家工厂函数，根据玩家名称创建对应类型的玩家
    
    参数:
        human_player_names: 人类玩家名称列表
        
    返回:
        自定义工厂函数
    """
    def player_factory(name: str, chips: int, position: int):
        """根据名称创建玩家实例"""
        if name in human_player_names:
            return HumanPlayer(name, chips, position)
        else:
            # 随机选择策略
            strategy = random.choice(["basic", "advanced"])
            return RobotPlayer(name, chips, strategy, 0.5, position)
    
    return player_factory


def get_player_selection(game: Game, human_player_name: str) -> Dict[str, str]:
    """
    获取玩家角色选择
    
    参数:
        game: 游戏实例
        human_player_name: 人类玩家名称
        
    返回:
        玩家名称到角色的映射字典
    """
    if not game.characters:
        return {}
    
    # 找到人类玩家
    human_player = next((p for p in game.table.players if p.name == human_player_name), None)
    if not human_player:
        return {}
    
    # 让人类玩家选择角色
    selected_character = get_character_selection(game.characters)
    
    # 为其他玩家随机分配角色
    assignments = {}
    if selected_character:
        assignments[human_player_name] = selected_character.name
    
    # 可用角色列表（排除已选择的）
    available_characters = [c for c in game.characters if c != selected_character]
    
    # 为机器人玩家随机分配角色
    for player in game.table.players:
        if player.name != human_player_name:
            if available_characters:
                char = random.choice(available_characters)
                assignments[player.name] = char.name
                available_characters.remove(char)
    
    return assignments


def setup_get_action_hook(game: Game):
    """
    配置下注决策策略：优先走玩家对象的 get_action（Human/Robot），否则回退默认策略。
    
    参数:
        game: 游戏实例
    """

    def before_decision(_game, player, _context):
        if hasattr(player, "get_action") and callable(player.get_action):
            display_game_state(game.table, player)
            display_tasks(game.task_manager)

    game.betting_strategy = PlayerMethodBettingStrategy(
        fallback=game.betting_strategy,
        before_decision=before_decision,
    )


def main():
    """主函数"""
    clear_screen()
    print("欢迎来到 JOJO 主题德州扑克游戏！")
    
    try:
        # 加载游戏数据
        print("正在加载游戏数据...")
        data = load_game_data()
        characters = data["characters"]
        stands = data["stands"]
        
        if not characters or not stands:
            print("无法加载游戏数据，程序将退出。")
            return
        
        # 游戏设置
        human_count = 1  # 默认1名人类玩家
        robot_count = int(input("请输入机器人玩家数量 (建议2-5名): ") or "3")
        robot_count = max(1, min(7, robot_count))  # 限制在1-7之间
        
        initial_chips = int(input("请输入初始筹码数量 (默认1000): ") or "1000")
        initial_chips = max(100, initial_chips)  # 至少100筹码
        
        small_blind = int(input("请输入小盲注金额 (默认10): ") or "10")
        big_blind = small_blind * 2
        
        max_rounds = int(input("请输入最大游戏轮数 (默认20): ") or "20")
        
        # 创建玩家
        player_names = create_players(human_count, robot_count, initial_chips)
        human_player_name = player_names[0]  # 第一个玩家是人类
        
        # 创建游戏实例
        game = Game(
            player_names=player_names,
            initial_chips=initial_chips,
            small_blind=small_blind,
            big_blind=big_blind,
            max_rounds=max_rounds,
            characters=characters,
            stands=stands
        )
        
        # 替换玩家工厂
        player_factory = create_custom_player_factory([human_player_name])
        game.table.players = []
        for name in player_names:
            position = len(game.table.players)
            player = player_factory(name, initial_chips, position)
            game.table.players.append(player)
        
        # 玩家选择角色
        character_assignments = get_player_selection(game, human_player_name)
        game.assign_characters(character_assignments)
        
        # 设置 get_action 钩子
        setup_get_action_hook(game)
        
        # 开始游戏
        clear_screen()
        print("\n游戏开始！\n")
        
        # 运行游戏
        winner = game.play_game()
        
        # 显示最终结果
        print("\n游戏结束！")
        if winner:
            print(f"最终获胜者: {winner.name}，剩余筹码: {winner.chips}")
        
        # 显示所有玩家的最终筹码情况
        print("\n最终排名:")
        sorted_players = sorted(game.table.players, key=lambda p: p.chips, reverse=True)
        for i, player in enumerate(sorted_players):
            print(f"{i+1}. {player.name}: {player.chips} 筹码")
        
    except KeyboardInterrupt:
        print("\n游戏被中断")
    except Exception as e:
        print(f"游戏运行时发生错误: {e}")
        import traceback
        traceback.print_exc()
    
    print("\n感谢您游玩 JOJO 主题德州扑克游戏！")


if __name__ == "__main__":
    main() 
