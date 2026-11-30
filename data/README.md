# Dữ liệu CSV cho workflow W2

- Sinh bằng [`scripts/gen_data.py`](../scripts/gen_data.py): chạy lại vẫn ra đúng nội dung này.
- Mã hóa UTF-8 không BOM, xuống dòng LF. `.gitattributes` giữ nguyên từng byte.
- Trong JMeter, CSV Data Set Config đặt: *File encoding* = `UTF-8`, *Ignore first line* = `True` (dòng đầu là tên cột), *Recycle on EOF* = `True`, *Stop thread on EOF* = `False`, *Sharing mode* = `All threads`.

| File | Số dòng | Cột | Dùng ở request |
|---|---|---|---|
| `users.csv` | 200 | `name,email,password,address` | setUp `POST /api/register`; `01 login`; `06 checkout` (`shipping_address`) |
| `lockout_users.csv` | 10 | `name,email,password,wrong_password` | setUp register; thread group Lockout probe |
| `keywords.csv` | 12 | `keyword,expected_count` | `03 GET /api/products?search=` |
| `products.csv` | 10 | `product_id,name,price,quantity,line_total` | `04 POST /api/cart`; tổng tiền cho `05 apply-coupon` |
| `perf_coupons.csv` | 1 | `code,type,discount_value,min_order_amount,expired_at,max_uses_per_user` | setUp `POST /api/admin/coupons` |
| `coupons.csv` | 20 | `code,cart_total_override,expected_status,expected_message` | `05 POST /api/apply-coupon` (assertion theo `expected_status`) |

## Kiểm chứng trên backend thật (30/11/2026, EShop `85af3ba` vừa khởi động, DB seed)

- Cả 12 từ khóa đều trả HTTP 200, và số kết quả **bằng đúng** `expected_count`. Có `Pro` → 3, `Bàn phím` → 1, `Nokia` → 0.
- `apply-coupon` (gửi `user_id`, tổng 6.000.000 ₫):

  | Mã | Kết quả |
  |---|---|
  | `PERFW2` | 200 (giảm 50.000 → 5.950.000) |
  | `EXPIRED` | 400 |
  | `KHONGTONTAI` | 404 |
  | mã rỗng | 400 |
  | `PERFW2` với tổng 50.000 | 400 "chưa đủ giá trị tối thiểu 100,000 ₫" |

  Cả 5 trường hợp khớp `expected_status` và `expected_message`.
- Một vòng đầy đủ (register → login → cart → apply → checkout → coupon-usage) đều trả 200. Đăng nhập tài khoản đã đăng ký ra `user_id`, checkout ra `orderId`.
- Tài khoản lockout sai mật khẩu 3 lần liên tiếp trả **401, 401, 403**: bị khóa ngay sau lần sai thứ 2 (#90, #91).
- Tạo lại `PERFW2` lần 2 (backend chưa restart) trả **500 `UNIQUE constraint failed`**. setUp ở Bước 4 phải chấp nhận cả 200 lẫn lỗi trùng mã này.
- Từ khóa `a'b` trả **500** (E3). Vì vậy dấu `'` không có trong `keywords.csv`.
