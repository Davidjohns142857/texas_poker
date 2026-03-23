"""
决策策略接口：下注动作与技能/替身触发决策。
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Any, Callable, Dict, List, Optional, Sequence, Tuple
import random

if TYPE_CHECKING:
    from .game import Game
    from .player import Player


@dataclass
class BettingDecisionContext:
    """
    下注决策上下文，供策略实现读取当前局面信息。
    """
    stage: str
    community_cards: List[Any]
    pot: int
    table_current_bet: int
    player_current_bet: int
    player_chips: int
    required_to_call: int
    small_blind: int
    big_blind: int
    valid_actions: List[str]
    disable_raise: bool = False
    active_player_snapshots: List[Dict[str, Any]] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class AbilityDecisionContext:
    """
    技能/替身等“是否发动”与“选项选择”决策上下文。
    """
    stage: str
    decision_key: str
    prompt: str
    options: List[int] = field(default_factory=list)
    trigger_point: str = ""
    community_cards: List[Any] = field(default_factory=list)
    pot: int = 0
    table_current_bet: int = 0
    player_current_bet: int = 0
    player_chips: int = 0
    metadata: Dict[str, Any] = field(default_factory=dict)


class BettingDecisionStrategy(ABC):
    """
    下注动作策略接口。
    """

    @abstractmethod
    def decide_action(
        self,
        game: "Game",
        player: "Player",
        context: BettingDecisionContext,
    ) -> Tuple[str, int]:
        """
        返回(action, amount)。
        amount 约定：
        - raise: 本次总投入（含跟注）
        - call: 忽略（由 Game 以 required_to_call 归一化）
        - check/fold: 0
        - all-in: 可返回任意值（由 Game 归一化为 player.chips）
        """
        raise NotImplementedError


class AbilityDecisionStrategy(ABC):
    """
    技能/替身发动决策策略接口。
    """

    @abstractmethod
    def decide_yes_no(
        self,
        game: "Game",
        player: "Player",
        context: AbilityDecisionContext,
    ) -> bool:
        raise NotImplementedError

    @abstractmethod
    def choose_int(
        self,
        game: "Game",
        player: "Player",
        options: Sequence[int],
        context: AbilityDecisionContext,
    ) -> int:
        raise NotImplementedError


class RandomBettingDecisionStrategy(BettingDecisionStrategy):
    """
    默认机器人/模拟下注策略：在可行动作空间内按权重随机选择。
    """

    def __init__(self, rng: Optional[random.Random] = None):
        self.rng = rng or random.Random()

    def _sample_weighted(self, weighted_actions: List[Tuple[str, float]]) -> str:
        total = sum(weight for _, weight in weighted_actions)
        r = self.rng.random() * total
        acc = 0.0
        for action, weight in weighted_actions:
            acc += weight
            if r <= acc:
                return action
        return weighted_actions[-1][0]

    def _build_raise_total(self, context: BettingDecisionContext) -> Optional[int]:
        required = context.required_to_call
        chips = context.player_chips
        available_for_raise = chips - required
        min_raise_extra = max(1, context.big_blind)

        if available_for_raise < min_raise_extra:
            return None

        max_raise_extra = max(min_raise_extra, min(available_for_raise, context.big_blind * 3))
        raise_extra = self.rng.randint(min_raise_extra, max_raise_extra)
        return required + raise_extra

    def decide_action(
        self,
        game: "Game",
        player: "Player",
        context: BettingDecisionContext,
    ) -> Tuple[str, int]:
        valid = list(context.valid_actions) or ["fold"]

        weighted: List[Tuple[str, float]] = []
        if "check" in valid:
            weighted.extend([("check", 0.58), ("fold", 0.10)])
            if "raise" in valid and not context.disable_raise:
                weighted.append(("raise", 0.22))
            if "all-in" in valid:
                weighted.append(("all-in", 0.10))
        else:
            weighted.extend([("call", 0.48), ("fold", 0.30)])
            if "raise" in valid and not context.disable_raise:
                weighted.append(("raise", 0.12))
            if "all-in" in valid:
                weighted.append(("all-in", 0.10))

        weighted = [(action, w) for action, w in weighted if action in valid]
        if not weighted:
            return "fold", 0

        action = self._sample_weighted(weighted)

        if action == "raise":
            total_amount = self._build_raise_total(context)
            if total_amount is None:
                if "call" in valid:
                    return "call", context.required_to_call
                if "check" in valid:
                    return "check", 0
                return "fold", 0
            return "raise", total_amount

        if action == "all-in":
            return "all-in", context.player_chips
        if action == "call":
            return "call", context.required_to_call
        if action == "check":
            return "check", 0
        return "fold", 0


class PlayerMethodBettingStrategy(BettingDecisionStrategy):
    """
    玩家自带 get_action 优先策略。
    - 人类玩家走 UI 输入
    - RobotPlayer 走自身算法
    - 无 get_action 时回退 fallback
    """

    def __init__(
        self,
        fallback: Optional[BettingDecisionStrategy] = None,
        before_decision: Optional[Callable[["Game", "Player", BettingDecisionContext], None]] = None,
    ):
        self.fallback = fallback or RandomBettingDecisionStrategy()
        self.before_decision = before_decision

    def decide_action(
        self,
        game: "Game",
        player: "Player",
        context: BettingDecisionContext,
    ) -> Tuple[str, int]:
        if self.before_decision:
            self.before_decision(game, player, context)

        if hasattr(player, "get_action") and callable(getattr(player, "get_action")):
            try:
                action, amount = player.get_action(
                    game.game_state,
                    context.valid_actions,
                    context.table_current_bet,
                )
                if not isinstance(amount, int):
                    amount = int(amount)
                return str(action), amount
            except Exception:
                # 保底回退，避免玩家策略异常导致牌局中断
                return self.fallback.decide_action(game, player, context)

        return self.fallback.decide_action(game, player, context)


class HybridAbilityDecisionStrategy(AbilityDecisionStrategy):
    """
    能力决策默认实现：
    - HumanPlayer: 控制台输入
    - 其他玩家: 在可行空间随机
    """

    def __init__(self, rng: Optional[random.Random] = None):
        self.rng = rng or random.Random()

    @staticmethod
    def _is_human_player(player: "Player") -> bool:
        return player.__class__.__name__ == "HumanPlayer"

    def decide_yes_no(
        self,
        game: "Game",
        player: "Player",
        context: AbilityDecisionContext,
    ) -> bool:
        if self._is_human_player(player):
            while True:
                answer = input(context.prompt).strip().lower()
                if answer in {"y", "yes"}:
                    return True
                if answer in {"n", "no"}:
                    return False
                print("请输入 y 或 n")

        decision = self.rng.choice([True, False])
        print(f"{player.name} 自动决策: {'使用' if decision else '不使用'}")
        return decision

    def choose_int(
        self,
        game: "Game",
        player: "Player",
        options: Sequence[int],
        context: AbilityDecisionContext,
    ) -> int:
        options_list = list(options)
        if not options_list:
            raise ValueError("options 不能为空")

        if self._is_human_player(player):
            while True:
                try:
                    value = int(input(context.prompt))
                    if value in options_list:
                        return value
                    print(f"请输入 {options_list}")
                except ValueError:
                    print("请输入有效数字")

        choice = self.rng.choice(options_list)
        print(f"{player.name} 自动决策: {choice}")
        return choice

