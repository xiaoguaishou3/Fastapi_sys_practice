"""
@File   : __init__.py
@Author : 74775
@Date   : 2025/10/13 17:37
"""
from fastapi import APIRouter, Depends

from .resources import router as resources_router
from .resources import get_current_admin

router = APIRouter()
router.include_router(resources_router, dependencies=[Depends(get_current_admin)])