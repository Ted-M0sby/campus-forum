#!/usr/bin/env python3
# 检查和初始化数据库脚本

import sqlite3
from user_manager import UserManager

def check_database():
    """检查数据库结构和数据"""
    try:
        conn = sqlite3.connect('forum.db')
        cursor = conn.cursor()
        
        # 检查表结构
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = cursor.fetchall()
        print("数据库中的表:")
        for table in tables:
            print(f"  - {table[0]}")
        
        # 检查users表是否存在
        users_table_exists = any(table[0] == 'users' for table in tables)
        
        if not users_table_exists:
            print("\n❌ users表不存在，需要初始化数据库")
            return False
        
        # 检查users表结构
        cursor.execute("PRAGMA table_info(users)")
        columns = cursor.fetchall()
        print("\nusers表结构:")
        for col in columns:
            print(f"  - {col[1]} ({col[2]})")
        
        # 检查用户数量
        cursor.execute("SELECT COUNT(*) FROM users")
        count = cursor.fetchone()[0]
        print(f"\n用户数量: {count}")
        
        conn.close()
        
        return count > 0
        
    except Exception as e:
        print(f"检查数据库时出错: {e}")
        return False

def create_sample_users():
    """创建示例用户数据"""
    user_manager = UserManager()
    
    # 示例用户数据
    sample_users = [
        {
            'username': 'admin',
            'password': 'admin123',
            'email': 'admin@campus.edu',
            'real_name': '系统管理员',
            'user_type': 'admin'
        },
        {
            'username': 'teacher1',
            'password': 'teacher123',
            'email': 'teacher1@campus.edu',
            'real_name': '张老师',
            'user_type': 'teacher'
        },
        {
            'username': 'student1',
            'password': 'student123',
            'email': 'student1@campus.edu',
            'real_name': '李小明',
            'user_type': 'student',
            'student_id': '20230001'
        },
        {
            'username': 'student2',
            'password': 'student123',
            'email': 'student2@campus.edu',
            'real_name': '王小红',
            'user_type': 'student',
            'student_id': '20230002'
        },
        {
            'username': 'student3',
            'password': 'student123',
            'email': 'student3@campus.edu',
            'real_name': '赵小刚',
            'user_type': 'student',
            'student_id': '20230003'
        }
    ]
    
    created_count = 0
    for user_data in sample_users:
        try:
            result = user_manager.register_user(**user_data)
            if result['success']:
                print(f"✅ 创建用户成功: {user_data['username']}")
                created_count += 1
            else:
                print(f"❌ 创建用户失败 {user_data['username']}: {result['message']}")
        except Exception as e:
            print(f"❌ 创建用户时出错 {user_data['username']}: {e}")
    
    return created_count

def main():
    print("=== 校园论坛数据库检查和初始化 ===\n")
    
    # 检查数据库
    has_users = check_database()
    
    if not has_users:
        print("\n⚠️ 数据库中没有用户数据，需要创建示例用户")
        print("\n正在创建示例用户...")
        created_count = create_sample_users()
        
        if created_count > 0:
            print(f"\n✅ 成功创建了 {created_count} 个示例用户")
            print("\n现在可以测试用户管理功能了！")
        else:
            print("\n❌ 创建示例用户失败，请检查数据库连接")
    else:
        print("\n✅ 数据库中已有用户数据，可以直接测试")
    
    # 测试API接口
    print("\n=== 测试API接口 ===")
    try:
        user_manager = UserManager()
        users = user_manager.get_all_users()
        if users:
            print(f"✅ API接口正常，返回 {len(users)} 个用户")
            print("\n前3个用户信息:")
            for i, user in enumerate(users[:3]):
                print(f"  {i+1}. {user['real_name']} ({user['username']}) - {user['role']}")
        else:
            print("❌ API接口返回空数据")
    except Exception as e:
        print(f"❌ 测试API接口时出错: {e}")

if __name__ == "__main__":
    main()