# Kết quả Stress — `23120017_Stress_20261130.jmx` (bản hiệu chỉnh 50 → 1.200 VU)

- **Lần chạy chính thức:** 02/12/2026 00:39:48 → 00:44:50, backend PID 5656. Trước đó đã reset khóa tài khoản ([Lockout_Reset.md](../Lockout_Reset.md)).
- **Bằng chứng:**
  - [`.jtl` raw](../../results/Stress/23120017_Stress_20261130.jtl) (315.858 dòng)
  - [HTML dashboard](../../results/Stress/html/index.html)
  - ảnh `evidence/screenshots/Stress_01…09`
- **Số liệu chi tiết:** [Stress_stats.md](Stress_stats.md).
- **Lần chạy 1** (30/11, bản 20 → 200 VU): 230 RPS, p95 4 ms, 0 lỗi. **Không gãy**, xem C9 trong [Plan_Review.md](../Plan_Review.md) và ảnh `Run1_Stress_200VU_no_breakpoint.png`.

## Kết quả theo bậc (cửa sổ 60 s)

| Bậc | VU (+2 probe) | RPS | p50 | p95 | p99 | Max | Lỗi | RAM `node.exe` (ảnh) |
|---|---|---|---|---|---|---|---|---|
| 1 | 50 | 481 | 1 | 5 | 8 | 18 | 0 | — |
| 2 | 150 | **1.231** | 19 | 64 | 94 | 168 | 0 | — |
| 3 | 300 | **1.292** | 132 | **239** | 294 | 448 | 0 | — |
| 4 | 600 | 1.057 ↓ | 326 | **1.331** | 1.678 | 2.817 | 0 | — |
| 5 | 1.200 | 1.199 | 900 | 1.610 | 1.941 | 2.371 | 0 | **177 MB** (`Stress_04_1200VU`) |

## Kết luận theo tiêu chí

| Tiêu chí (Workload_Model mục 5) | Kết quả |
|---|---|
| **Điểm bão hòa** (RPS tăng < 10% mà p95 tăng > 2 lần) | **Bậc 2 → 3 (150 → 300 VU):** RPS chỉ tăng 5% (1.231 → 1.292), p95 tăng 3,7 lần (64 → 239 ms) |
| **RPS ổn định tối đa** (p95 ≤ 500 ms, lỗi ≤ 1%) | **khoảng 1.290 RPS ở 300 VU** (p95 239 ms, 0 lỗi) |
| **Điểm gãy** (lỗi > 5% hoặc p95 > 2.000 ms), tính trên TOTAL | **Không chạm** ở 1.200 VU: p95 1.610 ms, 0 lỗi |
| Điểm gãy theo **từng label** | **`05 POST /api/apply-coupon` gãy ở bậc 5:** p95 = **2.028 ms** (các label khác khoảng 1.300 ms) |
| Suy giảm sau bão hòa | Bậc 4: throughput **giảm 18%** (1.292 → 1.057 RPS) trong khi p95 tăng 5,6 lần |

## Phân tích

1. **Backend gãy bằng độ trễ, không gãy bằng lỗi.**
   - Node.js chạy một luồng sự kiện và xếp hàng mọi request đến, không từ chối.
   - Khi quá tải, hàng đợi dài ra: p50 tăng từ 1 ms lên 900 ms, nhưng không có 5xx hay timeout. Timeout phản hồi của JMeter là 30 s, chưa bị chạm.
   - Với người dùng thật, đợi 1–2 s cho mỗi request (khoảng 7–10 s cho cả luồng mua) đã là thất bại về trải nghiệm, dù error rate = 0.
2. **`05 apply-coupon` là điểm nghẽn riêng.** p95 theo bậc:

   | Label | Bậc 1 | Bậc 2 | Bậc 3 | Bậc 4 | Bậc 5 |
   |---|---|---|---|---|---|
   | `05 apply-coupon` | 5 | 90 | 300 | 1.711 | **2.028** |
   | `06 checkout` | 6 | 63 | 197 | 1.353 | 1.342 |
   | `02 categories` | 4 | 57 | 194 | 1.331 | 1.295 |

   - `apply-coupon` chạy `SELECT COUNT(*) FROM coupon_usage WHERE coupon_id = ? AND user_id = ?` (`server.js`).
   - Bảng `coupon_usage` **không có index** và tăng thêm khoảng 37.800 dòng trong lần chạy này: mỗi vòng thành công ghi 1 dòng ở `07`.
   - Vì vậy truy vấn quét toàn bảng, mỗi lần chậm hơn lần trước. Đây là giả thuyết để Soak kiểm chứng (độ trễ `05` có trôi theo thời gian ở tải cố định không).
3. **`04 POST /api/cart` nhanh nhất** (p95 438 ms trên toàn lần chạy): chỉ `push` vào mảng trong RAM, không chạm SQLite.
4. **Throughput giảm ở bậc 4 rồi nhích lại ở bậc 5.** Khi có 600–1.200 thread, JMeter, chạy chung máy, cũng tranh CPU với backend. Một phần độ trễ đo được là thời gian chờ ở phía JMeter. Đây là **giới hạn môi trường** (Spec_Table, giới hạn 1).
5. **CPU:** Task Manager cho `node.exe` khoảng 6% trên 16 luồng, tức khoảng 1 nhân bão hòa. Khớp với mô hình một luồng của Node.
6. **RAM tăng 57 → 177 MB:** do hàng đợi request và các giỏ hàng trong RAM (`userCarts`, không bao giờ xóa, issue #14).

## Bug / issue hiệu năng đề xuất

- `POST /api/apply-coupon`: p95 vượt 2 s ở 1.200 VU, và chậm dần do bảng `coupon_usage` không có index. Issue hiệu năng, severity **medium** (chỉ xuất hiện khi vượt tải dự kiến).
- Không có lỗi chức năng mới dưới tải.
