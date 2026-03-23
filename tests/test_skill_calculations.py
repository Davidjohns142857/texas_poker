"""
技能计算专项回归测试：
1. 覆盖全部 5 个角色技能的核心数值与状态变化
2. 确保已弃牌玩家不会继续触发技能（避免任务计数异常加速）
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from data.json_loader import load_all_game_data
from jojo_features.skill import TriggerPoint
from pokergame.card import Card, Rank, Suit
from pokergame.decision_strategy import AbilityDecisionContext, AbilityDecisionStrategy
from pokergame.game import Game


class AlwaysYesAbilityStrategy(AbilityDecisionStrategy):
    def decide_yes_no(self, game, player, context: AbilityDecisionContext) -> bool:
        return True

    def choose_int(self, game, player, options, context: AbilityDecisionContext) -> int:
        return list(options)[0]


def _build_game(assignments):
    data = load_all_game_data("data/characters.json", "data/stands.json")
    game = Game(
        player_names=list(assignments.keys()),
        initial_chips=200,
        max_rounds=1,
        characters=data["characters"],
        stands=[],
        ability_strategy=AlwaysYesAbilityStrategy(),
    )
    game.assign_characters(assignments)
    return game


def test_ora_skill_gain_only_for_active_player():
    game = _build_game({"承太郎": "空条承太郎", "对手": "迪奥"})
    jotaro = next(p for p in game.table.players if p.name == "承太郎")

    before = jotaro.chips
    game._trigger_skills(TriggerPoint.AFTER_CARD_REVEALED)
    assert jotaro.chips == before + 5
    assert game.total_chips_created == 5

    jotaro.is_active = False
    game._trigger_skills(TriggerPoint.AFTER_CARD_REVEALED)
    assert jotaro.chips == before + 5  # 已弃牌后不再触发
    assert game.total_chips_created == 5


def test_muda_skill_fold_gain_and_showdown_loss_for_active_player():
    game = _build_game({"迪奥": "迪奥", "对手": "空条承太郎"})
    dio = next(p for p in game.table.players if p.name == "迪奥")

    before = dio.chips
    game._trigger_skills(TriggerPoint.PLAYER_FOLD)
    assert dio.chips == before + 5
    assert game.total_chips_created == 5

    game._trigger_skills(TriggerPoint.BEFORE_SHOWDOWN)
    assert dio.chips == before - 15  # +5 后 -20（2人开牌，含自己）
    assert game.total_chips_destroyed == 20


def test_muda_skill_not_triggered_after_player_folded():
    game = _build_game({"迪奥": "迪奥", "对手": "空条承太郎"})
    dio = next(p for p in game.table.players if p.name == "迪奥")
    before = dio.chips
    before_gain_count = dio.task_chip_gain_count

    dio.fold()
    game._trigger_skills(TriggerPoint.PLAYER_FOLD)

    assert dio.chips == before
    assert dio.task_chip_gain_count == before_gain_count
    assert game.total_chips_created == 0


def test_muda_showdown_loss_not_triggered_when_dio_folded():
    game = _build_game({"迪奥": "迪奥", "对手A": "空条承太郎", "对手B": "迪亚波罗"})
    dio = next(p for p in game.table.players if p.name == "迪奥")
    before = dio.chips

    dio.fold()
    game._trigger_skills(TriggerPoint.BEFORE_SHOWDOWN)

    assert dio.chips == before
    assert game.total_chips_destroyed == 0


def test_runaway_skill_refund_and_fold_logic():
    game = _build_game({"乔瑟夫": "乔瑟夫乔斯达", "对手": "空条承太郎"})
    joseph = next(p for p in game.table.players if p.name == "乔瑟夫")
    opponent = next(p for p in game.table.players if p.name == "对手")

    # 乔瑟夫筹码最少，且已有下注，满足“逃跑”发动条件
    joseph.chips = 40
    opponent.chips = 100
    joseph.current_bet = 20
    joseph.total_bet = 20
    before_chips = joseph.chips

    game._trigger_skills(TriggerPoint.BEFORE_BETTING)

    assert joseph.is_active is False
    assert joseph.chips == before_chips + 10  # 收回一半
    assert joseph.current_bet == 10
    assert joseph.total_bet == 10


def test_gold_experience_skill_cost_upgrade_and_pot_addition():
    game = _build_game({"乔鲁诺": "乔鲁诺乔巴拿", "对手": "空条承太郎"})
    giorno = next(p for p in game.table.players if p.name == "乔鲁诺")
    game.table.pot = 50

    # 仅 K 可升级，避免随机歧义
    giorno.hand.clear()
    giorno.add_cards([
        Card(Suit.SPADES, Rank.ACE),
        Card(Suit.CLUBS, Rank.KING),
    ])
    before = giorno.chips

    game._trigger_skills(TriggerPoint.BEFORE_SHOWDOWN)

    assert giorno.chips == before - 20
    assert game.table.pot == 70
    assert any(card.rank == Rank.ACE and card.suit == Suit.CLUBS for card in giorno.hand.cards)


def test_king_crimson_skill_changes_suit_only():
    game = _build_game({"迪亚波罗": "迪亚波罗", "对手": "空条承太郎"})
    diavolo = next(p for p in game.table.players if p.name == "迪亚波罗")
    diavolo.hand.clear()
    diavolo.add_cards([
        Card(Suit.CLUBS, Rank.QUEEN),
        Card(Suit.SPADES, Rank.ACE),
    ])

    before_cards = list(diavolo.hand.cards)
    before_ranks = sorted(card.rank.value for card in before_cards)
    before_suits = sorted(card.suit.value for card in before_cards)

    game._trigger_skills(TriggerPoint.BEFORE_RIVER)

    after_cards = list(diavolo.hand.cards)
    after_ranks = sorted(card.rank.value for card in after_cards)
    after_suits = sorted(card.suit.value for card in after_cards)

    assert after_ranks == before_ranks
    assert after_suits != before_suits
