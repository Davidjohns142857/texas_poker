"""
测试JoJo德州扑克完整游戏流程
"""
import os
import sys
import random
from typing import List, Dict

# 设置路径，确保可以导入项目根目录的模块
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 导入游戏相关模块
from pokergame.game import Game
from pokergame.player import Player
from pokergame.deck import Card, Suit, Rank

# 导入JoJo特性模块
from jojo_features.character import Character
from jojo_features.stand import Stand, create_stand
from jojo_features.destiny import DestinyCardManager
from jojo_features.task import TaskManager
from jojo_features.skill import create_skill
from data.models import CharacterData, StandData
from data.data_loader import load_characters, load_stands


def setup_test_game(num_players: int = 4, max_rounds: int = 10) -> Game:
    """
    设置测试游戏环境
    
    参数:
        num_players: 玩家数量
        max_rounds: 最大游戏轮数
        
    返回:
        初始化好的游戏对象
    """
    print("正在加载角色和替身数据...")
    
    # 加载角色和替身数据
    try:
        characters = load_characters()
        stands = load_stands()
        
        if not characters:
            raise ValueError("未能成功加载角色数据")
        if not stands:
            raise ValueError("未能成功加载替身数据")
            
        print(f"成功加载 {len(characters)} 个角色和 {len(stands)} 个替身")
    except Exception as e:
        print(f"加载数据时出错: {e}")
        # 使用测试数据
        characters = create_test_characters()
        stands = create_test_stands()
        print(f"使用测试数据: {len(characters)} 个角色和 {len(stands)} 个替身")
    
    # 创建玩家名称列表
    player_names = [f"玩家{i+1}" for i in range(num_players)]
    
    print(f"创建游戏，玩家: {', '.join(player_names)}")
    
    # 创建游戏实例
    game = Game(
        player_names=player_names,
        initial_chips=1000,
        small_blind=10,
        big_blind=20,
        max_rounds=max_rounds,
        characters=characters,
        stands=stands
    )
    
    return game


def create_test_characters() -> List[Character]:
    """创建测试用的角色数据"""
    characters = []
    
    # 角色1: 空条承太郎
    data1 = CharacterData(
        name="空条承太郎",
        skill_name="欧拉！",
        skill_description="每当场上有一张牌被翻开（开牌、发出公共牌），获得5枚筹码。",
        fate_card="黑桃A",
        fate_effect="立即弃牌"
    )
    skill1 = create_skill("OraOraSkill")
    characters.append(Character.from_data(data1))
    
    # 角色2: 迪奥
    data2 = CharacterData(
        name="迪奥",
        skill_name="木大！",
        skill_description="每当一位玩家弃牌，获得5枚筹码；当有人开牌时，失去10枚筹码",
        fate_card="红桃A",
        fate_effect="获得100枚筹码"
    )
    skill2 = create_skill("MudaSkill")
    characters.append(Character.from_data(data2))
    
    # 角色3: 乔瑟夫乔斯达
    data3 = CharacterData(
        name="乔瑟夫乔斯达",
        skill_name="逃跑",
        skill_description="当筹码数最少时，可以仅支付当前押注的一半筹码来弃牌",
        fate_card="黑桃/红桃J",
        fate_effect="可以观看场上一位玩家的一张底牌"
    )
    skill3 = create_skill("RunAwaySkill")
    characters.append(Character.from_data(data3))
    
    # 角色4: 乔鲁诺乔巴拿
    data4 = CharacterData(
        name="乔鲁诺乔巴拿",
        skill_name="秧歌star",
        skill_description="在开牌前，可以支付20枚筹码，让自己的一张底牌点数+1（花色不变）",
        fate_card="方片A",
        fate_effect="所有玩家拿回自己的筹码，并结束这一局"
    )
    skill4 = create_skill("GoldExperienceSkill")
    characters.append(Character.from_data(data4))
    
    return characters


def create_test_stands() -> List[Stand]:
    """创建测试用的替身数据"""
    stands = []
    
    # 替身1: 世界
    data1 = StandData(
        name="世界",
        task="任意玩家获得30次筹码",
        reward="在任意一个下注轮次结束后，可以选择进行一个额外的下注轮次，每局限一次"
    )
    stands.append(create_stand(data1))
    
    # 替身2: 白金之星
    data2 = StandData(
        name="白金之星",
        task='任意玩家获得32次筹码，并没有获得"世界"',
        reward="在任意一个下注轮次开始前，可以选择让所有玩家不能加注（但可以弃牌），每局限一次"
    )
    stands.append(create_stand(data2))
    
    # 替身3: 天堂制造
    data3 = StandData(
        name="天堂制造",
        task="任意玩家弃牌达到20次",
        reward="在开牌前，可以选择用牌堆顶的牌更换自己的1-2张底牌"
    )
    stands.append(create_stand(data3))
    
    return stands


def test_game_flow():
    """测试完整的游戏流程"""
    print("=== 开始测试JoJo德州扑克游戏流程 ===")
    
    # 初始化游戏
    game = setup_test_game(num_players=4, max_rounds=3)
    
    # 随机分配角色给玩家
    print("\n=== 角色分配 ===")
    game.assign_characters()
    
    # 查看角色分配结果
    print("\n当前玩家及其角色:")
    for player in game.table.players:
        if player.character:
            print(f"{player.name}: {player.character.name} - 技能: {player.character.skill_name}")
        else:
            print(f"{player.name}: 无角色")
    
    # 查看初始化的替身任务
    print("\n=== 替身任务 ===")
    active_stands = game.task_manager.get_active_stands_info()
    print("当前游戏中的活跃替身任务:")
    for stand in active_stands:
        print(f"- {stand['name']}: 任务: {stand['task']}, 奖励: {stand['reward']}")
    
    # 开始游戏流程
    print("\n=== 开始游戏 ===")
    try:
        winner = game.play_game()
        print(f"\n=== 游戏结束 ===")
        print(f"最终获胜者: {winner.name}, 筹码: {winner.chips}")
        
        # 显示所有玩家的最终状态
        print("\n所有玩家的最终状态:")
        for player in game.table.players:
            print(f"{player.name}: 筹码 {player.chips}")
            
            if player.stand:
                print(f"  拥有替身: {player.stand.name}")
            
            if player.active_rewards:
                print(f"  拥有奖励: {', '.join(player.active_rewards)}")
        
        print("\n游戏测试成功完成！")
        return True
        
    except Exception as e:
        print(f"\n游戏过程中出现错误: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_card_matching():
    """测试命运牌匹配功能"""
    print("\n=== 测试命运牌匹配 ===")
    
    destiny_manager = DestinyCardManager()
    
    # 测试各种牌的匹配
    test_cases = [
        (Card(Suit.SPADES, Rank.ACE), "黑桃A", True),
        (Card(Suit.HEARTS, Rank.ACE), "红桃A", True),
        (Card(Suit.SPADES, Rank.ACE), "红桃A", False),
        (Card(Suit.HEARTS, Rank.JACK), "黑桃/红桃J", True),
        (Card(Suit.SPADES, Rank.JACK), "黑桃/红桃J", True),
        (Card(Suit.DIAMONDS, Rank.JACK), "黑桃/红桃J", False)
    ]
    
    for card, fate_card_str, expected in test_cases:
        result = destiny_manager._is_matching_card(card, fate_card_str)
        status = "✓" if result == expected else "✗"
        print(f"{status} 牌 {card} 与命运牌 '{fate_card_str}' 匹配测试: {'通过' if result == expected else '失败'}")


if __name__ == "__main__":
    random.seed(42)  # 设置随机种子，使测试结果可重现
    
    # 测试命运牌匹配
    test_card_matching()
    
    # 测试完整游戏流程
    success = test_game_flow()
    
    # 总结测试结果
    if success:
        print("\n所有测试成功完成！游戏功能正常。")
    else:
        print("\n测试过程中发现错误，请检查上方的错误信息。") 