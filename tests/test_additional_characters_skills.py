"""
新增角色（露伴/花京院/安波利欧/布加拉提/安娜苏）技能回归测试。
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from data.json_loader import load_all_game_data
from jojo_features.skill import TriggerPoint, create_skill
from pokergame.card import Card, Rank, Suit
from pokergame.decision_strategy import AbilityDecisionContext, AbilityDecisionStrategy
from pokergame.game import Game


class AlwaysYesFirstAbility(AbilityDecisionStrategy):
    def decide_yes_no(self, game, player, context: AbilityDecisionContext) -> bool:
        return True

    def choose_int(self, game, player, options, context: AbilityDecisionContext) -> int:
        return list(options)[0]


class AlwaysYesMaxAbility(AbilityDecisionStrategy):
    def decide_yes_no(self, game, player, context: AbilityDecisionContext) -> bool:
        return True

    def choose_int(self, game, player, options, context: AbilityDecisionContext) -> int:
        return list(options)[-1]


def _build_game(assignments, ability_strategy=None):
    data = load_all_game_data("data/characters.json", "data/stands.json")
    game = Game(
        player_names=list(assignments.keys()),
        initial_chips=200,
        max_rounds=1,
        characters=data["characters"],
        stands=[],
        ability_strategy=ability_strategy or AlwaysYesFirstAbility(),
    )
    game.assign_characters(assignments)
    return game


def test_new_characters_registered_in_json_and_skill_factory():
    data = load_all_game_data("data/characters.json", "data/stands.json")
    ids = {c.id for c in data["characters"]}
    assert {"rohan", "kakyoin", "emporio", "bucciarati", "anasui"}.issubset(ids)

    for name in ["但是我拒绝", "迪奥的替身是…", "存款小屋", "反叛的觉悟", "求婚狂"]:
        assert create_skill(name) is not None


def test_rohan_call_waiver_sets_virtual_call_and_does_not_add_to_pot():
    game = _build_game({"露伴": "岸边露伴", "仗助": "东方仗助", "对手": "迪亚波罗"})
    rohan = next(p for p in game.table.players if p.name == "露伴")

    rohan.current_bet = 0
    game.table.current_bet = 20
    before_chips = rohan.chips

    game.game_state.current_stage = "preflop"
    game._sync_game_state()
    game._trigger_skills(TriggerPoint.BEFORE_BETTING)

    assert rohan.current_bet == 20
    assert rohan.waived_current_bet == 20
    assert rohan.chips == before_chips - 10  # 仗助在场触发惩罚
    assert game.total_chips_destroyed == 10

    game.table.collect_bets()
    assert game.table.pot == 0  # 免费跟注额度不入池


def test_kakyoin_reveal_suit_cost_reduced_when_jotaro_present():
    game = _build_game({"花京院": "花京院典明", "承太郎": "空条承太郎", "目标": "迪亚波罗"})
    kakyoin = next(p for p in game.table.players if p.name == "花京院")
    target = next(p for p in game.table.players if p.name == "目标")
    target.hand.clear()
    target.add_cards([Card(Suit.CLUBS, Rank.KING), Card(Suit.HEARTS, Rank.TWO)])

    before = kakyoin.chips
    game.game_state.current_stage = "preflop"
    game._sync_game_state()
    game._trigger_skills(TriggerPoint.BEFORE_BETTING)

    assert kakyoin.chips == before - 10
    assert game.total_chips_destroyed == 10


def test_emporio_deposit_before_showdown_and_return_after_showdown():
    game = _build_game(
        {"安波利欧": "安波利欧", "玩家A": "迪亚波罗", "玩家B": "空条承太郎"},
        ability_strategy=AlwaysYesMaxAbility(),
    )
    emporio = next(p for p in game.table.players if p.name == "安波利欧")
    a = next(p for p in game.table.players if p.name == "玩家A")
    b = next(p for p in game.table.players if p.name == "玩家B")
    a.chips = 30
    b.chips = 25
    before_a = a.chips
    before_b = b.chips
    before_emporio = emporio.chips

    game._trigger_skills(TriggerPoint.BEFORE_SHOWDOWN)
    assert a.chips == before_a - 20
    assert b.chips == before_b - 20
    assert emporio.chips == before_emporio + 4  # 两人存款，2*2保管费

    game._trigger_skills(TriggerPoint.AFTER_SHOWDOWN)
    assert a.chips == before_a
    assert b.chips == before_b
    assert emporio.chips == before_emporio + 4


def test_bucciarati_side_bet_resolves_after_showdown_for_folded_player():
    game = _build_game(
        {"布加拉提": "布加拉提", "目标": "迪亚波罗", "赢家": "空条承太郎"},
        ability_strategy=AlwaysYesFirstAbility(),
    )
    bucc = next(p for p in game.table.players if p.name == "布加拉提")
    target = next(p for p in game.table.players if p.name == "目标")

    start = bucc.chips
    bucc.fold()
    game.game_state.record_event("player_fold", {"player": bucc.name})
    game._trigger_skills(TriggerPoint.PLAYER_FOLD)

    assert bucc.chips == start - 1
    game.last_showdown_winners = {"赢家"}  # 目标未获胜
    game._trigger_skills(TriggerPoint.AFTER_SHOWDOWN)
    assert bucc.chips == start + 1  # -1 + (1*2)
    assert target.is_active is True


def test_anasui_copies_jolyne_on_odd_sum_and_uses_once():
    game = _build_game({"安娜苏": "安娜苏", "对手": "迪亚波罗"})
    anasui = next(p for p in game.table.players if p.name == "安娜苏")
    anasui.hand.clear()
    anasui.add_cards([Card(Suit.CLUBS, Rank.ACE), Card(Suit.DIAMONDS, Rank.TWO)])  # 1+2=3(奇)
    game.table.deck.cards.append(Card(Suit.SPADES, Rank.FOUR))

    game._trigger_skills(TriggerPoint.BEFORE_FLOP)
    assert getattr(anasui.skill, "_borrowed_skill").name == "乔家之女"
    before = anasui.chips

    game._trigger_skills(TriggerPoint.BEFORE_TURN)
    assert anasui.chips == before - 15

    after_once = anasui.chips
    game._trigger_skills(TriggerPoint.BEFORE_RIVER)
    assert anasui.chips == after_once  # 复制技能当局仅可用一次


def test_anasui_copies_emporio_on_even_sum():
    game = _build_game({"安娜苏": "安娜苏", "对手": "迪亚波罗"})
    anasui = next(p for p in game.table.players if p.name == "安娜苏")
    anasui.hand.clear()
    anasui.add_cards([Card(Suit.CLUBS, Rank.TWO), Card(Suit.DIAMONDS, Rank.TWO)])  # 2+2=4(偶)

    game._trigger_skills(TriggerPoint.BEFORE_FLOP)
    assert getattr(anasui.skill, "_borrowed_skill").name == "存款小屋"
