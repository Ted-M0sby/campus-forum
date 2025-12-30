# database.py
import sqlite3
from config import DB_CONFIG

def get_db_connection():
    """获取SQLite数据库连接"""
    try:
        conn = sqlite3.connect(DB_CONFIG['database'])
        conn.row_factory = sqlite3.Row  # 使结果可像字典一样访问
        return conn
    except sqlite3.Error as e:
        print(f"数据库连接错误: {e}")
        return None

def execute_query(query, params=None, fetch=True):
    """执行SQL查询的通用函数"""
    conn = get_db_connection()
    if conn is None:
        return None
    
    try:
        cursor = conn.cursor()
        cursor.execute(query, params or ())
        
        if fetch:
            if query.strip().upper().startswith('SELECT'):
                # 获取列名
                columns = [col[0] for col in cursor.description] if cursor.description else []
                rows = cursor.fetchall()
                # 转换为字典列表
                result = [dict(zip(columns, row)) for row in rows]
            else:
                # 对于非SELECT语句，返回lastrowid（INSERT）或受影响的行数
                if query.strip().upper().startswith('INSERT'):
                    result = cursor.lastrowid
                else:
                    result = cursor.rowcount
        else:
            if query.strip().upper().startswith('SELECT'):
                result = None
            else:
                # 对于非SELECT语句，返回lastrowid（INSERT）或受影响的行数
                if query.strip().upper().startswith('INSERT'):
                    result = cursor.lastrowid
                else:
                    result = cursor.rowcount
            
        conn.commit()
        return result
    except sqlite3.Error as e:
        conn.rollback()
        print(f"SQL执行错误: {e}")
        return None
    finally:
        cursor.close()
        conn.close()

def check_database_connection():
    """检查数据库连接是否正常"""
    try:
        conn = get_db_connection()
        if conn:
            conn.close()
            return True
        return False
    except:
        return False