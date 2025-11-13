"""
测试JoJo特色功能的基本结构。
"""
from jojo_features import Character, Stand
from data.loader import load_characters, load_stands


def test_characters():
    """测试角色功能"""
    try:
        # 从数据文件加载角色数据
        character_data_list = load_characters("data/character.txt")
        
        # 创建Character对象
        characters = [Character.from_data(data) for data in character_data_list]
        
        print(f"成功创建了 {len(characters)} 个角色:")
        for char in characters:
            print(f"\n{char}")
            print(f"命运牌对象: {char.destiny_card}")
    except Exception as e:
        print(f"角色测试出错: {str(e)}")


def test_stands():
    """测试替身功能"""
    try:
        # 从数据文件加载替身数据
        stand_data_list = load_stands("data/STAND.txt")
        
        # 创建Stand对象
        stands = [Stand.from_data(data) for data in stand_data_list]
        
        print(f"成功创建了 {len(stands)} 个替身:")
        for stand in stands:
            print(f"\n{stand}")
            print(f"任务类型: {stand.task_type.name}, 目标: {stand.task_params.get('target_count', '未知')}")
            
        # 模拟任务进度更新
        if stands:
            test_stand = stands[0]
            print(f"\n模拟 '{test_stand.name}' 的任务进度更新:")
            
            # 模拟10次筹码获取事件
            for i in range(10):
                updated = test_stand.update_progress({
                    'type': 'chip_gain',
                    'id': f'event_{i}',
                    'amount': 10
                })
                print(f"进度更新 {i+1}: {'成功' if updated else '失败'}, 当前进度: {test_stand.task_progress}")
            
            # 检查任务完成状态
            is_completed = test_stand.check_completion()
            print(f"任务完成状态: {'已完成' if is_completed else '未完成'}")
            
    except Exception as e:
        print(f"替身测试出错: {str(e)}")


if __name__ == "__main__":
    print("===== 测试角色功能 =====")
    test_characters()
    
    print("\n===== 测试替身功能 =====")
    test_stands() 