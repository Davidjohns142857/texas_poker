"""
统一数据加载入口（JSON）。

该模块保留旧函数名以兼容历史调用，但只支持 JSON 数据文件。
"""
from typing import List

from data.json_loader import (
    load_characters_json,
    load_stands_json,
    create_character_from_json,
    create_stands_from_json,
)


class DataLoader:
    @staticmethod
    def load_characters(filepath: str = "data/characters.json") -> List['Character']:
        if not filepath.endswith(".json"):
            raise ValueError("仅支持 JSON 角色数据，请使用 data/characters.json")
        return [create_character_from_json(item) for item in load_characters_json(filepath)]

    @staticmethod
    def load_stands(filepath: str = "data/stands.json") -> List['Stand']:
        if not filepath.endswith(".json"):
            raise ValueError("仅支持 JSON 替身数据，请使用 data/stands.json")
        return create_stands_from_json(load_stands_json(filepath))


def load_characters(filepath: str = "data/characters.json") -> List['Character']:
    return DataLoader.load_characters(filepath)


def load_stands(filepath: str = "data/stands.json") -> List['Stand']:
    return DataLoader.load_stands(filepath)
