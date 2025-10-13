"""
@File   : resources
@Author : 74775
@Date   : 2025/10/13 17:38
"""
from typing import Optional

from fastapi import APIRouter, Depends, Path, HTTPException
from starlette.status import HTTP_401_UNAUTHORIZED
from tortoise import Model, Tortoise
from starlette.requests import Request

router = APIRouter()


def get_model(resource: Optional[str] = Path(...)):
    if not resource:
        return
    for app, models in Tortoise.apps.items():
        models = {key.lower(): val for key, val in models.items()}
        model = models.get(resource)
        if model:
            return model


def get_current_admin(request: Request):
    admin = request.state.admin
    if not admin:
        raise HTTPException(status_code=HTTP_401_UNAUTHORIZED)
    return admin


@router.get("/{resource}/list")
async def list_view(resource: str):
    pass


@router.post("/{resource}/update/{pk}")
async def update(resource: str, pk: str = Path(...)):
    pass


@router.get("/{resource}/update/{pk}")
async def update_view(resource: str, pk: str = Path(...)):
    pass


@router.post("/{resource}/create")
async def create(resource: str):
    pass


@router.get("/{resource}/create")
async def create_view(resource: str):
    pass

@router.delete("/{resource}/delete/{pk}")
async def delete(resource: str, pk: str = Path(...)):
    pass

@router.delete("/{resource}/delete")
async def bulk_delete(request: Request, ids: str, model: Model = Depends(get_model)):
    pass
