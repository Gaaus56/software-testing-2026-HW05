# Kết quả Load — `23120017_Load_20261130.jmx`

- **Lần chạy chính thức:** 02/12/2026 00:30:26 → 00:36:27, máy LAPTOP-N09EAKDO, backend EShop `85af3ba` (PID 5656, vừa khởi động).
- **Bằng chứng:**
  - [`.jtl` raw](../../results/Load/23120017_Load_20261130.jtl)
  - [HTML dashboard](../../results/Load/html/index.html)
  - ảnh `evidence/screenshots/Load_01…06`
- **Số liệu chi tiết** (trích từ `.jtl` bằng [`scripts/analyze_jtl.py`](../../scripts/analyze_jtl.py)): [Load_stats.md](Load_stats.md).

## Đối chiếu với ngưỡng (Workload_Model mục 5)

| Tiêu chí | Ngưỡng | Đo được | Kết luận |
|---|---|---|---|
| p95 mỗi label | ≤ 500 ms | Cao nhất **7 ms** (`06 checkout`, `07 coupon-usage`) | ✅ Đạt |
| Error rate | ≤ 1% | **0 / 3.933 mẫu (0,00%)** | ✅ Đạt |
| Thông lượng | ≥ 90% mục tiêu (khoảng 9 RPS) | **10,9 RPS** (10,7 RPS của workflow + 0,2 RPS probe) | ✅ Đạt |
| Duration Assertion | Không mẫu nào > 2.000 ms | Max **36 ms** | ✅ Đạt |
| RAM backend | — | 57 MB lúc kết thúc, đỉnh 61 MB (Task Manager: 57.096 K → 58.792 K) | Ổn định |

## Nhận xét

- **Ramp-up đúng thiết kế:** `Active` tăng 4 → 22 trong khoảng 60 s (ảnh `Load_01`), rồi giữ 22 (20 VU + 2 probe) đến hết.
- **Throughput khớp Little's Law:** 20 VU / (6 khoảng nghĩ × 2 s + khoảng 0,02 s) × 7 request × 0,8 ≈ 9,3 RPS. Đo được 10,7 RPS. Chênh lệch là do 20% vòng lặp dừng sau `05` (mã bị từ chối) nên ngắn hơn, ra nhiều vòng hơn.
- **Request ghi DB chậm nhất:** `06 checkout`, `07 coupon-usage` (avg 5 ms, p95 7 ms). Đây là 2 lệnh `INSERT` SQLite có ghi đĩa. Request đọc và request chỉ ghi RAM (`04 cart`) chỉ khoảng 1–2 ms.
- **Một đỉnh 36 ms** ở `05 apply-coupon` ngay những giây đầu (biểu đồ `Load_05`): truy vấn đầu tiên trên bảng `coupons` sau khi khởi động (khởi động nguội). Sau đó phẳng ở 2–3 ms.
- **Ở tải dự kiến, backend chỉ dùng khoảng 1% năng lực:** 10,9 / khoảng 1.290 RPS bão hòa đo ở Stress. CPU `node.exe` trong Task Manager hiện `00`.
- **Phân bố mã phản hồi đúng dữ liệu CSV:** `05` trả 200 / 400 / 404 theo `expected_status`, `L1` trả 401 / 403. Tất cả đều Pass nhờ Ignore Status (C1).
