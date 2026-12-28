# Phân tích và thiết kế: cước theo vùng và khối lượng

## 1. Input / Output

### `normalize(text)`

Hàm “Có sẵn”, không yêu cầu triển khai.

| Trường hợp | Đầu vào | Kết quả |
|---|---|---|
| Bình thường | Chuỗi `text`, ví dụ `" ngoại thành "` | Chuỗi bỏ khoảng trắng hai đầu và đổi chữ thường: `"ngoại thành"` |
| Không có khoảng trắng | `"LIÊN TỈNH"` | `"liên tỉnh"` |

Hàm không được dùng để xác định vùng hợp lệ; `quote` dùng kết quả chuẩn hóa để tra trong `tables`.

### `table_error(limits, fees)`

| Trường hợp | Đầu vào | Giá trị trả về |
|---|---|---|
| Bảng hợp lệ | `limits` là list ngưỡng dương, tăng ngặt; `len(fees) == len(limits) + 1` | `None` |
| Thiếu/thừa mức cước | Số phần tử không thỏa `len(fees) == len(limits) + 1` | `"số mức cước phải nhiều hơn số ngưỡng một"` |
| Ngưỡng bằng 0 hoặc âm | Có `x <= 0` | `"ngưỡng phải dương và tăng dần"` |
| Ngưỡng không tăng ngặt | Có `limits[index] <= limits[index - 1]` | `"ngưỡng phải dương và tăng dần"` |
| Danh sách ngưỡng rỗng | `limits=[]`, `fees=[9]` | `None` |

Ví dụ `table_error([500, 1000], [22000, 27000, 33000])` trả `None`.  
Ví dụ `table_error([500, 500], [1, 2, 3])` trả `"ngưỡng phải dương và tăng dần"`.

Thứ tự kiểm tra trong bài: kiểm tra số lượng trước, sau đó kiểm tra ngưỡng. Do đó một bảng sai đồng thời hai điều kiện có thể ưu tiên thông báo số lượng cước.

### `quote(zone, weight, tables)`

| Trường hợp | Đầu vào | Giá trị trả về |
|---|---|---|
| Hợp lệ | Vùng tồn tại, `weight > 0`, bảng hợp lệ | Cước là số nguyên |
| Vùng sai | Ví dụ `zone="hải đảo"` | `"Vùng không hợp lệ: hải đảo"` |
| Khối lượng sai | `weight <= 0`, ví dụ `0` hoặc `-1` | `"Khối lượng không hợp lệ: <weight>"` |
| Bảng sai | `tables[z]` không thỏa `table_error` | `"Bảng cước lỗi (<vùng chuẩn hóa>): <lý do>"` |

Thứ tự kiểm tra bắt buộc là: vùng → khối lượng → bảng. Tên vùng được chuẩn hóa bằng `normalize`.

Ví dụ `quote(" ngoại thành ", 3000, TABLES)` trả `42000`.

### `quote_many(orders, tables)`

`orders` là list các tuple `(mã_đơn, vùng, gam)`.

| Trường hợp | Kết quả |
|---|---|
| Đơn hợp lệ | Một dòng `<mã> | <vùng chuẩn hóa> | <gam> g | <cước>` và cộng cước vào tổng |
| Đơn lỗi | Một dòng `<mã> | lỗi: <thông báo>` và không cộng vào tổng |
| Danh sách rỗng | `["Tổng cước: 0"]` |

Luôn có dòng cuối `"Tổng cước: <tổng>"`.

## 2. Chọn `bisect_left` hay `bisect_right`

Quy tắc công bố “đến X gam” gồm cả X. Vì thế với danh sách ngưỡng `limits`, cần tìm vị trí ngưỡng đầu tiên có giá trị **>= khối lượng**. `bisect_left(limits, weight)` làm đúng điều này.

Bảng liên tỉnh:

- `limits = [500, 1000, 2000, 3000, 5000]`
- `fees = [32000, 37000, 45000, 52000, 68000, 90000]`

| Gam | `bisect_left(limits, weight)` | `fees[index]` | `bisect_right(limits, weight)` | `fees[index]` | Cước đúng |
|---|---:|---:|---:|---:|---:|
| 500 | 0 | 32000 | 1 | 37000 | 32000 |
| 501 | 1 | 37000 | 1 | 37000 | 37000 |
| 3000 | 3 | 52000 | 4 | 68000 | 52000 |
| 3001 | 4 | 68000 | 4 | 68000 | 68000 |

Nếu dùng `bisect_right` thì đúng ngưỡng 500 hoặc 3000 sẽ nhảy sang mức sau. Vì vậy cần `bisect_left`.

## 3. Chạy tay bảng lỗi `[500, 500, 2000]`

Giả sử `fees = [22000, 27000, 33000, 45000]`.

### Với 500 gam

`bisect_left([500, 500, 2000], 500)` so:

- phần tử đầu 500 bằng trọng lượng → vị trí đầu tiên bằng 500 là 0.
- kết quả là `0`, `fees[0] = 22000`.

### Với 700 gam

`bisect_left([500, 500, 2000], 700)`:

- 500 < 700;
- phần tử 500 thứ hai vẫn < 700;
- 2000 >= 700 → vị trí chèn là 2;
- kết quả `fees[2] = 33000`.

Hai tra vẫn cho số vì `bisect` chỉ cần một danh sách có thứ tự tăng, có thể xử lý phần tử trùng. Tuy nhiên bảng trùng ngưỡng làm mất ý nghĩa ranh giới:

- Không thể xác định một khoảng riêng cho ngưỡng trùng;
- Có thể bỏ qua/sai mức nếu cập nhật hoặc thay đổi bảng;
- Hai ngưỡng 500 đại diện cho cùng một ranh giới nhưng cần tăng ngặt.

Do đó `bisect` không thay thế kiểm tra bảng.

## 4. Thiết kế `quote` và lưu đồ

Các bước:

1. **B1:** chuẩn hóa vùng `z = normalize(zone)`.
2. **B2:** nếu `z` không nằm trong `tables`, trả `"Vùng không hợp lệ: z"`.
3. **B3:** nếu `weight <= 0`, trả `"Khối lượng không hợp lệ: weight"`.
4. **B4:** lấy `limits, fees = tables[z]`.
5. **B5:** gọi `table_error(limits, fees)`.
6. **B6:** nếu `table_error` không phải `None`, trả `"Bảng cước lỗi (z): <lý do>"`.
7. **B7:** dùng `index = bisect_left(limits, weight)`.
8. **B8:** trả `fees[index]`.

Lưu đồ:

```text
Bắt đầu quote(zone, weight, tables)
  |
  v
Chuẩn hóa zone
  |
  v
Vùng có trong tables? --Không--> Trả Vùng không hợp lệ
  | Có
  v
weight > 0? --Không--> Trả Khối lượng không hợp lệ
  | Có
  v
Lấy (limits, fees)
  |
  v
Bảng hợp lệ? --Không--> Trả Bảng cước lỗi
  | Có
  v
index = bisect_left(limits, weight)
  |
  v
Trả fees[index]
  |
  v
Kết thúc
```

Thứ tự vùng → khối lượng → bảng phải được giữ; ví dụ vùng sai và khối lượng sai vẫn ưu tiên báo vùng sai.

## 5. Bộ dữ liệu thử

Kết quả mong đợi được tính trước; kết quả chạy thật lấy từ kịch bản `python bang_cuoc_vung.py`, test hoặc gọi hàm tương ứng.

| Đầu vào | Bẫy | Kết quả mong đợi | Kết quả chạy thật |
|---|---|---|---|
| `quote(" nội thành ", 500, TABLES)` | Chuẩn hóa tên vùng, đúng ngưỡng | `22000` | `22000` |
| `quote("ngoại thành", 3000, TABLES)` | Đúng ngưỡng cuối của bảng | `42000` | `42000` |
| `quote("liên tỉnh", 3001, TABLES)` | Vượt ngưỡng 3000 một gam | `68000` | `68000` |
| `quote("liên tỉnh", 120, TABLES)` | Nhỏ hơn ngưỡng đầu | `32000` | `32000` |
| `quote("hải đảo", 800, TABLES)` | Vùng lạ | `"Vùng không hợp lệ: hải đảo"` | `"Vùng không hợp lệ: hải đảo"` |
| `quote("nội thành", 0, TABLES)` | Khối lượng không dương | `"Khối lượng không hợp lệ: 0"` | `"Khối lượng không hợp lệ: 0"` |
| `quote("nội thành", 700, bảng ngưỡng trùng)` | Bảng lỗi | `"Bảng cước lỗi (nội thành): ngưỡng phải dương và tăng dần"` | `"Bảng cước lỗi (nội thành): ngưỡng phải dương và tăng dần"` |
| `quote("nội thành", 700, bảng thiếu cước)` | Sai số lượng cước/ngưỡng | `"Bảng cước lỗi (nội thành): số mức cước phải nhiều hơn số ngưỡng một"` | `"Bảng cước lỗi (nội thành): số mức cước phải nhiều hơn số ngưỡng một"` |
| `quote_many([], TABLES)` | Danh sách rỗng | `["Tổng cước: 0"]` | `["Tổng cước: 0"]` |

Bộ đơn của kịch bản chạy thử có kết quả:

```text
GH101 | nội thành | 500 g | 22000
GH102 | ngoại thành | 3000 g | 42000
GH103 | liên tỉnh | 3001 g | 68000
GH104 | liên tỉnh | 120 g | 32000
GH105 | lỗi: Vùng không hợp lệ: hải đảo
GH106 | lỗi: Khối lượng không hợp lệ: 0
Tổng cước: 164000
Bảng cước lỗi (nội thành): ngưỡng phải dương và tăng dần
Bảng cước lỗi (nội thành): số mức cước phải nhiều hơn số ngưỡng một
```

## 6. Độ phức tạp và kiểm tra bảng một lần

Giả sử `m` là số đơn, `k` là số ngưỡng của bảng được tra.

### `table_error`

- Kiểm tra độ dài: `O(1)`.
- Duyệt tối đa `k` ngưỡng: `O(k)`.
- Tổng: `O(k)`.

### `quote`

- Chuẩn hóa và tra vùng: phụ thuộc độ dài chuỗi vùng và danh sách/dict; xem thao tác tra dict là `O(1)` trung bình.
- Kiểm tra bảng: `O(k)`.
- `bisect_left`: `O(log k)`.
- Tổng: `O(k + log k)`, có thể viết gọn `O(k)` nếu coi kiểm tra bảng chi phối.

### `quote_many`

Nếu mỗi đơn gọi `quote` một lần, gọi kiểm tra bảng lại cho mỗi đơn:

```text
O(m * (k + log k))
```

Với 100.000 đơn và bảng được kiểm tra lại 100.000 lần, phần kiểm tra `O(k)` có thể làm chậm. `bisect` nhanh là `O(log k)` nhưng công việc kiểm tra bảng lặp lại không cần thiết.

### Đề xuất kiểm tra mỗi bảng một lần

Có thể kiểm tra trước danh sách vùng cần dùng:

```python
def valid_tables(tables):
    errors = {}
    for zone, (limits, fees) in tables.items():
        error = table_error(limits, fees)
        if error is not None:
            errors[zone] = error
    return errors
```

Sau đó `quote_many` kiểm tra bảng một lần cho từng vùng; `quote` có thể nhận tùy chọn không kiểm tra lại hoặc gọi hàm thấp cấp đã biết bảng hợp lệ.

Một cách đơn giản theo cấu trúc bài hiện tại:

- Trong `quote_many`, tạo `table_errors = {zone: table_error(limits, fees) ...}`.
- Với mỗi đơn, tra `table_errors[z]` thay vì gọi `table_error` qua `quote` cho từng đơn.
- Nếu vẫn dùng `quote`, cần tránh kiểm tra lặp bằng thiết kế `quote_checked(zone, weight, tables)` hoặc cache kết quả kiểm tra.

Nếu số vùng là `t`, tổng độ phức tạp khi kiểm tra trước:

- Kiểm tra các bảng: `O(t * k)` (với giả sử mỗi bảng có tối đa `k` ngược).
- `m` lần tra `bisect`: `O(m log k)`.
- Tổng: `O(tk + m log k)`, thay vì `O(m(k + log k))` nếu kiểm tra lại qua mọi đơn.
- Với ba vùng trong bài, `t` là hằng số nên về dạng `O(k + m log k)`; tổng số đơn `m` chi phối.

Cache kiểm tra theo nội dung bảng vẫn có thể dùng, nhưng nên cẩn thận dữ liệu `tables` thay đổi trong lúc chạy. Với bài hiện tại, bảng cố định trong một lần tính hóa đơn nên kiểm tra một lần rồi tra mức là lựa chọn rõ ràng.

## 7. Kiểm tra thực tế

Lệnh:

```text
python -m pytest -q
```

Kết quả thực tế khi chạy:

```text
.....                                                    [100%]
5 passed in 1.79s
```

Khi chạy `python bang_cuoc_vung.py`, console của môi trường Windows có thể cần mã hóa UTF-8 để in tiếng Việt:

```text
$env:PYTHONIOENCODING='utf-8'
python bang_cuoc_vung.py
```

Kết quả đúng kịch bản đã ghi ở mục 5. Không đổi `TABLES` trong các test; test snapshot kiểm tra nội dung bảng trước và sau khi gọi `quote`.
