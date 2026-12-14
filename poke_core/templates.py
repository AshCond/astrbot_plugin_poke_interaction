"""发言模板引擎。

抽取方式：``随机``（默认，每次等概率抽一条）与 ``顺序``（按列表顺序循环）。
不再有权重 / 洗牌袋模式。

模板支持变量插值，例如 ``{sender} 又戳我，第 {count} 次了！``。
未知变量会原样保留，避免用户写错变量名时整条发言变成空白。
"""

from __future__ import annotations

import random
import re
from dataclasses import dataclass, field
from typing import Any, Mapping

_VAR_PATTERN = re.compile(r"\{([^{}\s]{1,32})\}")

MODE_RANDOM = "随机"
MODE_SEQUENCE = "顺序"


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
    """一组可抽取的发言模板。

    ``mode`` 为 ``"随机"`` 时等概率抽取；为 ``"顺序"`` 时按启用项顺序循环。
    顺序模式的游标属于该池实例（插件按机器人号各自一套池，互不干扰）。
    """

    items: tuple[dict, ...]
    mode: str = MODE_RANDOM
    _cursor: int = field(default=0, repr=False, compare=False)

    @property
    def enabled_items(self) -> list[dict]:
        return [item for item in self.items if item.get("enabled", True) and item.get("text")]

    def __bool__(self) -> bool:
        return bool(self.enabled_items)

    def __len__(self) -> int:
        return len(self.enabled_items)

    def pick(self, rng: random.Random | None = None) -> str | None:
        items = self.enabled_items
        if not items:
            return None
        if self.mode == MODE_SEQUENCE:
            item = items[self._cursor % len(items)]
            self._cursor = (self._cursor + 1) % len(items)
            return str(item.get("text", ""))
        rng = rng or random
        return str(rng.choice(items).get("text", ""))
