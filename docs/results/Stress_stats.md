Nguồn: `results/Stress/23120017_Stress_20261130.jtl` — 315,646 mẫu (đã bỏ SETUP), từ 2026-12-02 00:39:48 đến 2026-12-02 00:44:50 (301 s)

| Label | Mẫu | Lỗi | Lỗi % | Avg | Min | p50 | p90 | p95 | p99 | Max | RPS |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 01 POST /api/login | 48,317 | 0 | 0.00% | 330.9 | 0 | 164 | 985 | 1083 | 1505 | 2103 | 160.3 |
| 02 GET /api/categories | 48,142 | 0 | 0.00% | 322.9 | 0 | 154 | 972 | 1062 | 1487 | 1786 | 159.7 |
| 03 GET /api/products?search= | 47,958 | 0 | 0.00% | 321.0 | 0 | 154 | 962 | 1052 | 1497 | 1886 | 159.1 |
| 04 POST /api/cart | 47,774 | 0 | 0.00% | 121.7 | 0 | 58 | 375 | 438 | 628 | 1166 | 158.5 |
| 05 POST /api/apply-coupon | 47,714 | 0 | 0.00% | 476.0 | 0 | 230 | 1545 | 1690 | 2129 | 2817 | 158.3 |
| 06 POST /api/checkout | 37,916 | 0 | 0.00% | 328.9 | 1 | 156 | 993 | 1134 | 1510 | 1998 | 125.8 |
| 07 POST /api/coupon-usage | 37,767 | 0 | 0.00% | 322.9 | 1 | 154 | 970 | 1072 | 1492 | 1863 | 125.3 |
| L1 POST /api/login (sai mật khẩu) | 58 | 0 | 0.00% | 363.2 | 1 | 139 | 1243 | 1442 | 1591 | 1591 | 0.2 |
| **TOTAL** | 315,646 | 0 | 0.00% | 317.2 | 0 | 147 | 971 | 1146 | 1667 | 2817 | 1047.1 |

Đơn vị thời gian: ms (cột `elapsed` của .jtl).

Timeline (cửa sổ 60 s; `Thread` = allThreads lớn nhất trong cửa sổ, gồm 2 thread Lockout probe):

| Từ giây | Thread | Mẫu | RPS | p50 | p95 | p99 | Max | Lỗi |
|---|---|---|---|---|---|---|---|---|
| 0 | 52 | 28,884 | 481.4 | 1 | 5 | 8 | 18 | 0 |
| 60 | 152 | 73,853 | 1230.9 | 19 | 64 | 94 | 168 | 0 |
| 120 | 306 | 77,529 | 1292.2 | 132 | 239 | 294 | 448 | 0 |
| 180 | 630 | 63,398 | 1056.6 | 326 | 1331 | 1678 | 2817 | 0 |
| 240 | 1202 | 71,949 | 1199.2 | 900 | 1610 | 1941 | 2371 | 0 |
| 300 | 767 | 33 | 22.9 | 1252 | 1340 | 1347 | 1347 | 0 |

Lỗi theo label / mã phản hồi:

Không có mẫu lỗi.

Phân bố mã phản hồi:

| Label | Mã | Số lần |
|---|---|---|
| 01 POST /api/login | 200 | 48,317 |
| 02 GET /api/categories | 200 | 48,142 |
| 03 GET /api/products?search= | 200 | 47,958 |
| 04 POST /api/cart | 200 | 47,774 |
| 05 POST /api/apply-coupon | 200 | 38,173 |
| 05 POST /api/apply-coupon | 400 | 7,156 |
| 05 POST /api/apply-coupon | 404 | 2,385 |
| 06 POST /api/checkout | 200 | 37,916 |
| 07 POST /api/coupon-usage | 200 | 37,767 |
| L1 POST /api/login (sai mật khẩu) | 401 | 28 |
| L1 POST /api/login (sai mật khẩu) | 403 | 30 |
