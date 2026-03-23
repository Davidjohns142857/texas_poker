"""
新增角色/技能/命运牌集成测试。
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from data.json_loader import load_all_game_data
from jojo_features.skill import TriggerPoint, create_skill
from pokergame.card import Card, Rank, Suit
from pokergame.decision_strategy import AbilityDecisionContext, AbilityDecisionStrategy
from pokergame.game import Game


class AlwaysYesFirstChoiceAbilityStrategy(AbilityDecisionStrategy):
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
        ability_strategy=AlwaysYesFirstChoiceAbilityStrategy(),
    )
    game.assign_characters(assignments)
    return game


def test_new_character_entries_loaded_and_skills_registered():
    data = load_all_game_data("data/characters.json", "data/stands.json")
    ids = {c.id for c in data["characters"]}
    assert {"jolyne", "kira", "polnareff", "josuke", "pucci"}.issubset(ids)

    for skill_name in ["乔家之女", "留了一手", "骑士精神", "修复之心", "记忆窃取者"]:
        assert create_skill(skill_name) is not None


def test_jolyne_peek_cost_reduction_when_jotaro_present():
    game = _build_game({"徐伦": "空条徐伦", "承太郎": "空条承太郎", "对手": "迪亚波罗"})
    jolyne = next(p for p in game.table.players if p.name == "徐伦")

    marker_card = Card(Suit.SPADES, Rank.TWO)
    game.table.deck.cards.append(marker_card)
    before = jolyne.chips

    game._trigger_skills(TriggerPoint.BEFORE_FLOP)

    assert jolyne.chips == before - 10
    assert game.table.deck.cards[-1] == marker_card
    assert jolyne.skill.used_count == 1


def test_kira_bomb_card_transfers_chips_at_showdown_when_used_in_best_hand():
    game = _build_game({"吉良": "吉良吉影", "对手A": "空条承太郎", "对手B": "迪亚波罗"})
    players = {p.name: p for p in game.table.players}
    kira = players["吉良"]
    a = players["对手A"]
    b = players["对手B"]

    kira.hand.clear()
    kira.add_cards([Card(Suit.SPADES, Rank.ACE), Card(Suit.CLUBS, Rank.NINE)])
    game.table.community_cards = [
        Card(Suit.HEARTS, Rank.TWO),
        Card(Suit.DIAMONDS, Rank.THREE),
        Card(Suit.CLUBS, Rank.FOUR),
        Card(Suit.DIAMONDS, Rank.FIVE),
        Card(Suit.HEARTS, Rank.SEVEN),
    ]

    kira_before = kira.chips
    a_before = a.chips
    b_before = b.chips

    game._trigger_skills(TriggerPoint.BEFORE_FLOP)
    game._trigger_skills(TriggerPoint.BEFORE_SHOWDOWN)

    assert a.chips == a_before - 20
    assert b.chips == b_before - 20
    assert kira.chips == kira_before + 40


def test_polnareff_reveal_gains_bonus_when_allies_present():
    game = _build_game({"波波": "波鲁那雷夫", "承太郎": "空条承太郎", "对手": "迪亚波罗"})
    pol = next(p for p in game.table.players if p.name == "波波")
    pol.hand.clear()
    pol.add_cards([Card(Suit.CLUBS, Rank.TEN), Card(Suit.DIAMONDS, Rank.THREE)])

    before = pol.chips
    game._trigger_skills(TriggerPoint.BEFORE_BETTING)

    assert pol.chips == before + 20
    assert game.total_chips_created == 20


def test_pucci_steal_suppresses_target_skill_applies_bonus_and_borrows_until_target_folds():
    game = _build_game({"普奇": "恩里克·普奇", "承太郎": "空条承太郎", "对手": "迪亚波罗"})
    pucci = next(p for p in game.table.players if p.name == "普奇")
    jotaro = next(p for p in game.table.players if p.name == "承太郎")

    pucci_before = pucci.chips
    jotaro_before = jotaro.chips

    game._trigger_skills(TriggerPoint.BEFORE_BETTING)
    assert jotaro.is_skill_suppressed is True
    assert pucci.chips == pucci_before - 10  # -20 成本 +10 额外夺取
    assert jotaro.chips == jotaro_before - 10
    assert game.total_chips_destroyed == 20

    # 借用承太郎技能后，普奇应在翻牌触发点获得欧拉收益；被封禁的承太郎不应触发
    pucci_after_steal = pucci.chips
    game._trigger_skills(TriggerPoint.AFTER_CARD_REVEALED)
    assert pucci.chips == pucci_after_steal + 5
    assert jotaro.chips == jotaro_before - 10

    # 目标弃牌后，借用技能立即失效
    jotaro.fold()
    game.game_state.record_event("player_fold", {"player": jotaro.name})
    game._trigger_skills(TriggerPoint.PLAYER_FOLD)
    pucci_before_second_reveal = pucci.chips
    game._trigger_skills(TriggerPoint.AFTER_CARD_REVEALED)
    assert pucci.chips == pucci_before_second_reveal


def test_josuke_after_showdown_refunds_target_loss_with_cost_reduction():
    game = _build_game({"仗助": "东方仗助", "承太郎": "空条承太郎", "目标": "迪亚波罗"})
    josuke = next(p for p in game.table.players if p.name == "仗助")
    target = next(p for p in game.table.players if p.name == "目标")
    jotaro = next(p for p in game.table.players if p.name == "承太郎")

    game.round_start_chips = {"仗助": 200, "承太郎": 200, "目标": 200}
    josuke.chips = 200
    jotaro.chips = 220
    target.chips = 140  # 本局净亏损 60

    game._trigger_skills(TriggerPoint.AFTER_SHOWDOWN)

    assert josuke.chips == 190  # 有承太郎在场，成本减至10
    assert target.chips == 170  # 返还亏损的一半 30
    assert game.total_chips_destroyed == 10
    assert game.total_chips_created == 30


def test_destiny_gain_chips_supports_self_and_target_payload():
    game = _build_game({"仗助": "东方仗助", "对手": "迪亚波罗"})
    josuke = next(p for p in game.table.players if p.name == "仗助")
    target = next(p for p in game.table.players if p.name == "对手")

    before_self = josuke.chips
    before_target = target.chips
    game._check_destiny_card(Card(Suit.HEARTS, Rank.NINE))

    assert josuke.chips == before_self + 50
    assert target.chips == before_target + 20
    assert game.total_chips_created == 70


def test_pucci_steal_only_activates_in_preflop_before_betting():
    game = _build_game({"普奇": "恩里克·普奇", "承太郎": "空条承太郎"})
    pucci = next(p for p in game.table.players if p.name == "普奇")
    before = pucci.chips

    game.game_state.current_stage = "flop"
    game._sync_game_state()
    game._trigger_skills(TriggerPoint.BEFORE_BETTING)

    assert pucci.chips == before
    assert pucci.skill.used_count == 0


def test_destiny_reveal_remaining_cards_sets_force_showdown():
    game = _build_game({"普奇": "恩里克·普奇", "对手": "迪亚波罗"})
    game.table.community_cards = [
        Card(Suit.CLUBS, Rank.TWO),
        Card(Suit.DIAMONDS, Rank.THREE),
        Card(Suit.HEARTS, Rank.FOUR),
    ]
    game.table.deck.cards.extend([
        Card(Suit.CLUBS, Rank.FIVE),
        Card(Suit.SPADES, Rank.SIX),
    ])

    game._check_destiny_card(Card(Suit.SPADES, Rank.KING))

    assert game.end_round is False
    assert game.force_showdown is True
    assert len(game.table.community_cards) == 5
