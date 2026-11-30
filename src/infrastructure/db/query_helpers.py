"""Query fragments shared by the admin list repositories."""

from __future__ import annotations

import re

from sqlalchemy import ColumnElement, func, or_
from sqlalchemy.sql.elements import UnaryExpression

from src.domain.enums import SortOrder


def directed(column: ColumnElement, order: SortOrder) -> UnaryExpression:
    return column.desc() if order is SortOrder.DESC else column.asc()


def contains_folded(q: str, *columns: ColumnElement) -> ColumnElement:
    """Case- and accent-insensitive substring match of ``q`` on any of ``columns`` (``%`` and ``_`` are literal)."""
    escaped = re.sub(r"([\\%_])", r"\\\1", q.strip())
    pattern = func.unaccent(func.lower(f"%{escaped}%"))
    return or_(*(func.unaccent(func.lower(col)).like(pattern, escape="\\") for col in columns))
