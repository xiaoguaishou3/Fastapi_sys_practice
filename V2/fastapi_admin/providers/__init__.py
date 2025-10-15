"""
@File   : __init__.py
@Author : 74775
@Date   : 2025/10/15 16:05
"""
import typing

if typing.TYPE_CHECKING:
    from ..app import FastAPIAdmin


class Provider:
    name = "provider"

    async def register(self, app: "FastAPIAdmin"):
        setattr(app, self.name, self)