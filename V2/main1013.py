"""
@File   : main1013
@Author : 74775
@Date   : 2025-10-13 16:01
"""
import uvicorn
from fastapi import FastAPI

from .fastapi_admin.constants import BASE_DIR
# from starlette.middleware.base import BaseHTTPMiddleware

# from app.widgets.login import authenticate_user
from app import setting
from tortoise.contrib.fastapi import register_tortoise



def create_app():
    app = FastAPI()

    # TODO: add provider routers here
    # app.include_router(provider)

    register_tortoise(
        app,
        config={
            "connections": {"default": setting.DATABASE_URL},
            "apps": {
                "models": {
                    "models": ["app.models"],
                    "default_connection": "default",
                }
            },
        },
        generate_schemas=True,
    )

    # app.add_middleware(BaseHTTPMiddleware, dispatch=authenticate_user)

    return app
app_ = create_app()

if __name__ == "__main__":
    uvicorn.run("main1013:app_", host="127.0.0.1", port=23333, reload=True)
