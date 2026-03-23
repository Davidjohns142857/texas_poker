#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
自动运行JOJO主题德州扑克游戏，处理所有输入并检测错误
"""

import os
import sys
import time
import subprocess
import traceback

def run_main_with_inputs():
    """运行main.py，自动提供所有需要的输入"""
    try:
        # 准备输入数据
        inputs = [
            "3",     # 机器人玩家数量
            "1000",  # 初始筹码
            "10",    # 小盲注
            "5",     # 最大轮数（设置小一点，避免需要太多输入）
            "测试玩家",  # 玩家名称
            "1",     # 选择角色（选择第一个角色）
            # 添加足够的游戏操作输入，每轮至少需要4次（每个玩家动作）
            "1", "1", "1", "1", # 第一轮下注阶段操作 (跟注)
            "1", "1", "1", "1", # 翻牌圈下注
            "1", "1", "1", "1", # 转牌圈下注
            "1", "1", "1", "1", # 河牌圈下注
            # 再添加几轮操作以防万一
            "1", "1", "1", "1",
            "1", "1", "1", "1",
            "1", "1", "1", "1",
            "1", "1", "1", "1",
            "1", "1", "1", "1",
            # 应对可能的其他输入需求
            "1", "1", "1", "1", "1", "1", "1", "1", "1", "1",
            "1", "1", "1", "1", "1", "1", "1", "1", "1", "1"
        ]
        
        # 转换为bytes并用换行符连接
        input_data = "\n".join(inputs).encode()
        
        # 使用subprocess运行main.py，提供预先准备的输入
        print("启动游戏...")
        process = subprocess.Popen(
            [sys.executable, "main.py"],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            shell=False
        )
        
        # 发送输入并获取输出
        stdout, stderr = process.communicate(input=input_data)
        
        # 打印输出
        print("\n输出:")
        print(stdout.decode('utf-8', errors='replace'))
        
        # 检查是否有错误
        if stderr:
            print("\n错误输出:")
            print(stderr.decode('utf-8', errors='replace'))
            return False
        
        # 检查返回码
        if process.returncode != 0:
            print(f"\n程序以非零状态退出: {process.returncode}")
            return False
            
        return True
    except Exception as e:
        print(f"运行测试时发生异常: {e}")
        traceback.print_exc()
        return False

def fix_common_issues():
    """修复常见问题"""
    fixes_applied = []
    
    # 1. 检查robot/__init__.py是否存在
    if not os.path.exists("robot/__init__.py"):
        try:
            os.makedirs("robot", exist_ok=True)
            with open("robot/__init__.py", "w", encoding="utf-8") as f:
                f.write('"""Robot玩家模块"""')
            fixes_applied.append("创建了robot/__init__.py")
        except Exception as e:
            print(f"创建robot/__init__.py时出错: {e}")
    
    # 2. 检查ui/__init__.py是否存在
    if not os.path.exists("ui/__init__.py"):
        try:
            os.makedirs("ui", exist_ok=True)
            with open("ui/__init__.py", "w", encoding="utf-8") as f:
                f.write('"""UI模块"""')
            fixes_applied.append("创建了ui/__init__.py")
        except Exception as e:
            print(f"创建ui/__init__.py时出错: {e}")
    
    # 3. 检查JSON数据文件是否存在
    data_files = {
        "data/characters.json": "角色数据(JSON)",
        "data/stands.json": "替身数据(JSON)"
    }
    
    for file_path, description in data_files.items():
        if not os.path.exists(file_path):
            print(f"警告: {description}文件不存在: {file_path}")
            fixes_applied.append(f"缺少{description}文件: {file_path}")
    
    return fixes_applied

def main():
    """主函数"""
    print("开始运行JoJo德州扑克游戏自动测试...")
    
    # 修复常见问题
    fixes = fix_common_issues()
    if fixes:
        print("\n应用了以下修复:")
        for fix in fixes:
            print(f"- {fix}")
    
    # 运行主程序
    print("\n开始测试运行...")
    success = run_main_with_inputs()
    
    if success:
        print("\n✓ 游戏成功运行，没有发现错误。")
    else:
        print("\n✗ 游戏运行过程中出现了错误。")

if __name__ == "__main__":
    main() 
