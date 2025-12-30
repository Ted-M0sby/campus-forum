# config.py - 数据库配置
import os
from dotenv import load_dotenv

load_dotenv()

# SQLite数据库配置
DB_CONFIG = {
    'database': 'forum.db',  # SQLite数据库文件
    'driver': 'sqlite3'      # 数据库驱动
}

# 应用配置
APP_CONFIG = {
    'debug': True,
    'secret_key': 'campus_forum_secret_key_2024',
    'host': '0.0.0.0',
    'port': 5000
}