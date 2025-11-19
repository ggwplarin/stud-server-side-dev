from __future__ import annotations

import re
from pathlib import Path
from typing import Any, Dict, Optional


class View:
    def __init__(self, templates_dir: str | Path) -> None:
        self.templates_dir = Path(templates_dir)

    def _render_string(self, template: str, context: Dict[str, Any]) -> str:
        def resolve(key: str) -> Any:
            parts = key.split(".")
            value: Any = context.get(parts[0], "")
            for part in parts[1:]:
                if isinstance(value, dict):
                    value = value.get(part, "")
                else:
                    value = getattr(value, part, "")
            return value

        def replace(match: re.Match[str]) -> str:
            key = match.group(1).strip()
            return str(resolve(key))

        return re.sub(r"{{\s*(.*?)\s*}}", replace, template)

    def render(
        self, template_name: str, context: Optional[Dict[str, Any]] = None
    ) -> str:
        context = dict(context or {})
        context.setdefault("title", "Блог")

        template_path = self.templates_dir / template_name
        inner = self._render_string(template_path.read_text(encoding="utf-8"), context)

        base_path = self.templates_dir / "base.html"
        base_template = base_path.read_text(encoding="utf-8")
        full_context = dict(context)
        full_context.setdefault("content", inner)
        return self._render_string(base_template, full_context)
