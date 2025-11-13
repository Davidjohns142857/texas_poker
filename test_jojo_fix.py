"""
测试JoJo特性的加载函数是否正常工作。
"""
from jojo_features import load_characters_from_file, load_stands_from_file


def test_character_loading():
    """测试角色加载功能"""
    try:
        # 使用新添加的函数从文件加载角色
        characters = load_characters_from_file("data/character.txt")
        
        print(f"成功加载了 {len(characters)} 个角色:")
        for char in characters:
            print(f"- {char.name} (技能: {char.skill_name})")
        
        return True
    except Exception as e:
        print(f"角色加载测试失败: {e}")
        return False


def test_stand_loading():
    """测试替身加载功能"""
    try:
        # 使用新添加的函数从文件加载替身
        stands = load_stands_from_file("data/STAND.txt")
        
        print(f"成功加载了 {len(stands)} 个替身:")
        for stand in stands:
            print(f"- {stand.name} (任务: {stand.task_description[:30]}...)")
        
        return True
    except Exception as e:
        print(f"替身加载测试失败: {e}")
        return False


if __name__ == "__main__":
    print("===== 测试JoJo特性加载函数 =====")
    
    print("\n测试角色加载:")
    character_test_success = test_character_loading()
    
    print("\n测试替身加载:")
    stand_test_success = test_stand_loading()
    
    if character_test_success and stand_test_success:
        print("\n所有测试通过！JoJo特性加载功能正常工作。")
    else:
        print("\n测试失败！请检查错误信息。") 