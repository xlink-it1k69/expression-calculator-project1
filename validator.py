"""Các hàm tiện ích kiểm tra tính hợp lệ của biểu thức."""

from expression_parser import (
    ExpressionError,
    parse_expression,
    detect_notation,
)


def validate_expression(text: str, notation: str) -> tuple[bool, str]:
    """Trả về (hợp lệ, thông báo). notation có thể là Auto/Infix/Prefix/Postfix."""
    try:
        if notation == "Auto":
            result = detect_notation(text)
            if result.notation is None:
                names = ", ".join(result.candidates.keys())
                return False, f"Nhập nhằng giữa các dạng: {names}. Hãy chọn dạng cụ thể."
            if result.equivalent_candidates:
                return True, "Hợp lệ; không thể phân biệt duy nhất dạng vì các cách hiểu tương đương."
            return True, f"Hợp lệ; nhận diện là {result.notation}."
        parse_expression(text, notation)
        return True, f"Biểu thức {notation} hợp lệ."
    except ExpressionError as exc:
        return False, str(exc)
