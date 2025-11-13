"""
测试德州扑克游戏的核心逻辑。
"""
from pokergame.game import Game


def test_game():
    """测试游戏基本流程"""
    # 创建四名玩家，每人500筹码的游戏
    player_names = ["玩家A", "玩家B", "玩家C", "玩家D"]
    game = Game(
        player_names=player_names,
        initial_chips=500,
        small_blind=5,
        big_blind=10,
        max_rounds=5  # 限制为5轮游戏以便测试
    )
    
    # 运行游戏
    winner = game.play_game()
    
    print(f"游戏结束，最终获胜者: {winner.name}")


if __name__ == "__main__":
    test_game() 