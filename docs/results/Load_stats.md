Nguồn: `results/Load/23120017_Load_20261130.jtl` — 3,933 mẫu (đã bỏ SETUP), từ 2026-12-02 00:30:27 đến 2026-12-02 00:36:27 (360 s)

| Label | Mẫu | Lỗi | Lỗi % | Avg | Min | p50 | p90 | p95 | p99 | Max | RPS |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 01 POST /api/login | 594 | 0 | 0.00% | 1.2 | 0 | 1 | 2 | 2 | 3 | 6 | 1.7 |
| 02 GET /api/categories | 592 | 0 | 0.00% | 1.3 | 0 | 1 | 2 | 2 | 3 | 6 | 1.6 |
| 03 GET /api/products?search= | 590 | 0 | 0.00% | 1.4 | 0 | 1 | 2 | 2 | 3 | 7 | 1.6 |
| 04 POST /api/cart | 588 | 0 | 0.00% | 1.3 | 0 | 1 | 2 | 2 | 3 | 4 | 1.6 |
| 05 POST /api/apply-coupon | 582 | 0 | 0.00% | 1.9 | 0 | 2 | 3 | 3 | 5 | 36 | 1.6 |
| 06 POST /api/checkout | 459 | 0 | 0.00% | 5.0 | 2 | 5 | 6 | 7 | 8 | 16 | 1.3 |
| 07 POST /api/coupon-usage | 458 | 0 | 0.00% | 5.0 | 2 | 5 | 6 | 7 | 8 | 20 | 1.3 |
| L1 POST /api/login (sai mật khẩu) | 70 | 0 | 0.00% | 2.4 | 1 | 2 | 3 | 3 | 4 | 4 | 0.2 |
| **TOTAL** | 3,933 | 0 | 0.00% | 2.3 | 0 | 2 | 5 | 6 | 7 | 36 | 10.9 |

Đơn vị thời gian: ms (cột `elapsed` của .jtl).

Timeline (cửa sổ 60 s; `Thread` = allThreads lớn nhất trong cửa sổ, gồm 2 thread Lockout probe):

| Từ giây | Thread | Mẫu | RPS | p50 | p95 | p99 | Max | Lỗi |
|---|---|---|---|---|---|---|---|---|
| 0 | 22 | 383 | 6.4 | 2 | 6 | 7 | 36 | 0 |
| 60 | 22 | 708 | 11.8 | 2 | 6 | 7 | 14 | 0 |
| 120 | 22 | 720 | 12.0 | 2 | 6 | 7 | 16 | 0 |
| 180 | 22 | 718 | 12.0 | 1 | 6 | 7 | 7 | 0 |
| 240 | 22 | 704 | 11.7 | 1 | 6 | 7 | 14 | 0 |
| 300 | 22 | 700 | 11.7 | 1 | 6 | 7 | 13 | 0 |

Lỗi theo label / mã phản hồi:

Không có mẫu lỗi.

Phân bố mã phản hồi:

| Label | Mã | Số lần |
|---|---|---|
| 01 POST /api/login | 200 | 594 |
| 02 GET /api/categories | 200 | 592 |
| 03 GET /api/products?search= | 200 | 590 |
| 04 POST /api/cart | 200 | 588 |
| 05 POST /api/apply-coupon | 200 | 466 |
| 05 POST /api/apply-coupon | 400 | 87 |
| 05 POST /api/apply-coupon | 404 | 29 |
| 06 POST /api/checkout | 200 | 459 |
| 07 POST /api/coupon-usage | 200 | 458 |
| L1 POST /api/login (sai mật khẩu) | 401 | 30 |
| L1 POST /api/login (sai mật khẩu) | 403 | 40 |
