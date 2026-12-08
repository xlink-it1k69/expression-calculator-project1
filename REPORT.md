# BÁO CÁO BÀI TẬP LỚN PROJECT I

## Đề tài: Xây dựng chương trình kiểm tra, chuyển đổi và tính giá trị biểu thức số học

> **Thông tin nhóm thực hiện:** Điền họ tên, mã sinh viên, lớp học phần và giảng viên hướng dẫn trước khi nộp.

---

## TÓM TẮT

Đề tài xây dựng ứng dụng desktop cho phép người dùng nhập biểu thức số học ở một trong ba dạng trung tố (Infix), tiền tố (Prefix) hoặc hậu tố (Postfix). Chương trình kiểm tra tính hợp lệ của biểu thức, chuyển đổi giữa ba dạng biểu diễn và tính giá trị nếu biểu thức hợp lệ.

Giải pháp sử dụng thư viện Lark để phân tích cú pháp biểu thức trung tố; sử dụng cấu trúc dữ liệu Stack để kiểm tra và xây dựng cây biểu thức từ dạng tiền tố, hậu tố. Sau khi có cây cú pháp trừu tượng (Abstract Syntax Tree - AST), chương trình sinh ra cả ba dạng biểu diễn và tính toán giá trị. Giao diện người dùng được xây dựng bằng Tkinter.

**Từ khóa:** Biểu thức trung tố, biểu thức tiền tố, biểu thức hậu tố, Stack, cây biểu thức, phân tích cú pháp, Python.

## CHƯƠNG 1. GIỚI THIỆU ĐỀ TÀI

### 1.1. Đặt vấn đề

Biểu thức số học có thể được biểu diễn theo nhiều cách. Dạng trung tố đặt toán tử giữa hai toán hạng và gần với cách viết toán học thông thường. Dạng tiền tố đặt toán tử trước các toán hạng; dạng hậu tố đặt toán tử sau các toán hạng. Hai dạng tiền tố và hậu tố có thể biểu diễn thứ tự tính toán mà không cần dựa vào quy tắc ưu tiên toán tử hoặc dấu ngoặc như cách viết trung tố.

Việc chuyển đổi và tính toán các dạng biểu thức là bài toán điển hình để vận dụng Stack, cây biểu thức và kỹ thuật phân tích cú pháp. Đề tài xây dựng một chương trình hoàn chỉnh để minh họa các kiến thức này.

### 1.2. Mục tiêu

- Nhận đầu vào là biểu thức số học không chứa biến.
- Hỗ trợ Infix, Prefix và Postfix.
- Kiểm tra cú pháp và phát hiện các lỗi thường gặp.
- Chuyển đổi giữa ba dạng biểu diễn.
- Tính giá trị biểu thức hợp lệ.
- Cung cấp giao diện desktop thuận tiện cho việc trình diễn.

### 1.3. Phạm vi

Chương trình hỗ trợ toán hạng là số nguyên và số thực, gồm cả dạng khoa học; toán tử hai ngôi `+`, `-`, `*`, `/`, `^`; toán tử một ngôi `+`, `-`; và dấu ngoặc tròn trong Infix. Chương trình không xử lý biến, hàm toán học, phép modulo, toán tử logic hoặc phép nhân ngầm định.

### 1.4. Công nghệ sử dụng

- **Python:** ngôn ngữ triển khai.
- **Lark:** thư viện phân tích cú pháp theo grammar cho Infix.
- **Stack:** cấu trúc dữ liệu xử lý Prefix và Postfix.
- **Tkinter/ttk:** xây dựng giao diện desktop.
- **unittest:** kiểm thử tự động.

## CHƯƠNG 2. PHÂN TÍCH YÊU CẦU

### 2.1. Yêu cầu chức năng

| Mã | Chức năng | Mô tả |
|---|---|---|
| F01 | Nhập biểu thức | Nhập chuỗi biểu thức số học |
| F02 | Chọn/nhận diện dạng | Chọn Auto, Infix, Prefix hoặc Postfix |
| F03 | Kiểm tra hợp lệ | Kiểm tra token, cú pháp, ngoặc, số lượng toán hạng/toán tử |
| F04 | Chuyển đổi | Sinh Infix, Prefix và Postfix từ cùng một biểu thức |
| F05 | Tính toán | Tính giá trị của biểu thức hợp lệ |
| F06 | Thông báo lỗi | Hiển thị lỗi cú pháp hoặc lỗi số học |
| F07 | Hiển thị kết quả | Hiển thị ba dạng biểu thức và giá trị |

### 2.2. Yêu cầu phi chức năng

- Giao diện đơn giản, có thể sử dụng khi demo.
- Tách module để thuận tiện kiểm thử và bảo trì.
- Không thực thi chuỗi đầu vào như mã Python.
- Thông báo lỗi dễ hiểu.
- Kết quả chuyển đổi phải bảo toàn ý nghĩa và thứ tự thực hiện phép toán.

### 2.3. Quy ước biểu thức

| Nhóm | Quy ước |
|---|---|
| Toán hạng | Số nguyên, số thực, dạng khoa học |
| Toán tử hai ngôi | `+`, `-`, `*`, `/`, `^` |
| Toán tử một ngôi | `+`, `-` trong Infix; `pos`, `neg` trong Prefix/Postfix |
| Dấu ngoặc | `(`, `)` trong Infix |
| Phân tách token tuyến tính | Mỗi toán tử/toán hạng Prefix hoặc Postfix cách nhau bằng khoảng trắng |

Độ ưu tiên từ cao xuống thấp: lũy thừa; dấu một ngôi; nhân/chia; cộng/trừ. Lũy thừa kết hợp phải. Vì vậy `2^3^2` được hiểu là `2^(3^2)`; `-2^2` được hiểu là `-(2^2)`.

## CHƯƠNG 3. THIẾT KẾ GIẢI PHÁP

### 3.1. Ý tưởng tổng thể

Thay vì viết các thuật toán chuyển đổi độc lập cho từng cặp dạng, chương trình phân tích biểu thức đầu vào thành một cây AST chung. Từ AST này, chương trình có thể:

1. Duyệt tiền thứ tự để sinh Prefix.
2. Duyệt hậu thứ tự để sinh Postfix.
3. Duyệt cây và chèn ngoặc hợp lý để sinh Infix.
4. Duyệt cây đệ quy để tính giá trị.

Cách tiếp cận này giảm sự trùng lặp và giúp các chức năng dùng chung một mô hình biểu diễn.

### 3.2. Cấu trúc dữ liệu AST

AST gồm ba loại nút:

- `Number(value, raw)`: nút toán hạng số.
- `Unary(op, operand)`: nút toán tử một ngôi `neg` hoặc `pos`.
- `Binary(op, left, right)`: nút toán tử hai ngôi.

Ví dụ biểu thức `(2 + 3) * 4` có cây:

```text
          *
        /   \
       +     4
     /   \
    2     3
```

### 3.3. Phân tích Infix bằng Lark

Lark được cấu hình bằng grammar mô tả cấu trúc biểu thức. Grammar phân tầng thành các mức tổng, tích, toán tử một ngôi, lũy thừa và toán hạng. Cấu trúc tầng này mã hóa độ ưu tiên toán tử; quy tắc lũy thừa gọi đệ quy ở phía toán hạng phải để tạo tính kết hợp phải.

Nếu chuỗi sai cấu trúc, Lark phát sinh lỗi phân tích cú pháp. Chương trình chuyển lỗi này thành thông báo cho người dùng. Khi hợp lệ, một Transformer tạo các nút AST tương ứng.

### 3.4. Phân tích Prefix bằng Stack

Thuật toán duyệt dãy token từ phải sang trái:

1. Nếu gặp số, tạo nút Number và đẩy vào Stack.
2. Nếu gặp toán tử một ngôi, lấy một nút ở đỉnh Stack, tạo nút Unary rồi đẩy lại.
3. Nếu gặp toán tử hai ngôi, lấy hai nút ở đỉnh Stack. Nút lấy ra đầu tiên là cây con trái, nút tiếp theo là cây con phải; tạo nút Binary rồi đẩy lại.
4. Kết thúc, biểu thức hợp lệ khi Stack có đúng một cây.

Nếu Stack không đủ nút tại lúc gặp toán tử, biểu thức thiếu toán hạng. Nếu sau khi duyệt còn nhiều hơn một cây, biểu thức thừa toán hạng hoặc thiếu toán tử.

### 3.5. Phân tích Postfix bằng Stack

Thuật toán duyệt token từ trái sang phải:

1. Nếu gặp số, tạo nút Number và đẩy vào Stack.
2. Nếu gặp toán tử một ngôi, lấy một nút và tạo nút Unary.
3. Nếu gặp toán tử hai ngôi, lấy nút phải trước, sau đó lấy nút trái; tạo nút Binary và đẩy lại.
4. Kết thúc, Stack phải có đúng một cây.

Thứ tự lấy toán hạng là quan trọng đối với phép trừ, chia và lũy thừa.

### 3.6. Chuyển đổi từ AST

**Prefix:** duyệt nút hiện tại, cây con trái, cây con phải. Với nút một ngôi, in toán tử trước toán hạng.

**Postfix:** duyệt cây con trái, cây con phải, nút hiện tại. Với nút một ngôi, in toán hạng trước toán tử.

**Infix:** in toán hạng và toán tử theo thứ tự trung tố. Chương trình dựa trên độ ưu tiên và tính kết hợp để chèn ngoặc khi cần. Đối với toán hạng phải có cùng độ ưu tiên, chương trình chủ động thêm ngoặc để bảo toàn chính xác cấu trúc cây; với lũy thừa, ngoặc được xử lý theo tính kết hợp phải.

### 3.7. Tính giá trị AST

Hàm `evaluate` được định nghĩa đệ quy:

- Number: trả về giá trị số.
- Unary: tính toán hạng con rồi đổi dấu hoặc giữ dấu.
- Binary: tính hai cây con rồi thực hiện phép toán tương ứng.

Các tình huống được kiểm tra riêng gồm chia cho 0, `0^0`, lũy thừa số âm với số mũ không nguyên, tràn số và kết quả không hữu hạn. Chương trình không gọi `eval()` hoặc `exec()`.

### 3.8. Tự động nhận diện dạng

Ở chế độ Auto, chương trình thử ba bộ phân tích. Nếu chỉ một bộ phân tích chấp nhận chuỗi, dạng đó được nhận diện. Nếu nhiều bộ phân tích tạo ra cùng AST (chẳng hạn đầu vào chỉ có một số), chương trình thông báo rằng ký pháp không thể phân biệt nhưng kết quả vẫn xác định. Nếu nhiều cách phân tích tạo ra các AST khác nhau, người dùng phải chọn rõ dạng đầu vào.

Đây là cách xử lý thận trọng vì không phải mọi chuỗi đều mang đủ thông tin để tự xác định duy nhất một notation.

## CHƯƠNG 4. CÀI ĐẶT CHƯƠNG TRÌNH

### 4.1. Cấu trúc module

| Tệp | Vai trò |
|---|---|
| `main.py` | Khởi chạy chương trình |
| `gui.py` | Giao diện Tkinter |
| `ast_nodes.py` | Định nghĩa các loại nút AST |
| `expression_parser.py` | Grammar Lark và Stack parser |
| `converter.py` | Sinh ba dạng biểu thức |
| `evaluator.py` | Tính giá trị và xử lý lỗi số học |
| `validator.py` | API kiểm tra hợp lệ |
| `calculator.py` | Tích hợp phân tích, chuyển đổi, tính toán |
| `tests/` | Bộ kiểm thử tự động |

### 4.2. Luồng xử lý

1. Người dùng nhập biểu thức và chọn dạng đầu vào hoặc chế độ tự nhận diện.
2. Bộ phân tích cú pháp phù hợp được gọi: Lark cho Infix, Stack cho Prefix/Postfix.
3. Nếu biểu thức không hợp lệ, chương trình dừng và hiển thị thông báo lỗi.
4. Nếu hợp lệ, biểu thức được biểu diễn thành cây AST.
5. Từ AST, chương trình sinh cả Infix, Prefix, Postfix và tính giá trị.
6. Giao diện hiển thị ba dạng biểu thức cùng kết quả tính toán.

### 4.3. Giao diện

Giao diện gồm ô nhập biểu thức, danh sách chọn dạng đầu vào, nút phân tích/tính, nút xóa và các nút ví dụ. Khu vực kết quả hiển thị dạng đầu vào, ba biểu diễn sau chuyển đổi và giá trị biểu thức. Khi dữ liệu sai, ứng dụng hiển thị hộp thoại lỗi.

### 4.4. Cài đặt và chạy

Yêu cầu Python 3.10 trở lên và thư viện Lark. Cài đặt bằng:

```bash
python -m pip install -r requirements.txt
```

Khởi động ứng dụng:

```bash
python main.py
```

Chạy kiểm thử:

```bash
python -m unittest discover -s tests -v
```

## CHƯƠNG 5. KIỂM THỬ

### 5.1. Kiểm thử chuyển đổi và tính giá trị

| STT | Dạng | Đầu vào | Kết quả mong đợi |
|---:|---|---|---:|
| 1 | Infix | `2 + 3 * 4` | 14 |
| 2 | Infix | `(2 + 3) * 4` | 20 |
| 3 | Prefix | `+ 2 * 3 4` | 14 |
| 4 | Postfix | `2 3 4 * +` | 14 |
| 5 | Infix | `2 ^ 3 ^ 2` | 512 |
| 6 | Infix | `-2^2` | -4 |
| 7 | Infix | `2^-2` | 0.25 |
| 8 | Infix | `1.5 * 2e1` | 30 |
| 9 | Postfix | `-3 2 *` | -6 |
| 10 | Infix | `1 - (2 - 3)` | 2 |

### 5.2. Kiểm thử dữ liệu không hợp lệ

| STT | Đầu vào | Dạng | Lỗi cần phát hiện |
|---:|---|---|---|
| 1 | `(1 + 2` | Infix | Thiếu ngoặc đóng |
| 2 | `1 + * 2` | Infix | Sai vị trí toán tử |
| 3 | `1 2` | Infix | Thiếu toán tử |
| 4 | `+ 1` | Prefix | Thiếu toán hạng |
| 5 | `1 +` | Postfix | Thiếu toán hạng |
| 6 | `1 2` | Postfix | Thừa toán hạng/thiếu toán tử |
| 7 | `10 / (3 - 3)` | Infix | Chia cho 0 |
| 8 | `0 ^ 0` | Infix | Lũy thừa không xác định theo quy ước chương trình |
| 9 | `(-4)^0.5` | Infix | Không có kết quả thực |
| 10 | `__import__(...)` | Infix | Token/cú pháp không được hỗ trợ |

### 5.3. Kiểm thử chuyển đổi vòng

Với mỗi biểu thức Infix hợp lệ, chương trình sinh Prefix và Postfix. Sau đó phân tích ngược các kết quả này về AST và so sánh với AST gốc. Bộ kiểm thử cũng phân tích lại chuỗi Infix đã sinh. Ba cây phải bằng nhau, qua đó kiểm tra rằng chuyển đổi không làm thay đổi cấu trúc biểu thức.

### 5.4. Kết quả kiểm thử

Chạy lệnh `python -m unittest discover -s tests -v`. Trong lần kiểm thử của bản bàn giao này, **31/31 test đã thành công, không có test thất bại**. Nhóm vẫn nên chạy lại trên máy dùng để demo/nộp để xác nhận môi trường Python và thư viện Lark.

## CHƯƠNG 6. ĐÁNH GIÁ

### 6.1. Ưu điểm

- Tách rõ phân tích cú pháp, chuyển đổi, tính toán và giao diện.
- AST dùng chung giúp hạn chế trùng lặp thuật toán.
- Prefix/Postfix sử dụng Stack, thể hiện trực tiếp kiến thức cấu trúc dữ liệu.
- Có kiểm tra lỗi cú pháp và lỗi số học.
- Có kiểm thử tự động và kiểm thử chuyển đổi vòng.
- Không thực thi trực tiếp chuỗi người dùng nhập.

### 6.2. Hạn chế

- Chỉ hỗ trợ một tập toán tử số học đã quy định.
- Prefix/Postfix yêu cầu các token cách nhau bằng khoảng trắng.
- Auto-detect không thể phân biệt ký pháp khi đầu vào không chứa đủ thông tin, như một toán hạng đơn.
- Tính toán dùng số thực dấu phẩy động nên có thể có sai số làm tròn.
- Không hỗ trợ số phức, hàm lượng giác, logarit, biến hoặc biểu thức có đơn vị.

### 6.3. Hướng phát triển

Có thể mở rộng thêm toán tử modulo, hàm toán học, lưu lịch sử tính toán, xuất kết quả, chế độ hiển thị cây AST và hỗ trợ số học độ chính xác cao bằng Decimal. Những mở rộng này cần được bổ sung vào grammar, kiểm tra hợp lệ, chuyển đổi, tính toán và bộ test đồng bộ.

## KẾT LUẬN

Đề tài đã thiết kế một ứng dụng xử lý biểu thức số học theo ba dạng Infix, Prefix và Postfix. Giải pháp kết hợp thư viện phân tích cú pháp Lark, cấu trúc Stack và cây AST để kiểm tra biểu thức, chuyển đổi biểu diễn và tính kết quả. Giao diện Tkinter hỗ trợ trình diễn các chức năng chính.

Qua đề tài, nhóm có cơ hội vận dụng Stack, cây biểu thức, đệ quy, phân tích cú pháp, kiểm thử phần mềm và tổ chức chương trình theo module. Trước khi nộp, cần chạy lại toàn bộ bộ test trên môi trường thực tế, bổ sung thông tin nhóm và chèn ảnh chụp giao diện/chạy thử vào báo cáo.

## TÀI LIỆU THAM KHẢO

1. Lark Parser Documentation: https://lark-parser.readthedocs.io/en/stable/
2. Python Documentation - tkinter: https://docs.python.org/3/library/tkinter.html
3. Python Documentation - unittest: https://docs.python.org/3/library/unittest.html
4. Python Documentation - math: https://docs.python.org/3/library/math.html
