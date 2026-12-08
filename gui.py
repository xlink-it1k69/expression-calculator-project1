"""Giao diện desktop Tkinter cho Expression Calculator."""

from __future__ import annotations
import tkinter as tk
from tkinter import ttk, messagebox

from calculator import calculate
from expression_parser import ExpressionError


class ExpressionCalculatorApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Expression Calculator - Project I")
        self.root.geometry("980x760")
        self.root.minsize(820, 650)

        self.notation_var = tk.StringVar(value="Auto")
        self.input_var = tk.StringVar()
        self.status_var = tk.StringVar(
            value="Nhập biểu thức, chọn dạng hoặc để chương trình tự nhận diện."
        )

        self._build_ui()

    def _build_ui(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("Title.TLabel", font=("Segoe UI", 19, "bold"))
        style.configure("Section.TLabel", font=("Segoe UI", 11, "bold"))
        style.configure("Result.TLabel", font=("Segoe UI", 12, "bold"))
        style.configure("Action.TButton", font=("Segoe UI", 10, "bold"), padding=8)

        outer = ttk.Frame(self.root, padding=22)
        outer.pack(fill="both", expand=True)

        ttk.Label(
            outer,
            text="EXPRESSION CALCULATOR",
            style="Title.TLabel",
        ).pack(anchor="w")
        ttk.Label(
            outer,
            text="Chuyển đổi Infix - Prefix - Postfix và tính giá trị biểu thức số học",
        ).pack(anchor="w", pady=(4, 18))

        input_frame = ttk.LabelFrame(outer, text="1. Nhập biểu thức", padding=14)
        input_frame.pack(fill="x")

        ttk.Label(input_frame, text="Biểu thức:", style="Section.TLabel").pack(anchor="w")
        self.expression_entry = ttk.Entry(
            input_frame, textvariable=self.input_var, font=("Consolas", 14)
        )
        self.expression_entry.pack(fill="x", pady=(7, 12), ipady=5)
        self.expression_entry.bind("<Return>", lambda _event: self.process_expression())

        controls = ttk.Frame(input_frame)
        controls.pack(fill="x")
        ttk.Label(controls, text="Dạng đầu vào:").pack(side="left")
        self.notation_combo = ttk.Combobox(
            controls,
            textvariable=self.notation_var,
            values=["Auto", "Infix", "Prefix", "Postfix"],
            state="readonly",
            width=14,
        )
        self.notation_combo.pack(side="left", padx=(8, 16))

        ttk.Button(
            controls,
            text="Phân tích & Tính",
            style="Action.TButton",
            command=self.process_expression,
        ).pack(side="left")
        ttk.Button(
            controls,
            text="Xóa",
            command=self.clear_all,
        ).pack(side="left", padx=8)

        examples = ttk.Frame(input_frame)
        examples.pack(fill="x", pady=(12, 0))
        ttk.Label(examples, text="Ví dụ:").pack(side="left")
        for label, value, notation in [
            ("Infix", "(12 + 3) * 2 - 8 / 4", "Infix"),
            ("Prefix", "- * + 12 3 2 / 8 4", "Prefix"),
            ("Postfix", "12 3 + 2 * 8 4 / -", "Postfix"),
        ]:
            ttk.Button(
                examples,
                text=label,
                command=lambda v=value, n=notation: self.load_example(v, n),
            ).pack(side="left", padx=(8, 0))

        output_frame = ttk.LabelFrame(outer, text="2. Kết quả", padding=14)
        output_frame.pack(fill="both", expand=True, pady=(16, 0))

        self.detected_label = ttk.Label(
            output_frame,
            text="Dạng biểu thức: --",
            style="Section.TLabel",
        )
        self.detected_label.pack(anchor="w", pady=(0, 10))

        self.form_vars = {
            "Infix": tk.StringVar(value="--"),
            "Prefix": tk.StringVar(value="--"),
            "Postfix": tk.StringVar(value="--"),
        }
        for name in ("Infix", "Prefix", "Postfix"):
            row = ttk.Frame(output_frame)
            row.pack(fill="x", pady=5)
            ttk.Label(row, text=f"{name}:", width=9, style="Section.TLabel").pack(
                side="left", anchor="n"
            )
            value_label = ttk.Label(
                row,
                textvariable=self.form_vars[name],
                font=("Consolas", 11),
                wraplength=760,
                justify="left",
            )
            value_label.pack(side="left", fill="x", expand=True)

        ttk.Separator(output_frame).pack(fill="x", pady=14)
        result_row = ttk.Frame(output_frame)
        result_row.pack(fill="x")
        ttk.Label(result_row, text="Giá trị:", style="Section.TLabel").pack(side="left")
        self.value_label = ttk.Label(
            result_row,
            text="--",
            style="Result.TLabel",
            foreground="#146c43",
        )
        self.value_label.pack(side="left", padx=(12, 0))

        status_frame = ttk.Frame(outer)
        status_frame.pack(fill="x", pady=(12, 0))
        ttk.Label(status_frame, textvariable=self.status_var, wraplength=900).pack(
            anchor="w"
        )

        help_text = (
            "Quy ước: toán tử hai ngôi +, -, *, /, ^; hỗ trợ ngoặc và dấu + / - một ngôi. "
            "Trong Prefix/Postfix, các token cách nhau bằng dấu cách; toán tử một ngôi "
            "được ghi là neg hoặc pos."
        )
        ttk.Label(
            outer,
            text=help_text,
            wraplength=920,
            foreground="#555555",
            font=("Segoe UI", 9),
        ).pack(anchor="w", pady=(10, 0))

        self.expression_entry.focus_set()

    def load_example(self, value: str, notation: str):
        self.input_var.set(value)
        self.notation_var.set(notation)
        self.process_expression()

    def clear_all(self):
        self.input_var.set("")
        for variable in self.form_vars.values():
            variable.set("--")
        self.detected_label.config(text="Dạng biểu thức: --")
        self.value_label.config(text="--")
        self.status_var.set("Đã xóa dữ liệu. Hãy nhập biểu thức mới.")
        self.expression_entry.focus_set()

    def process_expression(self):
        text = self.input_var.get()
        notation = self.notation_var.get()
        try:
            result = calculate(text, notation)
        except ExpressionError as exc:
            self._show_error(str(exc))
            return
        except Exception as exc:  # Tránh để lỗi bất ngờ làm tắt ứng dụng.
            self._show_error(f"Đã xảy ra lỗi không mong đợi: {exc}")
            return

        self.form_vars["Infix"].set(result.infix)
        self.form_vars["Prefix"].set(result.prefix)
        self.form_vars["Postfix"].set(result.postfix)
        self.value_label.config(text=result.formatted_value)

        if result.detected_automatically:
            label = f"Dạng biểu thức: {result.input_notation} (tự động nhận diện)"
            if result.equivalent_ambiguity:
                label += " - các cách hiểu đều tương đương"
                status = (
                    "Biểu thức hợp lệ. Đây là biểu thức chỉ có một toán hạng nên "
                    "không thể phân biệt duy nhất Infix/Prefix/Postfix; kết quả không đổi."
                )
            else:
                status = "Biểu thức hợp lệ, đã chuyển đổi và tính giá trị thành công."
        else:
            label = f"Dạng biểu thức: {result.input_notation} (do người dùng chọn)"
            status = "Biểu thức hợp lệ, đã chuyển đổi và tính giá trị thành công."

        self.detected_label.config(text=label)
        self.status_var.set(status)

    def _show_error(self, message: str):
        self.detected_label.config(text="Dạng biểu thức: không xác định / không hợp lệ")
        for variable in self.form_vars.values():
            variable.set("--")
        self.status_var.set("Không thể xử lý biểu thức. Xem thông tin lỗi bên dưới.")
        self.value_label.config(text="Lỗi")
        messagebox.showerror("Biểu thức không hợp lệ", message, parent=self.root)


def main():
    root = tk.Tk()
    ExpressionCalculatorApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
