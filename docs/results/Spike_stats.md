Nguồn: `results/Spike/23120017_Spike_20261130.jtl` — 9,162 mẫu (đã bỏ SETUP), từ 2026-12-02 00:47:00 đến 2026-12-02 00:52:00 (300 s)

| Label | Mẫu | Lỗi | Lỗi % | Avg | Min | p50 | p90 | p95 | p99 | Max | RPS |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 01 POST /api/login | 1,458 | 0 | 0.00% | 1.2 | 0 | 1 | 2 | 3 | 4 | 7 | 4.9 |
| 02 GET /api/categories | 1,435 | 0 | 0.00% | 1.0 | 0 | 1 | 2 | 2 | 4 | 7 | 4.8 |
| 03 GET /api/products?search= | 1,411 | 0 | 0.00% | 1.0 | 0 | 1 | 2 | 2 | 4 | 20 | 4.7 |
| 04 POST /api/cart | 1,371 | 0 | 0.00% | 0.8 | 0 | 1 | 1 | 2 | 2 | 5 | 4.6 |
| 05 POST /api/apply-coupon | 1,344 | 0 | 0.00% | 2.7 | 0 | 3 | 4 | 5 | 7 | 29 | 4.5 |
| 06 POST /api/checkout | 1,055 | 0 | 0.00% | 3.8 | 2 | 4 | 5 | 6 | 7 | 18 | 3.5 |
| 07 POST /api/coupon-usage | 1,030 | 0 | 0.00% | 3.8 | 1 | 4 | 5 | 6 | 7 | 25 | 3.4 |
| L1 POST /api/login (sai mật khẩu) | 58 | 0 | 0.00% | 2.2 | 1 | 2 | 3 | 3 | 6 | 6 | 0.2 |
| **TOTAL** | 9,162 | 0 | 0.00% | 1.9 | 0 | 1 | 4 | 5 | 6 | 29 | 30.6 |

Đơn vị thời gian: ms (cột `elapsed` của .jtl).

Timeline (cửa sổ 20 s; `Thread` = allThreads lớn nhất trong cửa sổ, gồm 2 thread Lockout probe):

| Từ giây | Thread | Mẫu | RPS | p50 | p95 | p99 | Max | Lỗi |
|---|---|---|---|---|---|---|---|---|
| 0 | 12 | 126 | 6.3 | 2 | 6 | 8 | 27 | 0 |
| 20 | 12 | 156 | 7.8 | 2 | 5 | 6 | 7 | 0 |
| 40 | 12 | 160 | 8.0 | 2 | 6 | 7 | 7 | 0 |
| 60 | 12 | 161 | 8.1 | 2 | 6 | 6 | 7 | 0 |
| 80 | 12 | 156 | 7.8 | 2 | 6 | 9 | 15 | 0 |
| 100 | 12 | 165 | 8.2 | 1 | 6 | 13 | 24 | 0 |
| 120 | 162 | 2,228 | 111.4 | 1 | 4 | 6 | 8 | 0 |
| 140 | 162 | 2,508 | 125.4 | 1 | 5 | 6 | 29 | 0 |
| 160 | 162 | 2,524 | 126.2 | 1 | 4 | 6 | 9 | 0 |
| 180 | 17 | 166 | 8.3 | 1 | 5 | 6 | 6 | 0 |
| 200 | 12 | 169 | 8.4 | 1 | 5 | 6 | 6 | 0 |
| 220 | 12 | 154 | 7.7 | 1 | 5 | 7 | 7 | 0 |
| 240 | 12 | 163 | 8.2 | 1 | 5 | 6 | 6 | 0 |
| 260 | 12 | 165 | 8.2 | 1 | 6 | 7 | 7 | 0 |
| 280 | 12 | 161 | 8.1 | 1 | 6 | 6 | 16 | 0 |

Lỗi theo label / mã phản hồi:

Không có mẫu lỗi.

Phân bố mã phản hồi:

| Label | Mã | Số lần |
|---|---|---|
| 01 POST /api/login | 200 | 1,458 |
| 02 GET /api/categories | 200 | 1,435 |
| 03 GET /api/products?search= | 200 | 1,411 |
| 04 POST /api/cart | 200 | 1,371 |
| 05 POST /api/apply-coupon | 200 | 1,076 |
| 05 POST /api/apply-coupon | 400 | 200 |
| 05 POST /api/apply-coupon | 404 | 68 |
| 06 POST /api/checkout | 200 | 1,055 |
| 07 POST /api/coupon-usage | 200 | 1,030 |
| L1 POST /api/login (sai mật khẩu) | 401 | 28 |
| L1 POST /api/login (sai mật khẩu) | 403 | 30 |
