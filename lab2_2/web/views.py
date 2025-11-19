from pathlib import Path
import re
from typing import Any, Dict, Optional


class View:
    def __init__(self, templates_dir: str | Path) -> None:
        self.templates_dir = Path(templates_dir)

    def render(
        self, template_name: str, context: Optional[Dict[str, Any]] = None
    ) -> str:
        context = dict(context or {})
        context.setdefault("title", "Мой блог")

        template_path = self.templates_dir / template_name
        content = template_path.read_text(encoding="utf-8")

        def replace(match: re.Match[str]) -> str:
            key = match.group(1).strip()
            return str(context.get(key, ""))

        return re.sub(r"{{\s*(\w+)\s*}}", replace, content)
