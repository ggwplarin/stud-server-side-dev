from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any, Callable, Dict, Optional, Tuple, Type

from .controllers import ArticlesController, CommentsController, AuthController
from .views import View


Handler = Callable[..., Any]


@dataclass
class Route:
    pattern: re.Pattern[str]
    controller_cls: Type[Any]
    action: str
    methods: Tuple[str, ...] = ("GET",)

    def match(self, path: str, method: str) -> Optional[Dict[str, Any]]:
        if method not in self.methods:
            return None
        m = self.pattern.match(path)
        if not m:
            return None
        params: Dict[str, Any] = m.groupdict()
        return params


class Router:
    def __init__(self, view: View, current_user: Any | None = None) -> None:
        self.view = view
        self.current_user = current_user
        self.routes: list[Route] = []
        self._init_routes()

    def _init_routes(self) -> None:
        self.routes.append(
            Route(
                pattern=re.compile(r"^/$"),
                controller_cls=ArticlesController,
                action="index",
                methods=("GET",),
            )
        )
        self.routes.append(
            Route(
                pattern=re.compile(r"^/articles$"),
                controller_cls=ArticlesController,
                action="index",
                methods=("GET",),
            )
        )
        self.routes.append(
            Route(
                pattern=re.compile(r"^/articles/new$"),
                controller_cls=ArticlesController,
                action="create",
                methods=("GET", "POST"),
            )
        )
        self.routes.append(
            Route(
                pattern=re.compile(r"^/articles/(?P<id>\d+)$"),
                controller_cls=ArticlesController,
                action="show",
                methods=("GET",),
            )
        )
        self.routes.append(
            Route(
                pattern=re.compile(r"^/articles/(?P<id>\d+)/edit$"),
                controller_cls=ArticlesController,
                action="edit",
                methods=("GET", "POST"),
            )
        )
        self.routes.append(
            Route(
                pattern=re.compile(r"^/articles/(?P<id>\d+)/delete$"),
                controller_cls=ArticlesController,
                action="delete",
                methods=("POST",),
            )
        )
        self.routes.append(
            Route(
                pattern=re.compile(r"^/articles/(?P<id>\d+)/comments$"),
                controller_cls=CommentsController,
                action="create",
                methods=("POST",),
            )
        )
        self.routes.append(
            Route(
                pattern=re.compile(r"^/comments/(?P<id>\d+)/edit$"),
                controller_cls=CommentsController,
                action="edit",
                methods=("GET", "POST"),
            )
        )
        self.routes.append(
            Route(
                pattern=re.compile(r"^/login$"),
                controller_cls=AuthController,
                action="login",
                methods=("GET", "POST"),
            )
        )
        self.routes.append(
            Route(
                pattern=re.compile(r"^/logout$"),
                controller_cls=AuthController,
                action="logout",
                methods=("GET",),
            )
        )
        self.routes.append(
            Route(
                pattern=re.compile(r"^/register$"),
                controller_cls=AuthController,
                action="register",
                methods=("GET", "POST"),
            )
        )

    def resolve(self, path: str, method: str) -> Tuple[Handler, Dict[str, Any]]:
        for route in self.routes:
            params = route.match(path, method)
            if params is not None:
                controller = route.controller_cls(self.view, self.current_user)
                action = getattr(controller, route.action)
                return action, params
        # fallback — 404 отдадим в сервере
        raise LookupError("No route found")
