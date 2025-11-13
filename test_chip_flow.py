#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
详细的筹码流动测试脚本
用于追踪游戏中的筹码计算和流动，记录到日志文件
"""

import sys
from typing import List, Dict
from pokergame.game import Game
from pokergame.player import Player
from jojo_features import load_characters_from_file, load_stands_from_file


class ChipFlowLogger:
    """筹码流动日志记录器"""

    def __init__(self, filename: str = "chip_flow_test.log"):
        self.filename = filename
        self.log_entries = []

    def log(self, message: str):
        """记录日志信息"""
        print(message)
        self.log_entries.append(message)

    def save(self):
        """保存日志到文件"""
        with open(self.filename, 'w', encoding='utf-8') as f:
            f.write('\n'.join(self.log_entries))
        print(f"\n日志已保存到: {self.filename}")


def track_player_chips(game: Game, logger: ChipFlowLogger, stage: str):
    """记录所有玩家的筹码状态"""
    logger.log(f"\n{'='*60}")
    logger.log(f"阶段: {stage}")
    logger.log(f"{'='*60}")

    total_chips = 0
    total_in_pot = 0
    total_current_bets = 0

    for player in game.table.players:
        chips = player.chips
        current_bet = player.current_bet
        status = "活跃" if player.is_active else "弃牌"
        if player.is_all_in:
            status = "全押"

        logger.log(f"  {player.name}: 筹码={chips}, 当前下注={current_bet}, 状态={status}")
        total_chips += chips
        total_current_bets += current_bet

    logger.log(f"\n  底池: {game.table.pot}")
    logger.log(f"  当前最高下注: {game.table.current_bet}")
    logger.log(f"  总筹码: {total_chips}")
    logger.log(f"  所有玩家当前下注总和: {total_current_bets}")
    logger.log(f"  筹码总计 (筹码+底池+当前下注): {total_chips + game.table.pot + total_current_bets}")


def create_test_game(logger: ChipFlowLogger) -> Game:
    """创建测试游戏"""
    logger.log("=" * 80)
    logger.log("开始筹码流动测试")
    logger.log("=" * 80)

    # 创建简单的4人游戏
    player_names = ["玩家1", "玩家2", "玩家3", "玩家4"]
    initial_chips = 1000
    small_blind = 10
    big_blind = 20

    logger.log(f"\n游戏设置:")
    logger.log(f"  玩家数: {len(player_names)}")
    logger.log(f"  初始筹码: {initial_chips}")
    logger.log(f"  小盲注: {small_blind}")
    logger.log(f"  大盲注: {big_blind}")
    logger.log(f"  总筹码: {initial_chips * len(player_names)}")

    # 尝试加载角色和替身数据（可选）
    try:
        characters = load_characters_from_file("character.csv")
        stands = load_stands_from_file("STAND.csv")
        logger.log(f"  加载角色数: {len(characters)}")
        logger.log(f"  加载替身数: {len(stands)}")
    except Exception as e:
        logger.log(f"  警告: 无法加载JoJo数据: {e}")
        characters = []
        stands = []

    game = Game(
        player_names=player_names,
        initial_chips=initial_chips,
        small_blind=small_blind,
        big_blind=big_blind,
        max_rounds=3,  # 只玩3轮用于测试
        characters=characters,
        stands=stands
    )

    # 如果有角色数据，随机分配
    if characters:
        game.assign_characters()

    return game


def test_single_round(game: Game, logger: ChipFlowLogger, round_num: int, initial_total: int):
    """测试单轮游戏并记录详细信息"""
    logger.log(f"\n\n{'#'*80}")
    logger.log(f"第 {round_num} 轮游戏")
    logger.log(f"{'#'*80}")

    # 记录本轮开始前的筹码追踪
    round_start_created = getattr(game, 'total_chips_created', 0)
    round_start_destroyed = getattr(game, 'total_chips_destroyed', 0)
    round_start_total = sum(p.chips for p in game.table.players) + game.table.pot

    # 记录轮次开始前的状态
    track_player_chips(game, logger, "轮次开始前")

    # 保存原始的方法以便追踪
    original_post_blinds = game.table.post_blinds
    original_collect_bets = game.table.collect_bets
    original_fold = Player.fold
    original_call = Player.call
    original_raise = Player.raise_bet

    def tracked_post_blinds():
        result = original_post_blinds()
        logger.log(f"\n>>> 盲注收取: {result} 筹码")
        track_player_chips(game, logger, "盲注收取后")
        return result

    def tracked_collect_bets():
        logger.log(f"\n>>> 收集下注到底池")
        # 记录收集前的下注
        total_bets = sum(p.current_bet for p in game.table.players)
        logger.log(f"    收集前底池: {game.table.pot}")
        logger.log(f"    待收集下注总额: {total_bets}")

        result = original_collect_bets()

        logger.log(f"    收集后底池: {game.table.pot}")
        logger.log(f"    实际收集: {result}")
        track_player_chips(game, logger, "收集下注后")
        return result

    def tracked_fold(self):
        logger.log(f"\n>>> {self.name} 弃牌")
        original_fold(self)

    def tracked_call(self, amount):
        result = original_call(self, amount)
        logger.log(f"\n>>> {self.name} 跟注 {result} 筹码 (总下注: {self.current_bet})")
        return result

    def tracked_raise(self, current_bet, raise_amount):
        old_bet = self.current_bet
        result = original_raise(self, current_bet, raise_amount)
        logger.log(f"\n>>> {self.name} 加注 {raise_amount} (从 {old_bet} 到 {self.current_bet})")
        return result

    # 临时替换方法
    game.table.post_blinds = tracked_post_blinds
    game.table.collect_bets = tracked_collect_bets
    Player.fold = tracked_fold
    Player.call = tracked_call
    Player.raise_bet = tracked_raise

    try:
        # 执行一轮游戏
        game.play_round()

        # 记录轮次结束后的状态
        track_player_chips(game, logger, "轮次结束后")

        # 报告本轮筹码变化
        round_end_total = sum(p.chips for p in game.table.players) + game.table.pot
        round_end_created = getattr(game, 'total_chips_created', 0)
        round_end_destroyed = getattr(game, 'total_chips_destroyed', 0)

        round_created = round_end_created - round_start_created
        round_destroyed = round_end_destroyed - round_start_destroyed
        net_change = round_end_total - round_start_total

        logger.log(f"\n>>> 本轮筹码变化:")
        logger.log(f"    技能/命运牌创造: +{round_created}")
        logger.log(f"    技能销毁: -{round_destroyed}")
        logger.log(f"    净变化: {net_change:+d}")
        logger.log(f"    预期变化: {round_created - round_destroyed:+d}")
        if net_change == (round_created - round_destroyed):
            logger.log(f"    ✓ 筹码变化正确")
        else:
            logger.log(f"    ✗ 筹码变化不符！")

    finally:
        # 恢复原始方法
        game.table.post_blinds = original_post_blinds
        game.table.collect_bets = original_collect_bets
        Player.fold = original_fold
        Player.call = original_call
        Player.raise_bet = original_raise


def main():
    """主测试函数"""
    logger = ChipFlowLogger("chip_flow_test.log")

    try:
        # 创建测试游戏
        game = create_test_game(logger)
        initial_total = 4000

        # 初始化筹码追踪
        game.total_chips_created = 0
        game.total_chips_destroyed = 0

        # 测试多轮游戏
        for round_num in range(1, 4):
            # 检查是否还有足够玩家
            active_players = [p for p in game.table.players if p.chips > 0]
            if len(active_players) < 2:
                logger.log(f"\n只剩 {len(active_players)} 个玩家，游戏结束")
                break

            test_single_round(game, logger, round_num, initial_total)
            game.current_round = round_num

        # 最终总结
        logger.log(f"\n\n{'='*80}")
        logger.log("测试完成 - 最终状态")
        logger.log(f"{'='*80}")
        track_player_chips(game, logger, "游戏结束")

        # 验证筹码变化（JoJo规则：技能可以创造/销毁筹码）
        total_chips = sum(p.chips for p in game.table.players)
        total_created = getattr(game, 'total_chips_created', 0)
        total_destroyed = getattr(game, 'total_chips_destroyed', 0)

        logger.log(f"\n筹码变化分析 (JoJo特色规则):")
        logger.log(f"  初始总筹码: {initial_total}")
        logger.log(f"  最终总筹码: {total_chips}")
        logger.log(f"  底池剩余: {game.table.pot}")
        logger.log(f"  总计: {total_chips + game.table.pot}")
        logger.log(f"")
        logger.log(f"  技能/命运牌创造的筹码: +{total_created}")
        logger.log(f"  技能销毁的筹码: -{total_destroyed}")
        logger.log(f"  预期最终总计: {initial_total + total_created - total_destroyed}")
        logger.log(f"  实际最终总计: {total_chips + game.table.pot}")

        expected = initial_total + total_created - total_destroyed
        actual = total_chips + game.table.pot

        if actual == expected:
            logger.log(f"  ✓ 筹码计算正确！")
        else:
            logger.log(f"  ✗ 筹码计算错误! 差额: {expected - actual}")

    except Exception as e:
        logger.log(f"\n错误: {e}")
        import traceback
        logger.log(traceback.format_exc())
    finally:
        logger.save()


if __name__ == "__main__":
    main()
