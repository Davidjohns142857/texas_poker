#!/usr/bin/env python
"""
测试添加了JoJo特性的德州扑克游戏。
"""
import random
import sys
from typing import List

from pokergame.game import Game
from jojo_features.character import Character
from jojo_features.skill import Skill, create_skill
from jojo_features.stand import Stand
from data.models import CharacterData, StandData


def load_test_characters() -> List[Character]:
    """加载测试用的JoJo角色数据"""
    character_data = [
        CharacterData(
            name="空条承太郎",
            skill_name="欧拉！",
            skill_description="每当场上有一张牌被翻开（开牌、发出公共牌），获得5枚筹码。",
            fate_card="♠A",
            fate_effect="对玩家的牌型进行额外评估，如果不是同花或顺子，则提升一级"
        ),
        CharacterData(
            name="迪奥·布兰度",
            skill_name="木大！",
            skill_description="每当一位玩家弃牌，获得5枚筹码；当有人开牌时，失去10枚筹码",
            fate_card="♥K",
            fate_effect="在摊牌前可以与任意一名玩家交换手牌"
        ),
        CharacterData(
            name="乔瑟夫·乔斯达",
            skill_name="逃跑",
            skill_description="当筹码数最少时，可以仅支付当前押注的一半筹码来弃牌",
            fate_card="♣2",
            fate_effect="当你的牌是最小的对子时，可以视为两对"
        ),
        CharacterData(
            name="乔鲁诺·乔巴纳",
            skill_name="黄金体验",
            skill_description="每轮开始前可以查看1张公共牌，并决定是否重新洗牌。",
            fate_card="♦A",
            fate_effect="可以将任意一张手牌交换为指定的命运牌"
        ),
        CharacterData(
            name="迪亚波罗",
            skill_name="绯红之王",
            skill_description="每局游戏可以跳过一个回合的押注，直接进入下一阶段。",
            fate_card="♠K",
            fate_effect="可以选择一名玩家，他必须公开一张手牌"
        ),
    ]
    
    # 将数据转换为角色对象
    characters = [Character.from_data(data) for data in character_data]
    return characters


def load_test_stands() -> List[Stand]:
    """加载测试用的JoJo替身数据"""
    stand_data = [
        StandData(
            name="白金之星",
            task="获得100筹码",
            reward="每次下注加倍获得的筹码"
        ),
        StandData(
            name="世界",
            task="连续赢得3轮游戏",
            reward="可以查看其他玩家的一张手牌"
        ),
        StandData(
            name="疯狂钻石",
            task="使3名玩家弃牌",
            reward="可以保护一名玩家免受负面效果"
        ),
        StandData(
            name="黄金体验镇魂曲",
            task="获得一次葫芦或更好的牌型",
            reward="一轮内对手无法使用技能"
        ),
        StandData(
            name="银色战车",
            task="在不看牌的情况下赢得一轮",
            reward="可以把任意一张牌变成任意点数和花色"
        )
    ]
    
    # 将数据转换为替身对象
    stands = [Stand.from_data(data) for data in stand_data]
    return stands


def main():
    """主函数"""
    # 设置随机种子，使结果可复现
    random.seed(42)
    
    # 玩家名称
    player_names = ["玩家1", "玩家2", "玩家3", "玩家4"]
    
    # 加载角色和替身
    characters = load_test_characters()
    stands = load_test_stands()
    
    print("=== JoJo德州扑克游戏测试 ===")
    print(f"加载了 {len(characters)} 个角色和 {len(stands)} 个替身")
    
    # 创建游戏实例
    game = Game(
        player_names=player_names,
        initial_chips=1000,
        small_blind=10,
        big_blind=20,
        max_rounds=10,
        characters=characters,
        stands=stands
    )
    
    # 分配角色和替身
    print("\n=== 分配角色和技能 ===")
    game.assign_characters()
    
    print("\n=== 分配替身 ===")
    game.assign_stands()
    
    # 进行游戏
    print("\n=== 开始游戏 ===")
    winner = game.play_game()
    
    # 输出结果
    print("\n=== 游戏结束 ===")
    print(f"获胜者: {winner.name}，筹码: {winner.chips}")
    if winner.character:
        print(f"角色: {winner.character.name}，技能: {winner.character.skill_name}")
    if winner.stand:
        print(f"替身: {winner.stand.name}")
    
    return 0


if __name__ == "__main__":
    sys.exit(main()) 