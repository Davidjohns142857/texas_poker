"""
测试JoJo命运牌和任务系统的功能。
"""
import os
import sys
# 设置路径，确保可以导入项目根目录的模块
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from pokergame.game import Game
from pokergame.deck import Card, Suit, Rank
from pokergame.player import Player

from jojo_features.character import Character, load_characters_from_file
from jojo_features.stand import Stand, create_stand
from jojo_features.models import CharacterData, StandData
from jojo_features.skill import create_skill
from jojo_features.destiny import DestinyCardManager
from jojo_features.task import TaskManager

def create_test_characters():
    """创建测试角色数据"""
    characters = []
    
    # 空条承太郎
    jotaro = CharacterData(
        name="空条承太郎",
        skill_name="白金之星",
        skill_description="使用强力的白金之星进行战斗，下注时可以将下注金额翻倍获得更多筹码",
        fate_card="A♠",
        fate_effect="immediate_fold"
    )
    characters.append(Character(jotaro, create_skill("OraOraSkill")))
    
    # 迪奥
    dio = CharacterData(
        name="迪奥",
        skill_name="世界",
        skill_description="可以停止时间，在停止的时间内可以查看其他玩家的一张手牌",
        fate_card="A♥",
        fate_effect="gain_chips:100"
    )
    characters.append(Character(dio, create_skill("MudaSkill")))
    
    # 乔鲁诺·乔巴纳
    giorno = CharacterData(
        name="乔鲁诺·乔巴纳",
        skill_name="黄金体验镇魂曲",
        skill_description="将对手的行动归零，使其无法使用技能",
        fate_card="A♦",
        fate_effect="end_round"
    )
    characters.append(Character(giorno, create_skill("GoldExperienceSkill")))
    
    # 迪亚波罗
    diavolo = CharacterData(
        name="迪亚波罗",
        skill_name="绯红之王",
        skill_description="能预知十秒内的未来，可以提前知道下一张要发的牌",
        fate_card="A♣",
        fate_effect="permanent_big_blind"
    )
    characters.append(Character(diavolo, create_skill("KingCrimsonSkill")))
    
    # 乔瑟夫·乔斯达
    joseph = CharacterData(
        name="乔瑟夫·乔斯达",
        skill_name="隐者紫",
        skill_description="可以使用替身能力查看任意一位玩家的底牌",
        fate_card="J♥",
        fate_effect="peek_card"
    )
    characters.append(Character(joseph, create_skill("RunAwaySkill")))
    
    return characters

def create_test_stands():
    """创建测试替身数据"""
    stands = []
    
    # 白金之星
    star_platinum = StandData(
        name="白金之星",
        task="获得100筹码",
        reward="每次下注加倍获得的筹码"
    )
    stands.append(create_stand(star_platinum))
    
    # 世界
    the_world = StandData(
        name="世界",
        task="连续赢得3轮游戏",
        reward="可以查看其他玩家的一张手牌"
    )
    stands.append(create_stand(the_world))
    
    # 疯狂钻石
    crazy_diamond = StandData(
        name="疯狂钻石",
        task="使3名玩家弃牌",
        reward="可以保护一名玩家免受负面效果"
    )
    stands.append(create_stand(crazy_diamond))
    
    # 黄金体验镇魂曲
    gold_experience_requiem = StandData(
        name="黄金体验镇魂曲",
        task="获得一次葫芦或更好的牌型",
        reward="一轮内对手无法使用技能"
    )
    stands.append(create_stand(gold_experience_requiem))
    
    # 银色战车
    silver_chariot = StandData(
        name="银色战车",
        task="在不看牌的情况下赢得一轮",
        reward="可以把任意一张牌变成任意点数和花色"
    )
    stands.append(create_stand(silver_chariot))
    
    return stands

def test_destiny_cards():
    """测试命运牌功能"""
    print("测试命运牌系统...")
    
    # 创建测试角色和替身
    characters = create_test_characters()
    stands = create_test_stands()
    
    # 创建游戏，并指定使用的角色和替身
    player_names = ["承太郎", "迪奥", "乔鲁诺", "迪亚波罗"]
    game = Game(player_names, 
                initial_chips=1000, 
                small_blind=10, 
                big_blind=20, 
                characters=characters, 
                stands=stands)
    
    # 为玩家分配角色
    for i, player in enumerate(game.table.players):
        player.character = characters[i]
        print(f"玩家 {player.name} 选择了角色 {player.character.data.name}")
        print(f"  技能: {player.character.data.skill_name} - {player.character.data.skill_description}")
        print(f"  命运牌: {player.character.data.fate_card} - {player.character.data.fate_effect}")
    
    # 测试命运牌管理器
    destiny_manager = DestinyCardManager()
    
    # 使用覆盖牌桌的方法，主动触发某些命运牌
    # 测试情景1: 触发空条承太郎的命运牌 (A♠)
    print("\n测试情景1: 触发空条承太郎的命运牌 (A♠)")
    spade_ace = Card(Suit.SPADES, Rank.ACE)
    trigger_info = destiny_manager.check_destiny_cards(spade_ace, game.table.players, game)
    if trigger_info:
        print(f"命运牌触发: {trigger_info['result']['message']}")
    
    # 测试情景2: 触发迪奥的命运牌 (A♥)
    print("\n测试情景2: 触发迪奥的命运牌 (A♥)")
    heart_ace = Card(Suit.HEARTS, Rank.ACE)
    # 记录迪奥触发前的筹码
    dio_player = game.table.players[1]
    dio_chips_before = dio_player.chips
    trigger_info = destiny_manager.check_destiny_cards(heart_ace, game.table.players, game)
    if trigger_info:
        print(f"命运牌触发: {trigger_info['result']['message']}")
        print(f"迪奥筹码变化: {dio_chips_before} -> {dio_player.chips}")
    
    # 测试情景3: 触发乔鲁诺的命运牌 (A♦)
    print("\n测试情景3: 触发乔鲁诺的命运牌 (A♦)")
    diamond_ace = Card(Suit.DIAMONDS, Rank.ACE)
    game.table.pot = 500  # 设置一些筹码到底池
    trigger_info = destiny_manager.check_destiny_cards(diamond_ace, game.table.players, game)
    if trigger_info:
        print(f"命运牌触发: {trigger_info['result']['message']}")
        print(f"底池变化: 500 -> {game.table.pot}")
    
    # 测试情景4: 触发迪亚波罗的命运牌 (A♣)
    print("\n测试情景4: 触发迪亚波罗的命运牌 (A♣)")
    club_ace = Card(Suit.CLUBS, Rank.ACE)
    diavolo_player = game.table.players[3]
    trigger_info = destiny_manager.check_destiny_cards(club_ace, game.table.players, game)
    if trigger_info:
        print(f"命运牌触发: {trigger_info['result']['message']}")
        print(f"迪亚波罗永久大盲注状态: {diavolo_player.is_permanent_big_blind}")
    
    # 测试情景5: 触发乔瑟夫的命运牌 (J♥)
    print("\n测试情景5: 模拟乔瑟夫加入游戏并触发命运牌 (J♥)")
    # 添加乔瑟夫到游戏
    game.table.add_player("乔瑟夫", 1000)
    game.table.players[-1].character = characters[4]  # 分配乔瑟夫角色
    # 测试命运牌触发
    heart_jack = Card(Suit.HEARTS, Rank.JACK)
    trigger_info = destiny_manager.check_destiny_cards(heart_jack, game.table.players, game)
    if trigger_info:
        print(f"命运牌触发: {trigger_info['result']['message']}")

def test_task_system():
    """测试任务系统功能"""
    print("\n测试替身任务系统...")
    
    # 创建测试替身
    stands = create_test_stands()
    
    # 创建任务管理器
    task_manager = TaskManager(stands)
    
    # 初始化任务（选择3个替身作为当前游戏的活跃替身）
    task_manager.initialize_tasks(stands, 3)
    
    # 获取活跃的替身信息
    active_stands = task_manager.get_active_stands_info()
    print("当前游戏中的活跃替身:")
    for stand in active_stands:
        print(f"- {stand['name']}: 任务: {stand['task']}, 奖励: {stand['reward']}")
        print(f"  进度: {stand['progress']}, 完成状态: {'是' if stand['completed'] else '否'}, 拥有者: {stand['owner'] or '无'}")
    
    # 创建一些测试玩家
    players = [
        Player("承太郎", 1000),
        Player("迪奥", 1000),
        Player("乔鲁诺", 1000)
    ]
    
    # 模拟任务进度更新
    print("\n模拟任务进度更新...")
    
    # 模拟场景1: 玩家获得筹码
    print("\n场景1: 承太郎获得150筹码")
    task_manager.update_all_tasks("player_win", {
        "player": "承太郎",
        "amount": 150,
        "hand": "一对"
    }, players)
    
    # 模拟场景2: 玩家连胜
    print("\n场景2: 迪奥连续赢得3轮")
    for i in range(3):
        task_manager.update_all_tasks("player_win", {
            "player": "迪奥",
            "amount": 50,
            "hand": "三条"
        }, players)
    
    # 模拟场景3: 玩家使对手弃牌
    print("\n场景3: 乔鲁诺使3名玩家弃牌")
    for _ in range(3):
        task_manager.update_all_tasks("player_fold", {
            "player": "某玩家",
            "cause": "乔鲁诺加注"
        }, players)
    
    # 检查任务完成情况
    print("\n检查任务完成情况:")
    task_manager.check_task_completion(players[0])  # 检查承太郎的任务
    task_manager.check_task_completion(players[1])  # 检查迪奥的任务
    task_manager.check_task_completion(players[2])  # 检查乔鲁诺的任务
    
    # 再次获取活跃的替身信息，查看更新后的状态
    active_stands = task_manager.get_active_stands_info()
    print("\n更新后的替身状态:")
    for stand in active_stands:
        print(f"- {stand['name']}: 任务: {stand['task']}, 奖励: {stand['reward']}")
        print(f"  进度: {stand['progress']}, 完成状态: {'是' if stand['completed'] else '否'}, 拥有者: {stand['owner'] or '无'}")
    
    # 检查玩家获得的奖励
    print("\n检查玩家获得的奖励:")
    for player in players:
        if player.active_rewards:
            print(f"{player.name} 的奖励: {player.active_rewards}")

if __name__ == "__main__":
    # 测试命运牌系统
    test_destiny_cards()
    
    # 测试任务系统
    test_task_system() 