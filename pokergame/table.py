"""
定义牌桌（Table）类，表示德州扑克游戏中的牌桌环境。
"""
from typing import List, Dict, Tuple, Optional

from .player import Player
from .card import Card
from .deck import Deck


class Table:
    """
    牌桌类，表示德州扑克游戏中的牌桌环境。
    """

    def __init__(self, small_blind: int = 1, big_blind: int = 2):
        self.players: List[Player] = []
        self.community_cards: List[Card] = []
        self.pot: int = 0
        self.side_pots: List[Dict] = []
        self.current_bet: int = 0
        self.dealer_position: int = -1
        self.small_blind: int = small_blind
        self.big_blind: int = big_blind
        self.deck: Deck = Deck()

    def add_player(self, name: str, chips: int) -> Player:
        position = len(self.players)
        player = Player(name, chips, position)
        self.players.append(player)
        return player

    def remove_player(self, player: Player):
        if player in self.players:
            self.players.remove(player)
            for i, p in enumerate(self.players):
                p.position = i

            if self.players:
                self.dealer_position %= len(self.players)
            else:
                self.dealer_position = -1

    def deal_hole_cards(self):
        self.deck.shuffle()
        for _ in range(2):
            for player in self.players:
                if player.is_active and player.chips >= 0:
                    cards = self.deck.deal(1)
                    if cards:
                        player.add_cards(cards)

    def deal_community_cards(self, count: int):
        cards = self.deck.deal(count)
        self.community_cards.extend(cards)

    def deal_flop(self):
        self.deal_community_cards(3)

    def deal_turn(self):
        self.deal_community_cards(1)

    def deal_river(self):
        self.deal_community_cards(1)

    def _active_indices(self, require_in_hand: bool = False) -> List[int]:
        indices = []
        for idx, p in enumerate(self.players):
            if p.chips <= 0:
                continue
            if require_in_hand and not p.is_active:
                continue
            indices.append(idx)
        return indices

    def _next_active_index(self, start_idx: int, active_indices: List[int]) -> Optional[int]:
        if not active_indices:
            return None

        n = len(self.players)
        idx = start_idx
        for _ in range(n):
            idx = (idx + 1) % n
            if idx in active_indices:
                return idx
        return None

    def _prev_active_index(self, start_idx: int, active_indices: List[int]) -> Optional[int]:
        if not active_indices:
            return None

        n = len(self.players)
        idx = start_idx
        for _ in range(n):
            idx = (idx - 1 + n) % n
            if idx in active_indices:
                return idx
        return None

    def rotate_dealer(self):
        active_indices = self._active_indices(require_in_hand=False)
        if not active_indices:
            self.dealer_position = -1
            return

        if self.dealer_position not in active_indices:
            self.dealer_position = active_indices[0]
            return

        next_idx = self._next_active_index(self.dealer_position, active_indices)
        if next_idx is not None:
            self.dealer_position = next_idx

    def get_blinds_positions(self) -> Tuple[int, int]:
        active_indices = self._active_indices(require_in_hand=False)
        num_players = len(active_indices)

        if num_players < 2:
            return -1, -1

        # 命运牌效果：永久大盲注
        forced_bb = [idx for idx in active_indices if self.players[idx].is_permanent_big_blind]
        if forced_bb:
            bb_pos = forced_bb[0]
            if num_players == 2:
                sb_pos = active_indices[0] if active_indices[1] == bb_pos else active_indices[1]
            else:
                sb_pos = self._prev_active_index(bb_pos, active_indices)
            return sb_pos, bb_pos

        if self.dealer_position not in active_indices:
            self.dealer_position = active_indices[0]

        if num_players == 2:
            sb_pos = self.dealer_position
            bb_pos = self._next_active_index(sb_pos, active_indices)
        else:
            sb_pos = self._next_active_index(self.dealer_position, active_indices)
            bb_pos = self._next_active_index(sb_pos, active_indices) if sb_pos is not None else None

        return sb_pos if sb_pos is not None else -1, bb_pos if bb_pos is not None else -1

    def get_player_order(self, preflop: bool = False) -> List[Player]:
        acting_indices = self._active_indices(require_in_hand=True)
        if not acting_indices:
            return []

        # 排除无法行动的全押玩家
        acting_indices = [idx for idx in acting_indices if not self.players[idx].is_all_in]
        if not acting_indices:
            return []

        if preflop:
            sb_pos, bb_pos = self.get_blinds_positions()
            if len(acting_indices) == 2:
                first_idx = sb_pos if sb_pos in acting_indices else acting_indices[0]
            else:
                first_idx = self._next_active_index(bb_pos, acting_indices) if bb_pos != -1 else acting_indices[0]
        else:
            first_idx = self._next_active_index(self.dealer_position, acting_indices)

        if first_idx is None:
            first_idx = acting_indices[0]

        ordered = []
        idx = first_idx
        while True:
            if idx in acting_indices:
                ordered.append(self.players[idx])
            idx = (idx + 1) % len(self.players)
            if idx == first_idx:
                break
        return ordered

    def post_blinds(self) -> int:
        active_indices = self._active_indices(require_in_hand=False)
        if len(active_indices) < 2:
            return 0

        sb_pos, bb_pos = self.get_blinds_positions()
        total_blinds = 0

        if 0 <= sb_pos < len(self.players):
            sb_player = self.players[sb_pos]
            sb_amount = sb_player.post_small_blind(self.small_blind)
            total_blinds += sb_amount
            self.current_bet = max(self.current_bet, sb_player.current_bet)

        if 0 <= bb_pos < len(self.players):
            bb_player = self.players[bb_pos]
            bb_amount = bb_player.post_big_blind(self.big_blind)
            total_blinds += bb_amount
            self.current_bet = max(self.current_bet, bb_player.current_bet)

        return total_blinds

    def collect_bets(self) -> int:
        total_collected = 0
        for player in self.players:
            if player.current_bet > 0:
                waived = min(player.current_bet, max(0, getattr(player, "waived_current_bet", 0)))
                total_collected += max(0, player.current_bet - waived)
                player.current_bet = 0
                player.waived_current_bet = 0

        self.pot += total_collected
        self.current_bet = 0
        return total_collected

    def calculate_side_pots(self) -> List[Dict]:
        """
        基于整手累计下注(total_bet)计算主池/边池。
        返回结构：
        [{
            'amount': int,
            'eligible_players': List[Player]
        }]
        """
        contributors = {p: p.total_bet for p in self.players if p.total_bet > 0}
        if not contributors:
            self.side_pots = []
            return []

        levels = sorted(set(contributors.values()))
        pots: List[Dict] = []
        prev = 0
        for level in levels:
            participants = [p for p, bet in contributors.items() if bet >= level]
            amount = (level - prev) * len(participants)
            if amount > 0:
                eligible = [p for p in participants if p.is_active]
                if eligible:
                    pots.append({
                        "amount": amount,
                        "eligible_players": eligible
                    })
            prev = level

        self.side_pots = pots
        return pots

    # 兼容旧调用名
    def _calculate_side_pots(self):
        return self.calculate_side_pots()

    def reset_round(self):
        self.community_cards = []
        self.pot = 0
        self.side_pots = []
        self.current_bet = 0
        self.deck = Deck()

        for player in self.players:
            player.reset_hand()

        self.rotate_dealer()

    def __str__(self) -> str:
        players_str = "\n".join(str(p) for p in self.players)
        community_str = ", ".join(str(card) for card in self.community_cards)

        return (
            f"牌桌信息:\n"
            f"玩家: \n{players_str}\n"
            f"公共牌: {community_str}\n"
            f"主池: {self.pot}\n"
            f"边池数: {len(self.side_pots)}\n"
            f"当前最高下注: {self.current_bet}\n"
            f"庄家位置: {self.dealer_position}\n"
            f"小盲/大盲: {self.small_blind}/{self.big_blind}"
        )
