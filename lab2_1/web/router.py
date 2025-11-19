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
        pattern=re.compile(r"^/bye/(?P<name>[^/]+)$"),
        controller_class=MainController,
        action_name="say_bye",
    ),
]


MatchResult = Tuple[Any, Callable[..., str], Dict[str, str]]


def match_route(path: str) -> Optional[MatchResult]:
    """
    Находит маршрут по path.

    Возвращает кортеж: (controller_instance, action_callable, params_dict) или None.
    """
    for route in ROUTES:
        match = route.pattern.match(path)
        if not match:
            continue

        controller = route.controller_class()
        action = getattr(controller, route.action_name, None)
        if action is None:
            continue

        params = match.groupdict()
        return controller, action, params

    return None
