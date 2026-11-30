"""Sinh dữ liệu CSV cho workflow W2 (Bước 3, [T1][data]).

Cách chạy (ở thư mục gốc repo):  python -I scripts/gen_data.py
Ghi đè các file trong data/. Kết quả cố định, chạy lại vẫn ra đúng nội dung cũ.
Mã hóa: UTF-8 **không BOM**. JMeter CSV Data Set Config đặt File encoding = UTF-8;
nếu có BOM thì tên cột đầu tiên bị dính ký tự lạ.
"""
import csv
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
DATA = Path(__file__).resolve().parent.parent / "data"
DATA.mkdir(exist_ok=True)

STREETS = ["Nguyễn Văn Cừ, Quận 5", "Lê Lợi, Quận 1", "Võ Văn Ngân, Thủ Đức", "Cách Mạng Tháng Tám, Quận 3",
           "Phan Xích Long, Phú Nhuận", "Trần Hưng Đạo, Quận 1", "Lý Thường Kiệt, Quận 10", "Hoàng Văn Thụ, Tân Bình"]


def write(name, header, rows):
    with open(DATA / name, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)
    print(f"{name}: {len(rows)} dòng dữ liệu")


# 1. Tài khoản cho VU chính: đăng ký ở setUp, luôn dùng đúng mật khẩu, nên không bao giờ bị khóa
write("users.csv", ["name", "email", "password", "address"],
      [[f"Perf User {i:03d}", f"perf{i:03d}@eshop.test", "Perf@1234",
        f"{i} {STREETS[i % len(STREETS)]}, TP.HCM"] for i in range(1, 201)])

# 2. Tài khoản riêng cho Lockout probe (không trùng users.csv)
write("lockout_users.csv", ["name", "email", "password", "wrong_password"],
      [[f"Lockout Probe {i:02d}", f"lock{i:02d}@eshop.test", "Lock@1234", "Wrong@0000"] for i in range(1, 11)])

# 3. Từ khóa tìm kiếm, expected_count = số sản phẩm seed khớp LIKE '%keyword%' (DB reseed nên cố định)
write("keywords.csv", ["keyword", "expected_count"], [
    ["iPhone", 1], ["Samsung", 1], ["Galaxy", 1], ["MacBook", 1], ["Pro", 3], ["AirPods", 1],
    ["Keychron", 1], ["Tai nghe", 1], ["Bàn phím", 1], ["phím cơ", 1], ["Nokia", 0], ["xyz123", 0],
])

# 4. Sản phẩm cho giỏ hàng: id 1–5 theo giá seed, số lượng 1 hoặc 2; line_total = price * quantity
SEED = [(1, "iPhone 15 Pro Max", 30000000), (2, "Samsung Galaxy S24 Ultra", 28000000),
        (3, "MacBook Pro M3", 45000000), (4, "Tai nghe AirPods Pro 2", 6000000),
        (5, "Bàn phím cơ Keychron Q1", 4000000)]
write("products.csv", ["product_id", "name", "price", "quantity", "line_total"],
      [[pid, name, price, q, price * q] for q in (1, 2) for pid, name, price in SEED])

# 5. Mã perf do setUp tạo qua POST /api/admin/coupons: giới hạn lượt dùng rất lớn để đường thành công
#    không bị chặn bởi max_uses_per_user (mã seed chỉ cho 1–2 lần/người)
write("perf_coupons.csv", ["code", "type", "discount_value", "min_order_amount", "expired_at", "max_uses_per_user"],
      [["PERFW2", "fixed", 50000, 100000, "2099-12-31", 1000000]])

# 6. Mã áp dụng mỗi vòng: 20 dòng, 16 thành công (80%) + 4 từ chối đúng lý do (20%)
#    cart_total_override rỗng = dùng line_total của products.csv; có giá trị = gửi tổng tiền này (server tin client)
ok = [["PERFW2", "", 200, "Áp dụng thành công"]] * 16
rejects = [
    ["EXPIRED", "", 400, "Mã giảm giá đã hết hạn"],
    ["KHONGTONTAI", "", 404, "Mã giảm giá không tồn tại"],
    ["", "", 400, "Vui lòng nhập mã giảm giá"],
    ["PERFW2", 50000, 400, "Đơn hàng chưa đủ giá trị tối thiểu"],
]
rows = ok[:4] + [rejects[0]] + ok[4:8] + [rejects[1]] + ok[8:12] + [rejects[2]] + ok[12:16] + [rejects[3]]
write("coupons.csv", ["code", "cart_total_override", "expected_status", "expected_message"], rows)
