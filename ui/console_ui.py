"""
控制台用户界面模块，提供基于文本的用户交互功能。
"""
from typing import List, Dict, Any, Optional, Tuple
import os

from pokergame.table import Table
from pokergame.player import Player
from jojo_features.task import TaskManager
from jojo_features.character import Character


# ANSI 颜色代码
class Colors:
    RESET = "\033[0m"
    BOLD = "\033[1m"
    RED = "\033[31m"
    GREEN = "\033[32m"
    YELLOW = "\033[33m"
    BLUE = "\033[34m"
    MAGENTA = "\033[35m"
    CYAN = "\033[36m"
    WHITE = "\033[37m"
    GRAY = "\033[90m"


def clear_screen():
    """清除控制台屏幕"""
    os.system('cls' if os.name == 'nt' else 'clear')


def display_game_state(table: Table, current_player: Player):
    """
    显示当前牌桌状态。
    
    参数:
        table: 牌桌对象
        current_player: 当前玩家
    """
    print("\n" + Colors.BOLD + "=" * 60 + Colors.RESET)
    print(f"{Colors.CYAN}【牌桌状态】{Colors.RESET}")
    
    # 显示公共牌
    if table.community_cards:
        print(f"公共牌: {Colors.GREEN}{' '.join(str(card) for card in table.community_cards)}{Colors.RESET}")
    else:
        print("公共牌: 暂无")
    
    # 显示底池
    print(f"底池: {Colors.YELLOW}{table.pot}{Colors.RESET} 筹码")
    if table.side_pots:
        for i, side_pot in enumerate(table.side_pots):
            print(f"边池 {i+1}: {side_pot['amount']} 筹码")
    
    # 显示庄家位置
    dealer_idx = table.dealer_position
    if 0 <= dealer_idx < len(table.players):
        dealer_name = table.players[dealer_idx].name
        print(f"庄家: {dealer_name}")
    
    # 显示当前最高下注
    print(f"当前下注: {table.current_bet}")
    
    # 显示玩家信息
    print("\n" + Colors.CYAN + "【玩家信息】" + Colors.RESET)
    for player in table.players:
        # 标记当前玩家
        is_current = player.name == current_player.name
        prefix = f"{Colors.YELLOW}▶ {Colors.RESET}" if is_current else "  "
        
        # 玩家状态
        status = ""
        if not player.is_active:
            status = f"{Colors.GRAY}(已弃牌){Colors.RESET}"
        elif player.is_all_in:
            status = f"{Colors.RED}(全押){Colors.RESET}"
        
        # 玩家角色
        character_info = f", 角色: {player.character.name}" if player.character else ""
        
        # 玩家替身
        stand_info = f", 替身: {player.stand.name}" if player.stand else ""
        
        # 玩家筹码和下注
        print(f"{prefix}{player.name}: 筹码 {player.chips}, 已下注 {player.current_bet} {status}{character_info}{stand_info}")
    
    print(Colors.BOLD + "=" * 60 + Colors.RESET + "\n")


def display_player_hand(player: Player):
    """
    显示玩家的手牌。
    
    参数:
        player: 玩家对象
    """
    if not player.hand or not player.hand.cards:
        print("您没有手牌")
        return
    
    print(f"\n{Colors.BOLD}{Colors.CYAN}【您的手牌】{Colors.RESET}")
    print(f"{Colors.GREEN}{' '.join(str(card) for card in player.hand.cards)}{Colors.RESET}")


def display_tasks(task_manager: TaskManager):
    """
    显示当前活跃的替身任务及其进度。
    
    参数:
        task_manager: 任务管理器对象
    """
    if not task_manager:
        print("没有活跃的任务")
        return

    tasks = task_manager.get_active_tasks_info() if hasattr(task_manager, "get_active_tasks_info") else []
    if not tasks:
        print("没有活跃的任务")
        return

    print(f"\n{Colors.BOLD}{Colors.MAGENTA}【活跃任务】{Colors.RESET}")
    for i, task in enumerate(tasks):
        status = f"{Colors.GREEN}[已完成]{Colors.RESET}" if task.get("completed") else f"{Colors.YELLOW}[进行中]{Colors.RESET}"
        if task.get("completed_by"):
            status += f" 归属: {task['completed_by']}"

        print(f"{i+1}. 替身: {task.get('stand_name', task.get('name', '未知'))}")
        print(f"   任务: {task.get('description', '未知任务')}")
        print(f"   目标: {task.get('target', '-')}")
        reward = task.get("reward_description", "")
        if reward:
            print(f"   奖励: {reward}")
        print(f"   状态: {status}")
        print()


def get_player_action(player: Player, available_actions: List[str], required_bet: int) -> Tuple[str, int]:
    """
    获取玩家的行动决策。
    
    参数:
        player: 玩家对象
        available_actions: 可用的行动列表
        required_bet: 当前需要的最小下注金额
        
    返回:
        (行动类型, 下注金额)
    """
    print(f"\n{Colors.BOLD}{Colors.CYAN}【您的回合】{Colors.RESET}")
    print(f"当前筹码: {player.chips}, 已下注: {player.current_bet}")
    
    actions = list(available_actions)

    # 显示可用行动
    print(f"\n{Colors.YELLOW}可选操作:{Colors.RESET}")
    
    # 规范化行动名称
    action_names = {
        "fold": "弃牌",
        "check": "过牌",
        "call": f"跟注 ({required_bet - player.current_bet})",
        "raise": "加注",
        "all-in": f"全押 ({player.chips})"
    }
    
    # 如果玩家有技能且可以使用
    can_use_skill = False
    if player.skill and hasattr(player, 'can_use_skill') and callable(player.can_use_skill):
        # 通常这里会需要GameState对象，但我们暂时无法获取，所以默认为False
        can_use_skill = player.skill is not None
        if can_use_skill and "skill" not in actions:
            action_names["skill"] = f"使用技能: {player.skill.name}" if player.skill else "使用技能"
            actions.append("skill")
    
    # 显示可用操作
    for i, action in enumerate(actions):
        print(f"{i+1}. {action_names.get(action, action)}")
    
    # 获取玩家输入
    while True:
        try:
            choice = input(f"\n{Colors.BOLD}请选择操作 (1-{len(actions)}): {Colors.RESET}")
            
            # 处理数字选择
            if choice.isdigit():
                idx = int(choice) - 1
                if 0 <= idx < len(actions):
                    action = actions[idx]
                    
                    # 处理需要额外输入的操作
                    if action == "raise":
                        min_raise = required_bet - player.current_bet + 1
                        while True:
                            try:
                                amount_str = input(f"请输入加注金额 (最小 {min_raise}, 最大 {player.chips}): ")
                                amount = int(amount_str)
                                if min_raise <= amount <= player.chips:
                                    return (action, amount)
                                else:
                                    print(f"{Colors.RED}加注金额无效，必须在 {min_raise} 和 {player.chips} 之间{Colors.RESET}")
                            except ValueError:
                                print(f"{Colors.RED}请输入有效的数字{Colors.RESET}")
                    
                    # 返回不需要额外输入的操作
                    if action == "fold":
                        return (action, 0)
                    elif action == "check":
                        return (action, 0)
                    elif action == "call":
                        return (action, required_bet - player.current_bet)
                    elif action == "all-in":
                        return (action, player.chips)
                    elif action == "skill":
                        return (action, 0)
                else:
                    print(f"{Colors.RED}无效的选择，请输入 1 到 {len(actions)} 之间的数字{Colors.RESET}")
            else:
                print(f"{Colors.RED}请输入数字{Colors.RESET}")
        except ValueError:
            print(f"{Colors.RED}无效的输入，请重试{Colors.RESET}")


def get_character_selection(available_characters: List[Character]) -> Character:
    """
    获取玩家选择的角色。
    
    参数:
        available_characters: 可选角色列表
        
    返回:
        选择的角色对象
    """
    if not available_characters:
        print("没有可选角色")
        return None
    
    clear_screen()
    print(f"\n{Colors.BOLD}{Colors.CYAN}【选择角色】{Colors.RESET}")
    print("请选择一个角色作为您的战斗伙伴:\n")
    
    for i, character in enumerate(available_characters):
        print(f"{i+1}. {Colors.YELLOW}{character.name}{Colors.RESET}")
        print(f"   技能: {Colors.GREEN}{character.skill_name}{Colors.RESET}")
        print(f"   技能描述: {character.skill_description}")
        print(f"   命运牌: {character.destiny_card_repr}")
        fate_display = getattr(character, "destiny_card_effect_display", character.destiny_card_effect)
        print(f"   命运效果: {fate_display}")
        print()
    
    while True:
        try:
            choice = input(f"{Colors.BOLD}请选择角色 (1-{len(available_characters)}): {Colors.RESET}")
            if choice.isdigit():
                idx = int(choice) - 1
                if 0 <= idx < len(available_characters):
                    return available_characters[idx]
                else:
                    print(f"{Colors.RED}无效的选择，请输入 1 到 {len(available_characters)} 之间的数字{Colors.RESET}")
            else:
                print(f"{Colors.RED}请输入数字{Colors.RESET}")
        except ValueError:
            print(f"{Colors.RED}无效的输入，请重试{Colors.RESET}")


def display_round_result(winners: List[Player], pot: int, winning_hand_info: Optional[Dict[str, Any]] = None):
    """
    显示一轮结束时的结果。
    
    参数:
        winners: 获胜者列表
        pot: 底池大小
        winning_hand_info: 获胜手牌信息
    """
    print(f"\n{Colors.BOLD}{Colors.GREEN}【回合结果】{Colors.RESET}")
    
    if not winners:
        print("没有玩家获胜，底池将被平分")
        return
    
    if len(winners) == 1:
        winner = winners[0]
        print(f"{Colors.YELLOW}{winner.name}{Colors.RESET} 赢得了 {Colors.GREEN}{pot}{Colors.RESET} 筹码")
    else:
        winner_names = ", ".join(w.name for w in winners)
        split_amount = pot // len(winners)
        print(f"{Colors.YELLOW}{winner_names}{Colors.RESET} 平分底池，每人获得 {Colors.GREEN}{split_amount}{Colors.RESET} 筹码")
    
    if winning_hand_info:
        hand_name = winning_hand_info.get('hand_name', '')
        cards = winning_hand_info.get('cards', [])
        
        if hand_name and cards:
            card_str = " ".join(str(card) for card in cards)
            print(f"获胜牌型: {Colors.CYAN}{hand_name}{Colors.RESET}")
            print(f"组成牌: {Colors.GREEN}{card_str}{Colors.RESET}")


def display_message(message: str):
    """
    显示游戏过程中的各种信息。
    
    参数:
        message: 要显示的消息
    """
    print(f"{Colors.BLUE}>> {message}{Colors.RESET}") 
