"""
@File   : admin_provider
@Author : 74775
@Date   : 2025/10/15 16:07
"""
import uuid
from datetime import datetime, timedelta

from fastapi import Depends, Form
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import RedirectResponse
from starlette.status import HTTP_401_UNAUTHORIZED, HTTP_303_SEE_OTHER

from ..constants import CACHE
from ..providers import Provider
from ..template import templates
from ..utils.depends_func import get_resources, get_current_admin
from ..widgets.utils import check_password
from ..i18n import _

import typing
if typing.TYPE_CHECKING:
    from ..app import FastAPIAdmin

class UsernamePasswordProvider(Provider):
    name = "login_provider"

    access_token = "access_token"

    def __init__(
        self,
        admin_model,
        login_path="/login",
        logout_path="/logout",
        template="providers/login/login.html",
        login_title="Login to your account",
        login_logo_url: str = None,
    ):
        self.login_path = login_path
        self.logout_path = logout_path
        self.template = template
        self.admin_model = admin_model
        self.login_title = login_title
        self.login_logo_url = login_logo_url

    async def login_view(self, request: Request,):
        return templates.TemplateResponse(
            self.template,
            context={
                "request": request,
                "login_logo_url": self.login_logo_url,
                "login_title": self.login_title,
            },
        )

    async def register(self, app: "FastAPIAdmin"):
        await super(UsernamePasswordProvider, self).register(app)

        app.get(self.logout_path)(self.logout)

        app.get(self.login_path)(self.login_view)
        app.post(self.login_path)(self.login)

        app.get("/init")(self.init_view)
        app.post("/init")(self.init)

        app.get("/password")(self.password_view)
        app.post("/password")(self.password)

        app.add_middleware(BaseHTTPMiddleware, dispatch=self.auth_middleware)

    async def auth_middleware(self, request: Request, call_next):
        """
        Interception requests include:
        1. An initialization account has been created. Re-visiting /admin/init will intercept and redirect it.
        2. Access to /admin/password without logging into the administrator account will be intercepted and returned to status401.
        :param request:
        :param call_next:
        :return:
        """
        token = request.cookies.get(self.access_token)
        path = request.scope["path"]
        admin = None
        if token:
            admin_id = CACHE.get(token, 0)
            admin = await self.admin_model.get_or_none(pk=admin_id)
        request.state.admin = admin

        # 判断是否是admin用户 而且正在登录页面
        if admin and (self.login_path in path):
            return RedirectResponse(url=request.app.admin_path, status_code=HTTP_303_SEE_OTHER)

        response = await call_next(request)
        return response

    async def login(self, request: Request):
        form = await request.form()
        username = form.get("username")
        password = form.get("password")
        remember_me = form.get("remember_me")

        admin = await self.admin_model.get_or_none(username=username)
        token = request.cookies.get("access_token", uuid.uuid4().hex)

        if not admin or not check_password(password, admin.password):
            return templates.TemplateResponse(
                self.template,
                status_code=HTTP_401_UNAUTHORIZED,
                context={"request": request, "error": _("login_failed")},
            )
        response = RedirectResponse(url=request.app.admin_path, status_code=HTTP_303_SEE_OTHER)
        if remember_me == "on":
            expire = 3600 * 24 * 30
            response.set_cookie("remember_me", "on")
        else:
            expire = 3600
            response.delete_cookie("remember_me")
        response.set_cookie(
            self.access_token,
            token,
            expires=expire,
            path=request.app.admin_path,
            httponly=True,
        )
        expire_timestamp = datetime.now() + timedelta(expire)
        CACHE.update({token: admin.id})
        # await redis.set(constants.LOGIN_USER.format(token=token), admin.pk, ex=expire)
        return response

    async def create_user(self, username, password):
        return await self.admin_model.create(username=username, password=password)

    async def init_view(self, request: Request):
        exists = await self.admin_model.all().limit(1).exists()
        if exists:
            return await self.redirect_login(request)
        return templates.TemplateResponse("init.html", context={"request": request})


    async def init(self, request: Request):
        exists = await self.admin_model.all().limit(1).exists()
        if exists:
            return await self.redirect_login(request)
        form = await request.form()
        username = form.get("username")
        password = form.get("password")
        confirm_password = form.get("confirm_password")

        if password != confirm_password:
            return templates.TemplateResponse(
                "init.html",
                context={"request": request, "error": _("confirm_password_different")},
            )

        await self.create_user(username, password)
        return await self.redirect_login(request)

    async def password_view(self, request: Request, resources=Depends(get_resources)):
        return templates.TemplateResponse(
            "providers/login/password.html",
            context={
                "request": request,
                "resources": resources,
            },
        )

    async def password(
        self,
        request: Request,
        old_password: str = Form(...),
        new_password: str = Form(...),
        re_new_password: str = Form(...),
        admin = Depends(get_current_admin),
        resources = Depends(get_resources),
    ):
        if not admin:
            return RedirectResponse(url=request.app.admin_path + self.login_path, status_code=HTTP_401_UNAUTHORIZED)
        error = None
        if not check_password(old_password, admin.password):
            error = _("old_password_error")
        elif new_password != re_new_password:
            error = _("new_password_different")
        if error:
            return templates.TemplateResponse(
                "password.html",
                context={"request": request, "resources": resources, "error": error},
            )
        admin.password = new_password

        await admin.save(update_fields=["password"])

        # TODO: edit_password_success logout currently user
        return await self.logout(request)

    async def logout(self, request: Request):
        response = await self.redirect_login(request)
        response.delete_cookie(self.access_token, path=request.app.admin_path)
        token = request.cookies.get(self.access_token)
        # await request.app.redis.delete(constants.LOGIN_USER.format(token=token))
        CACHE.pop(token)
        return response


    async def redirect_login(self, request: Request):
        return RedirectResponse(url=request.app.admin_path + self.login_path, status_code=HTTP_303_SEE_OTHER)
