"""
测试命运牌与任务系统（JSON 路线）。
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from data.json_loader import load_all_game_data
from pokergame.game import Game
from pokergame.player import Player
from jojo_features.task import TaskManager, TaskDefinition
from pokergame.card import Card, Suit, Rank


def test_destiny_gain_chips_and_end_round():
    data = load_all_game_data("data/characters.json", "data/stands.json")
    game = Game(["迪奥玩家", "乔鲁诺玩家"], characters=data["characters"], stands=[])
    game.assign_characters({"迪奥玩家": "迪奥", "乔鲁诺玩家": "乔鲁诺乔巴拿"})

    dio = next(p for p in game.table.players if p.name == "迪奥玩家")
    before = dio.chips
    info = game.destiny_manager.check_destiny_cards(Card(Suit.HEARTS, Rank.ACE), game.table.players, game)
    assert info is not None
    assert dio.chips == before + 100
    assert info["result"]["success"] is True

    # end_round：返还 total_bet，pot 清空，并设置 end_round 标记
    giorno = next(p for p in game.table.players if p.name == "乔鲁诺玩家")
    dio.total_bet = 40
    giorno.total_bet = 60
    dio.chips -= 40
    giorno.chips -= 60
    game.table.pot = 100

    info2 = game.destiny_manager.check_destiny_cards(Card(Suit.DIAMONDS, Rank.ACE), game.table.players, game)
    assert info2 is not None
    assert game.end_round is True
    assert game.table.pot == 0
    assert dio.total_bet == 0 and giorno.total_bet == 0


def test_task_manager_complete_and_assign_stand():
    data = load_all_game_data("data/characters.json", "data/stands.json")
    stands = data["stands"]
    tm = TaskManager(stands)

    p1 = Player("玩家1", 1000, 0)
    p2 = Player("玩家2", 1000, 1)
    players = [p1, p2]

    # 触发“世界”任务：筹码获得次数达到目标
    task = next(t for t in tm.active_tasks if t.task_id == "the_world")
    for _ in range(task.target):
        p1.receive_award(1)

    result = tm.check_task_completion(players)
    assert result is not None
    assert result["task"].task_id == "the_world"
    tm.complete_task("the_world", p1, players)

    assert p1.stand is not None
    assert p1.stand.stand_id == "the_world"
    assert p2.task_locks.get("the_world") is True
