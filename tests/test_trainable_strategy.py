"""
可训练下注策略测试。
"""
import os
import sys
import random

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from pokergame.card import Card, Rank, Suit
from pokergame.decision_strategy import BettingDecisionContext
from pokergame.game import Game
from robot.trainable_strategy import TrainableBettingDecisionStrategy, TrainableStrategyConfig


def _build_context(player_chips: int = 120, required_to_call: int = 20) -> BettingDecisionContext:
    return BettingDecisionContext(
        stage="flop",
        community_cards=[
            Card(Suit.HEARTS, Rank.TEN),
            Card(Suit.CLUBS, Rank.NINE),
            Card(Suit.DIAMONDS, Rank.TWO),
        ],
        pot=150,
        table_current_bet=required_to_call,
        player_current_bet=0,
        player_chips=player_chips,
        required_to_call=required_to_call,
        small_blind=5,
        big_blind=10,
        valid_actions=["fold", "call", "raise", "all-in"],
        disable_raise=False,
        active_player_snapshots=[
            {"name": "A", "chips": player_chips, "current_bet": 0, "is_active": True, "is_all_in": False},
            {"name": "B", "chips": 180, "current_bet": required_to_call, "is_active": True, "is_all_in": False},
        ],
    )


def test_trainable_strategy_returns_valid_action_and_amount():
    config = TrainableStrategyConfig(exploration_rate=0.0, temperature=0.4, aggression=0.7)
    strategy = TrainableBettingDecisionStrategy(config=config, rng=random.Random(7))

    game = Game(["A", "B"], initial_chips=500, max_rounds=1)
    player = game.table.players[0]
    player.hand.add_cards([Card(Suit.SPADES, Rank.ACE), Card(Suit.HEARTS, Rank.ACE)])

    context = _build_context(player_chips=120, required_to_call=20)
    action, amount = strategy.decide_action(game, player, context)

    assert action in context.valid_actions
    if action == "raise":
        assert amount >= context.required_to_call + context.big_blind
        assert amount <= context.required_to_call + context.player_chips
    elif action == "call":
        assert amount == context.required_to_call
    elif action == "all-in":
        assert amount == context.player_chips
    else:
        assert amount == 0


def test_trainable_strategy_updates_after_reward():
    config = TrainableStrategyConfig(
        learning_rate=0.1,
        exploration_rate=0.0,
        temperature=0.5,
        aggression=0.6,
    )
    strategy = TrainableBettingDecisionStrategy(config=config, rng=random.Random(3))

    game = Game(["A", "B"], initial_chips=500, max_rounds=1)
    player = game.table.players[0]
    player.hand.add_cards([Card(Suit.SPADES, Rank.KING), Card(Suit.HEARTS, Rank.KING)])
    context = _build_context(player_chips=150, required_to_call=15)

    strategy.decide_action(game, player, context)
    strategy.decide_action(game, player, context)
    before = strategy.get_state()
    assert strategy.episode_memory

    strategy.apply_episode_reward(1.0)
    after = strategy.get_state()

    assert strategy.episode_memory == []
    assert before["action_bias"] != after["action_bias"] or before["action_weights"] != after["action_weights"]


def test_trainable_strategy_state_roundtrip():
    config = TrainableStrategyConfig(learning_rate=0.03, aggression=0.9, exploration_rate=0.02)
    strategy = TrainableBettingDecisionStrategy(config=config, rng=random.Random(1))
    state = strategy.get_state()
    cloned = TrainableBettingDecisionStrategy.from_state(state, rng=random.Random(2))

    assert cloned.get_state()["config"] == state["config"]
    assert cloned.get_state()["action_bias"] == state["action_bias"]
    assert cloned.get_state()["action_weights"] == state["action_weights"]

