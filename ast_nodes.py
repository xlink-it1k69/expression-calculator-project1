"""Các nút của cây cú pháp trừu tượng (Abstract Syntax Tree - AST)."""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import Union


@dataclass(frozen=True)
class Number:
    value: float
    # Không dùng chuỗi gốc khi so sánh hai AST; 1, 1.0 và 1e0 có cùng giá trị.
    raw: str = field(compare=False)


@dataclass(frozen=True)
class Unary:
    op: str  # "neg" hoặc "pos"
    operand: "Expression"


@dataclass(frozen=True)
class Binary:
    op: str  # +, -, *, /, ^
    left: "Expression"
    right: "Expression"


Expression = Union[Number, Unary, Binary]

BINARY_OPERATORS = {"+", "-", "*", "/", "^"}
UNARY_OPERATORS = {"neg", "pos"}
ALL_OPERATORS = BINARY_OPERATORS | UNARY_OPERATORS


def expression_fingerprint(node: Expression):
    """Tạo biểu diễn bất biến để so sánh cấu trúc/ý nghĩa của hai AST."""
    if isinstance(node, Number):
        return ("number", node.value)
    if isinstance(node, Unary):
        return ("unary", node.op, expression_fingerprint(node.operand))
    return (
        "binary",
        node.op,
        expression_fingerprint(node.left),
        expression_fingerprint(node.right),
    )
