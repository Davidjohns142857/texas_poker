"""
定义牌桌（Table）类，表示德州扑克游戏中的牌桌环境。
"""
from typing import List, Dict, Optional, Tuple
import random

from .player import Player
from .card import Card
from .deck import Deck


class Table:
    """
    牌桌类，表示德州扑克游戏中的牌桌环境。
    
    属性:
        players: 玩家列表
        community_cards: 公共牌（翻牌、转牌、河牌）
        pot: 主彩池
        side_pots: 边池列表，当有玩家全押时使用
        current_bet: 当前轮次的最高下注额
        dealer_position: 庄家位置
        small_blind: 小盲注金额
        big_blind: 大盲注金额
        deck: 牌组
    """
    
    def __init__(self, small_blind: int = 1, big_blind: int = 2):
        """
        初始化一个牌桌。
        
        参数:
            small_blind: 小盲注金额
            big_blind: 大盲注金额
        """
        self.players: List[Player] = []
        self.community_cards: List[Card] = []
        self.pot: int = 0
        self.side_pots: List[Dict] = []
        self.current_bet: int = 0
        self.dealer_position: int = -1  # 第一轮会递增为0
        self.small_blind: int = small_blind
        self.big_blind: int = big_blind
        self.deck: Deck = Deck()
    
    def add_player(self, name: str, chips: int) -> Player:
        """
        向牌桌添加一个玩家。
        
        参数:
            name: 玩家姓名
            chips: 玩家初始筹码
            
        返回:
            添加的玩家对象
        """
        position = len(self.players)
        player = Player(name, chips, position)
        self.players.append(player)
        return player
    
    def remove_player(self, player: Player):
        """
        从牌桌移除一个玩家。
        
        参数:
            player: 要移除的玩家对象
        """
        if player in self.players:
            self.players.remove(player)
            # 更新剩余玩家的位置
            for i, p in enumerate(self.players):
                p.position = i
    
    def deal_hole_cards(self):
        """
        向所有玩家发放底牌（每人两张）。
        """
        self.deck.shuffle()
        for _ in range(2):  # 每人两张牌
            for player in self.players:
                if player.is_active:
                    cards = self.deck.deal(1)  # deal() returns a list
                    if cards:
                        player.add_cards(cards)
    
    def deal_community_cards(self, count: int):
        """
        发放指定数量的公共牌。

        参数:
            count: 要发放的公共牌数量
        """
        cards = self.deck.deal(count)  # deal() returns a list of cards
        self.community_cards.extend(cards)
    
    def deal_flop(self):
        """
        发放翻牌（3张公共牌）。
        """
        self.deal_community_cards(3)
    
    def deal_turn(self):
        """
        发放转牌（1张公共牌）。
        """
        self.deal_community_cards(1)
    
    def deal_river(self):
        """
        发放河牌（1张公共牌）。
        """
        self.deal_community_cards(1)
    
    def rotate_dealer(self):
        """
        轮换庄家位置。
        """
        active_players = [p for p in self.players if p.chips > 0]
        if not active_players:
            return
        
        self.dealer_position = (self.dealer_position + 1) % len(active_players)
    
    def get_player_order(self) -> List[Player]:
        """
        确定当前轮次的玩家行动顺序。
        
        返回:
            按照行动顺序排列的玩家列表
        """
        active_players = [p for p in self.players if p.is_active and p.chips > 0]
        if not active_players:
            return []
        
        # 预翻牌阶段，小盲注和大盲注之后的玩家先行动
        dealer_idx = self.dealer_position
        
        # 创建一个从庄家位置开始的有序玩家列表
        ordered_players = active_players[dealer_idx:] + active_players[:dealer_idx]
        
        return ordered_players
    
    def get_blinds_positions(self) -> Tuple[int, int]:
        """
        获取小盲注和大盲注的位置。
        
        返回:
            (小盲注位置, 大盲注位置)
        """
        active_players = [p for p in self.players if p.chips > 0]
        num_players = len(active_players)
        
        if num_players < 2:
            return (-1, -1)
        
        if num_players == 2:  # 只有两个玩家时，庄家是小盲注
            sb_pos = self.dealer_position
            bb_pos = (self.dealer_position + 1) % num_players
        else:  # 三个或更多玩家时，庄家后一位是小盲注
            sb_pos = (self.dealer_position + 1) % num_players
            bb_pos = (self.dealer_position + 2) % num_players
        
        return (sb_pos, bb_pos)
    
    def post_blinds(self) -> int:
        """
        收取小盲注和大盲注。

        注意：盲注会添加到玩家的current_bet中，但不会直接添加到底池。
        collect_bets()会在第一轮下注后收集这些筹码到底池。
        这样可以保持筹码守恒：筹码从玩家筹码 -> 玩家当前下注 -> 底池

        返回:
            收取的盲注总额
        """
        active_players = [p for p in self.players if p.chips > 0]
        if len(active_players) < 2:
            return 0

        sb_pos, bb_pos = self.get_blinds_positions()

        total_blinds = 0

        # 收取小盲注
        if 0 <= sb_pos < len(active_players):
            sb_player = active_players[sb_pos]
            sb_amount = sb_player.post_small_blind(self.small_blind)
            total_blinds += sb_amount
            self.current_bet = sb_amount

        # 收取大盲注
        if 0 <= bb_pos < len(active_players):
            bb_player = active_players[bb_pos]
            bb_amount = bb_player.post_big_blind(self.big_blind)
            total_blinds += bb_amount
            self.current_bet = bb_amount

        # 不要在这里添加到底池 - 盲注已经在玩家的current_bet中
        # collect_bets()会在第一轮下注前收集这些筹码到底池
        return total_blinds
    
    def collect_bets(self) -> int:
        """
        收集所有玩家的下注到彩池中。
        
        返回:
            收集的下注总额
        """
        total_collected = 0
        
        # 先计算是否需要边池
        all_in_players = [p for p in self.players if p.is_all_in]
        if all_in_players:
            self._calculate_side_pots()
        
        # 收集当前下注
        for player in self.players:
            if player.current_bet > 0:
                total_collected += player.current_bet
                player.current_bet = 0
        
        self.pot += total_collected
        self.current_bet = 0
        
        return total_collected
    
    def _calculate_side_pots(self):
        """
        计算边池。当有玩家全押时，需要创建边池。
        """
        active_players = [p for p in self.players if p.is_active or p.is_all_in]
        if not active_players:
            return
        
        # 按照当前下注额从小到大排序
        all_in_players = sorted([p for p in active_players if p.is_all_in], 
                               key=lambda p: p.current_bet)
        
        if not all_in_players:
            return
        
        # 创建边池
        self.side_pots = []
        prev_bet = 0
        
        for all_in_player in all_in_players:
            current_pot = {
                'amount': 0,
                'eligible_players': [p for p in active_players if p.current_bet >= all_in_player.current_bet]
            }
            
            # 计算这个边池的金额
            for player in active_players:
                contribution = min(all_in_player.current_bet, player.current_bet) - prev_bet
                if contribution > 0:
                    current_pot['amount'] += contribution
                    player.current_bet -= contribution
            
            self.side_pots.append(current_pot)
            prev_bet = all_in_player.current_bet
        
        # 主池包含剩余的下注
        main_pot = {
            'amount': sum(p.current_bet for p in active_players),
            'eligible_players': [p for p in active_players if p.current_bet > 0]
        }
        
        if main_pot['amount'] > 0:
            self.side_pots.append(main_pot)
    
    def award_pot(self, winners: List[Player]):
        """
        向获胜者分发彩池。
        
        参数:
            winners: 获胜者列表
        """
        if not winners:
            return
        
        # 如果有边池，先分发边池
        if self.side_pots:
            for side_pot in self.side_pots:
                eligible_winners = [w for w in winners if w in side_pot['eligible_players']]
                if eligible_winners:
                    amount_per_winner = side_pot['amount'] // len(eligible_winners)
                    for winner in eligible_winners:
                        winner.receive_award(amount_per_winner)
        else:
            # 没有边池，直接分主池
            amount_per_winner = self.pot // len(winners)
            for winner in winners:
                winner.receive_award(amount_per_winner)
        
        # 重置彩池
        self.pot = 0
        self.side_pots = []
    
    def reset_round(self):
        """
        重置牌桌，准备开始新的一轮。
        """
        # 清空公共牌
        self.community_cards = []
        
        # 重置彩池和下注
        self.pot = 0
        self.side_pots = []
        self.current_bet = 0
        
        # 重置牌组
        self.deck = Deck()
        
        # 重置玩家手牌和状态
        for player in self.players:
            player.reset_hand()
        
        # 轮换庄家位置
        self.rotate_dealer()
    
    def __str__(self) -> str:
        """
        返回牌桌的字符串表示。
        """
        players_str = "\n".join(str(p) for p in self.players)
        community_str = ", ".join(str(card) for card in self.community_cards)
        
        return (f"牌桌信息:\n"
                f"玩家: \n{players_str}\n"
                f"公共牌: {community_str}\n"
                f"主池: {self.pot}\n"
                f"边池数: {len(self.side_pots)}\n"
                f"当前最高下注: {self.current_bet}\n"
                f"庄家位置: {self.dealer_position}\n"
                f"小盲/大盲: {self.small_blind}/{self.big_blind}") 