"""
完整流程回归测试（精简版）。
"""
import os
import sys
import random

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from pokergame.game import Game


def test_complete_game_can_finish():
    random.seed(42)
    from data.json_loader import load_all_game_data

    data = load_all_game_data("data/characters.json", "data/stands.json")
    characters = data["characters"]
    stands = data["stands"]

    game = Game(
        player_names=["玩家1", "玩家2", "玩家3", "玩家4"],
        initial_chips=1000,
        small_blind=10,
        big_blind=20,
        max_rounds=3,
        characters=characters,
        stands=stands,
    )
    game.assign_characters()

    winner = game.play_game()
    assert winner is not None
    assert winner.chips >= 0
    assert len(game.table.players) >= 1


def test_chip_create_destroy_tracking_is_numeric():
    from data.json_loader import load_all_game_data

    data = load_all_game_data("data/characters.json", "data/stands.json")
    characters = data["characters"]
    game = Game(
        player_names=["A", "B", "C"],
        initial_chips=1000,
        small_blind=5,
        big_blind=10,
        max_rounds=1,
        characters=characters,
        stands=[],
    )
    game.assign_characters()
    game.play_game()

    assert isinstance(game.total_chips_created, int)
    assert isinstance(game.total_chips_destroyed, int)
