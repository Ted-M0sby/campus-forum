#!/usr/bin/env python3
# 修复用户数据脚本

import sqlite3
from user_manager import UserManager

def delete_invalid_users():
    """删除无效的用户数据"""
    conn = sqlite3.connect('forum.db')
    cursor = conn.cursor()
    
    # 删除除了管理员之外的所有用户
    cursor.execute("DELETE FROM users WHERE username NOT IN ('admin')")
    deleted_count = cursor.rowcount
    
    # 删除相关的禁言记录和日志
    cursor.execute("DELETE FROM user_bans WHERE user_id NOT IN (SELECT user_id FROM users)")
    cursor.execute("DELETE FROM user_logs WHERE user_id NOT IN (SELECT user_id FROM users)")
    
    conn.commit()
    conn.close()
    
    return deleted_count

def create_proper_users():
    """创建正确的示例用户数据"""
    user_manager = UserManager()
    
    # 正确的示例用户数据
    proper_users = [
        {
            'username': 'teacher1',
            'password': 'teacher123',
            'email': 'zhanglaoshi@campus.edu',
            'real_name': '张老师',
            'user_type': 'teacher'
        },
        {
            'username': 'teacher2',
            'password': 'teacher123',
            'email': 'wanglaoshi@campus.edu',
            'real_name': '王老师',
            'user_type': 'teacher'
        },
        {
            'username': 'student1',
            'password': 'student123',
            'email': 'liming@campus.edu',
            'real_name': '李明',
            'user_type': 'student',
            'student_id': '20230001'
        },
        {
            'username': 'student2',
            'password': 'student123',
            'email': 'wangfang@campus.edu',
            'real_name': '王芳',
            'user_type': 'student',
            'student_id': '20230002'
        },
        {
            'username': 'student3',
            'password': 'student123',
            'email': 'zhangwei@campus.edu',
            'real_name': '张伟',
            'user_type': 'student',
            'student_id': '20230003'
        },
        {
            'username': 'student4',
            'password': 'student123',
            'email': 'lihua@campus.edu',
            'real_name': '李华',
            'user_type': 'student',
            'student_id': '20230004'
        },
        {
            'username': 'student5',
            'password': 'student123',
            'email': 'chenlei@campus.edu',
            'real_name': '陈磊',
            'user_type': 'student',
            'student_id': '20230005'
        }
    ]
    
    created_count = 0
    for user_data in proper_users:
        try:
            result = user_manager.register_user(**user_data)
            if result['success']:
                print(f"✅ 创建用户成功: {user_data['real_name']} ({user_data['username']})")
                created_count += 1
            else:
                print(f"❌ 创建用户失败 {user_data['username']}: {result['message']}")
        except Exception as e:
            print(f"❌ 创建用户时出错 {user_data['username']}: {e}")
    
    return created_count

def main():
    print("=== 修复用户数据 ===\n")
    
    # 删除无效的用户数据
    print("正在删除无效的用户数据...")
    deleted_count = delete_invalid_users()
    print(f"✅ 删除了 {deleted_count} 个无效用户")
    
    # 创建正确的用户数据
    print("\n正在创建正确的示例用户...")
    created_count = create_proper_users()
    
    if created_count > 0:
        print(f"\n✅ 成功创建了 {created_count} 个正确的示例用户")
        
        # 验证数据
        print("\n=== 验证用户数据 ===")
        conn = sqlite3.connect('forum.db')
        cursor = conn.cursor()
        cursor.execute("SELECT user_id, username, real_name, user_type, email, created_at FROM users ORDER BY created_at DESC")
        users = cursor.fetchall()
        
        print(f"\n数据库中共有 {len(users)} 个用户:")
        for user in users:
            print(f"  - {user[2]} ({user[1]}) - {user[3]} - {user[4]}")
        
        conn.close()
        
        print("\n🎉 用户数据修复完成！现在用户管理界面应该能正常显示已注册人员了。")
    else:
        print("\n❌ 创建示例用户失败")

if __name__ == "__main__":
    main()