# Expression Calculator - Project I

Ứng dụng Python hỗ trợ kiểm tra, chuyển đổi giữa ba dạng biểu thức số học **Infix (trung tố)**, **Prefix (tiền tố)**, **Postfix (hậu tố)** và tính giá trị biểu thức.

## 1. Chức năng

- Nhập biểu thức ở dạng Infix, Prefix hoặc Postfix.
- Tự động thử nhận diện dạng biểu thức; người dùng cũng có thể chọn dạng đầu vào.
- Kiểm tra cú pháp, số lượng toán hạng/toán tử, token không hợp lệ và dấu ngoặc.
- Chuyển đổi cả ba dạng thông qua một cây cú pháp AST chung.
- Tính giá trị biểu thức mà không sử dụng `eval()`.
- Hiển thị thông báo lỗi khi cú pháp sai, chia cho 0, `0^0`, lũy thừa không có kết quả thực hoặc kết quả vượt phạm vi số thực.

## 2. Yêu cầu môi trường

- Python 3.10 trở lên (khuyến nghị Python 3.11+).
- Tkinter (thường được tích hợp cùng Python; trên một số bản Linux cần cài gói Tk riêng).
- Thư viện Lark.

Cài đặt thư viện:

```bash
python -m pip install -r requirements.txt
```

Hoặc:

```bash
python -m pip install "lark>=1.1,<2.0"
```

## 3. Chạy chương trình

Trên Windows:

```powershell
cd expression_calculator
python -m pip install -r requirements.txt
python main.py
```

Có thể chạy `run_windows.bat` sau khi đã cài thư viện.

Trên macOS/Linux:

```bash
python3 -m pip install -r requirements.txt
python3 main.py
```

## 4. Cách sử dụng

1. Nhập biểu thức vào ô nhập.
2. Chọn `Auto` để chương trình thử nhận diện hoặc chọn rõ `Infix`, `Prefix`, `Postfix`.
3. Nhấn **Phân tích & Tính**.
4. Đọc kết quả ở ba dạng và giá trị được hiển thị.

Một số ví dụ:

| Dạng | Đầu vào | Giá trị |
|---|---|---:|
| Infix | `(12 + 3) * 2 - 8 / 4` | 28 |
| Prefix | `- * + 12 3 2 / 8 4` | 28 |
| Postfix | `12 3 + 2 * 8 4 / -` | 28 |

Ba ví dụ trên biểu diễn cùng một biểu thức.

## 5. Quy ước cú pháp

### Toán hạng

- Số nguyên: `12`, `0`, `-5`.
- Số thực: `3.14`, `.5`, `2.`, `1.2e-3`.
- Không hỗ trợ biến hoặc tên hàm.

### Toán tử

| Toán tử | Ý nghĩa | Độ ưu tiên |
|---|---|---:|
| `^` | Lũy thừa, kết hợp phải | Cao nhất |
| dấu `+`, `-` một ngôi | Dương/âm | Sau lũy thừa, trước nhân chia |
| `*`, `/` | Nhân, chia | Trung bình |
| `+`, `-` hai ngôi | Cộng, trừ | Thấp nhất |

- Dấu ngoặc tròn được hỗ trợ trong Infix.
- Không hỗ trợ phép nhân ngầm định: `2(3+4)` phải viết `2 * (3+4)`.
- `^` kết hợp phải: `2^3^2` được hiểu là `2^(3^2)`.
- `-2^2` được hiểu là `-(2^2)`, còn `(-2)^2` được hiểu là lũy thừa của số âm.

### Prefix/Postfix

Trong Prefix và Postfix, **mỗi token phải được cách nhau bằng ít nhất một khoảng trắng**. Ví dụ:

- Prefix: `+ 2 * 3 4`
- Postfix: `2 3 4 * +`

Toán tử một ngôi được ghi tường minh là `neg` (đổi dấu) và `pos` (giữ dấu dương):

- Prefix: `neg ^ 2 2`
- Postfix: `2 2 ^ neg`

Số âm đứng riêng có thể nhập dưới dạng token số, ví dụ `-3`, hoặc dùng toán tử `neg` trong biểu thức ghép.

## 6. Nhận diện dạng biểu thức

Chế độ `Auto` thử phân tích lần lượt theo ba grammar/thuật toán:

- Infix: sử dụng Lark với grammar xác định độ ưu tiên và tính kết hợp.
- Prefix: phân tích từ phải sang trái bằng Stack.
- Postfix: phân tích từ trái sang phải bằng Stack.

Nếu chỉ có một cách phân tích hợp lệ, chương trình nhận diện dạng đó. Nếu nhiều cách phân tích cùng tạo ra một AST tương đương (điển hình là một toán hạng đơn như `25`), chương trình thông báo không thể phân biệt duy nhất nhưng vẫn tính được kết quả. Nếu có nhiều cách hiểu khác nhau, yêu cầu người dùng chọn dạng đầu vào.

## 7. Kiểm thử

Chạy toàn bộ unit test:

```bash
python -m unittest discover -s tests -v
```

Hoặc chạy `run_tests.bat` trên Windows.

Các nhóm kiểm thử gồm: ưu tiên toán tử, dấu ngoặc, số mũ kết hợp phải, dấu một ngôi, số thực, cú pháp sai, thiếu/thừa toán hạng, chuyển đổi vòng giữa ba dạng, chia cho 0 và lỗi miền của phép lũy thừa. Bản bàn giao hiện có 31 test và cả 31 đều đã chạy thành công trong môi trường tạo sản phẩm.

## 8. Cấu trúc thư mục

```text
expression_calculator/
├── main.py                       # Khởi chạy GUI
├── gui.py                        # Giao diện Tkinter
├── ast_nodes.py                  # Các nút AST
├── expression_parser.py          # Lark/Infix và Stack/Prefix/Postfix
├── converter.py                  # Chuyển đổi AST sang 3 dạng
├── evaluator.py                  # Tính giá trị AST
├── calculator.py                 # Tích hợp nghiệp vụ
├── validator.py                  # API kiểm tra hợp lệ
├── requirements.txt
├── REPORT.md                     # Báo cáo kỹ thuật
├── tests/
│   └── test_expression_calculator.py
├── run_windows.bat
└── run_tests.bat
```

## 9. Lưu ý kỹ thuật

- Chương trình dùng số thực dấu phẩy động IEEE-754 của Python; một số phép tính thập phân có thể có sai số làm tròn.
- Kết quả được định dạng tối đa 15 chữ số có nghĩa để hiển thị gọn.
- Chương trình không dùng `eval()` hoặc `exec()` với nội dung người dùng nhập.
- Auto-detect có giới hạn mang tính bản chất: một token số không chứa thông tin để phân biệt Infix/Prefix/Postfix. Khi cần chắc chắn về dạng, hãy chọn rõ trong giao diện.
