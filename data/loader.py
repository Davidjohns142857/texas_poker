"""
数据加载模块，负责从文本文件中加载游戏配置数据。
"""
import csv
import os
import json
from typing import List, Optional, Dict, Any

from .models import CharacterData, StandData


class DataLoader:
    """
    数据加载器类，用于从文本文件中加载游戏配置数据。
    """
    
    @staticmethod
    def load_characters(filepath: str) -> List[CharacterData]:
        """
        从文本文件加载角色数据。
        
        参数:
            filepath: 文本文件路径
            
        返回:
            CharacterData对象列表
        
        异常:
            FileNotFoundError: 如果文件不存在
            UnicodeDecodeError: 如果文件编码有问题
        """
        characters = []
        
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"角色数据文件不存在: {filepath}")
        
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                lines = f.readlines()
                # 跳过表头
                header = lines[0] if lines else ""
                
                for line in lines[1:]:
                    # 去除引号并按制表符分割
                    line = line.strip()
                    if not line:
                        continue
                    
                    # 处理引号包裹的数据
                    if line.startswith('"') and line.endswith('"'):
                        line = line[1:-1]
                    
                    # 分割数据
                    row = line.split('\t')
                    
                    if len(row) >= 5:
                        character = CharacterData(
                            name=row[0],
                            fate_card=row[1],  # 这里修正了顺序，对应到实际数据结构
                            skill_name=row[2],
                            skill_description=row[3],
                            fate_effect=row[4]
                        )
                        characters.append(character)
        except UnicodeDecodeError:
            try:
                # 尝试使用其他编码
                with open(filepath, 'r', encoding='gbk') as f:
                    lines = f.readlines()
                    # 跳过表头
                    header = lines[0] if lines else ""
                    
                    for line in lines[1:]:
                        # 去除引号并按制表符分割
                        line = line.strip()
                        if not line:
                            continue
                        
                        # 处理引号包裹的数据
                        if line.startswith('"') and line.endswith('"'):
                            line = line[1:-1]
                        
                        # 分割数据
                        row = line.split('\t')
                        
                        if len(row) >= 5:
                            character = CharacterData(
                                name=row[0],
                                fate_card=row[1],
                                skill_name=row[2],
                                skill_description=row[3],
                                fate_effect=row[4]
                            )
                            characters.append(character)
            except Exception as e:
                raise Exception(f"加载角色数据时出错: {str(e)}")
        
        return characters
    
    @staticmethod
    def load_stands(filepath: str) -> List[StandData]:
        """
        从文本文件加载替身数据。
        
        参数:
            filepath: 文本文件路径
            
        返回:
            StandData对象列表
        
        异常:
            FileNotFoundError: 如果文件不存在
            UnicodeDecodeError: 如果文件编码有问题
        """
        stands = []
        
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"替身数据文件不存在: {filepath}")
        
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                lines = f.readlines()
                # 跳过表头
                header = lines[0] if lines else ""
                
                for line in lines[1:]:
                    # 去除引号并按制表符分割
                    line = line.strip()
                    if not line:
                        continue
                    
                    # 处理引号包裹的数据
                    if line.startswith('"') and line.endswith('"'):
                        line = line[1:-1]
                    
                    # 分割数据
                    row = line.split('\t')
                    
                    if len(row) >= 3:
                        stand = StandData(
                            name=row[0],
                            task=row[1],
                            reward=row[2]
                        )
                        stands.append(stand)
        except UnicodeDecodeError:
            try:
                # 尝试使用其他编码
                with open(filepath, 'r', encoding='gbk') as f:
                    lines = f.readlines()
                    # 跳过表头
                    header = lines[0] if lines else ""
                    
                    for line in lines[1:]:
                        # 去除引号并按制表符分割
                        line = line.strip()
                        if not line:
                            continue
                        
                        # 处理引号包裹的数据
                        if line.startswith('"') and line.endswith('"'):
                            line = line[1:-1]
                        
                        # 分割数据
                        row = line.split('\t')
                        
                        if len(row) >= 3:
                            stand = StandData(
                                name=row[0],
                                task=row[1],
                                reward=row[2]
                            )
                            stands.append(stand)
            except Exception as e:
                raise Exception(f"加载替身数据时出错: {str(e)}")
        
        return stands


# 方便直接使用的函数
def load_characters(filepath: str) -> List[CharacterData]:
    """从文本文件加载角色数据的便捷函数"""
    return DataLoader.load_characters(filepath)


def load_stands(filepath: str) -> List[StandData]:
    """从文本文件加载替身数据的便捷函数"""
    return DataLoader.load_stands(filepath) 