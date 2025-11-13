#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
将CSV格式的游戏数据转换为JSON格式，解决中文编码问题
"""

import json
import os


def convert_characters_to_json():
    """将角色CSV数据转换为JSON"""

    # 手动输入正确的角色数据（从JOJO_RULES.md和设计文档中获取）
    characters = [
        {
            "name": "空条承太郎",
            "fate_card": "梅花A",
            "skill": {
                "name": "欧拉！",
                "description": "每当场上有一张牌被翻开（开牌、发出公共牌），获得5枚筹码。",
                "trigger_point": "AFTER_CARD_REVEALED"
            },
            "fate_effect": {
                "type": "gain_chips",
                "description": "获得100枚筹码",
                "amount": 100
            }
        },
        {
            "name": "迪奥",
            "fate_card": "方块A",
            "skill": {
                "name": "木大！",
                "description": "每当一位玩家弃牌，获得5枚筹码；当有人开牌时，失去10枚筹码",
                "trigger_point": "PLAYER_FOLD"
            },
            "fate_effect": {
                "type": "gain_chips",
                "description": "获得100枚筹码",
                "amount": 100
            }
        },
        {
            "name": "乔瑟夫乔斯达",
            "fate_card": "红桃/黑桃J",
            "skill": {
                "name": "逃跑",
                "description": "当筹码数最少时，弃牌可以收回已押注筹码的一半",
                "trigger_point": "BEFORE_BETTING"
            },
            "fate_effect": {
                "type": "peek_card",
                "description": "可以观看任意一位玩家的一张底牌"
            }
        },
        {
            "name": "乔鲁诺乔巴拿",
            "fate_card": "红心A",
            "skill": {
                "name": "秧歌star",
                "description": "在开牌前，可以支付20枚筹码，让自己的一张底牌点数+1（花色不变）",
                "trigger_point": "BEFORE_SHOWDOWN"
            },
            "fate_effect": {
                "type": "card_upgrade",
                "description": "可以让自己的底牌，超越对手"
            }
        },
        {
            "name": "迪亚波罗",
            "fate_card": "梅花A",
            "skill": {
                "name": "黑帮老大",
                "description": "在河牌被派发前，可以改变自己的一张底牌的花色（点数不变）",
                "trigger_point": "BEFORE_RIVER"
            },
            "fate_effect": {
                "type": "permanent_big_blind",
                "description": "直到下一次取胜前，永远是大盲注位"
            }
        }
    ]

    # 写入JSON文件
    with open('characters.json', 'w', encoding='utf-8') as f:
        json.dump({"characters": characters}, f, ensure_ascii=False, indent=2)

    print("✓ 角色数据已转换为 characters.json")
    return characters


def convert_stands_to_json():
    """将替身CSV数据转换为JSON"""

    # 手动输入正确的替身数据
    stands = [
        {
            "name": "白金之星",
            "task": {
                "type": "consecutive_wins",
                "description": "连续赢得30次回合",
                "target": 30
            },
            "reward": {
                "description": "连续赢得一局胜注筹码后，可以选择再赢一局（胜注筹码），每局增加一次"
            }
        },
        {
            "name": "白金之星",
            "task": {
                "type": "consecutive_wins_no_fold",
                "description": "连续赢得32次回合，且没有「弃牌」",
                "target": 32
            },
            "reward": {
                "description": "连续赢得一局胜注筹码开始前，可以选择：不能加注、不能弃牌，每局增加一次"
            }
        },
        {
            "name": "暗黑意志",
            "task": {
                "type": "chip_threshold",
                "description": "拥有的筹码达到20倍",
                "target": 20
            },
            "reward": {
                "description": "在开牌前，可以选择：筹码堆数给其他任一张1-2张底牌"
            }
        }
    ]

    # 写入JSON文件
    with open('stands.json', 'w', encoding='utf-8') as f:
        json.dump({"stands": stands}, f, ensure_ascii=False, indent=2)

    print("✓ 替身数据已转换为 stands.json")
    return stands


def create_json_loader():
    """创建支持JSON格式的数据加载器"""

    loader_code = '''#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
JSON数据加载器 - 替代CSV加载器，解决编码问题
"""

import json
import os
from typing import List, Dict, Any


def load_characters_json(filepath: str = "characters.json") -> List[Dict[str, Any]]:
    """
    从JSON文件加载角色数据

    参数:
        filepath: JSON文件路径

    返回:
        角色数据字典列表
    """
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"角色数据文件不存在: {filepath}")

    with open(filepath, 'r', encoding='utf-8') as f:
        data = json.load(f)

    return data.get("characters", [])


def load_stands_json(filepath: str = "stands.json") -> List[Dict[str, Any]]:
    """
    从JSON文件加载替身数据

    参数:
        filepath: JSON文件路径

    返回:
        替身数据字典列表
    """
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"替身数据文件不存在: {filepath}")

    with open(filepath, 'r', encoding='utf-8') as f:
        data = json.load(f)

    return data.get("stands", [])


if __name__ == "__main__":
    # 测试加载
    try:
        characters = load_characters_json()
        print(f"成功加载 {len(characters)} 个角色")
        for char in characters:
            print(f"  - {char['name']}: {char['skill']['name']}")

        stands = load_stands_json()
        print(f"\\n成功加载 {len(stands)} 个替身")
        for stand in stands:
            print(f"  - {stand['name']}: {stand['task']['description']}")
    except Exception as e:
        print(f"加载失败: {e}")
'''

    with open('data/json_loader.py', 'w', encoding='utf-8') as f:
        f.write(loader_code)

    print("✓ JSON加载器已创建: data/json_loader.py")


def main():
    """主函数"""
    print("="*60)
    print("CSV to JSON 转换工具")
    print("="*60)
    print()

    # 转换角色数据
    print("1. 转换角色数据...")
    characters = convert_characters_to_json()
    print(f"   转换了 {len(characters)} 个角色\\n")

    # 转换替身数据
    print("2. 转换替身数据...")
    stands = convert_stands_to_json()
    print(f"   转换了 {len(stands)} 个替身\\n")

    # 创建JSON加载器
    print("3. 创建JSON加载器...")
    create_json_loader()
    print()

    print("="*60)
    print("转换完成！")
    print("="*60)
    print()
    print("新文件：")
    print("  - characters.json   (角色数据)")
    print("  - stands.json       (替身数据)")
    print("  - data/json_loader.py  (JSON加载器)")
    print()
    print("后续步骤：")
    print("  1. 测试JSON加载器: python data/json_loader.py")
    print("  2. 更新游戏代码使用JSON数据")
    print("  3. 测试游戏: python test_chip_flow.py")
    print("  4. 删除旧的CSV文件（可选）")
    print()


if __name__ == "__main__":
    main()
