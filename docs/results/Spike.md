# Kết quả Spike — `23120017_Spike_20261130.jmx`

- **Lần chạy chính thức:** 02/12/2026 00:46:59 → 00:52:00, backend PID 5656. Trước đó đã reset khóa tài khoản: 8 tài khoản đang khóa, 403 → 200 ([Lockout_Reset.md](../Lockout_Reset.md)).
- **Bằng chứng:**
  - [`.jtl` raw](../../results/Spike/23120017_Spike_20261130.jtl)
  - [HTML dashboard](../../results/Spike/html/index.html)
  - ảnh `evidence/screenshots/Spike_01…08`
- **Số liệu chi tiết** (cửa sổ 20 s): [Spike_stats.md](Spike_stats.md).

## Ba pha

| Pha | Thời gian | Thread | RPS | p95 | p99 | Lỗi |
|---|---|---|---|---|---|---|
| Nền | 0–120 s | 12 | 6,3–8,2 | 5–6 ms | 6–13 ms | 0 |
| **Đột biến** (+150 VU trong 5 s) | 120–180 s | **162** | **111–126** | **4–5 ms** | 6 ms | 0 |
| Hồi phục | 180–300 s | 17 → 12 | 7,7–8,4 | 5–6 ms | 6–7 ms | 0 |

## Kết luận theo tiêu chí

| Tiêu chí | Ngưỡng | Kết quả |
|---|---|---|
| Error rate trong đỉnh | ≤ 10%, không crash | **0%**, backend không crash ✅ |
| Hồi phục | Trong 60 s sau đỉnh, p95 về ≤ nền + 20% | Hồi phục **ngay trong cửa sổ đầu tiên** sau đỉnh (180–200 s: p95 5 ms, bằng pha nền) ✅ |
| Thread tăng/giảm đúng thiết kế | 12 → 162 → 12 | `.jtl`: allThreads 12 → 162 (giây 120) → 12 (giây 200); ảnh `Spike_02` (đỉnh), `Spike_03` (hồi phục) ✅ |

## Phân tích

- **Đỉnh RPS tăng 15 lần** (8 → 126 RPS), nhưng chỉ bằng khoảng **10% năng lực bão hòa** đo ở Stress (khoảng 1.290 RPS). Vì vậy backend hấp thụ trọn đột biến: p95 thậm chí giảm nhẹ (6 → 4–5 ms), do CPU được "làm nóng" và kết nối keep-alive đã mở sẵn.
- **Giới hạn của kịch bản:** đột biến dùng nhịp người dùng thật (think-time 1–2 s), nên 150 VU chỉ tạo khoảng 120 RPS. Để đột biến vượt điểm bão hòa thì cần khoảng 1.500 VU với think-time như vậy, hoặc giảm think-time như Stress. Như vậy sẽ thành bài Stress thứ hai và JMeter chạy chung máy sẽ nghẽn trước.
- **Kết luận cho EShop:** với lưu lượng người dùng thật, một đợt tăng đột ngột gấp 15 lần (ví dụ mở bán khuyến mãi) **không gây ảnh hưởng nhìn thấy được**. Rủi ro thật nằm ở mức tải duy trì gần 1.300 RPS (xem Stress) và ở bảng `coupon_usage` lớn dần (xem Soak).
- **Lockout probe trong Spike:** 401 ×28, 403 ×30 (khóa rồi hết hạn khóa xen kẽ), 0 lỗi. Không VU chính nào nhận 401/403.
