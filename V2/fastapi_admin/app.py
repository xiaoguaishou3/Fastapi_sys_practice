"""
@File   : app
@Author : 74775
@Date   : 2025/10/13 16:15
"""
from typing import Dict, List, Optional, Type
from fastapi import FastAPI, Depends
from pydantic import HttpUrl
from starlette.responses import RedirectResponse
from starlette.status import HTTP_403_FORBIDDEN
from tortoise import Model
from starlette.requests import Request

from . import template, i18n
from .resources import Dropdown
from .resources import Model as ModelResource
from .resources import Resource
from .routes import router, get_current_admin
from .providers import Provider
from .template import templates
from .utils.depends_func import get_resources


class FastAPIAdmin(FastAPI):
    logo_url: str
    login_logo_url: str
    admin_path: str
    resources: List[Type[Resource]] = []
    model_resources: Dict[Type[Model], Type[Resource]] = {}
    # redis: Redis
    language_switch: bool = True
    favicon_url: Optional[HttpUrl] = None

    async def configure(
        self,
        # redis: Redis,
        logo_url: str = None,
        default_locale: str = "en_US",
        language_switch: bool = True,
        admin_path: str = "/admin",
        template_folders: Optional[List[str]] = None,
        providers: Optional[List[Provider]] = None,
        favicon_url: Optional[HttpUrl] = None,
    ):
        # self.redis = redis
        i18n.set_locale(default_locale)
        self.admin_path = admin_path
        self.language_switch = language_switch
        self.logo_url = logo_url
        self.favicon_url = favicon_url
        if template_folders:
            template.add_template_folder(*template_folders)
        await self._register_providers(providers)

    async def _register_providers(self, providers: Optional[List[Provider]] = None):
        for p in providers or []:
            await p.register(self)

    def register_resources(self, *resource: Type[Resource]):
        for r in resource:
            self.register(r)

    def _set_model_resource(self, resource: Type[Resource]):
        if issubclass(resource, ModelResource):
            self.model_resources[resource.model] = resource
        elif issubclass(resource, Dropdown):
            for r in resource.resources:
                self._set_model_resource(r)

    def register(self, resource: Type[Resource]):
        self._set_model_resource(resource)
        self.resources.append(resource)

    def get_model_resource(self, model: Type[Model]):
        r = self.model_resources.get(model)
        return r() if r else None


app = FastAPIAdmin(
    title="FastAdmin",
    description="A fast admin dashboard based on fastapi and tortoise-orm with tabler ui.",
)
app.include_router(router)

@app.get("/")
async def home(
    request: Request,
    resources=Depends(get_resources),
    admin=Depends(get_current_admin)
):
    if admin:
        return templates.TemplateResponse(
            "dashboard.html",
            context={
                "request": request,
                "resources": resources,
                "resource_label": "Dashboard",
                "page_pre_title": "overview",
                "page_title": "Dashboard",
            },
        )
    else:
        return RedirectResponse(url=request.app.admin_path + "/login", status_code=HTTP_403_FORBIDDEN)

