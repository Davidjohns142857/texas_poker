"""
JSON 数据加载兼容入口。

历史上该模块加载 txt/csv 数据；现已统一到 data/*.json。
"""
from typing import List

from data.json_loader import load_all_game_data


def load_characters() -> List['Character']:
    """
    加载角色（来自 data/characters.json）。
    """
    return load_all_game_data()["characters"]


def load_stands() -> List['Stand']:
    """
    加载替身（来自 data/stands.json）。
    """
    return load_all_game_data()["stands"]
