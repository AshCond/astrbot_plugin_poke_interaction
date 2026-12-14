"""发言模板引擎。

随机抽取：每次从已启用的模板里等概率随机选一条（不再有权重 / 轮换 / 洗牌袋）。

模板支持变量插值，例如 ``{sender} 又戳我，第 {count} 次了！``。
未知变量会原样保留，避免用户写错变量名时整条发言变成空白。
"""

from __future__ import annotations

import random
import re
from dataclasses import dataclass
from typing import Any, Mapping

_VAR_PATTERN = re.compile(r"\{([^{}\s]{1,32})\}")


def render_template(text: str, context: Mapping[str, Any]) -> str:
    """把 ``{var}`` 替换成上下文里的值；未知变量原样保留。"""
    if not text or "{" not in text:
        return text

    def _replace(match: re.Match[str]) -> str:
        key = match.group(1)
        if key in context:
            value = context[key]
            return "" if value is None else str(value)
        return match.group(0)

    return _VAR_PATTERN.sub(_replace, text)


@dataclass
class TemplatePool:
    """一组可抽取的发言模板。"""

    items: tuple[dict, ...]

    @property
    def enabled_items(self) -> list[dict]:
        return [item for item in self.items if item.get("enabled", True) and item.get("text")]

    def __bool__(self) -> bool:
        return bool(self.enabled_items)

    def __len__(self) -> int:
        return len(self.enabled_items)

    def pick(self, rng: random.Random | None = None) -> str | None:
        """等概率随机抽一条；池子为空时返回 ``None``。"""
        items = self.enabled_items
        if not items:
            return None
        rng = rng or random
        return str(rng.choice(items).get("text", ""))
