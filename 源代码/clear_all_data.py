#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
清除论坛所有数据脚本
用于删除所有用户、帖子、回复等数据，重置论坛状态
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database import get_db_connection

def clear_all_data():
    """删除所有论坛数据"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        print("开始清除论坛所有数据...")
        
        # 按照外键约束的顺序删除数据
        # 1. 先删除回复表数据
        cursor.execute("DELETE FROM replies")
        print(f"✓ 已删除 {cursor.rowcount} 条回复记录")
        
        # 2. 删除帖子表数据
        cursor.execute("DELETE FROM posts")
        print(f"✓ 已删除 {cursor.rowcount} 条帖子记录")
        
        # 3. 删除用户操作日志
        cursor.execute("DELETE FROM user_logs")
        print(f"✓ 已删除 {cursor.rowcount} 条用户操作日志")
        
        # 4. 删除用户禁言记录
        cursor.execute("DELETE FROM user_bans")
        print(f"✓ 已删除 {cursor.rowcount} 条用户禁言记录")
        
        # 5. 最后删除用户表数据（保留admin用户）
        cursor.execute("DELETE FROM users WHERE user_type != 'admin'")
        print(f"✓ 已删除 {cursor.rowcount} 条普通用户记录")
        
        # 提交事务
        conn.commit()
        
        print("\n 数据清除完成！")
        print("所有用户（除管理员外）、帖子、回复等数据已全部删除")
        print("论坛已重置为初始状态")
        
        # 显示剩余数据统计
        cursor.execute("SELECT COUNT(*) FROM users")
        remaining_users = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM posts")
        remaining_posts = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM replies")
        remaining_replies = cursor.fetchone()[0]
        
        print(f"\n 当前数据统计：")
        print(f"   用户数量: {remaining_users}")
        print(f"   帖子数量: {remaining_posts}")
        print(f"   回复数量: {remaining_replies}")
        
        cursor.close()
        conn.close()
        
    except Exception as e:
        print(f"❌ 清除数据时发生错误: {e}")
        if 'conn' in locals():
            conn.rollback()

if __name__ == "__main__":
    print("=" * 50)
    print("校园论坛数据清除工具")
    print("=" * 50)
    
    # 确认操作
    confirm = input("\n  警告：此操作将删除所有用户、帖子和回复数据，且不可恢复！\n"
                   "请输入 'YES' 确认执行清除操作: ")
    
    if confirm == "YES":
        clear_all_data()
    else:
        print(" 操作已取消")