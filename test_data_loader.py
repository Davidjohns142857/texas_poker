"""
测试数据加载模块的功能。
"""
from data.loader import load_characters, load_stands


def test_load_characters():
    """测试加载角色数据的功能"""
    try:
        characters = load_characters("data/character.txt")
        print(f"成功加载了 {len(characters)} 个角色:")
        for char in characters:
            print(f"\n{char}")
    except Exception as e:
        print(f"加载角色数据时出错: {str(e)}")


def test_load_stands():
    """测试加载替身数据的功能"""
    try:
        stands = load_stands("data/STAND.txt")
        print(f"成功加载了 {len(stands)} 个替身:")
        for stand in stands:
            print(f"\n{stand}")
    except Exception as e:
        print(f"加载替身数据时出错: {str(e)}")


if __name__ == "__main__":
    print("===== 测试角色数据加载 =====")
    test_load_characters()
    
    print("\n===== 测试替身数据加载 =====")
    test_load_stands() 