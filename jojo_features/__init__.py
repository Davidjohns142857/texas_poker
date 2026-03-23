"""
jojo_features 包，提供JoJo主题的扩展功能。

该包包含角色、技能和替身等JoJo主题的游戏元素。
"""

from .character import Character, load_characters_from_file
from .skill import Skill, TriggerPoint, create_skill
from .stand import Stand, StandReward, load_stands_from_json
from .task import TaskDefinition, TaskManager
from .game_state import GameState

__all__ = [
    'Character',
    'load_characters_from_file',
    'Skill',
    'TriggerPoint',
    'create_skill',
    'Stand',
    'StandReward',
    'load_stands_from_json',
    'TaskDefinition',
    'TaskManager',
    'GameState',
] 