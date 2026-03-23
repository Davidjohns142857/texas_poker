"""
定义玩家（Player）类，表示德州扑克游戏中的一个玩家。
"""
from typing import List, Optional, Tuple, Any, Dict

from .hand import Hand
from .card import Card


class Player:
    """
    玩家类，表示德州扑克游戏中的一个玩家。
    
    属性:
        name: 玩家姓名
        chips: 玩家筹码数量
        hand: 玩家的手牌
        is_active: 玩家是否仍在当前牌局中活跃
        current_bet: 当前轮次中已下注的筹码数
        total_bet: 当前牌局累计下注总额（用于边池结算）
        is_all_in: 玩家是否全押
        position: 玩家在桌子上的位置
        character: 玩家选择的JoJo角色
        skill: 玩家角色的技能
        stand: 玩家拥有的替身
        active_rewards: 玩家的活跃奖励效果
        is_permanent_big_blind: 是否永久处于大盲注位
    """
    
    def __init__(self, name: str, chips: int, position: int):
        """
        初始化一个玩家。

        参数:
            name: 玩家姓名
            chips: 初始筹码数量
            position: 玩家在桌子上的位置
        """
        self.name = name
        self.chips = chips
        self.hand = Hand()
        self.is_active = True
        self.current_bet = 0
        self.total_bet = 0
        self.waived_current_bet = 0  # 技能等效果产生的“视为已跟注但不入池”额度
        self.is_all_in = False
        self.position = position

        # JoJo主题相关属性
        self.character = None  # 玩家的角色
        self.skill = None  # 玩家的技能
        self.stand = None  # 玩家的替身
        self.active_rewards = []  # 玩家的活跃奖励效果
        self.is_permanent_big_blind = False  # 是否永久处于大盲注位
        self.is_skill_suppressed = False  # 本局是否被封禁技能（如普奇技能）

        # 任务追踪变量 - 每个玩家独立追踪，在每次操作后更新
        # 这些变量与筹码数量同步，在每个小操作后实时更新
        self.task_chip_gain_count = 0  # 筹码获得次数（用于"世界"和"白金之星"任务）
        self.task_fold_count = 0  # 弃牌次数（用于"天堂制造"任务）
        self.task_locks = {}  # 任务锁定状态 {task_id: is_locked}

        # 替身奖励使用记录 - 每轮重置
        self.reward_uses_this_round = {}  # {reward_type: times_used}
    
    def set_character(self, character: 'Character') -> None:
        """
        设置玩家角色。
        
        参数:
            character: 角色对象
        """
        self.character = character
    
    def set_skill(self, skill: 'Skill') -> None:
        """
        设置玩家技能。
        
        参数:
            skill: 技能对象
        """
        self.skill = skill
    
    def set_stand(self, stand: 'Stand') -> None:
        """
        设置玩家替身。
        
        参数:
            stand: 替身对象
        """
        self.stand = stand
        if stand:
            stand.assign_to_player(self)
    
    def can_use_skill(self, game_state: 'GameState') -> bool:
        """
        判断玩家是否可以使用技能。
        
        参数:
            game_state: 当前游戏状态
            
        返回:
            是否可以使用技能
        """
        if not self.skill:
            return False
        return self.skill.can_activate(game_state, self)
    
    def use_skill(self, game_state: 'GameState') -> Dict[str, Any]:
        """
        使用技能。
        
        参数:
            game_state: 当前游戏状态
            
        返回:
            技能使用结果
        """
        if not self.skill or not self.can_use_skill(game_state):
            return {"success": False, "message": "无法使用技能"}
        return self.skill.activate(game_state, self)
    
    def reset_hand(self):
        """
        重置玩家的手牌，通常在每轮游戏开始时调用。
        """
        self.hand.clear()
        self.is_active = True
        self.current_bet = 0
        self.total_bet = 0
        self.waived_current_bet = 0
        self.is_all_in = False

        # 重置技能状态
        if self.skill:
            self.skill.reset_for_new_round()

        # 重置替身奖励使用记录（每轮限一次）
        self.reward_uses_this_round = {}
        self.is_skill_suppressed = False
    
    def add_cards(self, cards: List[Card]):
        """
        向玩家的手牌添加卡牌。
        
        参数:
            cards: 要添加的卡牌列表
        """
        self.hand.add_cards(cards)
    
    def post_small_blind(self, amount: int) -> int:
        """
        玩家下小盲注。
        
        参数:
            amount: 小盲注金额
            
        返回:
            实际下注金额（考虑到玩家可能没有足够的筹码）
        """
        return self._place_bet(amount)
    
    def post_big_blind(self, amount: int) -> int:
        """
        玩家下大盲注。
        
        参数:
            amount: 大盲注金额
            
        返回:
            实际下注金额（考虑到玩家可能没有足够的筹码）
        """
        return self._place_bet(amount)
    
    def _place_bet(self, amount: int) -> int:
        """
        内部方法，用于处理下注操作。
        
        参数:
            amount: 下注金额
            
        返回:
            实际下注金额
        """
        if amount <= 0:
            return 0

        if amount >= self.chips:
            amount = self.chips
            self.is_all_in = True
        
        self.chips -= amount
        self.current_bet += amount
        self.total_bet += amount
        return amount

    def gain_chips(self, amount: int, count_as_task_event: bool = True) -> int:
        """
        增加玩家筹码。

        参数:
            amount: 增加数量
            count_as_task_event: 是否计入任务“获得筹码次数”

        返回:
            实际增加数量
        """
        if amount <= 0:
            return 0

        self.chips += amount
        if count_as_task_event:
            self._increment_task_chip_gain_count()
        return amount

    def lose_chips(self, amount: int) -> int:
        """
        扣除玩家筹码（不会扣成负数）。

        参数:
            amount: 扣除数量

        返回:
            实际扣除数量
        """
        if amount <= 0:
            return 0

        loss = min(self.chips, amount)
        self.chips -= loss
        return loss

    def refund_bet(self, amount: int) -> int:
        """
        从当前下注中退回筹码给玩家（用于特殊技能/效果）。

        参数:
            amount: 期望退回数量

        返回:
            实际退回数量
        """
        if amount <= 0:
            return 0

        refund = min(amount, self.current_bet)
        self.current_bet -= refund
        self.total_bet = max(0, self.total_bet - refund)
        self.chips += refund
        return refund
    
    def fold(self):
        """
        玩家弃牌。
        """
        self.is_active = False
        # 更新任务追踪：弃牌次数 +1
        self._increment_task_fold_count()
    
    def call(self, table_bet: int) -> int:
        """
        玩家跟注。
        
        参数:
            table_bet: 当前桌面上的最高下注额
            
        返回:
            实际下注金额
        """
        call_amount = table_bet - self.current_bet
        return self._place_bet(call_amount)
    
    def raise_bet(self, table_bet: int, raise_by: int) -> int:
        """
        玩家加注。
        
        参数:
            table_bet: 当前桌面上的最高下注额
            raise_by: 要加注的额外金额
            
        返回:
            实际下注金额
        """
        total_amount = table_bet - self.current_bet + raise_by
        return self._place_bet(total_amount)
    
    def check(self) -> bool:
        """
        玩家过牌。
        
        返回:
            是否可以过牌（当前下注等于桌面最高下注时）
        """
        return True  # 实际判断逻辑将在Table类中实现
    
    def receive_award(self, amount: int):
        """
        玩家获得奖金。

        参数:
            amount: 获得的奖金金额
        """
        self.gain_chips(amount, count_as_task_event=True)
    
    def take_action(self, action: str, amount: int = 0, table_bet: int = 0) -> Tuple[str, int]:
        """
        玩家根据给定的动作采取行动。
        
        参数:
            action: 动作类型，可以是 'fold', 'check', 'call', 'raise', 'all-in'
            amount: 涉及的筹码数量（如果适用）
            table_bet: 当前桌面的最高下注额
            
        返回:
            (动作类型, 实际下注金额)
        """
        if not self.is_active:
            return ('inactive', 0)
        
        if self.is_all_in:
            return ('all-in', 0)
        
        if action == 'fold':
            self.fold()
            return ('fold', 0)
        
        elif action == 'check':
            if self.check():
                return ('check', 0)
            else:
                return ('invalid', 0)
        
        elif action == 'call':
            call_amount = self.call(table_bet)
            if self.is_all_in:
                return ('all-in', call_amount)
            return ('call', call_amount)
        
        elif action == 'raise':
            raise_amount = self.raise_bet(table_bet, amount)
            if self.is_all_in:
                return ('all-in', raise_amount)
            return ('raise', raise_amount)
        
        elif action == 'all-in':
            all_in_amount = self._place_bet(self.chips)
            return ('all-in', all_in_amount)
        
        return ('invalid', 0)
    
    def __str__(self) -> str:
        """
        返回玩家的字符串表示。
        """
        status = "在局" if self.is_active else "弃牌"
        all_in = " (全押)" if self.is_all_in else ""
        character_info = f", 角色: {self.character.name}" if self.character else ""
        return f"{self.name}: 筹码 {self.chips}, 已下注 {self.current_bet}, {status}{all_in}, 手牌: {self.hand}{character_info}"
    
    def __repr__(self) -> str:
        """
        返回玩家的详细表示，用于调试。
        """
        return f"Player(name='{self.name}', chips={self.chips}, position={self.position}, active={self.is_active}, current_bet={self.current_bet}, all_in={self.is_all_in})"

    # ========== 任务追踪方法 ==========
    # 这些方法在每个小操作后更新玩家的任务进度变量
    # 与筹码数量同步，确保任务进度实时准确

    def _increment_task_chip_gain_count(self):
        """
        增加筹码获得次数计数器（用于"世界"和"白金之星"任务）。
        在以下情况调用：
        - receive_award() 获得底池奖金
        - 技能获得筹码
        - 命运牌获得筹码
        """
        if not self.task_locks.get('the_world', False) and not self.task_locks.get('star_platinum', False):
            self.task_chip_gain_count += 1

    def _increment_task_fold_count(self):
        """
        增加弃牌次数计数器（用于"天堂制造"任务）。
        在 fold() 方法中调用。
        """
        if not self.task_locks.get('made_in_heaven', False):
            self.task_fold_count += 1

    def lock_task(self, task_id: str):
        """
        锁定任务，防止该玩家继续为该任务累积进度。
        当其他玩家完成任务时调用。

        参数:
            task_id: 任务ID（例如 'the_world', 'star_platinum', 'made_in_heaven'）
        """
        self.task_locks[task_id] = True

    def get_task_progress(self, task_id: str) -> int:
        """
        获取指定任务的当前进度。

        参数:
            task_id: 任务ID

        返回:
            任务进度值
        """
        if task_id in ['the_world', 'star_platinum']:
            return self.task_chip_gain_count if not self.task_locks.get(task_id, False) else 0
        elif task_id == 'made_in_heaven':
            return self.task_fold_count if not self.task_locks.get(task_id, False) else 0
        return 0

    def can_use_reward(self, reward_type: str, max_uses: int = 1) -> bool:
        """
        检查玩家是否可以使用指定的替身奖励。

        参数:
            reward_type: 奖励类型（例如 'extra_betting_round', 'disable_raise', 'replace_hole_cards'）
            max_uses: 本轮最大使用次数（默认1）

        返回:
            是否可以使用
        """
        used_count = self.reward_uses_this_round.get(reward_type, 0)
        return used_count < max_uses

    def use_reward(self, reward_type: str):
        """
        标记替身奖励已使用一次。

        参数:
            reward_type: 奖励类型
        """
        current_count = self.reward_uses_this_round.get(reward_type, 0)
        self.reward_uses_this_round[reward_type] = current_count + 1 
