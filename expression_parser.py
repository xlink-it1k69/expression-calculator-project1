"""Phân tích Infix bằng Lark và Prefix/Postfix bằng Stack."""

from __future__ import annotations
import math
import re
from dataclasses import dataclass
from typing import Dict, List

from lark import Lark, Transformer, UnexpectedInput, v_args

from ast_nodes import (
    BINARY_OPERATORS,
    UNARY_OPERATORS,
    Binary,
    Expression,
    Number,
    Unary,
)


class ExpressionError(ValueError):
    """Lỗi đầu vào hoặc cú pháp biểu thức."""


class ExpressionSyntaxError(ExpressionError):
    """Biểu thức không đúng cú pháp của dạng đã chọn."""


class AmbiguousNotationError(ExpressionError):
    """Không thể tự xác định duy nhất dạng biểu thức."""


MAX_EXPRESSION_LENGTH = 2000
MAX_TOKENS = 500

# Token số cho Prefix/Postfix có thể có dấu ở đầu, ví dụ -3 hoặc +2.5.
_UNSIGNED_NUMBER = r"(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?"
_SIGNED_NUMBER_RE = re.compile(rf"[+-]?{_UNSIGNED_NUMBER}\Z")

# Grammar xử lý đúng thứ tự ưu tiên:
# ^ kết hợp phải; ^ có độ ưu tiên cao hơn dấu + / - một ngôi.
# Do đó -2^2 được hiểu là -(2^2), còn 2^-2 được chấp nhận.
_INFIX_GRAMMAR = r"""
?start: sum
?sum: sum "+" product  -> add
    | sum "-" product  -> sub
    | product
?product: product "*" unary -> mul
        | product "/" unary -> div
        | unary
?unary: "+" unary -> pos
      | "-" unary -> neg
      | power
?power: atom "^" unary -> pow
      | atom
?atom: NUMBER -> number
     | "(" sum ")"
NUMBER: /(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?/
%import common.WS
%ignore WS
"""


@v_args(inline=True)
class _ASTBuilder(Transformer):
    def number(self, token):
        raw = str(token)
        value = float(raw)
        if not math.isfinite(value):
            raise ExpressionSyntaxError(f"Số '{raw}' nằm ngoài phạm vi biểu diễn.")
        return Number(value=value, raw=raw)

    def add(self, left, right):
        return Binary("+", left, right)

    def sub(self, left, right):
        return Binary("-", left, right)

    def mul(self, left, right):
        return Binary("*", left, right)

    def div(self, left, right):
        return Binary("/", left, right)

    def pow(self, left, right):
        return Binary("^", left, right)

    def neg(self, operand):
        return Unary("neg", operand)

    def pos(self, operand):
        return Unary("pos", operand)


_INFIX_PARSER = Lark(_INFIX_GRAMMAR, parser="lalr", start="start")


def _check_input_text(text: str) -> str:
    if not isinstance(text, str):
        raise ExpressionSyntaxError("Biểu thức đầu vào phải là chuỗi ký tự.")
    stripped = text.strip()
    if not stripped:
        raise ExpressionSyntaxError("Bạn chưa nhập biểu thức.")
    if len(stripped) > MAX_EXPRESSION_LENGTH:
        raise ExpressionSyntaxError(
            f"Biểu thức quá dài (tối đa {MAX_EXPRESSION_LENGTH} ký tự)."
        )
    return stripped


def parse_infix(text: str) -> Expression:
    """Phân tích biểu thức trung tố bằng grammar Lark và tạo AST."""
    source = _check_input_text(text)
    try:
        tree = _INFIX_PARSER.parse(source)
        return _ASTBuilder().transform(tree)
    except ExpressionSyntaxError:
        raise
    except UnexpectedInput as exc:
        context = exc.get_context(source, span=35).strip()
        location = f"dòng {exc.line}, cột {exc.column}"
        detail = f" tại {location}"
        if context:
            detail += f":\n{context}"
        raise ExpressionSyntaxError("Biểu thức trung tố không hợp lệ" + detail) from None
    except Exception as exc:
        # Lark bọc một số lỗi do Transformer trong VisitError.
        original = getattr(exc, "orig_exc", None)
        if isinstance(original, ExpressionSyntaxError):
            raise original
        raise ExpressionSyntaxError(f"Không thể phân tích biểu thức trung tố: {exc}") from None


def _linear_tokens(text: str, notation_name: str) -> List[str]:
    source = _check_input_text(text)
    tokens = source.split()
    if len(tokens) > MAX_TOKENS:
        raise ExpressionSyntaxError(
            f"Biểu thức có quá nhiều token (tối đa {MAX_TOKENS})."
        )
    if not tokens:
        raise ExpressionSyntaxError("Bạn chưa nhập biểu thức.")
    # Prefix/Postfix cần phân tách token bằng khoảng trắng để tránh nhập nhằng.
    if len(tokens) == 1 and re.search(r"\d[^\s]*[+*/^]", source):
        raise ExpressionSyntaxError(
            f"{notation_name} cần tách các toán tử và toán hạng bằng khoảng trắng. "
            "Ví dụ: '1 2 +' hoặc '+ 1 2'."
        )
    return tokens


def _parse_operand_token(token: str) -> Expression:
    if not _SIGNED_NUMBER_RE.fullmatch(token):
        raise ExpressionSyntaxError(
            f"Token '{token}' không phải số hợp lệ hoặc toán tử được hỗ trợ."
        )

    value = float(token)
    if not math.isfinite(value):
        raise ExpressionSyntaxError(f"Số '{token}' nằm ngoài phạm vi biểu diễn.")

    # Chuẩn hóa số có dấu thành nút một ngôi để các dạng có thể so sánh AST.
    if token.startswith("-"):
        return Unary("neg", Number(abs(value), token[1:]))
    if token.startswith("+"):
        return Unary("pos", Number(value, token[1:]))
    return Number(value, token)


def parse_prefix(text: str) -> Expression:
    """Phân tích Prefix bằng cách duyệt token từ phải sang trái và dùng Stack."""
    tokens = _linear_tokens(text, "Prefix")
    stack: List[Expression] = []

    for token in reversed(tokens):
        if token in BINARY_OPERATORS:
            if len(stack) < 2:
                raise ExpressionSyntaxError(
                    f"Prefix không hợp lệ: toán tử '{token}' thiếu toán hạng."
                )
            left = stack.pop()
            right = stack.pop()
            stack.append(Binary(token, left, right))
        elif token in UNARY_OPERATORS:
            if len(stack) < 1:
                raise ExpressionSyntaxError(
                    f"Prefix không hợp lệ: toán tử một ngôi '{token}' thiếu toán hạng."
                )
            stack.append(Unary(token, stack.pop()))
        else:
            stack.append(_parse_operand_token(token))

    if len(stack) != 1:
        raise ExpressionSyntaxError(
            "Prefix không hợp lệ: biểu thức thừa toán hạng hoặc thiếu toán tử."
        )
    return stack[0]


def parse_postfix(text: str) -> Expression:
    """Phân tích Postfix bằng Stack, duyệt token từ trái sang phải."""
    tokens = _linear_tokens(text, "Postfix")
    stack: List[Expression] = []

    for token in tokens:
        if token in BINARY_OPERATORS:
            if len(stack) < 2:
                raise ExpressionSyntaxError(
                    f"Postfix không hợp lệ: toán tử '{token}' thiếu toán hạng."
                )
            right = stack.pop()
            left = stack.pop()
            stack.append(Binary(token, left, right))
        elif token in UNARY_OPERATORS:
            if len(stack) < 1:
                raise ExpressionSyntaxError(
                    f"Postfix không hợp lệ: toán tử một ngôi '{token}' thiếu toán hạng."
                )
            stack.append(Unary(token, stack.pop()))
        else:
            stack.append(_parse_operand_token(token))

    if len(stack) != 1:
        raise ExpressionSyntaxError(
            "Postfix không hợp lệ: biểu thức thừa toán hạng hoặc thiếu toán tử."
        )
    return stack[0]


PARSERS = {
    "Infix": parse_infix,
    "Prefix": parse_prefix,
    "Postfix": parse_postfix,
}


def parse_expression(text: str, notation: str) -> Expression:
    """Phân tích biểu thức theo dạng được chỉ định."""
    if notation not in PARSERS:
        raise ExpressionSyntaxError(
            "Dạng biểu thức phải là Infix, Prefix hoặc Postfix."
        )
    return PARSERS[notation](text)


@dataclass
class DetectionResult:
    candidates: Dict[str, Expression]
    notation: str | None
    tree: Expression | None
    equivalent_candidates: bool


def detect_notation(text: str) -> DetectionResult:
    """Thử phân tích theo cả ba dạng; không đoán khi kết quả nhập nhằng."""
    candidates: Dict[str, Expression] = {}
    errors: Dict[str, str] = {}

    for notation, parser in PARSERS.items():
        try:
            candidates[notation] = parser(text)
        except ExpressionError as exc:
            errors[notation] = str(exc)

    if not candidates:
        messages = "\n".join(f"- {name}: {message}" for name, message in errors.items())
        raise ExpressionSyntaxError(
            "Không thể phân tích biểu thức theo bất kỳ dạng nào.\n" + messages
        )

    if len(candidates) == 1:
        notation, tree = next(iter(candidates.items()))
        return DetectionResult(candidates, notation, tree, False)

    trees = list(candidates.values())
    fingerprints = [
        _fingerprint_for_detection(tree) for tree in trees
    ]
    same_meaning = all(item == fingerprints[0] for item in fingerprints[1:])

    if same_meaning:
        # Ví dụ một toán hạng đơn: 25 có thể được đọc ở cả ba dạng.
        # Chọn Infix để hiển thị, nhưng thông báo rõ không thể phân biệt ký pháp.
        return DetectionResult(candidates, "Infix", candidates["Infix"], True)

    return DetectionResult(candidates, None, None, False)


def _fingerprint_for_detection(tree: Expression):
    from ast_nodes import expression_fingerprint

    return expression_fingerprint(tree)
