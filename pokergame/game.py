"""
定义游戏（Game）类，实现德州扑克游戏的核心逻辑。
"""
from typing import List, Dict, Optional, Tuple, Any
import random

from .player import Player
from .table import Table
from .deck import Deck
from .evaluator import Evaluator
from .simple_evaluator import SimpleEvaluator

# 导入JoJo相关特性
from jojo_features.character import Character
from jojo_features.skill import Skill, TriggerPoint, create_skill
from jojo_features.stand import Stand
from jojo_features.game_state import GameState
from jojo_features.destiny import DestinyCardManager
from jojo_features.task import TaskManager


class Game:
    """
    游戏类，负责管理德州扑克游戏的主要流程，整合Player、Table和Evaluator。
    
    属性:
        table: 牌桌对象
        max_rounds: 最大游戏轮数
        current_round: 当前游戏轮数
        game_state: 游戏状态，用于技能系统
        characters: 可用角色列表
        stands: 可用替身列表
        destiny_manager: 命运牌管理器
        task_manager: 任务管理器
    """
    
    def __init__(self, player_names: List[str], initial_chips: int = 1000,
                 small_blind: int = 5, big_blind: int = 10, max_rounds: int = 100,
                 characters: List[Character] = None, stands: List[Stand] = None):
        """
        初始化一个游戏实例。
        
        参数:
            player_names: 玩家名称列表
            initial_chips: 每位玩家的初始筹码数量
            small_blind: 小盲注金额
            big_blind: 大盲注金额
            max_rounds: 最大游戏轮数
            characters: 可用角色列表，如果为None则不使用角色系统
            stands: 可用替身列表，如果为None则不使用替身系统
        """
        self.table = Table(small_blind=small_blind, big_blind=big_blind)
        self.max_rounds = max_rounds
        self.current_round = 0
        self.game_state = GameState()
        self.characters = characters or []
        self.stands = stands or []
        
        # 初始化命运牌管理器和任务管理器
        self.destiny_manager = DestinyCardManager()
        self.task_manager = TaskManager(stands)
        
        # 初始化任务
        if stands:
            self.task_manager.initialize_tasks(stands, 3)
        
        # 添加玩家到牌桌
        for name in player_names:
            self.table.add_player(name, initial_chips)
    
    def assign_characters(self, assignments: Dict[str, str] = None):
        """
        为玩家分配角色和技能。
        
        参数:
            assignments: 玩家名称到角色名称的映射字典，如果为None则随机分配
        """
        if not self.characters:
            print("没有可用角色，跳过分配")
            return
            
        # 如果没有指定分配，则随机分配
        if assignments is None:
            available_characters = self.characters.copy()
            random.shuffle(available_characters)
            assignments = {}
            for i, player in enumerate(self.table.players):
                if i < len(available_characters):
                    assignments[player.name] = available_characters[i].name
        
        # 为玩家分配角色和技能
        for player in self.table.players:
            if player.name in assignments:
                character_name = assignments[player.name]
                # 查找匹配的角色
                character = next((c for c in self.characters if c.name == character_name), None)
                if character:
                    player.set_character(character)
                    # 创建并分配对应的技能
                    skill = create_skill(character.skill_name)
                    if skill:
                        player.set_skill(skill)
                    print(f"为 {player.name} 分配角色: {character.name}，技能: {character.skill_name}")
    
    def assign_stands(self, assignments: Dict[str, str] = None):
        """
        为玩家分配替身。
        
        参数:
            assignments: 玩家名称到替身名称的映射字典，如果为None则随机分配
        """
        if not self.stands:
            print("没有可用替身，跳过分配")
            return
            
        # 如果没有指定分配，则随机分配
        if assignments is None:
            available_stands = self.stands.copy()
            random.shuffle(available_stands)
            assignments = {}
            for i, player in enumerate(self.table.players):
                if i < len(available_stands):
                    assignments[player.name] = available_stands[i].name
        
        # 为玩家分配替身
        for player in self.table.players:
            if player.name in assignments:
                stand_name = assignments[player.name]
                # 查找匹配的替身
                stand = next((s for s in self.stands if s.name == stand_name), None)
                if stand:
                    player.set_stand(stand)
                    print(f"为 {player.name} 分配替身: {stand.name}")
    
    def play_game(self) -> Player:
        """
        进行完整的游戏，直到只剩一名玩家或达到最大轮数。
        
        返回:
            获胜者（剩余唯一的玩家或筹码最多的玩家）
        """
        # 游戏主循环
        while self.current_round < self.max_rounds:
            self.current_round += 1
            print(f"\n开始第 {self.current_round} 轮游戏:")
            
            # 更新游戏状态
            self.game_state.current_round = self.current_round
            
            # 玩家少于2人时游戏结束
            active_players = [p for p in self.table.players if p.chips > 0]
            if len(active_players) < 2:
                break
            
            # 进行一轮游戏
            self.play_round()
            
            # 移除破产玩家
            self._remove_bankrupt_players()
        
        # 确定最终获胜者（筹码最多的玩家）
        return self._determine_winner()
    
    def play_round(self):
        """
        进行一轮完整的德州扑克牌局。
        """
        # 1. 重置牌桌和玩家状态
        self.table.reset_round()
        
        # 2. 触发回合开始技能
        self._trigger_skills(TriggerPoint.ROUND_START)
        
        # 3. 收取盲注
        self.table.post_blinds()
        
        # 4. 发底牌
        self.table.deal_hole_cards()
        
        # 更新游戏状态
        self.game_state.update_from_game(self)
        
        # 打印当前状态
        print("\n发底牌后:")
        print(self.table)
        
        # 5. 触发翻牌前技能
        self._trigger_skills(TriggerPoint.BEFORE_FLOP)
        
        # 6. 第一轮下注（预翻牌阶段）
        print("\n预翻牌阶段下注:")
        self._trigger_skills(TriggerPoint.BEFORE_BETTING)
        active_players = self._run_betting_round()
        self._trigger_skills(TriggerPoint.AFTER_BETTING)
        
        if len(active_players) <= 1:
            self._handle_early_showdown(active_players)
            return
        
        # 7. 发翻牌（3张公共牌）
        self.table.deal_flop()
        
        # 更新游戏状态
        self.game_state.update_from_game(self)
        self.game_state.current_stage = "flop"
        
        # 检查命运牌
        for card in self.table.community_cards[-3:]:
            self._check_destiny_card(card)
        
        # 触发翻牌后技能
        self._trigger_skills(TriggerPoint.AFTER_FLOP)
        self._trigger_skills(TriggerPoint.AFTER_CARD_REVEALED)
        
        print("\n发翻牌后:")
        print(f"公共牌: {' '.join(str(card) for card in self.table.community_cards)}")
        
        # 8. 第二轮下注（翻牌阶段）
        print("\n翻牌阶段下注:")
        self._trigger_skills(TriggerPoint.BEFORE_BETTING)
        active_players = self._run_betting_round()
        self._trigger_skills(TriggerPoint.AFTER_BETTING)
        
        if len(active_players) <= 1:
            self._handle_early_showdown(active_players)
            return
        
        # 9. 发转牌（第4张公共牌）
        self.table.deal_turn()
        
        # 更新游戏状态
        self.game_state.update_from_game(self)
        self.game_state.current_stage = "turn"
        
        # 检查命运牌
        self._check_destiny_card(self.table.community_cards[-1])
        
        # 触发转牌后技能
        self._trigger_skills(TriggerPoint.AFTER_TURN)
        self._trigger_skills(TriggerPoint.AFTER_CARD_REVEALED)
        
        print("\n发转牌后:")
        print(f"公共牌: {' '.join(str(card) for card in self.table.community_cards)}")
        
        # 10. 第三轮下注（转牌阶段）
        print("\n转牌阶段下注:")
        self._trigger_skills(TriggerPoint.BEFORE_BETTING)
        active_players = self._run_betting_round()
        self._trigger_skills(TriggerPoint.AFTER_BETTING)
        
        if len(active_players) <= 1:
            self._handle_early_showdown(active_players)
            return
        
        # 11. 发河牌（第5张公共牌）
        self.table.deal_river()
        
        # 更新游戏状态
        self.game_state.update_from_game(self)
        self.game_state.current_stage = "river"
        
        # 检查命运牌
        self._check_destiny_card(self.table.community_cards[-1])
        
        # 触发河牌后技能
        self._trigger_skills(TriggerPoint.AFTER_RIVER)
        self._trigger_skills(TriggerPoint.AFTER_CARD_REVEALED)
        
        print("\n发河牌后:")
        print(f"公共牌: {' '.join(str(card) for card in self.table.community_cards)}")
        
        # 12. 第四轮下注（河牌阶段）
        print("\n河牌阶段下注:")
        self._trigger_skills(TriggerPoint.BEFORE_BETTING)
        active_players = self._run_betting_round()
        self._trigger_skills(TriggerPoint.AFTER_BETTING)
        
        if len(active_players) <= 1:
            self._handle_early_showdown(active_players)
            return
        
        # 13. 触发摊牌前技能
        self._trigger_skills(TriggerPoint.BEFORE_SHOWDOWN)
        
        # 14. 摊牌和比牌
        self._showdown()
    
    def _trigger_skills(self, trigger_point: TriggerPoint):
        """
        触发指定触发点的所有技能。

        参数:
            trigger_point: 技能触发点
        """
        # 更新游戏状态中的触发点
        self.game_state.set_trigger(trigger_point)

        # 记录触发事件
        self.game_state.record_event("trigger", {
            "trigger_point": trigger_point.name
        })

        # 检查每个玩家的技能是否可以触发
        for player in self.table.players:
            if player.skill and player.skill.trigger_point == trigger_point:
                if player.can_use_skill(self.game_state):
                    result = player.use_skill(self.game_state)
                    print(result.get("message", ""))

                    # 跟踪筹码创造/销毁（JoJo特色规则）
                    if "chips_created" in result:
                        # 技能创造了新筹码
                        if not hasattr(self, 'total_chips_created'):
                            self.total_chips_created = 0
                        self.total_chips_created += result["chips_created"]

                    if "chips_destroyed" in result:
                        # 技能销毁了筹码
                        if not hasattr(self, 'total_chips_destroyed'):
                            self.total_chips_destroyed = 0
                        self.total_chips_destroyed += result["chips_destroyed"]

                    # YangoStar技能支付到底池（这个保持不变）
                    if "pot_addition" in result:
                        addition = result["pot_addition"]
                        self.table.pot += addition
    
    def _run_betting_round(self) -> List[Player]:
        """
        进行一轮下注。

        返回:
            下注后仍然活跃的玩家列表
        """
        # 获取玩家行动顺序
        players_to_act = self.table.get_player_order()

        # 如果只有一个活跃玩家，直接返回
        if len(players_to_act) <= 1:
            return players_to_act

        # ========== Star Platinum (白金之星) 奖励：禁止加注 ==========
        # 检查是否有玩家拥有"白金之星"替身并可以使用奖励
        disable_raise = False
        for player in self.table.players:
            if player.stand and player.stand.stand_id == 'star_platinum':
                if player.stand.can_use_reward(player):
                    # 询问玩家是否使用奖励
                    print(f"\n【替身能力】{player.name} 拥有替身【白金之星】")
                    print("奖励：在任意一个下注轮次开始前，可以选择让所有玩家不能加注（但可以弃牌），每局限一次")
                    choice = input("是否使用此奖励？(y/n): ").strip().lower()

                    if choice == 'y':
                        # 标记奖励已使用
                        player.stand.use_reward(player)
                        disable_raise = True
                        print(f"\n【欧拉欧拉】{player.name} 使用了【白金之星】的能力，本轮禁止所有加注！")
                        break  # 只允许一个玩家使用

        # 标记已经行动过的玩家
        acted_players = set()

        # 下注轮循环
        betting_continues = True
        while betting_continues:
            # 检查是否所有活跃玩家都已行动且下注相等
            active_players = [p for p in players_to_act if p.is_active]
            betting_complete = len(acted_players) >= len(active_players)
            
            # 检查是否所有玩家的下注都相等（或已全押）
            if betting_complete:
                betting_complete = all(
                    (p.current_bet == self.table.current_bet) or p.is_all_in
                    for p in active_players
                )
            
            if betting_complete or len(active_players) <= 1:
                betting_continues = False
                break
            
            # 玩家依次行动
            for player in players_to_act:
                # 跳过非活跃或全押玩家
                if not player.is_active or player.is_all_in:
                    continue
                
                # 获取玩家行动（这里使用模拟行动，后续会由真实玩家或AI决策替代）
                action, amount = self._get_simulated_action(player)
                acted_players.add(player)
                
                print(f"{player.name} {action} {amount if amount > 0 else ''}")
                
                # 根据行动类型执行操作
                if action == "fold":
                    player.fold()
                    # 记录弃牌事件，用于技能和替身任务
                    self.game_state.record_event("player_fold", {"player": player.name})
                    # 触发弃牌技能
                    self._trigger_skills(TriggerPoint.PLAYER_FOLD)
                    # 更新任务进度
                    self.task_manager.update_all_tasks("player_fold", {"player": player.name}, self.table.players)
                    # 检查任务完成情况
                    self.task_manager.check_task_completion(player)
                elif action == "check":
                    pass  # 不需要额外操作
                elif action == "call":
                    call_amount = player.call(self.table.current_bet)
                    # 更新任务进度
                    self.task_manager.update_all_tasks("player_call", {"player": player.name, "amount": call_amount}, self.table.players)
                elif action == "raise":
                    # 检查是否被禁止加注（白金之星能力）
                    if disable_raise:
                        print(f"{player.name} 无法加注，【白金之星】已禁止本轮加注！自动跟注。")
                        # 强制改为跟注
                        call_amount = player.call(self.table.current_bet)
                        self.task_manager.update_all_tasks("player_call", {"player": player.name, "amount": call_amount}, self.table.players)
                    else:
                        raise_amount = player.raise_bet(self.table.current_bet, amount)
                        self.table.current_bet = player.current_bet
                        # 更新任务进度
                        self.task_manager.update_all_tasks("player_raise", {"player": player.name, "amount": raise_amount}, self.table.players)
                elif action == "all-in":
                    all_in_amount = player._place_bet(player.chips)
                    self.table.current_bet = max(self.table.current_bet, player.current_bet)
                    # 记录全押事件
                    self.game_state.record_event("player_all_in", {"player": player.name, "amount": all_in_amount})
                    # 触发全押技能
                    self._trigger_skills(TriggerPoint.PLAYER_ALL_IN)
                    # 更新任务进度
                    self.task_manager.update_all_tasks("player_all_in", {"player": player.name, "amount": all_in_amount}, self.table.players)
                    # 检查任务完成情况
                    self.task_manager.check_task_completion(player)
                
                # 重新检查玩家行动顺序，因为可能有人加注
                if action in ["raise", "all-in"]:
                    # 重置已行动集合，只保留当前玩家
                    acted_players = {player}
                
                # 如果只剩一个活跃玩家，结束下注
                active_players = [p for p in players_to_act if p.is_active]
                if len(active_players) <= 1:
                    betting_continues = False
                    break
        
        # 收集下注到底池
        self.table.collect_bets()

        # ========== The World (世界) 奖励：额外下注轮次 ==========
        # 检查是否有玩家拥有"世界"替身并可以使用奖励
        for player in self.table.players:
            if player.stand and player.stand.stand_id == 'the_world':
                if player.stand.can_use_reward(player):
                    # 询问玩家是否使用奖励
                    print(f"\n【替身能力】{player.name} 拥有替身【世界】")
                    print("奖励：在任意一个下注轮次结束后，可以选择进行一个额外的下注轮次，每局限一次")
                    choice = input("是否使用此奖励？(y/n): ").strip().lower()

                    if choice == 'y':
                        # 标记奖励已使用
                        player.stand.use_reward(player)
                        print(f"\n【时间停止】{player.name} 使用了【世界】的能力，触发额外的下注轮次！")

                        # 递归调用，再进行一轮下注
                        self._run_betting_round()
                        break  # 只允许一个玩家使用

        # 返回下注后仍活跃的玩家
        return [p for p in players_to_act if p.is_active]
    
    def _get_simulated_action(self, player: Player) -> Tuple[str, int]:
        """
        获取模拟的玩家行动，供测试使用。
        在实际游戏中，这将由玩家输入或AI决策替代。
        
        参数:
            player: 需要行动的玩家
            
        返回:
            (行动类型, 下注金额)，例如 ("raise", 20)
        """
        # 检查玩家可以执行的操作
        can_check = player.current_bet == self.table.current_bet
        must_call_amount = self.table.current_bet - player.current_bet
        
        # 随机决定操作
        r = random.random()
        
        # 如果可以过牌且不需要跟注
        if can_check:
            if r < 0.7:  # 70%的概率过牌
                return ("check", 0)
            elif r < 0.9:  # 20%的概率加注
                raise_amount = min(
                    random.randint(self.table.big_blind, self.table.big_blind * 4),
                    player.chips
                )
                return ("raise", raise_amount)
            else:  # 10%的概率弃牌（虽然可以过牌）
                return ("fold", 0)
        else:  # 需要跟注
            if r < 0.4:  # 40%的概率跟注
                return ("call", must_call_amount)
            elif r < 0.6:  # 20%的概率加注
                raise_amount = min(
                    must_call_amount + random.randint(
                        self.table.big_blind,
                        self.table.big_blind * 4
                    ),
                    player.chips
                )
                return ("raise", raise_amount)
            else:  # 40%的概率弃牌
                return ("fold", 0)
    
    def _handle_early_showdown(self, active_players: List[Player]):
        """
        处理提前结束的牌局（只剩一个或没有活跃玩家）。
        
        参数:
            active_players: 活跃玩家列表
        """
        if len(active_players) == 1:
            winner = active_players[0]
            winner.receive_award(self.table.pot)
            print(f"\n{winner.name} 赢得了 {self.table.pot} 筹码（其他玩家都弃牌）")
            
            # 更新任务进度
            self.task_manager.update_all_tasks("player_win", {
                "player": winner.name,
                "amount": self.table.pot,
                "type": "early_win"
            }, self.table.players)
            
            # 检查任务完成情况
            self.task_manager.check_task_completion(winner)
            
            # 重置永久大盲注标记（如果是命运牌效果）
            if winner.is_permanent_big_blind:
                winner.is_permanent_big_blind = False
                print(f"{winner.name}获胜，不再永久处于大盲注位")
            
            self.table.pot = 0
        elif len(active_players) == 0:
            print("\n所有玩家都弃牌，平分底池")
            split_amount = self.table.pot // len(self.table.players)
            for player in self.table.players:
                player.receive_award(split_amount)
            self.table.pot = 0
    
    def _showdown(self):
        """
        进行摊牌和比牌，确定赢家。
        """
        print("\n摊牌环节:")

        # 获取所有活跃玩家
        active_players = [p for p in self.table.players if p.is_active]
        if not active_players:
            print("没有活跃玩家，游戏结束")
            return

        # ========== Made in Heaven (天堂制造) 奖励：更换底牌 ==========
        # 检查是否有玩家拥有"天堂制造"替身并可以使用奖励
        for player in active_players:
            if player.stand and player.stand.stand_id == 'made_in_heaven':
                if player.stand.can_use_reward(player):
                    # 询问玩家是否使用奖励
                    print(f"\n【替身能力】{player.name} 拥有替身【天堂制造】")
                    print("奖励：在开牌前，可以选择用牌堆顶的牌更换自己的1-2张底牌")
                    print(f"您的底牌：{' '.join(str(card) for card in player.hand.cards)}")
                    choice = input("是否使用此奖励？(y/n): ").strip().lower()

                    if choice == 'y':
                        # 标记奖励已使用
                        player.stand.use_reward(player)
                        print(f"\n【时间加速】{player.name} 使用了【天堂制造】的能力！")

                        # 询问要更换几张牌
                        while True:
                            try:
                                num_to_replace = int(input("请输入要更换的牌数 (1-2): "))
                                if num_to_replace in [1, 2]:
                                    break
                                else:
                                    print("请输入 1 或 2")
                            except ValueError:
                                print("请输入有效的数字")

                        # 选择要更换的牌
                        cards_to_replace = []
                        for i in range(num_to_replace):
                            while True:
                                print(f"您的底牌：{' '.join(f'{j+1}.{str(card)}' for j, card in enumerate(player.hand.cards))}")
                                try:
                                    idx = int(input(f"请选择第 {i+1} 张要更换的牌 (1-{len(player.hand.cards)}): ")) - 1
                                    if 0 <= idx < len(player.hand.cards):
                                        selected_card = player.hand.cards[idx]
                                        if selected_card not in cards_to_replace:
                                            cards_to_replace.append(selected_card)
                                            break
                                        else:
                                            print("该牌已被选择，请选择其他牌")
                                    else:
                                        print(f"请输入 1 到 {len(player.hand.cards)} 之间的数字")
                                except ValueError:
                                    print("请输入有效的数字")

                        # 从牌堆顶抽取新牌
                        new_cards = [self.deck.deal_card() for _ in range(num_to_replace)]

                        # 更换底牌
                        for old_card, new_card in zip(cards_to_replace, new_cards):
                            player.hand.cards.remove(old_card)
                            player.hand.cards.append(new_card)

                        print(f"已更换 {num_to_replace} 张底牌")
                        print(f"新底牌：{' '.join(str(card) for card in player.hand.cards)}")

        # 检查摊牌时的底牌是否触发命运牌
        for player in active_players:
            for card in player.hand.cards:
                self._check_destiny_card(card)

        # 计算每位玩家的最佳牌型
        evaluator = SimpleEvaluator()
        for player in active_players:
            # 所有牌（手牌 + 公共牌）
            all_cards = player.hand.cards + self.table.community_cards
            # 评估最佳手牌组合
            player_best = evaluator.evaluate(all_cards)
            player.hand_value = player_best[0]  # 牌型评分
            player.hand_name = player_best[1]   # 牌型名称
            player.best_cards = player_best[2]  # 最佳五张牌
            print(f"{player.name} 的牌型: {player.hand_name}")
            
        # 确定赢家（可能有多个平手）
        winners = []
        best_value = min(p.hand_value for p in active_players)  # 注意：德州扑克中较小的值表示更好的牌型
        
        for player in active_players:
            if player.hand_value == best_value:
                winners.append(player)
        
        # 分配奖金
        win_amount = self.table.pot // len(winners)
        for winner in winners:
            winner.receive_award(win_amount)
            
            # 记录获胜事件，用于技能和替身任务
            win_event_data = {
                "player": winner.name,
                "amount": win_amount,
                "hand": winner.hand_name
            }
            
            self.game_state.record_event("player_win", win_event_data)
            
            # 更新任务进度
            self.task_manager.update_all_tasks("player_win", win_event_data, self.table.players)
            self.task_manager.update_all_tasks("showdown", {
                "player": winner.name,
                "hand": winner.hand_name,
                "hand_value": winner.hand_value
            }, self.table.players)
            
            # 检查任务完成情况
            self.task_manager.check_task_completion(winner)
            
            # 重置永久大盲注标记（如果是命运牌效果）
            if winner.is_permanent_big_blind:
                winner.is_permanent_big_blind = False
                print(f"{winner.name}获胜，不再永久处于大盲注位")
            
            print(f"{winner.name} 赢得了 {win_amount} 筹码")
        
        # 清空底池
        self.table.pot = 0
    
    def _remove_bankrupt_players(self):
        """
        移除破产的玩家（筹码为0）。
        """
        self.table.players = [p for p in self.table.players if p.chips > 0]
    
    def _determine_winner(self) -> Player:
        """
        确定最终的获胜者（筹码最多的玩家）。
        
        返回:
            获胜的玩家
        """
        if not self.table.players:
            raise ValueError("没有玩家，无法确定获胜者")
            
        return max(self.table.players, key=lambda p: p.chips)
    
    def _check_destiny_card(self, card: 'Card'):
        """
        检查翻开的牌是否触发命运牌效果。
        
        参数:
            card: 翻开的牌
        """
        # 获取当前活跃玩家
        active_players = [p for p in self.table.players if p.is_active]
        
        # 检查命运牌
        trigger_info = self.destiny_manager.check_destiny_cards(card, active_players, self)
        
        # 如果有命运牌被触发，输出触发信息
        if trigger_info:
            print(f"\n命运牌触发: {trigger_info['result']['message']}")
            
            # 更新任务进度
            self.task_manager.update_all_tasks("destiny_card_triggered", trigger_info, self.table.players)
            
            # 检查任务完成情况
            self.task_manager.check_task_completion(trigger_info['player']) 