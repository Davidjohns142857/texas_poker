#!/usr/bin/env python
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
        print(f"\n成功加载 {len(stands)} 个替身")
        for stand in stands:
            print(f"  - {stand['name']}: {stand['task']['description']}")
    except Exception as e:
        print(f"加载失败: {e}")
