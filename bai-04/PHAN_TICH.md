# Phân tích và thiết kế: thứ tự lên máy bay Vietjet

Quy ước: `passengers` là list theo thứ tự check-in, mỗi phần tử là `[mã vé, nhóm, ghế]`, ví dụ `["VJ1004", "Hỗ trợ đặc biệt", "18B"]`. Dữ liệu được lưu ở dạng chuẩn: mã vé viết hoa, nhóm đúng như trong `GROUPS`, ghế viết hoa không có số 0 đứng đầu (`25D`).

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem thứ tự lên máy bay | Không nhập gì. Đọc `passengers`. | In `k. mã \| nhóm \| ghế <ghế>`, ví dụ `1. VJ1004 \| Hỗ trợ đặc biệt \| ghế 18B`. Danh sách rỗng thì in `Không còn khách chờ`. | **Bẫy 1**: nhóm trước, trong nhóm hàng lớn trước, cùng hàng chữ nhỏ trước (31A trước 31F). **Bẫy 5**: xem chỉ xếp trên bản chép, `passengers` vẫn theo thứ tự check-in; không dùng `sort()`/`sorted()`. |
| 2. Check-in | `ticket`, `group`, `seat` (ba chuỗi). | `Đã check-in <mã vé viết hoa>`; khách mới nằm cuối `passengers`. | **Bẫy 2**: `vj1007`, `thường`, `25d` hợp lệ, lưu thành `VJ1007`, `Thường`, `25D`. Mã sai (không phải VJ + 4 chữ số) → `Lỗi: Mã vé phải có dạng VJ và 4 chữ số`. **Bẫy 3**: mã đã có → `Lỗi: Hành khách đã check-in: <mã>`; ghế đã có người, kể cả viết thường (`31f`) → `Lỗi: Ghế 31F đã có người`. Nhóm sai (`VIP`) → `Lỗi: Nhóm phải là một trong: Hỗ trợ đặc biệt, SkyBoss, Thường`. Ghế sai (`0A`, `41A`, `12G`, `A12`, `12`, rỗng) → `Lỗi: Ghế phải gồm hàng 1-40 và chữ A-F, ví dụ 31F`. Mọi lỗi không làm đổi danh sách. |
| 3. Mời k khách | `k_text` (chuỗi). | `Mời lên máy bay: <mã>, <mã>` theo thứ tự lên máy bay; những khách này bị xóa khỏi `passengers`. | **Bẫy 4**: `k` là `0`, chữ, rỗng, âm, lớn hơn số khách chờ → `Lỗi: Số khách phải từ 1 đến <n>` (n là số khách đang chờ). Mời hết thì danh sách trống, lần xem sau in `Không còn khách chờ`. Lỗi thì không ai bị xóa. |
| 4. Thoát | Không nhập gì. | `Còn <n> khách chờ. Tạm biệt!` rồi dừng vòng lặp. | Không có lỗi. |
| Menu | Lựa chọn (chuỗi). | In lại menu sau mỗi thao tác. | Ngoài 1-4 → `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4.` (không có `Lỗi:`); chương trình không dừng. |

Thứ tự kiểm tra trong `check_in`: mã vé → trùng mã vé → nhóm → định dạng ghế → trùng ghế → mới thêm vào danh sách.

## 2. Luồng chương trình

Hàm nghiệp vụ (`len_may_bay.py`) không `input()`/`print()`: nhận tham số, trả kết quả hoặc ném `ValueError(thông_báo)`. `main.py` lo nhập/xuất và bắt `ValueError`.

```text
passengers ← make_passengers()
lặp mãi:
    in menu; đọc choice (bỏ khoảng trắng hai đầu)
    nếu choice = "4": in "Còn n khách chờ. Tạm biệt!"; dừng
    thử:
        "1": ordered ← boarding_order(passengers)
             nếu rỗng: in "Không còn khách chờ"; ngược lại in từng dòng "k. mã | nhóm | ghế X"
        "2": đọc ticket, group, seat; in "Đã check-in " + check_in(...)
        "3": đọc k_text; in "Mời lên máy bay: " + các mã nối bằng ", " (board xóa họ khỏi passengers)
        khác: in "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4."
    nếu ValueError: in "Lỗi: " + thông báo      (quay lại đầu vòng lặp, không dừng)
```

`board(passengers, k_text)`: kiểm tra `k` → lấy k mã đầu của `boarding_order(passengers)` → giữ lại trong `passengers` những khách không có mã đó (giữ thứ tự check-in), ghi lại bằng `passengers[:] = ...` để list của `main.py` cũng đổi theo.

## 3. Khóa so sánh ba tiêu chí

Cần: nhóm tăng dần (Hỗ trợ đặc biệt → SkyBoss → Thường), hàng **giảm dần**, chữ ghế tăng dần. Mỗi khách đổi thành một bộ ba số/chữ, rồi so sánh bộ ba theo thứ tự từ trái sang phải (so tiêu chí đầu; hòa mới so tiêu chí sau):

```text
khóa(khách) = (hạng nhóm, -hàng, chữ ghế)
```

- **Hạng nhóm** từ `group_rank`: 0, 1, 2, nhỏ hơn thì được gọi trước.
- **Hàng giảm dần:** lấy số đối `-hàng`. Hàng 31 cho -31, hàng 12 cho -12; vì -31 < -12 nên hàng 31 đứng trước hàng 12. Nghĩa là các tiêu chí khác tăng dần, riêng hàng đảo chiều bằng dấu trừ, vẫn dùng được một phép so sánh `<` chung cho cả bộ ba.
- **Chữ ghế tăng dần:** so sánh chuỗi một ký tự, `A < B < ... < F`, nên 31A đứng trước 31F.

Hai khách đi trước/sau nhau khi khóa của họ nhỏ/lớn hơn. Ghế là duy nhất nên hai khóa không bao giờ bằng nhau (Bẫy 3 đảm bảo).

Ví dụ: VJ1005 (Thường, 31A) có khóa `(2, -31, "A")` nhỏ hơn VJ1003 (Thường, 31F) `(2, -31, "F")` nhỏ hơn VJ1001 (Thường, 12C) `(2, -12, "C")`.

## 4. Insertion sort: giải thuật, lưu đồ, chạy tay

**Giải thuật `boarding_order(passengers)`**

- B1. Tạo `result` là bản chép từng khách `[mã, nhóm, ghế]`; tính `keys[i]` là khóa của `result[i]`. `passengers` không bị đụng tới (Bẫy 5).
- B2. Với `index` chạy từ 1 đến n - 1, làm B3 đến B6 (phần `result[0..index-1]` đã xếp đúng).
- B3. Lấy `current ← result[index]`, `current_key ← keys[index]`; `position ← index - 1`.
- B4. Khi `position ≥ 0` và `keys[position] > current_key`: dời `result[position]` và `keys[position]` sang ô bên phải (`position + 1`), rồi `position ← position - 1`.
- B5. Đặt `current` vào ô `position + 1`.
- B6. Tăng `index`, quay lại B3.
- B7. Hết vòng, trả về `result`.

Vì danh sách thường gần như đã xếp, vòng B4 hầu như dừng ngay (ít lần dời), nên Insertion sort chạy gần `O(n)` trong trường hợp này; xấu nhất là `O(n²)`.

**Lưu đồ**

```mermaid
flowchart TD
    A([Bắt đầu]) --> B["result ← bản chép từng khách; keys ← khóa của từng khách"]
    B --> C["index ← 1"]
    C --> D{"index ≤ n - 1 ?"}
    D -- Không --> Z(["Trả về result"])
    D -- Có --> E["current ← result[index]; position ← index - 1"]
    E --> F{"position ≥ 0 và keys[position] > current_key ?"}
    F -- Có --> G["Dời result[position] sang phải; position ← position - 1"]
    G --> F
    F -- Không --> H["result[position + 1] ← current"]
    H --> I["index ← index + 1"]
    I --> D
```

**Chạy tay trên 6 khách mẫu**

Khóa: VJ1001 = (2, -12, C); VJ1002 = (1, -2, A); VJ1003 = (2, -31, F); VJ1004 = (0, -18, B); VJ1005 = (2, -31, A); VJ1006 = (1, -1, C). Dấu `|` ngăn phần đã xếp và phần chưa xếp.

| Lượt (`index`) | Khách đang chèn | Dời qua phải | List sau lượt |
|---|---|---|---|
| Ban đầu | | | 1001, 1002, 1003, 1004, 1005, 1006 |
| 1 | VJ1002 (1, -2, A) | 1001 (vì (2,…) > (1,…)); dừng ở đầu | 1002, 1001 \| 1003, 1004, 1005, 1006 |
| 2 | VJ1003 (2, -31, F) | 1001 (-12 > -31); gặp 1002 có nhóm 1 < 2 thì dừng | 1002, 1003, 1001 \| 1004, 1005, 1006 |
| 3 | VJ1004 (0, -18, B) | 1001, 1003, 1002 (nhóm 0 nhỏ nhất); tới đầu | 1004, 1002, 1003, 1001 \| 1005, 1006 |
| 4 | VJ1005 (2, -31, A) | 1001 (-12 > -31), 1003 (chữ F > A); gặp 1002 nhóm 1 thì dừng | 1004, 1002, 1005, 1003, 1001 \| 1006 |
| 5 | VJ1006 (1, -1, C) | 1001, 1003, 1005 (nhóm 2 > 1); gặp 1002 (1, -2, A): -2 < -1 nên không dời nữa | 1004, 1002, 1006, 1005, 1003, 1001 |

Kết quả: VJ1004, VJ1002, VJ1006, VJ1005, VJ1003, VJ1001, khớp màn hình mẫu (18B; 2A; 1C; 31A; 31F; 12C). Tổng cộng 1 + 1 + 3 + 2 + 3 = 10 lần dời.
