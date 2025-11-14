"""
测试新的任务追踪系统和JSON数据加载

测试内容：
1. JSON数据加载（characters.json, stands.json）
2. Player类的任务追踪变量和方法
3. TaskManager的任务检查和锁定机制
4. Stand奖励系统
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from pokergame.player import Player
from jojo_features.task import TaskManager, TaskDefinition
from jojo_features.stand import Stand, StandReward, load_stands_from_json
from data.json_loader import load_all_game_data


def test_json_data_loading():
    """测试 JSON 数据加载"""
    print("=" * 60)
    print("测试 1: JSON 数据加载")
    print("=" * 60)

    try:
        data = load_all_game_data()

        # 测试角色数据
        characters = data['characters']
        print(f"✓ 成功加载 {len(characters)} 个角色")
        for char in characters:
            print(f"  - {char.name}")
            print(f"    技能: {char.skill_name}")
            print(f"    命运牌: {char.destiny_card}")
            print(f"    命运牌效果: {char.destiny_card_effect}")

        # 测试替身数据
        stands = data['stands']
        print(f"\n✓ 成功加载 {len(stands)} 个替身")
        for stand in stands:
            print(f"  - {stand.name}")
            print(f"    任务: {stand.task.display_description}")
            print(f"    目标: {stand.task.target}")
            print(f"    奖励: {stand.reward.display_description}")

        print("\n✅ JSON 数据加载测试通过！\n")
        return True, data
    except Exception as e:
        print(f"\n❌ JSON 数据加载测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False, None


def test_player_task_tracking():
    """测试 Player 类的任务追踪功能"""
    print("=" * 60)
    print("测试 2: Player 任务追踪")
    print("=" * 60)

    try:
        # 创建测试玩家
        player1 = Player("玩家1", 1000, 0)
        player2 = Player("玩家2", 1000, 1)

        # 测试初始状态
        assert player1.task_chip_gain_count == 0, "初始筹码获得次数应为0"
        assert player1.task_fold_count == 0, "初始弃牌次数应为0"
        assert len(player1.task_locks) == 0, "初始任务锁应为空"
        print("✓ 初始状态正确")

        # 测试筹码获得次数追踪
        player1.receive_award(100)
        assert player1.task_chip_gain_count == 1, "筹码获得次数应增加"
        assert player1.chips == 1100, "筹码应增加"
        print(f"✓ 筹码获得追踪正常: count={player1.task_chip_gain_count}, chips={player1.chips}")

        # 测试弃牌次数追踪
        player2.fold()
        assert player2.task_fold_count == 1, "弃牌次数应增加"
        assert not player2.is_active, "玩家应处于非活跃状态"
        print(f"✓ 弃牌追踪正常: count={player2.task_fold_count}, active={player2.is_active}")

        # 测试任务锁定
        player1.lock_task('the_world')
        assert player1.task_locks['the_world'] == True, "任务应被锁定"

        # 锁定后不应增加计数
        player1.receive_award(50)
        assert player1.task_chip_gain_count == 1, "锁定后筹码获得次数不应增加"
        print(f"✓ 任务锁定正常: locked tasks={list(player1.task_locks.keys())}")

        # 测试任务进度获取
        progress = player1.get_task_progress('the_world')
        assert progress == 0, "锁定的任务进度应返回0"
        print(f"✓ 进度获取正常: the_world progress={progress}")

        # 测试奖励使用
        assert player1.can_use_reward('extra_betting_round'), "初始应可以使用奖励"
        player1.use_reward('extra_betting_round')
        assert not player1.can_use_reward('extra_betting_round'), "使用后不应再可用"
        print(f"✓ 奖励使用追踪正常")

        # 测试重置
        player1.reset_hand()
        assert player1.can_use_reward('extra_betting_round'), "重置后应可以再次使用"
        print(f"✓ 重置功能正常")

        print("\n✅ Player 任务追踪测试通过！\n")
        return True
    except AssertionError as e:
        print(f"\n❌ Player 任务追踪测试失败: {e}")
        return False
    except Exception as e:
        print(f"\n❌ Player 任务追踪测试出错: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_task_manager():
    """测试 TaskManager 的任务检查和锁定"""
    print("=" * 60)
    print("测试 3: TaskManager 任务管理")
    print("=" * 60)

    try:
        # 创建任务定义
        task1 = TaskDefinition(
            task_id='the_world',
            name='世界',
            task_type='chip_gain_count',
            target=5,  # 降低目标便于测试
            description='Test task',
            display_description='获得5次筹码'
        )

        task2 = TaskDefinition(
            task_id='made_in_heaven',
            name='天堂制造',
            task_type='fold_count',
            target=3,
            description='Test task',
            display_description='弃牌3次'
        )

        # 创建任务管理器
        task_manager = TaskManager([task1, task2])

        # 创建测试玩家
        players = [
            Player("玩家1", 1000, 0),
            Player("玩家2", 1000, 1),
            Player("玩家3", 1000, 2)
        ]

        # 模拟玩家1获得筹码
        for _ in range(5):
            players[0].receive_award(10)

        print(f"玩家1筹码获得次数: {players[0].task_chip_gain_count}")

        # 检查任务完成
        result = task_manager.check_task_completion(players)
        assert result is not None, "应检测到任务完成"
        assert result['task'].task_id == 'the_world', "应是世界任务完成"
        assert result['player'] == players[0], "应是玩家1完成"
        print(f"✓ 检测到任务完成: {result['task'].name} by {result['player'].name}")

        # 完成任务
        task_manager.complete_task('the_world', players[0], players)

        # 检查其他玩家是否被锁定
        assert players[1].task_locks.get('the_world') == True, "其他玩家应被锁定"
        assert players[2].task_locks.get('the_world') == True, "其他玩家应被锁定"
        assert players[0].task_locks.get('the_world') != True, "完成者不应被锁定"
        print(f"✓ 其他玩家已锁定任务")

        # 测试锁定后的行为
        players[1].receive_award(10)
        assert players[1].task_chip_gain_count == 0, "锁定后不应增加计数"
        print(f"✓ 锁定后计数不增加")

        # 测试条件任务（白金之星的依赖条件）
        task3 = TaskDefinition(
            task_id='star_platinum',
            name='白金之星',
            task_type='chip_gain_count',
            target=3,
            description='Test conditional task',
            display_description='获得3次筹码（世界未完成）',
            conditions=[{'type': 'task_not_completed', 'task_id': 'the_world'}]
        )

        task_manager2 = TaskManager([task3])
        players2 = [Player("测试玩家", 1000, 0)]

        # 给玩家足够的进度
        for _ in range(3):
            players2[0].receive_award(10)

        # 如果世界任务未完成，应该可以完成白金之星
        result2 = task_manager2.check_task_completion(players2)
        assert result2 is not None, "条件满足应可完成"
        print(f"✓ 条件任务检查正常")

        # 模拟世界任务已完成
        task_manager2.completed_tasks['the_world'] = 'other_player'
        result3 = task_manager2.check_task_completion(players2)
        assert result3 is None, "条件不满足应无法完成"
        print(f"✓ 条件依赖检查正常")

        print("\n✅ TaskManager 测试通过！\n")
        return True
    except AssertionError as e:
        print(f"\n❌ TaskManager 测试失败: {e}")
        return False
    except Exception as e:
        print(f"\n❌ TaskManager 测试出错: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_stand_reward_system():
    """测试 Stand 奖励系统"""
    print("=" * 60)
    print("测试 4: Stand 奖励系统")
    print("=" * 60)

    try:
        # 创建任务和奖励
        task = TaskDefinition(
            task_id='test_stand',
            name='测试替身',
            task_type='chip_gain_count',
            target=5,
            description='Test',
            display_description='测试任务'
        )

        reward = StandReward(
            reward_type='test_reward',
            description='Test reward',
            display_description='测试奖励',
            max_uses_per_round=1,
            activation_point='after_betting_round',
            implementation_location='test'
        )

        stand = Stand(
            stand_id='test_stand',
            name='测试替身',
            task=task,
            reward=reward
        )

        # 创建玩家
        player = Player("测试玩家", 1000, 0)

        # 分配替身
        stand.assign_to_player(player)

        assert player.stand == stand, "替身应分配给玩家"
        assert stand.owner == player, "玩家应成为替身拥有者"
        assert 'test_reward' in player.active_rewards, "奖励应添加到活跃奖励列表"
        print(f"✓ 替身分配正常")

        # 测试奖励使用
        assert stand.can_use_reward(player), "应可以使用奖励"
        result = stand.use_reward(player)
        assert result == True, "使用应成功"
        assert not stand.can_use_reward(player), "使用后不应再可用"
        print(f"✓ 奖励使用正常")

        # 测试重置
        player.reset_hand()
        assert stand.can_use_reward(player), "重置后应可再次使用"
        print(f"✓ 奖励重置正常")

        print("\n✅ Stand 奖励系统测试通过！\n")
        return True
    except AssertionError as e:
        print(f"\n❌ Stand 奖励系统测试失败: {e}")
        return False
    except Exception as e:
        print(f"\n❌ Stand 奖励系统测试出错: {e}")
        import traceback
        traceback.print_exc()
        return False


def run_all_tests():
    """运行所有测试"""
    print("\n" + "=" * 60)
    print("开始运行新任务系统测试套件")
    print("=" * 60 + "\n")

    results = []

    # 测试1: JSON数据加载
    success, data = test_json_data_loading()
    results.append(("JSON数据加载", success))

    # 测试2: Player任务追踪
    success = test_player_task_tracking()
    results.append(("Player任务追踪", success))

    # 测试3: TaskManager
    success = test_task_manager()
    results.append(("TaskManager", success))

    # 测试4: Stand奖励系统
    success = test_stand_reward_system()
    results.append(("Stand奖励系统", success))

    # 汇总结果
    print("\n" + "=" * 60)
    print("测试结果汇总")
    print("=" * 60)

    for test_name, success in results:
        status = "✅ 通过" if success else "❌ 失败"
        print(f"{test_name}: {status}")

    all_passed = all(success for _, success in results)

    print("\n" + "=" * 60)
    if all_passed:
        print("🎉 所有测试通过！新任务系统运行正常。")
    else:
        print("⚠️ 部分测试失败，请检查上方错误信息。")
    print("=" * 60 + "\n")

    return all_passed


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
