"""
定义Character类，表示游戏中的JoJo角色及其特殊能力。
"""
from typing import Optional, List

from data.models import CharacterData
from pokergame.card import Card


class Character:
    """
    角色类，表示游戏中的JoJo角色及其特殊能力。
    
    属性:
        name: 角色名称
        skill_name: 技能名称
        skill_description: 技能描述
        destiny_card_repr: 命运牌的字符串表示（如 "♠A"）
        destiny_card_effect: 命运牌效果类型码（如 immediate_fold / gain_chips）
        destiny_card_effect_display: 命运牌效果显示文案（中文）
        destiny_card: 对应的Card对象（如果转换成功）
    """
    
    def __init__(self, name: str, skill_name: str, skill_description: str,
                destiny_card_repr: str, destiny_card_effect: str):
        """
        初始化一个角色。
        
        参数:
            name: 角色名称
            skill_name: 技能名称
            skill_description: 技能描述
            destiny_card_repr: 命运牌的字符串表示（如 "♠A"）
            destiny_card_effect: 命运牌效果描述
        """
        self.name = name
        self.skill_name = skill_name
        self.skill_description = skill_description
        self.destiny_card_repr = destiny_card_repr
        self.destiny_card_effect = destiny_card_effect
        self.destiny_card_effect_display = destiny_card_effect
        self.destiny_card: Optional[Card] = None
        self.fate_effect_type = destiny_card_effect
        self.fate_effect_params = {}
        
        # 尝试将命运牌字符串转换为Card对象
        try:
            if '/' in self.destiny_card_repr:
                # 特殊情况：多个可能的命运牌（如 "黑桃/红桃J"）
                # 暂时不转换，后续可能需要特殊处理
                pass
            else:
                from pokergame.card import Card
                self.destiny_card = Card.from_string(self.destiny_card_repr)
        except (ImportError, ValueError, AttributeError):
            # 如果转换失败，保持为None
            pass
    
    @classmethod
    def from_data(cls, data: CharacterData) -> 'Character':
        """
        从CharacterData对象创建Character实例。
        
        参数:
            data: CharacterData对象
            
        返回:
            Character实例
        """
        return cls(
            name=data.name,
            skill_name=data.skill_name,
            skill_description=data.skill_description,
            destiny_card_repr=data.fate_card,
            destiny_card_effect=data.fate_effect
        )
    
    def __str__(self) -> str:
        """返回角色的字符串表示"""
        return (f"角色: {self.name}\n"
                f"技能: {self.skill_name} - {self.skill_description}\n"
                f"命运牌: {self.destiny_card_repr} - {self.destiny_card_effect}")
    
    def __repr__(self) -> str:
        """返回角色的详细表示"""
        return f"Character(name='{self.name}', skill='{self.skill_name}', destiny_card='{self.destiny_card_repr}')"


def load_characters_from_file(filepath: str) -> List[Character]:
    """
    从JSON文件加载角色列表。

    参数:
        filepath: 角色JSON文件路径

    返回:
        Character对象列表
    """
    if not filepath.endswith(".json"):
        raise ValueError("仅支持JSON角色数据，请使用 data/characters.json")

    from data.json_loader import load_characters_json, create_character_from_json

    char_dicts = load_characters_json(filepath)
    return [create_character_from_json(item) for item in char_dicts]
