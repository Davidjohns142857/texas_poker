"""
极端局面回归测试：
1) 决策策略接口（技能发动/下注）
2) 多层边池结算
3) 命运牌 end_round 退款
4) 技能叠加（筹码创造/销毁 + 底池叠加）
"""
import os
import sys
from typing import Dict, List, Sequence, Tuple

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from data.json_loader import load_all_game_data
from jojo_features.skill import TriggerPoint
from pokergame.card import Card, Rank, Suit
from pokergame.decision_strategy import (
    AbilityDecisionContext,
    AbilityDecisionStrategy,
    BettingDecisionContext,
    BettingDecisionStrategy,
)
from pokergame.game import Game


class RecordingBettingStrategy(BettingDecisionStrategy):
    """可脚本下注策略：用于强制分支并记录上下文。"""

    def __init__(self, scripted_actions: Dict[str, List[Tuple[str, int]]]):
        self.scripted_actions = {name: list(actions) for name, actions in scripted_actions.items()}
        self.contexts: List[Tuple[str, BettingDecisionContext]] = []

    def decide_action(
        self,
        game: Game,
        player,
        context: BettingDecisionContext,
    ) -> Tuple[str, int]:
        self.contexts.append((player.name, context))
        queue = self.scripted_actions.get(player.name, [])
        if queue:
            return queue.pop(0)
        if "check" in context.valid_actions:
            return "check", 0
        if "call" in context.valid_actions:
            return "call", context.required_to_call
        return "fold", 0


class RecordingAbilityStrategy(AbilityDecisionStrategy):
    """可控能力策略：默认总是发动，并记录决策上下文。"""

    def __init__(self, default_yes: bool = True):
        self.default_yes = default_yes
        self.yes_no_calls: List[Tuple[str, str, str, int, int]] = []
        self.int_calls: List[Tuple[str, str, List[int], int]] = []

    def decide_yes_no(
        self,
        game: Game,
        player,
        context: AbilityDecisionContext,
    ) -> bool:
        self.yes_no_calls.append(
            (
                player.name,
                context.decision_key,
                context.trigger_point,
                context.pot,
                context.player_chips,
            )
        )
        return self.default_yes

    def choose_int(
        self,
        game: Game,
        player,
        options: Sequence[int],
        context: AbilityDecisionContext,
    ) -> int:
        choice = list(options)[0]
        self.int_calls.append((player.name, context.decision_key, list(options), choice))
        return choice


def test_betting_strategy_interface_controls_round_and_receives_state():
    strategy = RecordingBettingStrategy({"A": [("fold", 0)]})
    game = Game(
        player_names=["A", "B"],
        initial_chips=100,
        small_blind=5,
        big_blind=10,
        max_rounds=1,
        betting_strategy=strategy,
    )

    game.table.reset_round()
    game.game_state.current_stage = "preflop"
    game.table.post_blinds()
    game.table.deal_hole_cards()
    game._sync_game_state()

    active_players = game._run_betting_round(preflop=True)

    assert [p.name for p in active_players] == ["B"]
    assert len(strategy.contexts) == 1
    acted_name, context = strategy.contexts[0]
    assert acted_name == "A"
    assert context.required_to_call == 5
    assert context.player_chips == 95
    assert context.community_cards == []
    assert "fold" in context.valid_actions
    assert "call" in context.valid_actions


def test_optional_skill_activation_uses_ability_strategy_interface():
    data = load_all_game_data("data/characters.json", "data/stands.json")
    ability_strategy = RecordingAbilityStrategy(default_yes=True)

    game = Game(
        player_names=["技能玩家", "对手"],
        initial_chips=300,
        max_rounds=1,
        characters=data["characters"],
        stands=[],
        ability_strategy=ability_strategy,
    )
    game.assign_characters({"技能玩家": "迪亚波罗", "对手": "空条承太郎"})

    skill_player = next(p for p in game.table.players if p.name == "技能玩家")
    skill_player.hand.clear()
    skill_player.add_cards([
        Card(Suit.CLUBS, Rank.TWO),
        Card(Suit.DIAMONDS, Rank.KING),
    ])

    before_cards = list(skill_player.hand.cards)
    game.game_state.current_stage = "turn"
    game._sync_game_state()
    game._trigger_skills(TriggerPoint.BEFORE_RIVER)

    assert any(key == "skill:黑帮老大:BEFORE_RIVER" for _, key, _, _, _ in ability_strategy.yes_no_calls)
    assert skill_player.skill.used_count == 1
    assert sorted(card.rank.value for card in skill_player.hand.cards) == sorted(card.rank.value for card in before_cards)
    assert skill_player.hand.cards != before_cards


def test_showdown_side_pot_distribution_with_three_levels():
    game = Game(
        player_names=["A", "B", "C", "D"],
        initial_chips=1000,
        small_blind=5,
        big_blind=10,
        max_rounds=1,
    )

    players = {p.name: p for p in game.table.players}
    game.table.community_cards = [
        Card(Suit.CLUBS, Rank.TWO),
        Card(Suit.DIAMONDS, Rank.SEVEN),
        Card(Suit.SPADES, Rank.NINE),
        Card(Suit.HEARTS, Rank.JACK),
        Card(Suit.CLUBS, Rank.QUEEN),
    ]

    players["A"].hand.clear()
    players["A"].add_cards([Card(Suit.SPADES, Rank.ACE), Card(Suit.HEARTS, Rank.ACE)])
    players["B"].hand.clear()
    players["B"].add_cards([Card(Suit.SPADES, Rank.KING), Card(Suit.HEARTS, Rank.KING)])
    players["C"].hand.clear()
    players["C"].add_cards([Card(Suit.CLUBS, Rank.TEN), Card(Suit.DIAMONDS, Rank.TEN)])
    players["D"].hand.clear()
    players["D"].add_cards([Card(Suit.CLUBS, Rank.THREE), Card(Suit.DIAMONDS, Rank.FOUR)])

    contributions = {"A": 50, "B": 120, "C": 200, "D": 200}
    for name, total_bet in contributions.items():
        p = players[name]
        p.is_active = True
        p.is_all_in = True
        p.chips = 0
        p.total_bet = total_bet
        p.current_bet = 0

    game.table.pot = sum(contributions.values())
    game._showdown()

    assert players["A"].chips == 200
    assert players["B"].chips == 210
    assert players["C"].chips == 160
    assert players["D"].chips == 0
    assert game.table.pot == 0
    assert game.table.side_pots == []


def test_multi_all_in_with_skill_trigger_and_side_pot_remainder_split():
    data = load_all_game_data("data/characters.json", "data/stands.json")
    game = Game(
        player_names=["A", "B", "C"],
        initial_chips=500,
        max_rounds=1,
        characters=data["characters"],
        stands=[],
    )
    game.assign_characters({"A": "空条承太郎", "B": "迪亚波罗", "C": "迪奥"})

    players = {p.name: p for p in game.table.players}
    game.table.community_cards = [
        Card(Suit.CLUBS, Rank.TWO),
        Card(Suit.DIAMONDS, Rank.SEVEN),
        Card(Suit.SPADES, Rank.NINE),
        Card(Suit.HEARTS, Rank.JACK),
        Card(Suit.CLUBS, Rank.QUEEN),
    ]
    players["A"].hand.clear()
    players["A"].add_cards([Card(Suit.SPADES, Rank.THREE), Card(Suit.HEARTS, Rank.FOUR)])
    players["B"].hand.clear()
    players["B"].add_cards([Card(Suit.SPADES, Rank.KING), Card(Suit.DIAMONDS, Rank.KING)])
    players["C"].hand.clear()
    players["C"].add_cards([Card(Suit.CLUBS, Rank.KING), Card(Suit.HEARTS, Rank.KING)])

    # 三人全押，主池153（奇数）会在B/C平分时产生1筹码余数
    contributions = {"A": 51, "B": 101, "C": 101}
    for name, total_bet in contributions.items():
        p = players[name]
        p.is_active = True
        p.is_all_in = True
        p.chips = 0
        p.total_bet = total_bet
        p.current_bet = 0

    game.table.pot = sum(contributions.values())

    # 触发一次“欧拉！”：创造筹码但不影响底池/边池
    game._trigger_skills(TriggerPoint.AFTER_CARD_REVEALED)
    assert game.total_chips_created == 5
    assert game.table.pot == 253

    game._showdown()

    # A不赢池，只保留技能创造的5筹码；B/C同牌型平分主池和边池，余数给顺序靠前的B
    assert players["A"].chips == 5
    assert players["B"].chips == 127  # 77(main) + 50(side)
    assert players["C"].chips == 126  # 76(main) + 50(side)
    assert game.table.pot == 0
    assert game.table.side_pots == []


def test_destiny_end_round_refunds_total_bet_and_clears_side_pots():
    data = load_all_game_data("data/characters.json", "data/stands.json")
    game = Game(
        player_names=["乔鲁诺", "承太郎", "迪奥"],
        initial_chips=1000,
        max_rounds=1,
        characters=data["characters"],
        stands=[],
    )
    game.assign_characters({"乔鲁诺": "乔鲁诺乔巴拿", "承太郎": "空条承太郎", "迪奥": "迪奥"})

    players = {p.name: p for p in game.table.players}
    setup = {
        "乔鲁诺": {"total_bet": 80, "current_bet": 20},
        "承太郎": {"total_bet": 140, "current_bet": 40},
        "迪奥": {"total_bet": 200, "current_bet": 80},
    }

    for name, values in setup.items():
        p = players[name]
        p.total_bet = values["total_bet"]
        p.current_bet = values["current_bet"]
        p.chips -= values["total_bet"]

    game.table.pot = sum(values["total_bet"] for values in setup.values())
    game.table.calculate_side_pots()
    assert game.table.side_pots

    info = game.destiny_manager.check_destiny_cards(
        Card(Suit.DIAMONDS, Rank.ACE),
        game.table.players,
        game,
    )

    assert info is not None
    assert info["result"]["success"] is True
    assert game.end_round is True
    assert game.table.pot == 0
    assert game.table.side_pots == []
    assert all(p.chips == 1000 for p in game.table.players)
    assert all(p.total_bet == 0 for p in game.table.players)
    assert all(p.current_bet == 0 for p in game.table.players)


def test_skill_stacking_tracks_chip_create_destroy_and_pot_addition():
    data = load_all_game_data("data/characters.json", "data/stands.json")
    ability_strategy = RecordingAbilityStrategy(default_yes=True)
    game = Game(
        player_names=["承太郎", "迪奥", "乔鲁诺"],
        initial_chips=100,
        max_rounds=1,
        characters=data["characters"],
        stands=[],
        ability_strategy=ability_strategy,
    )
    game.assign_characters({"承太郎": "空条承太郎", "迪奥": "迪奥", "乔鲁诺": "乔鲁诺乔巴拿"})

    players = {p.name: p for p in game.table.players}
    players["乔鲁诺"].hand.clear()
    players["乔鲁诺"].add_cards([
        Card(Suit.SPADES, Rank.ACE),
        Card(Suit.CLUBS, Rank.KING),
    ])

    game.table.pot = 100
    chips_before = {name: p.chips for name, p in players.items()}

    game._trigger_skills(TriggerPoint.AFTER_CARD_REVEALED)
    game._trigger_skills(TriggerPoint.AFTER_CARD_REVEALED)
    assert game.table.pot == 100  # 欧拉/木大产生或销毁筹码，不改底池

    game._trigger_skills(TriggerPoint.PLAYER_FOLD)
    game._trigger_skills(TriggerPoint.BEFORE_SHOWDOWN)

    assert players["承太郎"].chips == chips_before["承太郎"] + 10
    assert players["迪奥"].chips == chips_before["迪奥"] - 25  # +5（弃牌触发）-30（3人开牌，含自己）
    assert players["乔鲁诺"].chips == chips_before["乔鲁诺"] - 20
    assert game.table.pot == 120  # 秧歌star成本入池

    assert game.total_chips_created == 15
    assert game.total_chips_destroyed == 30
    assert any(key == "skill:秧歌star:BEFORE_SHOWDOWN" for _, key, _, _, _ in ability_strategy.yes_no_calls)
