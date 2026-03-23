"""
可训练/可配置的下注策略（基于 BettingDecisionStrategy）。

设计目标：
1. 直接接入 Game.betting_strategy
2. 参数可配置（温度、学习率、激进度等）
3. 可通过回合奖励进行在线更新（轻量级策略梯度近似）
"""
from __future__ import annotations

from dataclasses import dataclass, asdict
from typing import Any, Dict, List, Optional, Tuple
import math
import random

from pokergame.decision_strategy import BettingDecisionContext, BettingDecisionStrategy
from pokergame.evaluator import Evaluator


ACTION_SPACE = ["fold", "check", "call", "raise", "all-in"]
FEATURE_KEYS = [
    "hand_strength",
    "pot_odds",
    "stack_pressure",
    "stage_progress",
    "position_factor",
    "aggression",
    "bias",
]


def _clamp(value: float, low: float, high: float) -> float:
    return max(low, min(high, value))


@dataclass
class TrainableStrategyConfig:
    """
    训练策略配置。
    """
    learning_rate: float = 0.05
    temperature: float = 0.70
    exploration_rate: float = 0.08
    reward_clip: float = 3.0
    aggression: float = 0.50
    min_raise_in_bb: int = 1
    max_abs_weight: float = 6.0

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "TrainableStrategyConfig":
        if not data:
            return cls()
        kwargs = {}
        for key in cls.__dataclass_fields__:
            if key in data:
                kwargs[key] = data[key]
        return cls(**kwargs)


class TrainableBettingDecisionStrategy(BettingDecisionStrategy):
    """
    可训练的下注策略：
    - 使用线性打分 + softmax 采样进行动作选择
    - 记录一局内决策轨迹
    - 回合结束后通过 reward 更新参数
    """

    def __init__(
        self,
        config: Optional[TrainableStrategyConfig] = None,
        rng: Optional[random.Random] = None,
        action_weights: Optional[Dict[str, Dict[str, float]]] = None,
        action_bias: Optional[Dict[str, float]] = None,
    ):
        self.config = config or TrainableStrategyConfig()
        self.rng = rng or random.Random()
        self.evaluator = Evaluator()
        self.action_weights = self._build_initial_weights(action_weights)
        self.action_bias = self._build_initial_bias(action_bias)
        self.episode_memory: List[Dict[str, Any]] = []

    def _build_initial_weights(
        self,
        override: Optional[Dict[str, Dict[str, float]]],
    ) -> Dict[str, Dict[str, float]]:
        defaults = {
            "fold": {
                "hand_strength": -1.70,
                "pot_odds": 1.40,
                "stack_pressure": 1.35,
                "stage_progress": 0.10,
                "position_factor": -0.10,
                "aggression": -0.45,
                "bias": 0.20,
            },
            "check": {
                "hand_strength": 0.50,
                "pot_odds": 0.10,
                "stack_pressure": -0.20,
                "stage_progress": 0.10,
                "position_factor": 0.10,
                "aggression": 0.10,
                "bias": 0.00,
            },
            "call": {
                "hand_strength": 1.05,
                "pot_odds": -0.60,
                "stack_pressure": -0.70,
                "stage_progress": 0.20,
                "position_factor": 0.10,
                "aggression": 0.20,
                "bias": 0.00,
            },
            "raise": {
                "hand_strength": 1.45,
                "pot_odds": -0.65,
                "stack_pressure": -0.95,
                "stage_progress": 0.35,
                "position_factor": 0.25,
                "aggression": 0.90,
                "bias": -0.05,
            },
            "all-in": {
                "hand_strength": 1.75,
                "pot_odds": -0.90,
                "stack_pressure": -1.10,
                "stage_progress": 0.35,
                "position_factor": 0.10,
                "aggression": 0.65,
                "bias": -0.35,
            },
        }

        merged: Dict[str, Dict[str, float]] = {}
        for action in ACTION_SPACE:
            merged[action] = dict(defaults[action])
            if override and action in override:
                for key, value in override[action].items():
                    if key in FEATURE_KEYS:
                        merged[action][key] = float(value)
        return merged

    def _build_initial_bias(self, override: Optional[Dict[str, float]]) -> Dict[str, float]:
        base = {
            "fold": 0.00,
            "check": 0.10,
            "call": 0.20,
            "raise": 0.10,
            "all-in": -0.25,
        }
        if override:
            for action, value in override.items():
                if action in base:
                    base[action] = float(value)
        return base

    def _estimate_preflop_strength(self, player) -> float:
        cards = list(getattr(player.hand, "cards", []))
        if len(cards) < 2:
            return 0.0

        c1, c2 = cards[0], cards[1]
        high = max(c1.rank.value, c2.rank.value)
        low = min(c1.rank.value, c2.rank.value)

        strength = (high + low) / 28.0
        if c1.rank == c2.rank:
            strength += 0.25
        if c1.suit == c2.suit:
            strength += 0.06

        gap = high - low
        if gap == 1:
            strength += 0.04
        elif gap >= 4:
            strength -= 0.05

        return _clamp(strength, 0.0, 1.0)

    def _estimate_postflop_strength(self, player, community_cards: List[Any]) -> float:
        cards = list(getattr(player.hand, "cards", []))
        if len(cards) < 2:
            return 0.0

        all_cards = cards + list(community_cards)
        if len(all_cards) < 5:
            return self._estimate_preflop_strength(player)

        result = self.evaluator.evaluate(all_cards)
        rank_component = (result.rank.value - 1) / 9.0
        kicker_component = 0.0
        if result.kickers:
            kicker_component = sum(result.kickers) / (14.0 * len(result.kickers))
        return _clamp(rank_component * 0.75 + kicker_component * 0.25, 0.0, 1.0)

    def _position_factor(self, player_name: str, context: BettingDecisionContext) -> float:
        snapshots = context.active_player_snapshots or []
        if len(snapshots) <= 1:
            return 0.5

        names = [item.get("name", "") for item in snapshots]
        if player_name not in names:
            return 0.5

        idx = names.index(player_name)
        return idx / float(len(names) - 1)

    def _stage_progress(self, stage: str) -> float:
        mapping = {
            "preflop": 0.0,
            "flop": 0.33,
            "turn": 0.66,
            "river": 1.0,
            "showdown": 1.0,
        }
        return mapping.get(stage, 0.0)

    def _extract_features(
        self,
        player,
        context: BettingDecisionContext,
    ) -> Dict[str, float]:
        if context.stage == "preflop":
            hand_strength = self._estimate_preflop_strength(player)
        else:
            hand_strength = self._estimate_postflop_strength(player, context.community_cards)

        pot_odds_den = max(1.0, float(context.pot + context.required_to_call))
        pot_odds = context.required_to_call / pot_odds_den
        stack_pressure = context.required_to_call / max(1.0, float(context.player_chips))

        features = {
            "hand_strength": _clamp(hand_strength, 0.0, 1.0),
            "pot_odds": _clamp(pot_odds, 0.0, 1.0),
            "stack_pressure": _clamp(stack_pressure, 0.0, 1.0),
            "stage_progress": _clamp(self._stage_progress(context.stage), 0.0, 1.0),
            "position_factor": _clamp(self._position_factor(player.name, context), 0.0, 1.0),
            "aggression": _clamp(self.config.aggression, 0.0, 1.0),
            "bias": 1.0,
        }
        return features

    def _score_action(self, action: str, features: Dict[str, float]) -> float:
        weights = self.action_weights.get(action, {})
        linear = sum(weights.get(key, 0.0) * features.get(key, 0.0) for key in FEATURE_KEYS)
        return linear + self.action_bias.get(action, 0.0)

    def _softmax_sample(self, scores: Dict[str, float]) -> str:
        if not scores:
            return "fold"

        temperature = max(0.05, self.config.temperature)
        max_score = max(scores.values())
        exp_scores = {
            action: math.exp((score - max_score) / temperature)
            for action, score in scores.items()
        }
        total = sum(exp_scores.values())
        if total <= 0:
            return max(scores, key=scores.get)

        r = self.rng.random() * total
        acc = 0.0
        for action, value in exp_scores.items():
            acc += value
            if r <= acc:
                return action
        return list(exp_scores.keys())[-1]

    def _fallback_action(self, valid_actions: List[str], context: BettingDecisionContext) -> Tuple[str, int]:
        if "check" in valid_actions:
            return "check", 0
        if "call" in valid_actions:
            return "call", context.required_to_call
        return "fold", 0

    def _decide_raise_total(
        self,
        context: BettingDecisionContext,
        features: Dict[str, float],
    ) -> Optional[int]:
        required = context.required_to_call
        available_raise = context.player_chips - required
        min_raise_extra = max(1, context.big_blind * max(1, self.config.min_raise_in_bb))
        if available_raise < min_raise_extra:
            return None

        hand_strength = features["hand_strength"]
        if hand_strength >= 0.85:
            pot_fraction = 0.85
        elif hand_strength >= 0.65:
            pot_fraction = 0.55
        elif hand_strength >= 0.45:
            pot_fraction = 0.35
        else:
            pot_fraction = 0.20

        target_extra = int((context.pot + required) * pot_fraction)
        target_extra = int(target_extra * (0.70 + 0.60 * self.config.aggression))
        target_extra = max(min_raise_extra, target_extra)
        target_extra = min(target_extra, available_raise)

        if target_extra <= 0:
            return None
        return required + target_extra

    def decide_action(self, game, player, context: BettingDecisionContext) -> Tuple[str, int]:
        valid_actions = [a for a in context.valid_actions if a in ACTION_SPACE]
        if not valid_actions:
            return "fold", 0

        features = self._extract_features(player, context)

        if self.rng.random() < self.config.exploration_rate:
            action = self.rng.choice(valid_actions)
        else:
            scores = {action: self._score_action(action, features) for action in valid_actions}
            action = self._softmax_sample(scores)

        if action == "raise":
            total = self._decide_raise_total(context, features)
            if total is None:
                action, amount = self._fallback_action(valid_actions, context)
            else:
                amount = total
        elif action == "all-in":
            amount = context.player_chips
        elif action == "call":
            amount = context.required_to_call
        elif action in {"check", "fold"}:
            amount = 0
        else:
            action, amount = self._fallback_action(valid_actions, context)

        self.episode_memory.append(
            {
                "action": action,
                "features": features,
                "valid_actions": list(valid_actions),
            }
        )
        return action, int(amount)

    def clear_episode(self) -> None:
        self.episode_memory = []

    def apply_episode_reward(self, reward: float) -> None:
        """
        用回合奖励更新策略参数。
        reward > 0: 强化本局行为
        reward < 0: 抑制本局行为
        """
        if not self.episode_memory:
            return

        clipped_reward = _clamp(reward, -self.config.reward_clip, self.config.reward_clip)
        lr = max(0.0, self.config.learning_rate)
        step_reward = clipped_reward / float(len(self.episode_memory))

        for sample in self.episode_memory:
            chosen_action = sample["action"]
            features = sample["features"]
            valid_actions = [a for a in sample["valid_actions"] if a in ACTION_SPACE]
            if not valid_actions:
                continue

            denom = max(1, len(valid_actions) - 1)
            for action in valid_actions:
                direction = 1.0 if action == chosen_action else -1.0 / float(denom)
                self.action_bias[action] = _clamp(
                    self.action_bias.get(action, 0.0) + lr * step_reward * direction * 0.25,
                    -self.config.max_abs_weight,
                    self.config.max_abs_weight,
                )

                weights = self.action_weights.setdefault(action, {k: 0.0 for k in FEATURE_KEYS})
                for key in FEATURE_KEYS:
                    value = features.get(key, 0.0)
                    weights[key] = _clamp(
                        weights.get(key, 0.0) + lr * step_reward * direction * value,
                        -self.config.max_abs_weight,
                        self.config.max_abs_weight,
                    )

        self.clear_episode()

    def get_state(self) -> Dict[str, Any]:
        return {
            "config": asdict(self.config),
            "action_weights": {
                action: dict(weights)
                for action, weights in self.action_weights.items()
            },
            "action_bias": dict(self.action_bias),
        }

    @classmethod
    def from_state(
        cls,
        state: Dict[str, Any],
        rng: Optional[random.Random] = None,
    ) -> "TrainableBettingDecisionStrategy":
        config = TrainableStrategyConfig.from_dict(state.get("config", {}))
        return cls(
            config=config,
            rng=rng,
            action_weights=state.get("action_weights"),
            action_bias=state.get("action_bias"),
        )
