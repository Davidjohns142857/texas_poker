"""
定义游戏数据模型，包括角色和替身的数据结构。
"""
from dataclasses import dataclass
from typing import Optional


@dataclass
class CharacterData:
    """
    角色数据类，表示游戏中的一个角色及其属性。
    
    属性:
        name: 角色名称
        skill_name: 技能名称
        skill_description: 技能描述 
        fate_card: 命运牌表示（如 "♠A"）
        fate_effect: 命运牌效果描述
        skill_effect: 技能效果描述
    """
    name: str
    skill_name: str
    skill_description: str
    fate_card: str
    fate_effect: str
    skill_effect: Optional[str] = None
    
    def __str__(self) -> str:
        """返回角色的字符串表示"""
        return (f"角色: {self.name}\n"
                f"技能: {self.skill_name} - {self.skill_description}\n"
                f"命运牌: {self.fate_card} - {self.fate_effect}")


@dataclass
class StandData:
    """
    替身数据类，表示游戏中的一个替身及其任务与奖励。
    
    属性:
        name: 替身名称
        task: 任务描述
        reward: 奖励能力描述
    """
    name: str
    task: str
    reward: str
    
    def __str__(self) -> str:
        """返回替身的字符串表示"""
        return (f"替身: {self.name}\n"
                f"任务: {self.task}\n"
                f"奖励: {self.reward}") 