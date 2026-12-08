"""Chuyển đổi AST sang các cách viết Infix, Prefix và Postfix."""

from __future__ import annotations
from ast_nodes import Binary, Expression, Number, Unary


_PRECEDENCE = {
    "+": 1,
    "-": 1,
    "*": 2,
    "/": 2,
    "neg": 3,
    "pos": 3,
    "^": 4,
}


def _need_parentheses(child: Expression, parent_op: str, side: str) -> bool:
    """Quyết định thêm ngoặc để giữ nguyên cấu trúc AST khi in Infix."""
    if isinstance(child, Number):
        return False

    child_precedence = _PRECEDENCE[child.op]
    parent_precedence = _PRECEDENCE[parent_op]

    if child_precedence < parent_precedence:
        # Grammar cho phép số mũ có toán hạng phải là một biểu thức một ngôi.
        if parent_op == "^" and side == "right" and isinstance(child, Unary):
            return False
        return True
    if child_precedence > parent_precedence:
        return False

    # Cùng độ ưu tiên.
    if parent_op == "^":
        # Lũy thừa kết hợp phải: (a^b)^c cần ngoặc, a^(b^c) thì không.
        return side == "left" and isinstance(child, Binary) and child.op == "^"

    if isinstance(child, Unary):
        return True

    # Các phép hai ngôi còn lại kết hợp trái. Nhánh trái không cần ngoặc;
    # nhánh phải được ngoặc để bảo toàn chính xác cây biểu thức ban đầu.
    return side == "right"


def to_infix(node: Expression) -> str:
    if isinstance(node, Number):
        return node.raw

    if isinstance(node, Unary):
        symbol = "-" if node.op == "neg" else "+"
        child = to_infix(node.operand)
        if isinstance(node.operand, Unary):
            child = f"({child})"
        elif isinstance(node.operand, Binary) and _PRECEDENCE[node.operand.op] < _PRECEDENCE[node.op]:
            child = f"({child})"
        return symbol + child

    left = to_infix(node.left)
    right = to_infix(node.right)
    if _need_parentheses(node.left, node.op, "left"):
        left = f"({left})"
    if _need_parentheses(node.right, node.op, "right"):
        right = f"({right})"
    return f"{left} {node.op} {right}"


def to_prefix(node: Expression) -> str:
    if isinstance(node, Number):
        return node.raw
    if isinstance(node, Unary):
        return f"{node.op} {to_prefix(node.operand)}"
    return f"{node.op} {to_prefix(node.left)} {to_prefix(node.right)}"


def to_postfix(node: Expression) -> str:
    if isinstance(node, Number):
        return node.raw
    if isinstance(node, Unary):
        return f"{to_postfix(node.operand)} {node.op}"
    return f"{to_postfix(node.left)} {to_postfix(node.right)} {node.op}"


def convert_all(node: Expression) -> dict[str, str]:
    """Sinh cả ba dạng từ cùng một AST."""
    return {
        "Infix": to_infix(node),
        "Prefix": to_prefix(node),
        "Postfix": to_postfix(node),
    }
