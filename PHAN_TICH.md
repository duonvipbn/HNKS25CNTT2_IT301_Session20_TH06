# Phân tích và thiết kế: danh sách chờ nâng hạng Vietnam Airlines

## 1. Input / Output

| Chức năng | Input | Kết quả hợp lệ | Bẫy / thông báo |
|---|---|---|---|
| Xem danh sách | Không nhập | In danh sách theo thứ tự ưu tiên | Không sửa danh sách gốc |
| Thêm hành khách | Mã, tên, hạng, điểm, giờ | Thêm vào cuối; `Đã thêm <mã>` | Kiểm tra lần lượt mã, trùng mã, tên, hạng, điểm, giờ |
| Cấp ghế | Số ghế k | Cấp k người đầu ưu tiên, xóa khỏi danh sách, in số còn lại | Số ngoài 1..n: `Lỗi: Số ghế phải từ 1 đến <n>`; rỗng: `Lỗi: Danh sách chờ đang trống` |
| Thoát | Chọn 4 | `Tạm biệt!` | Menu sai: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4.` |

Các thông báo bắt buộc:

- `Mã hành khách phải có dạng VN và 4 chữ số`
- `Hành khách đã trong danh sách chờ: <mã>`
- `Tên hành khách không được để trống`
- `Hạng thẻ phải là một trong: Bạch kim, Vàng, Titan, Bạc, Thường`
- `Điểm tích lũy phải là số nguyên từ 0 đến 10000000`
- `Giờ check-in phải có dạng HH:MM`

Luồng: in menu -> đọc lựa chọn -> gọi hàm -> bắt `ValueError` -> in `Lỗi: <nội dung>` -> tiếp tục menu.

## 2. Luồng chương trình

1. Tạo danh sách bằng `make_waitlist()`.
2. Chức năng 1: gọi `priority_list`, đánh số và in.
3. Chức năng 2: đọc lần lượt dữ liệu, gọi `add_passenger`.
4. Chức năng 3: gọi `upgrade`; danh sách còn lại giữ thứ tự đăng ký.
5. Chức năng 4: thoát.

## 3. Khóa tuple và chạy tay

Khóa là `(TIER_RANK[hạng], -điểm, giờ_check-in, mã)`. Python so từng phần từ trái sang phải. Hạng thấp hơn có rank lớn hơn, nên đứng sau.

| Hành khách | Khóa |
|---|---|
| VN1001 | `(3, -52000, "06:40", "VN1001")` |
| VN1002 | `(1, -88000, "06:55", "VN1002")` |
| VN1003 | `(0, -150000, "07:20", "VN1003")` |
| VN1004 | `(1, -88000, "06:30", "VN1004")` |
| VN1005 | `(2, -61000, "06:10", "VN1005")` |
| VN1006 | `(4, 0, "06:05", "VN1006")` |
| VN1007 | `(1, -120000, "07:05", "VN1007")` |

Kết quả: `VN1003, VN1007, VN1004, VN1002, VN1005, VN1001, VN1006`.

## 4. Hai cách làm sai

- So tên hạng bằng chuỗi: thứ tự chữ cái sai có thể đưa "Bạc" trước "Bạch kim" và "Thường" trước "Vàng".
- Khóa `(hạng, điểm, giờ)` kèm `reverse=True`: đảo toàn bộ thứ tự; giờ check-in muộn trước giờ sớm, không đúng yêu cầu.

## 5. Big-O

`priority_list` dùng một lần `sorted` nên O(n log n), với bộ nhớ phụ trợ O(n). `upgrade` gọi `priority_list` O(n log n), sau đó lọc/gỡ người khỏi danh sách O(n), vì vậy O(n log n). Tra `TIER_RANK[hạng]` là tra hash trung bình O(1).
