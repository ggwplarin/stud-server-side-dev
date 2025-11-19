import re
from dataclasses import dataclass
from typing import Any, Callable, Dict, Optional, Tuple, Type

from .controllers import MainController


@dataclass
class Route:
    pattern: re.Pattern
    controller_class: Type[Any]
    action_name: str


ROUTES = [
    Route(
        pattern=re.compile(r"^/hello/(?P<name>[^/]+)$"),
        controller_class=MainController,
        action_name="say_hello",
    ),
    Route(
        pattern=re.compile(r"^/$"),
        controller_class=MainController,
        action_name="index",
    ),
]


MatchResult = Tuple[Any, Callable[..., str], Dict[str, str]]


def match_route(path: str) -> Optional[MatchResult]:
    for route in ROUTES:
        match = route.pattern.match(path)
        if not match:
            continue

        controller = route.controller_class.with_default_view()
        action = getattr(controller, route.action_name, None)
        if action is None:
            continue

        params = match.groupdict()
        return controller, action, params

    return None
