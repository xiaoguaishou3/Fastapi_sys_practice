"""
@File   : setting
@Author : 74775
@Date   : 2025/8/27 17:40
"""
import os

from dotenv import load_dotenv

load_dotenv()
# TODO: 数据库连接这部分的代码处理等待总结。是可复用模式
DATABASE_URL = os.getenv("DATABASE_URL")
