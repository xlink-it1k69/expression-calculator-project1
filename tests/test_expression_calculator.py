import math
import unittest

from calculator import calculate
from converter import convert_all
from evaluator import EvaluationError, evaluate
from expression_parser import (
    AmbiguousNotationError,
    ExpressionSyntaxError,
    detect_notation,
    parse_infix,
    parse_postfix,
    parse_prefix,
)


class InfixParsingTests(unittest.TestCase):
    def test_precedence_and_parentheses(self):
        result = calculate("2 + 3 * 4", "Infix")
        self.assertEqual(result.formatted_value, "14")
        self.assertEqual(result.prefix, "+ 2 * 3 4")
        self.assertEqual(result.postfix, "2 3 4 * +")

    def test_parentheses_change_precedence(self):
        result = calculate("(2 + 3) * 4", "Infix")
        self.assertEqual(result.formatted_value, "20")
        self.assertEqual(result.prefix, "* + 2 3 4")

    def test_power_is_right_associative(self):
        result = calculate("2 ^ 3 ^ 2", "Infix")
        self.assertEqual(result.formatted_value, "512")
        self.assertEqual(result.prefix, "^ 2 ^ 3 2")

    def test_unary_minus_has_lower_precedence_than_power(self):
        result = calculate("-2^2", "Infix")
        self.assertEqual(result.formatted_value, "-4")
        self.assertEqual(result.prefix, "neg ^ 2 2")

    def test_negative_exponent(self):
        result = calculate("2^-2", "Infix")
        self.assertEqual(result.formatted_value, "0.25")
        self.assertEqual(result.prefix, "^ 2 neg 2")

    def test_decimal_and_scientific_notation(self):
        result = calculate("1.5 * 2e1", "Infix")
        self.assertEqual(result.formatted_value, "30")

    def test_invalid_parentheses(self):
        with self.assertRaises(ExpressionSyntaxError):
            parse_infix("(1 + 2")

    def test_invalid_adjacent_numbers(self):
        with self.assertRaises(ExpressionSyntaxError):
            parse_infix("1 2")

    def test_invalid_operator_sequence(self):
        with self.assertRaises(ExpressionSyntaxError):
            parse_infix("1 + * 2")

    def test_implicit_multiplication_is_not_supported(self):
        with self.assertRaises(ExpressionSyntaxError):
            parse_infix("2(3 + 4)")


class PrefixPostfixTests(unittest.TestCase):
    def test_prefix(self):
        result = calculate("+ 2 * 3 4", "Prefix")
        self.assertEqual(result.formatted_value, "14")
        self.assertEqual(result.infix, "2 + 3 * 4")
        self.assertEqual(result.postfix, "2 3 4 * +")

    def test_postfix(self):
        result = calculate("2 3 4 * +", "Postfix")
        self.assertEqual(result.formatted_value, "14")
        self.assertEqual(result.prefix, "+ 2 * 3 4")

    def test_prefix_unary(self):
        result = calculate("neg ^ 2 2", "Prefix")
        self.assertEqual(result.formatted_value, "-4")
        self.assertEqual(result.postfix, "2 2 ^ neg")

    def test_postfix_unary(self):
        result = calculate("2 2 ^ neg", "Postfix")
        self.assertEqual(result.formatted_value, "-4")

    def test_signed_numeric_operand(self):
        result = calculate("-3 2 *", "Postfix")
        self.assertEqual(result.formatted_value, "-6")

    def test_prefix_missing_operand(self):
        with self.assertRaises(ExpressionSyntaxError):
            parse_prefix("+ 1")

    def test_postfix_missing_operand(self):
        with self.assertRaises(ExpressionSyntaxError):
            parse_postfix("1 +")

    def test_extra_operands(self):
        with self.assertRaises(ExpressionSyntaxError):
            parse_postfix("1 2")

    def test_invalid_token(self):
        with self.assertRaises(ExpressionSyntaxError):
            parse_prefix("+ 1 x")


class ConversionRoundTripTests(unittest.TestCase):
    def test_round_trip_all_notations(self):
        samples = [
            "(12 + 3) * 2 - 8 / 4",
            "-2^2 + 3 * (4 - 1)",
            "2^(1 + 2) / 4",
            "1 + (2 - (3 * 4))",
        ]
        for expression in samples:
            with self.subTest(expression=expression):
                original = parse_infix(expression)
                forms = convert_all(original)
                from_prefix = parse_prefix(forms["Prefix"])
                from_postfix = parse_postfix(forms["Postfix"])
                from_infix = parse_infix(forms["Infix"])
                self.assertEqual(original, from_prefix)
                self.assertEqual(original, from_postfix)
                self.assertEqual(original, from_infix)

    def test_parenthesized_right_child_is_preserved(self):
        result = calculate("1 - (2 - 3)", "Infix")
        self.assertEqual(result.infix, "1 - (2 - 3)")
        self.assertEqual(result.formatted_value, "2")

    def test_nested_power_is_preserved(self):
        result = calculate("(2^3)^2", "Infix")
        self.assertEqual(result.infix, "(2 ^ 3) ^ 2")
        self.assertEqual(result.formatted_value, "64")


class ValidationAndEvaluationTests(unittest.TestCase):
    def test_auto_detect_infix(self):
        detection = detect_notation("5 + 7 * 2")
        self.assertEqual(detection.notation, "Infix")

    def test_auto_detect_prefix(self):
        detection = detect_notation("+ 5 * 7 2")
        self.assertEqual(detection.notation, "Prefix")

    def test_auto_detect_postfix(self):
        detection = detect_notation("5 7 2 * +")
        self.assertEqual(detection.notation, "Postfix")

    def test_single_operand_is_equivalent_ambiguity(self):
        detection = detect_notation("25")
        self.assertTrue(detection.equivalent_candidates)
        result = calculate("25", "Auto")
        self.assertEqual(result.formatted_value, "25")

    def test_division_by_zero(self):
        with self.assertRaises(EvaluationError):
            calculate("10 / (3 - 3)", "Infix")

    def test_zero_to_zero(self):
        with self.assertRaises(EvaluationError):
            calculate("0 ^ 0", "Infix")

    def test_fractional_power_of_negative_number(self):
        with self.assertRaises(EvaluationError):
            calculate("(-4) ^ 0.5", "Infix")

    def test_no_eval_dependency(self):
        with self.assertRaises(ExpressionSyntaxError):
            parse_infix("__import__('os').system('echo unsafe')")

    def test_parentheses_missing_or_extra(self):
        for expression in ["1 + 2)", "((1 + 2)", "()"]:
            with self.subTest(expression=expression):
                with self.assertRaises(ExpressionSyntaxError):
                    parse_infix(expression)


if __name__ == "__main__":
    unittest.main()
