"""
测试JoJo特性和机器人玩家集成的德州扑克游戏。
"""
from pokergame.game import Game
from robot import RobotPlayer
from jojo_features import load_characters_from_file, load_stands_from_file
import random


def test_integrated_game():
    """测试JoJo特性和机器人玩家集成的游戏"""
    # 加载JoJo特性数据
    characters = load_characters_from_file("data/character.txt")
    stands = load_stands_from_file("data/STAND.txt")
    
    print(f"加载了 {len(characters)} 个角色和 {len(stands)} 个替身")
    
    # 创建玩家，包括一个真实玩家（用随机策略模拟）和三个机器人玩家
    players = [
        "人类玩家",  # 真实玩家会在游戏中被创建
        RobotPlayer("机器人-保守", 1000, "basic", 0.3, 1),
        RobotPlayer("机器人-平衡", 1000, "advanced", 0.5, 2),
        RobotPlayer("机器人-激进", 1000, "advanced", 0.8, 3)
    ]
    
    # 创建游戏实例
    game = Game(
        player_names=players,
        initial_chips=1000,
        small_blind=5,
        big_blind=10,
        max_rounds=5,  # 限制为5轮游戏以便测试
        characters=characters,
        stands=stands
    )
    
    # 分配JoJo角色给玩家
    # 使用Game的assign_characters方法进行分配
    try:
        game.assign_characters()
        
        # 打印牌桌上的玩家
        print("\n牌桌上的玩家:")
        for player in game.table.players:
            character_info = f"(角色: {player.character.name})" if player.character else "(无角色)"
            print(f"- {player.name} {character_info}")
        
        # 运行游戏
        winner = game.play_game()
        print(f"\n游戏结束，最终获胜者: {winner.name}")
    except Exception as e:
        print(f"游戏运行出错: {e}")


if __name__ == "__main__":
    print("===== 测试JoJo特性和机器人玩家集成 =====")
    test_integrated_game() 