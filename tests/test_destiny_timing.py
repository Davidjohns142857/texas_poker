"""
命运牌触发时机专项测试。

规则要求：
1) 仅在“河牌发出”与“任意玩家开牌（摊牌亮底牌）”时检查命运牌
2) 命运牌触发与角色是否已弃牌无关
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from data.json_loader import load_all_game_data
from pokergame.card import Card, Rank, Suit
from pokergame.decision_strategy import BettingDecisionContext, BettingDecisionStrategy
from pokergame.game import Game


class PassiveNoFoldStrategy(BettingDecisionStrategy):
    """稳定推进到摊牌：优先 check，其次 call，绝不 fold。"""

    def decide_action(self, game, player, context: BettingDecisionContext):
        if "check" in context.valid_actions:
            return "check", 0
        if "call" in context.valid_actions:
            return "call", context.required_to_call
        if "all-in" in context.valid_actions:
            return "all-in", context.player_chips
        return "fold", 0


def test_destiny_checks_only_river_and_showdown_reveals():
    game = Game(
        player_names=["A", "B"],
        initial_chips=500,
        max_rounds=1,
        characters=[],
        stands=[],
        betting_strategy=PassiveNoFoldStrategy(),
    )

    seen_cards = []
    original = game._check_destiny_card

    def wrapped_check(card):
        seen_cards.append(str(card))
        return original(card)

    game._check_destiny_card = wrapped_check  # noqa: B010
    game.play_round()

    # 仅应检查 1 张河牌 + 2名玩家各2张底牌 = 5 次
    assert len(seen_cards) == 5


def test_destiny_triggers_even_if_owner_has_folded():
    data = load_all_game_data("data/characters.json", "data/stands.json")
    game = Game(
        player_names=["迪奥玩家", "对手"],
        initial_chips=300,
        max_rounds=1,
        characters=data["characters"],
        stands=[],
    )
    game.assign_characters({"迪奥玩家": "迪奥", "对手": "空条承太郎"})

    dio = next(p for p in game.table.players if p.name == "迪奥玩家")
    before = dio.chips
    dio.fold()

    # 红桃A -> 迪奥命运牌 gain_chips
    game._check_destiny_card(Card(Suit.HEARTS, Rank.ACE))

    assert dio.is_active is False
    assert dio.chips == before + 100
    assert game.total_chips_created == 100

