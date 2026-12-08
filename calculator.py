"""API mức ứng dụng, dùng chung cho GUI và kiểm thử."""

from __future__ import annotations
from dataclasses import dataclass

from converter import convert_all
from evaluator import evaluate, format_number
from expression_parser import (
    AmbiguousNotationError,
    DetectionResult,
    Expression,
    ExpressionError,
    detect_notation,
    parse_expression,
)


@dataclass
class CalculationResult:
    input_notation: str
    detected_automatically: bool
    equivalent_ambiguity: bool
    infix: str
    prefix: str
    postfix: str
    value: float
    formatted_value: str


def calculate(text: str, notation: str = "Auto") -> CalculationResult:
    """Kiểm tra, chuyển đổi và tính giá trị một biểu thức."""
    if notation == "Auto":
        detection: DetectionResult = detect_notation(text)
        if detection.notation is None or detection.tree is None:
            possible = ", ".join(detection.candidates.keys())
            raise AmbiguousNotationError(
                "Biểu thức hợp lệ theo nhiều cách hiểu khác nhau "
                f"({possible}). Hãy chọn rõ dạng Infix, Prefix hoặc Postfix."
            )
        selected_notation = detection.notation
        tree = detection.tree
        auto = True
        equivalent_ambiguity = detection.equivalent_candidates
    else:
        selected_notation = notation
        tree = parse_expression(text, notation)
        auto = False
        equivalent_ambiguity = False

    forms = convert_all(tree)
    value = evaluate(tree)

    return CalculationResult(
        input_notation=selected_notation,
        detected_automatically=auto,
        equivalent_ambiguity=equivalent_ambiguity,
        infix=forms["Infix"],
        prefix=forms["Prefix"],
        postfix=forms["Postfix"],
        value=value,
        formatted_value=format_number(value),
    )
