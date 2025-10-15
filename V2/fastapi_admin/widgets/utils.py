"""
@File   : utils
@Author : 74775
@Date   : 2025/10/15 16:42
"""
import bcrypt


def check_password(password: str, password_hash: str):
    return bcrypt.checkpw(password.encode(), password_hash.encode())

