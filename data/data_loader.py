"""
数据加载器 - 负责从数据文件加载角色、技能、命运牌、替身和任务等数据
"""
import os
import csv
from typing import List, Dict, Any, Optional
import logging

from data.models import CharacterData, StandData
from jojo_features.character import Character
from jojo_features.stand import Stand, create_stand

# 数据文件路径
CHARACTER_FILE = "data/character.txt"
STAND_FILE = "data/STAND.txt"

def load_characters() -> List[Character]:
    """
    从数据文件加载角色信息
    
    返回:
        角色列表
    """
    characters = []
    
    try:
        file_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), CHARACTER_FILE)
        
        if not os.path.exists(file_path):
            logging.warning(f"角色数据文件不存在: {file_path}")
            return []
            
        with open(file_path, 'r', encoding='utf-8') as f:
            # 跳过标题行
            header = f.readline().strip().strip('"').split('\t')
            
            # 读取数据行
            for line in f:
                if not line.strip():
                    continue
                    
                fields = line.strip().strip('"').split('\t')
                if len(fields) >= 5:
                    character_data = CharacterData(
                        name=fields[0],
                        fate_card=fields[1],
                        skill_name=fields[2],
                        skill_description=fields[3],
                        fate_effect=fields[4]
                    )
                    characters.append(Character.from_data(character_data))
                    
        logging.info(f"成功加载 {len(characters)} 个角色")
        return characters
        
    except Exception as e:
        logging.error(f"加载角色数据时出错: {e}")
        return []

def load_stands() -> List[Stand]:
    """
    从数据文件加载替身信息
    
    返回:
        替身列表
    """
    stands = []
    
    try:
        file_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), STAND_FILE)
        
        if not os.path.exists(file_path):
            logging.warning(f"替身数据文件不存在: {file_path}")
            return []
            
        with open(file_path, 'r', encoding='utf-8') as f:
            # 跳过标题行
            header = f.readline().strip().strip('"').split('\t')
            
            # 读取数据行
            for line in f:
                if not line.strip():
                    continue
                    
                fields = line.strip().strip('"').split('\t')
                if len(fields) >= 3:
                    stand_data = StandData(
                        name=fields[0],
                        task=fields[1],
                        reward=fields[2]
                    )
                    stands.append(create_stand(stand_data))
                    
        logging.info(f"成功加载 {len(stands)} 个替身")
        return stands
        
    except Exception as e:
        logging.error(f"加载替身数据时出错: {e}")
        return [] 