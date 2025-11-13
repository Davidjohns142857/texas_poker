#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
项目清理脚本 - 删除不必要的文件和目录

警告：此脚本会删除文件！使用前请仔细检查。
建议先运行 dry_run=True 查看将要删除的文件。
"""

import os
import shutil


def cleanup_project(dry_run=True):
    """
    清理项目中不必要的文件

    参数:
        dry_run: 如果为True，只显示要删除的文件，不实际删除
    """

    # 定义要删除的文件和目录
    files_to_delete = [
        # 旧的测试日志
        "chip_flow_test_final.log",
        "chip_flow_test_fixed.log",
        "chip_flow_test_success.log",

        # 重复的文档
        "CHIP_ANALYSIS.md",
        "CHIP_FIX_SUMMARY.md",
        "CLAUDE.md",
        "deck.md",

        # 旧的测试文件（功能已整合）
        "test_data_loader.py",
        "test_game.py",
        "test_jojo_fix.py",
        "test_pokergame_basics.py",

        # 敏感文件（应该添加到.gitignore）
        # "apikey.txt",  # 注释掉，让用户手动决定

        # macOS系统文件
        ".DS_Store",
    ]

    dirs_to_delete = [
        # Python缓存目录
        "pokergame/__pycache__",
        "jojo_features/__pycache__",
        "data/__pycache__",
        "ui/__pycache__",
        "robot/__pycache__",

        # IDE配置（用户特定，但可能有用户想保留）
        # ".cursor",  # 注释掉，让用户决定
        # ".claude",  # 注释掉，让用户决定
    ]

    # 统计信息
    deleted_files = []
    deleted_dirs = []
    kept_files = []

    print("="*60)
    print("项目清理工具")
    print("="*60)
    print(f"模式: {'预览模式（不会删除文件）' if dry_run else '删除模式（会实际删除文件）'}")
    print()

    # 删除文件
    print("1. 检查文件...")
    for file_path in files_to_delete:
        if os.path.exists(file_path):
            if dry_run:
                print(f"   [预览] 将删除文件: {file_path}")
                deleted_files.append(file_path)
            else:
                try:
                    os.remove(file_path)
                    print(f"   [✓] 已删除文件: {file_path}")
                    deleted_files.append(file_path)
                except Exception as e:
                    print(f"   [✗] 删除失败: {file_path} - {e}")
        else:
            kept_files.append(file_path)

    print()

    # 删除目录
    print("2. 检查目录...")
    for dir_path in dirs_to_delete:
        if os.path.exists(dir_path):
            if dry_run:
                print(f"   [预览] 将删除目录: {dir_path}")
                deleted_dirs.append(dir_path)
            else:
                try:
                    shutil.rmtree(dir_path)
                    print(f"   [✓] 已删除目录: {dir_path}")
                    deleted_dirs.append(dir_path)
                except Exception as e:
                    print(f"   [✗] 删除失败: {dir_path} - {e}")
        else:
            kept_files.append(dir_path)

    print()
    print("="*60)
    print("清理完成")
    print("="*60)
    print(f"文件删除数: {len(deleted_files)}")
    print(f"目录删除数: {len(deleted_dirs)}")
    print(f"未找到的项: {len(kept_files)}")
    print()

    if dry_run:
        print("这是预览模式。要实际删除文件，请运行:")
        print("  python cleanup_project.py --execute")
        print()
        print("注意：删除操作不可逆！请确保你了解将要删除的文件。")


def create_gitignore():
    """创建或更新 .gitignore 文件"""

    gitignore_content = """# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python

# Distribution / packaging
dist/
build/
*.egg-info/

# Virtual environments
venv/
env/
ENV/

# IDE
.vscode/
.idea/
.cursor/
.claude/

# OS
.DS_Store
Thumbs.db

# Project specific
apikey.txt
*.log
!chip_flow_test.log

# Old data files (migrated to JSON)
character.csv
STAND.csv
"""

    with open('.gitignore', 'w', encoding='utf-8') as f:
        f.write(gitignore_content)

    print("✓ 已创建/更新 .gitignore 文件")


def main():
    """主函数"""
    import sys

    # 检查命令行参数
    execute = "--execute" in sys.argv or "-e" in sys.argv

    if not execute:
        print("⚠️  警告：这是预览模式")
        print()

    # 运行清理
    cleanup_project(dry_run=not execute)

    # 创建 .gitignore
    print()
    print("3. 创建 .gitignore...")
    create_gitignore()

    print()
    print("="*60)
    print("建议后续操作：")
    print("="*60)
    print("1. 检查 PROJECT_STRUCTURE.md 了解项目结构")
    print("2. 使用新的 JSON 数据文件（characters.json, stands.json）")
    print("3. 运行测试验证: python test_chip_flow.py")
    print("4. 将 apikey.txt 添加到 .gitignore（如果使用版本控制）")
    print()


if __name__ == "__main__":
    main()
