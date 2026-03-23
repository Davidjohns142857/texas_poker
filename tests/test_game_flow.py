"""
集成测试：JSON 路线下的游戏流程。
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from data.json_loader import load_all_game_data
from pokergame.game import Game


def test_game_flow_runs_with_json_data():
    data = load_all_game_data("data/characters.json", "data/stands.json")
    characters = data["characters"]
    stands = data["stands"]

    game = Game(
        player_names=["玩家1", "玩家2", "玩家3", "玩家4"],
        initial_chips=1000,
        small_blind=10,
        big_blind=20,
        max_rounds=2,
        characters=characters,
        stands=stands,
    )

    game.assign_characters()
    winner = game.play_game()

    assert winner is not None
    assert winner.name in [p.name for p in game.table.players]
    assert all(p.chips >= 0 for p in game.table.players)


def test_destiny_card_type_from_json_is_executable():
    data = load_all_game_data("data/characters.json", "data/stands.json")
    game = Game(["A", "B"], characters=data["characters"], stands=[])
    game.assign_characters({"A": "空条承太郎", "B": "迪奥"})

    # 黑桃A应触发 immediate_fold，而不是“未知效果”
    from pokergame.card import Card, Suit, Rank

    info = game.destiny_manager.check_destiny_cards(
        Card(Suit.SPADES, Rank.ACE),
        game.table.players,
        game
    )
    assert info is not None
    assert info["result"]["success"] is True
    assert "立即弃牌" in info["result"]["message"]
