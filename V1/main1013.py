"""
@File   : main0827
@Author : 74775
@Date   : 2025/8/27 17:22
"""
import uvicorn
from fastapi import FastAPI
# from starlette.middleware.base import BaseHTTPMiddleware

from app.routes.users import router as users
# from app.widgets.login import authenticate_user
from app import setting
from tortoise.contrib.fastapi import register_tortoise



def create_app():
    app = FastAPI()

    app.include_router(users)
    # TODO: add provider routers here
    # app.include_router(provider)

    register_tortoise(
        app,
        config={
            "connections": {"default": setting.DATABASE_URL},
            "apps": {
                "models": {
                    "models": ["models"],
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
    uvicorn.run("main0827:app_", reload=True)
