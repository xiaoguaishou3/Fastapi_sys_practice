"""
@File   : main1013
@Author : 74775
@Date   : 2025-10-13 16:01
"""
import os
import uvicorn
from fastapi import FastAPI
from starlette.responses import RedirectResponse
from starlette.staticfiles import StaticFiles

from app.models import Admin
from fastapi_admin.providers.admin_provider import UsernamePasswordProvider
from fastapi_admin.constants import BASE_DIR
# from starlette.middleware.base import BaseHTTPMiddleware

# from app.widgets.login import authenticate_user
from app import setting
from tortoise.contrib.fastapi import register_tortoise

from fastapi_admin.app import app as admin_app



def create_app():
    app = FastAPI()

    app.mount(
        "/static",
        StaticFiles(directory=os.path.join(os.path.dirname(os.path.abspath(__file__)), "static")),
        name="static",
    )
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

    @app.get("/")
    async def index():
        return RedirectResponse(url="/admin")

    @app.on_event("startup")
    async def startup():
        await admin_app.configure(
            logo_url="/static/icon-white.svg",
            template_folders=[os.path.join(BASE_DIR, "templates")],
            favicon_url="/static/favicon.png",
            providers=[
                UsernamePasswordProvider(
                    login_logo_url="/static/xixi.png",
                    admin_model=Admin,
                )
            ],
        )


    app.mount("/admin", admin_app)
    # app.add_middleware(BaseHTTPMiddleware, dispatch=authenticate_user)

    return app
app_ = create_app()

if __name__ == "__main__":
    uvicorn.run("main1013:app_", host="127.0.0.1", port=23333)
