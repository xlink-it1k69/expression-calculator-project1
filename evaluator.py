"""Tính giá trị AST; không dùng eval() hay thực thi mã nguồn đầu vào."""

from __future__ import annotations
import math

from ast_nodes import Binary, Expression, Number, Unary


class EvaluationError(ArithmeticError):
    """Lỗi khi tính giá trị biểu thức."""


def evaluate(node: Expression) -> float:
    if isinstance(node, Number):
        return node.value

    if isinstance(node, Unary):
        value = evaluate(node.operand)
        result = -value if node.op == "neg" else value
        if not math.isfinite(result):
            raise EvaluationError("Kết quả vượt quá phạm vi số thực.")
        return result

    left = evaluate(node.left)
    right = evaluate(node.right)

    try:
        if node.op == "+":
            result = left + right
        elif node.op == "-":
            result = left - right
        elif node.op == "*":
            result = left * right
        elif node.op == "/":
            if right == 0:
                raise EvaluationError("Không thể chia cho 0.")
            result = left / right
        elif node.op == "^":
            if left == 0 and right == 0:
                raise EvaluationError("Biểu thức 0^0 không được xác định trong chương trình.")
            result = math.pow(left, right)
        else:
            raise EvaluationError(f"Toán tử '{node.op}' không được hỗ trợ.")
    except EvaluationError:
        raise
    except OverflowError:
        raise EvaluationError("Phép tính làm kết quả vượt quá phạm vi số thực.") from None
    except ValueError:
        raise EvaluationError(
            "Phép lũy thừa không có kết quả thực (ví dụ số âm mũ số thập phân)."
        ) from None

    if not math.isfinite(result):
        raise EvaluationError("Kết quả không phải số hữu hạn.")
    return result


def format_number(value: float) -> str:
    """Định dạng kết quả gọn, tránh hiển thị .0 không cần thiết."""
    if not math.isfinite(value):
        return str(value)
    if value == 0:
        return "0"
    if value.is_integer() and abs(value) < 1e16:
        return str(int(value))
    return format(value, ".15g")
