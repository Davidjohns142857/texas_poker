"""
定义游戏（Game）类，实现德州扑克游戏核心逻辑（JSON 路线）。
"""
from typing import List, Dict, Optional, Tuple, Any
import random

from .player import Player
from .table import Table
from .evaluator import Evaluator, HandRank
from .decision_strategy import (
    AbilityDecisionContext,
    AbilityDecisionStrategy,
    BettingDecisionContext,
    BettingDecisionStrategy,
    HybridAbilityDecisionStrategy,
    RandomBettingDecisionStrategy,
)

from jojo_features.character import Character
from jojo_features.skill import TriggerPoint, create_skill
from jojo_features.stand import Stand
from jojo_features.game_state import GameState
from jojo_features.destiny import DestinyCardManager
from jojo_features.task import TaskManager


RANK_NAME_CN = {
    HandRank.HIGH_CARD: "高牌",
    HandRank.ONE_PAIR: "一对",
    HandRank.TWO_PAIR: "两对",
    HandRank.THREE_OF_A_KIND: "三条",
    HandRank.STRAIGHT: "顺子",
    HandRank.FLUSH: "同花",
    HandRank.FULL_HOUSE: "葫芦",
    HandRank.FOUR_OF_A_KIND: "四条",
    HandRank.STRAIGHT_FLUSH: "同花顺",
    HandRank.ROYAL_FLUSH: "皇家同花顺",
}


class Game:
    """
    游戏类，负责管理德州扑克游戏的主要流程。
    """

    def __init__(
        self,
        player_names: List[str],
        initial_chips: int = 1000,
        small_blind: int = 5,
        big_blind: int = 10,
        max_rounds: int = 100,
        characters: Optional[List[Character]] = None,
        stands: Optional[List[Stand]] = None,
        betting_strategy: Optional[BettingDecisionStrategy] = None,
        ability_strategy: Optional[AbilityDecisionStrategy] = None,
    ):
        self.table = Table(small_blind=small_blind, big_blind=big_blind)
        self.max_rounds = max_rounds
        self.current_round = 0
        self.game_state = GameState()

        self.characters = characters or []
        self.stands = stands or []

        self.destiny_manager = DestinyCardManager()
        self.task_manager = TaskManager(self.stands)

        self.total_chips_created = 0
        self.total_chips_destroyed = 0
        self.end_round = False
        self.force_showdown = False
        self.round_start_chips: Dict[str, int] = {}
        self.last_showdown_winners: set[str] = set()
        self.betting_strategy = betting_strategy or RandomBettingDecisionStrategy()
        self.ability_strategy = ability_strategy or HybridAbilityDecisionStrategy()

        for name in player_names:
            self.table.add_player(name, initial_chips)

    def _sync_game_state(self):
        self.game_state.update_from_game(self)

    def _is_human_player(self, player: Player) -> bool:
        return player.__class__.__name__ == "HumanPlayer"

    def _build_ability_context(
        self,
        player: Player,
        decision_key: str,
        prompt: str,
        options: Optional[List[int]] = None,
        trigger_point: Optional[TriggerPoint] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> AbilityDecisionContext:
        return AbilityDecisionContext(
            stage=self.game_state.current_stage,
            decision_key=decision_key,
            prompt=prompt,
            options=list(options or []),
            trigger_point=trigger_point.name if trigger_point else "",
            community_cards=list(self.table.community_cards),
            pot=self.table.pot,
            table_current_bet=self.table.current_bet,
            player_current_bet=player.current_bet,
            player_chips=player.chips,
            metadata=metadata or {},
        )

    def _choose_yes_no(
        self,
        player: Player,
        prompt: str,
        decision_key: str = "",
        trigger_point: Optional[TriggerPoint] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> bool:
        context = self._build_ability_context(
            player=player,
            decision_key=decision_key or "yes_no_decision",
            prompt=prompt,
            trigger_point=trigger_point,
            metadata=metadata,
        )
        return self.ability_strategy.decide_yes_no(self, player, context)

    def _choose_int_from_options(
        self,
        player: Player,
        options: List[int],
        prompt: str,
        decision_key: str = "",
        trigger_point: Optional[TriggerPoint] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> int:
        if not options:
            raise ValueError("options 不能为空")
        context = self._build_ability_context(
            player=player,
            decision_key=decision_key or "int_option_decision",
            prompt=prompt,
            options=options,
            trigger_point=trigger_point,
            metadata=metadata,
        )
        return self.ability_strategy.choose_int(self, player, options, context)

    def _get_valid_actions(self, player: Player, disable_raise: bool = False) -> List[str]:
        can_check = player.current_bet == self.table.current_bet
        valid_actions: List[str] = ["fold"]
        valid_actions.insert(0, "check" if can_check else "call")

        if player.chips > 0:
            if not disable_raise:
                valid_actions.append("raise")
            valid_actions.append("all-in")
        return valid_actions

    def _build_betting_context(
        self,
        player: Player,
        disable_raise: bool = False,
    ) -> BettingDecisionContext:
        active_snapshots = [
            {
                "name": p.name,
                "chips": p.chips,
                "current_bet": p.current_bet,
                "is_active": p.is_active,
                "is_all_in": p.is_all_in,
            }
            for p in self.table.players
            if p.is_active
        ]
        return BettingDecisionContext(
            stage=self.game_state.current_stage,
            community_cards=list(self.table.community_cards),
            pot=self.table.pot,
            table_current_bet=self.table.current_bet,
            player_current_bet=player.current_bet,
            player_chips=player.chips,
            required_to_call=max(0, self.table.current_bet - player.current_bet),
            small_blind=self.table.small_blind,
            big_blind=self.table.big_blind,
            valid_actions=self._get_valid_actions(player, disable_raise=disable_raise),
            disable_raise=disable_raise,
            active_player_snapshots=active_snapshots,
        )

    def _sanitize_betting_decision(
        self,
        player: Player,
        action: str,
        amount: int,
        context: BettingDecisionContext,
    ) -> Tuple[str, int]:
        normalized_action = self._normalize_action(action)
        valid_actions = context.valid_actions
        if normalized_action not in valid_actions:
            if "check" in valid_actions:
                return "check", 0
            if "call" in valid_actions:
                return "call", context.required_to_call
            return "fold", 0

        if normalized_action == "check":
            return "check", 0
        if normalized_action == "fold":
            return "fold", 0
        if normalized_action == "call":
            return "call", context.required_to_call
        if normalized_action == "all-in":
            return "all-in", player.chips
        if normalized_action != "raise":
            return "fold", 0

        required = context.required_to_call
        min_total = required + max(1, self.table.big_blind)
        max_total = required + player.chips

        if max_total <= required:
            if "call" in valid_actions:
                return "call", required
            if "check" in valid_actions:
                return "check", 0
            return "fold", 0

        clamped = max(min_total, amount)
        clamped = min(clamped, max_total)
        if clamped <= required:
            if "call" in valid_actions:
                return "call", required
            if "check" in valid_actions:
                return "check", 0
            return "fold", 0
        return "raise", clamped

    def assign_characters(self, assignments: Dict[str, str] = None):
        if not self.characters:
            print("没有可用角色，跳过分配")
            return

        if assignments is None:
            available_characters = self.characters.copy()
            random.shuffle(available_characters)
            assignments = {}
            for i, player in enumerate(self.table.players):
                if i < len(available_characters):
                    assignments[player.name] = available_characters[i].name

        for player in self.table.players:
            if player.name not in assignments:
                continue
            character_name = assignments[player.name]
            character = next((c for c in self.characters if c.name == character_name), None)
            if not character:
                continue
            player.set_character(character)
            skill = create_skill(character.skill_name)
            if skill:
                player.set_skill(skill)
            print(f"为 {player.name} 分配角色: {character.name}，技能: {character.skill_name}")

    def assign_stands(self, assignments: Dict[str, str] = None):
        if not self.stands:
            print("没有可用替身，跳过分配")
            return

        if assignments is None:
            available_stands = self.stands.copy()
            random.shuffle(available_stands)
            assignments = {}
            for i, player in enumerate(self.table.players):
                if i < len(available_stands):
                    assignments[player.name] = available_stands[i].name

        for player in self.table.players:
            if player.name not in assignments:
                continue
            stand_name = assignments[player.name]
            stand = next((s for s in self.stands if s.name == stand_name), None)
            if stand:
                player.set_stand(stand)
                print(f"为 {player.name} 分配替身: {stand.name}")

    def _check_and_complete_tasks(self):
        completions = self.task_manager.try_complete_tasks(self.table.players)
        for item in completions:
            task = item["task"]
            winner = item["player"]
            stand = self.task_manager.task_to_stand.get(task.task_id)
            if stand:
                print(f"【替身任务完成】{winner.name} 完成了任务「{task.display_description}」，获得替身【{stand.name}】")
            else:
                print(f"【任务完成】{winner.name} 完成了任务「{task.display_description}」")

    def play_game(self) -> Optional[Player]:
        while self.current_round < self.max_rounds:
            active_players = [p for p in self.table.players if p.chips > 0]
            if len(active_players) < 2:
                break

            self.current_round += 1
            self.game_state.current_round = self.current_round
            print(f"\n开始第 {self.current_round} 轮游戏:")
            self.play_round()
            self._remove_bankrupt_players()

        return self._determine_winner()

    def play_round(self):
        self.end_round = False
        self.force_showdown = False
        self.table.reset_round()
        self.game_state.current_stage = "preflop"
        self._sync_game_state()
        self.round_start_chips = {p.name: p.chips for p in self.table.players}
        self.last_showdown_winners = set()

        self._trigger_skills(TriggerPoint.ROUND_START)
        self.table.post_blinds()
        self.table.deal_hole_cards()
        self._sync_game_state()

        print("\n发底牌后:")
        print(self.table)

        self._trigger_skills(TriggerPoint.BEFORE_FLOP)
        active_players = self._run_betting_round(preflop=True)
        if self.end_round:
            return
        if self.force_showdown:
            self._trigger_skills(TriggerPoint.BEFORE_SHOWDOWN)
            if self.end_round:
                return
            self._showdown()
            return
        if len(active_players) <= 1:
            self._handle_early_showdown(active_players)
            return

        # Flop
        self.table.deal_flop()
        self.game_state.current_stage = "flop"
        self._sync_game_state()
        for _card in self.table.community_cards[-3:]:
            self._trigger_skills(TriggerPoint.AFTER_CARD_REVEALED)
        self._trigger_skills(TriggerPoint.AFTER_FLOP)
        print("\n发翻牌后:")
        print(f"公共牌: {' '.join(str(card) for card in self.table.community_cards)}")

        active_players = self._run_betting_round(preflop=False)
        if self.end_round:
            return
        if self.force_showdown:
            self._trigger_skills(TriggerPoint.BEFORE_SHOWDOWN)
            if self.end_round:
                return
            self._showdown()
            return
        if len(active_players) <= 1:
            self._handle_early_showdown(active_players)
            return

        # Turn
        self._trigger_skills(TriggerPoint.BEFORE_TURN)
        self.table.deal_turn()
        self.game_state.current_stage = "turn"
        self._sync_game_state()
        self._trigger_skills(TriggerPoint.AFTER_CARD_REVEALED)
        self._trigger_skills(TriggerPoint.AFTER_TURN)
        print("\n发转牌后:")
        print(f"公共牌: {' '.join(str(card) for card in self.table.community_cards)}")

        active_players = self._run_betting_round(preflop=False)
        if self.end_round:
            return
        if self.force_showdown:
            self._trigger_skills(TriggerPoint.BEFORE_SHOWDOWN)
            if self.end_round:
                return
            self._showdown()
            return
        if len(active_players) <= 1:
            self._handle_early_showdown(active_players)
            return

        # River
        self._trigger_skills(TriggerPoint.BEFORE_RIVER)
        self.table.deal_river()
        self.game_state.current_stage = "river"
        self._sync_game_state()
        self._check_destiny_card(self.table.community_cards[-1])
        if self.end_round:
            return
        self._trigger_skills(TriggerPoint.AFTER_CARD_REVEALED)
        self._trigger_skills(TriggerPoint.AFTER_RIVER)
        if self.force_showdown:
            self._trigger_skills(TriggerPoint.BEFORE_SHOWDOWN)
            if self.end_round:
                return
            self._showdown()
            return
        print("\n发河牌后:")
        print(f"公共牌: {' '.join(str(card) for card in self.table.community_cards)}")

        active_players = self._run_betting_round(preflop=False)
        if self.end_round:
            return
        if len(active_players) <= 1:
            self._handle_early_showdown(active_players)
            return

        self._trigger_skills(TriggerPoint.BEFORE_SHOWDOWN)
        if self.end_round:
            return
        self._showdown()

    def _should_activate_skill(self, player: Player, trigger_point: TriggerPoint) -> bool:
        """
        处理需要“可选择是否发动”的技能（按技能声明的 optional_trigger_points）。
        """
        if not player.skill:
            return False

        if not player.skill.is_optional_at(trigger_point):
            return True

        return self._choose_yes_no(
            player,
            f"是否发动技能「{player.skill.name}」？(y/n): ",
            decision_key=f"skill:{player.skill.name}:{trigger_point.name}",
            trigger_point=trigger_point,
            metadata={"skill_name": player.skill.name},
        )

    def _trigger_skills(self, trigger_point: TriggerPoint):
        self.game_state.set_trigger(trigger_point)
        self.game_state.record_event("trigger", {"trigger_point": trigger_point.name})
        self._sync_game_state()

        for player in self.table.players:
            if not player.skill:
                continue
            allow_inactive = trigger_point in getattr(player.skill, "allow_inactive_triggers", [])
            # 默认仅活跃玩家触发；个别技能可声明在特定触发点允许弃牌后触发
            if not player.is_active and not allow_inactive:
                continue
            if getattr(player, "is_skill_suppressed", False):
                continue

            triggers = [player.skill.trigger_point] + list(getattr(player.skill, "extra_trigger_points", []))
            if trigger_point not in triggers:
                continue
            if not player.can_use_skill(self.game_state):
                continue
            if not self._should_activate_skill(player, trigger_point):
                continue

            result = player.use_skill(self.game_state)
            if result.get("message"):
                print(result["message"])

            if "chips_created" in result:
                self.total_chips_created += int(result["chips_created"])
            if "chips_destroyed" in result:
                self.total_chips_destroyed += int(result["chips_destroyed"])
            if "pot_addition" in result:
                self.table.pot += int(result["pot_addition"])

            self._check_and_complete_tasks()

    def _normalize_action(self, action: str) -> str:
        if not isinstance(action, str):
            return "fold"
        action = action.lower().strip()
        if action in {"all-in", "all_in", "allin"}:
            return "all-in"
        return action

    def _run_betting_round(self, preflop: bool = False) -> List[Player]:
        self._trigger_skills(TriggerPoint.BEFORE_BETTING)
        if self.end_round or self.force_showdown:
            return [p for p in self.table.players if p.is_active]

        players_to_act = self.table.get_player_order(preflop=preflop)
        if len(players_to_act) <= 1:
            return [p for p in self.table.players if p.is_active]

        disable_raise = False
        for player in self.table.players:
            if not player.stand or player.stand.stand_id != "star_platinum":
                continue
            if not player.stand.can_use_reward(player):
                continue
            print(f"\n【替身能力】{player.name} 拥有替身【白金之星】")
            print("奖励：在下注轮开始前可禁止所有玩家加注（每轮一次）")
            if self._choose_yes_no(
                player,
                "是否使用此奖励？(y/n): ",
                decision_key="stand_reward:star_platinum:disable_raise",
                metadata={"stand_id": "star_platinum"},
            ):
                player.stand.use_reward(player)
                disable_raise = True
                print(f"{player.name} 使用了【白金之星】，本轮禁止加注！")
                break

        acted_players = set()

        while True:
            all_active = [p for p in self.table.players if p.is_active]
            active_can_act = [p for p in self.table.players if p.is_active and not p.is_all_in]

            if len(all_active) <= 1:
                break
            if not active_can_act:
                break

            betting_complete = len(acted_players) >= len(active_can_act) and all(
                (p.current_bet == self.table.current_bet) or p.is_all_in
                for p in all_active
            )
            if betting_complete:
                break

            for player in players_to_act:
                if not player.is_active or player.is_all_in:
                    continue

                self._sync_game_state()
                context = self._build_betting_context(player, disable_raise=disable_raise)
                action, amount = self._get_simulated_action(player, context=context)
                action, amount = self._sanitize_betting_decision(player, action, amount, context)
                acted_players.add(player)

                previous_table_bet = self.table.current_bet
                print(f"{player.name} {action} {amount if amount > 0 else ''}")

                if action == "fold":
                    player.fold()
                    self.game_state.record_event("player_fold", {"player": player.name})
                    self._trigger_skills(TriggerPoint.PLAYER_FOLD)
                elif action == "check":
                    pass
                elif action == "call":
                    player.call(self.table.current_bet)
                elif action == "raise":
                    if disable_raise:
                        print(f"{player.name} 无法加注，自动跟注。")
                        player.call(self.table.current_bet)
                    else:
                        # amount 约定为本次总投入（含跟注），转换为 raise_by
                        to_call = max(0, self.table.current_bet - player.current_bet)
                        raise_by = max(0, amount - to_call)
                        player.raise_bet(self.table.current_bet, raise_by)
                        self.table.current_bet = max(self.table.current_bet, player.current_bet)
                elif action == "all-in":
                    all_in_amount = player._place_bet(player.chips)
                    self.table.current_bet = max(self.table.current_bet, player.current_bet)
                    self.game_state.record_event("player_all_in", {"player": player.name, "amount": all_in_amount})
                    self._trigger_skills(TriggerPoint.PLAYER_ALL_IN)
                else:
                    # 无效动作默认弃牌，避免死循环
                    player.fold()

                self._check_and_complete_tasks()

                # 只有当最高注被抬高时，其他玩家才需要重新响应
                if self.table.current_bet > previous_table_bet:
                    acted_players = {player}

                if self.end_round or self.force_showdown:
                    return [p for p in self.table.players if p.is_active]

                if len([p for p in self.table.players if p.is_active]) <= 1:
                    break

        self.table.collect_bets()
        self._sync_game_state()
        self._trigger_skills(TriggerPoint.AFTER_BETTING)
        if self.end_round or self.force_showdown:
            return [p for p in self.table.players if p.is_active]

        for player in self.table.players:
            if not player.stand or player.stand.stand_id != "the_world":
                continue
            if not player.stand.can_use_reward(player):
                continue
            print(f"\n【替身能力】{player.name} 拥有替身【世界】")
            print("奖励：下注轮结束后可追加一个额外下注轮（每轮一次）")
            if self._choose_yes_no(
                player,
                "是否使用此奖励？(y/n): ",
                decision_key="stand_reward:the_world:extra_betting_round",
                metadata={"stand_id": "the_world"},
            ):
                player.stand.use_reward(player)
                print(f"{player.name} 使用了【世界】，触发额外下注轮！")
                self._run_betting_round(preflop=False)
                break

        return [p for p in self.table.players if p.is_active]

    def _get_simulated_action(
        self,
        player: Player,
        context: Optional[BettingDecisionContext] = None,
    ) -> Tuple[str, int]:
        """
        统一下注决策入口（兼容旧方法名）。
        """
        if context is None:
            context = self._build_betting_context(player, disable_raise=False)
        return self.betting_strategy.decide_action(self, player, context)

    def _handle_early_showdown(self, active_players: List[Player]):
        if len(active_players) == 1:
            winner = active_players[0]
            win_amount = self.table.pot
            winner.receive_award(win_amount)
            self.last_showdown_winners = {winner.name}
            print(f"\n{winner.name} 赢得了 {win_amount} 筹码（其他玩家都弃牌）")
            if winner.is_permanent_big_blind:
                winner.is_permanent_big_blind = False
                print(f"{winner.name}获胜，不再永久处于大盲注位")
            self.table.pot = 0
            self.table.side_pots = []
            self._check_and_complete_tasks()
            self.game_state.current_stage = "showdown"
            self._sync_game_state()
            self._trigger_skills(TriggerPoint.AFTER_SHOWDOWN)
            return

        if len(active_players) == 0:
            contributors = [p for p in self.table.players if p.total_bet > 0]
            if not contributors:
                return
            split = self.table.pot // len(contributors)
            for p in contributors:
                p.receive_award(split)
            self.last_showdown_winners = {p.name for p in contributors}
            self.table.pot = 0
            self.table.side_pots = []
            self._check_and_complete_tasks()
            self.game_state.current_stage = "showdown"
            self._sync_game_state()
            self._trigger_skills(TriggerPoint.AFTER_SHOWDOWN)

    def _replace_hole_cards_for_reward(self, player: Player):
        if not player.hand.cards:
            return

        max_replace = min(2, len(player.hand.cards))
        num_to_replace = self._choose_int_from_options(
            player,
            list(range(1, max_replace + 1)),
            f"请输入要更换的牌数 (1-{max_replace}): ",
            decision_key="stand_reward:made_in_heaven:replace_count",
            metadata={"stand_id": "made_in_heaven", "max_replace": max_replace},
        )

        if self._is_human_player(player):
            selected_indexes = []
            for i in range(num_to_replace):
                while True:
                    print(f"您的底牌：{' '.join(f'{j+1}.{str(card)}' for j, card in enumerate(player.hand.cards))}")
                    try:
                        idx = int(input(f"请选择第 {i+1} 张要更换的牌 (1-{len(player.hand.cards)}): ")) - 1
                        if 0 <= idx < len(player.hand.cards) and idx not in selected_indexes:
                            selected_indexes.append(idx)
                            break
                    except ValueError:
                        pass
                    print("输入无效，请重试。")
        else:
            selected_indexes = random.sample(range(len(player.hand.cards)), num_to_replace)

        new_cards = self.table.deck.deal(num_to_replace)
        for card_idx, new_card in zip(sorted(selected_indexes), new_cards):
            player.hand.cards[card_idx] = new_card
        print(f"{player.name} 已更换 {num_to_replace} 张底牌，当前底牌：{' '.join(str(c) for c in player.hand.cards)}")

    def _showdown(self):
        print("\n摊牌环节:")
        self.game_state.current_stage = "showdown"
        self._sync_game_state()
        self.last_showdown_winners = set()
        active_players = [p for p in self.table.players if p.is_active]
        if not active_players:
            print("没有活跃玩家，跳过摊牌")
            return

        for player in active_players:
            if not player.stand or player.stand.stand_id != "made_in_heaven":
                continue
            if not player.stand.can_use_reward(player):
                continue
            print(f"\n【替身能力】{player.name} 拥有替身【天堂制造】")
            print("奖励：开牌前可更换 1-2 张底牌（每轮一次）")
            if self._choose_yes_no(
                player,
                "是否使用此奖励？(y/n): ",
                decision_key="stand_reward:made_in_heaven:replace_cards",
                metadata={"stand_id": "made_in_heaven"},
            ):
                player.stand.use_reward(player)
                self._replace_hole_cards_for_reward(player)

        for player in active_players:
            for card in player.hand.cards:
                self._check_destiny_card(card)
                if self.end_round:
                    return

        evaluator = Evaluator()
        hand_results: Dict[Player, Any] = {}
        for player in active_players:
            result = evaluator.evaluate(player.hand.cards + self.table.community_cards)
            hand_results[player] = result
            player.hand_value = result.rank.value
            player.hand_name = RANK_NAME_CN.get(result.rank, result.rank.name)
            player.best_cards = result.cards
            print(f"{player.name} 的牌型: {player.hand_name}")

        pots = self.table.calculate_side_pots()
        covered = sum(p["amount"] for p in pots)
        extra = self.table.pot - covered
        if extra > 0:
            pots.append({"amount": extra, "eligible_players": active_players[:]})

        if not pots:
            pots = [{"amount": self.table.pot, "eligible_players": active_players[:]}]

        for pot in pots:
            eligible = [p for p in pot["eligible_players"] if p.is_active]
            if not eligible or pot["amount"] <= 0:
                continue

            best_result = max(hand_results[p] for p in eligible)
            winners = [p for p in eligible if hand_results[p] == best_result]

            share = pot["amount"] // len(winners)
            remainder = pot["amount"] % len(winners)

            for i, winner in enumerate(winners):
                amount = share + (1 if i < remainder else 0)
                if amount <= 0:
                    continue
                winner.receive_award(amount)
                self.last_showdown_winners.add(winner.name)
                print(f"{winner.name} 赢得了 {amount} 筹码")
                if winner.is_permanent_big_blind:
                    winner.is_permanent_big_blind = False
                    print(f"{winner.name}获胜，不再永久处于大盲注位")

        self.table.pot = 0
        self.table.side_pots = []
        self._check_and_complete_tasks()
        self._trigger_skills(TriggerPoint.AFTER_SHOWDOWN)

    def _remove_bankrupt_players(self):
        self.table.players = [p for p in self.table.players if p.chips > 0]
        for i, player in enumerate(self.table.players):
            player.position = i
        if self.table.players:
            self.table.dealer_position %= len(self.table.players)
        else:
            self.table.dealer_position = -1

    def _determine_winner(self) -> Optional[Player]:
        if not self.table.players:
            return None
        return max(self.table.players, key=lambda p: p.chips)

    def _force_reveal_remaining_community_cards(self):
        """
        在命运牌等效果下补齐公共牌到 5 张，并对每张新增公共牌触发“翻牌后”技能。
        仅河牌（第5张）会触发命运牌检查。
        """
        while len(self.table.community_cards) < 5:
            self.table.deal_community_cards(1)
            self._sync_game_state()
            card = self.table.community_cards[-1]
            if len(self.table.community_cards) == 5:
                self._check_destiny_card(card)
                if self.end_round:
                    return
            self._trigger_skills(TriggerPoint.AFTER_CARD_REVEALED)
            if self.end_round:
                return

    def _check_destiny_card(self, card: 'Card'):
        # 命运牌触发不受“是否已弃牌”影响：只要对应命运牌被翻出即触发
        trigger_info = self.destiny_manager.check_destiny_cards(card, self.table.players, self)
        if not trigger_info:
            return

        result = trigger_info.get("result", {})
        print(f"\n命运牌触发: {result.get('message', '')}")

        if "chips_created" in result:
            self.total_chips_created += int(result["chips_created"])
        if "chips_destroyed" in result:
            self.total_chips_destroyed += int(result["chips_destroyed"])
        if result.get("force_showdown"):
            self.force_showdown = True

        self._check_and_complete_tasks()
