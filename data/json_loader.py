"""
JSON数据加载器

从 characters.json 和 stands.json 加载游戏数据
"""
import json
import os
from typing import List, Dict, Any


def load_json_file(filepath: str) -> Dict[str, Any]:
    """
    加载 JSON 文件

    参数:
        filepath: JSON 文件路径

    返回:
        解析后的 JSON 数据
    """
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"文件不存在: {filepath}")

    with open(filepath, 'r', encoding='utf-8') as f:
        return json.load(f)


def load_characters_json(filepath: str = "data/characters.json") -> List[Dict[str, Any]]:
    """
    从 JSON 文件加载角色数据

    参数:
        filepath: characters.json 文件路径

    返回:
        角色数据列表
    """
    data = load_json_file(filepath)
    return data.get('characters', [])


def load_stands_json(filepath: str = "data/stands.json") -> List[Dict[str, Any]]:
    """
    从 JSON 文件加载替身数据

    参数:
        filepath: stands.json 文件路径

    返回:
        替身数据列表
    """
    data = load_json_file(filepath)
    return data.get('stands', [])


# ========== 对象创建函数 ==========


def create_character_from_json(char_data: Dict[str, Any]) -> 'Character':
    """
    从 JSON 数据创建 Character 对象

    参数:
        char_data: 角色 JSON 数据

    返回:
        Character 对象
    """
    from jojo_features.character import Character
    from pokergame.card import Card, Suit, Rank

    # 解析命运牌
    fate_card_data = char_data['fate_card']
    fate_card = None

    # 处理多选命运牌（如 "SPADES|HEARTS"）
    if '|' in fate_card_data['suit'] or '|' in fate_card_data.get('rank', ''):
        # 多选情况，暂不创建Card对象，保留字符串表示
        # Character类会在内部尝试解析，这里不强制转换
        pass
    else:
        # 单一命运牌，创建Card对象
        suit = getattr(Suit, fate_card_data['suit'])
        rank = getattr(Rank, fate_card_data['rank'])
        fate_card = Card(suit, rank)

    # 创建角色对象
    character = Character(
        name=char_data['name'],
        skill_name=char_data['skill']['name'],
        skill_description=char_data['skill']['display_description'],
        destiny_card_repr=char_data['fate_card']['display'],
        destiny_card_effect=char_data['fate_effect']['type']
    )

    # 设置命运牌Card对象（如果成功解析的话）
    if fate_card is not None:
        character.destiny_card = fate_card

    # 添加额外的元数据（用于技能实现）
    character.id = char_data['id']
    character.skill_tech_description = char_data['skill']['description']
    character.skill_trigger_points = char_data['skill'].get('trigger_points', [])
    character.skill_effect_type = char_data['skill'].get('effect_type', '')
    character.skill_effect_params = char_data['skill'].get('effect_params', {})

    character.fate_effect_tech_description = char_data['fate_effect']['description']
    character.fate_effect_params = char_data['fate_effect'].get('effect_params', {})
    character.fate_effect_type = char_data['fate_effect']['type']
    character.fate_card_display = char_data['fate_card']['display']
    character.destiny_card_effect_display = char_data['fate_effect']['display_description']

    return character


def create_stands_from_json(stands_data: List[Dict[str, Any]]) -> List['Stand']:
    """
    从 JSON 数据创建 Stand 对象列表

    参数:
        stands_data: 替身 JSON 数据列表

    返回:
        Stand 对象列表
    """
    from jojo_features.stand import load_stands_from_json
    return load_stands_from_json(stands_data)


# ========== 便利函数 ==========


def load_all_game_data(characters_path: str = "data/characters.json",
                      stands_path: str = "data/stands.json") -> Dict[str, Any]:
    """
    加载所有游戏数据

    参数:
        characters_path: characters.json 路径
        stands_path: stands.json 路径

    返回:
        包含所有游戏数据的字典
    """
    characters_json = load_characters_json(characters_path)
    stands_json = load_stands_json(stands_path)

    characters = [create_character_from_json(c) for c in characters_json]
    stands = create_stands_from_json(stands_json)

    return {
        'characters': characters,
        'stands': stands,
        'characters_json': characters_json,
        'stands_json': stands_json
    }


if __name__ == "__main__":
    # 测试加载
    try:
        data = load_all_game_data()
        print(f"✓ 成功加载 {len(data['characters'])} 个角色")
        for char in data['characters']:
            print(f"  - {char.name}: {char.skill_name}")

        print(f"\n✓ 成功加载 {len(data['stands'])} 个替身")
        for stand in data['stands']:
            print(f"  - {stand.name}: {stand.task.display_description}")

        print("\n数据加载测试成功！")
    except Exception as e:
        print(f"✗ 加载失败: {e}")
        import traceback
        traceback.print_exc()
