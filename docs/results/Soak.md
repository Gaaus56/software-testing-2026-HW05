# Kết quả Soak — `23120017_Soak_20261202.jmx` (ngưỡng chịu tải)

- **Lần chạy chính thức:** 02/12/2026 07:59:52 → 08:11:52 (12 phút), máy LAPTOP-N09EAKDO. Backend **restart trước khi chạy** (PID 8892, RAM bắt đầu 45 MB).
- **Bằng chứng:**
  - `.jtl` raw: 555.553 dòng, 92,7 MB. Repo và file zip nộp bài lưu bản nén gzip [`23120017_Soak_20261202.jtl.gz`](../../results/Soak/23120017_Soak_20261202.jtl.gz) (5,6 MB, đủ 555.553 dòng, giải nén ra đúng file raw). Lý do: giới hạn 100 MB/file của GitHub và 20 MB của Moodle.
  - [HTML dashboard](../../results/Soak/html/index.html).
  - RAM/CPU của `node.exe` đo mỗi 5 s: [`backend_resources.csv`](../../results/Soak/backend_resources.csv) (152 lần đo).
  - Ảnh `evidence/screenshots/Soak_01…09`.
- **Số liệu chi tiết:** [Soak_stats.md](Soak_stats.md).
- **Mức tải:** 100 VU, think-time 0–0,2 s, nhắm khoảng 900 RPS (70% của RPS ổn định tối đa khoảng 1.290 đo ở Stress).

## Timeline (cửa sổ 60 s, 100 VU + 2 probe suốt lần chạy)

| Phút | RPS | p50 | p95 | p99 | p95 `05 apply-coupon` | p95 `04 cart` (chỉ RAM) | CPU `node.exe` (% 1 nhân) | Working set |
|---|---|---|---|---|---|---|---|---|
| 1 (ramp-up) | 550 | 4 | 30 | 49 | 43 | 11 | 73 | 93 MB |
| 2 | **974** | 14 | **44** | 63 | 60 | 17 | 106 | 103 MB |
| 3 | 908 | 21 | 60 | 85 | 83 | 24 | 109 | 120 MB |
| 4 | 927 | 19 | 52 | 75 | 74 | 21 | 105 | 121 MB |
| 5 | 905 | 21 | 62 | 90 | 87 | 24 | 109 | 121 MB |
| 6 | 888 | 24 | 62 | 87 | 86 | 24 | 109 | 120 MB |
| 7 | 809 | 35 | 82 | 109 | 109 | 32 | 118 | 121 MB |
| 8 | 769 | 41 | 97 | 130 | 133 | 37 | 103 | 121 MB |
| 9 | 721 | 50 | 108 | 148 | 145 | 43 | 112 | 121 MB |
| 10 | 728 | 49 | 103 | 135 | 136 | 41 | 119 | 121 MB |
| 11 | 553 | 82 | **239** | 350 | 374 | 93 | 108 | 121 MB |
| 12 | **525** | 89 | **253** | 362 | **379** | 94 | 68* | 122 MB |

\* Lần đo cuối rơi vào lúc JMeter đang dừng thread. CPU lấy từ `backend_resources.csv` (giá trị gần nhất với đầu mỗi phút).

Toàn lần chạy: **555.341 mẫu, 0 lỗi**, trung bình 771 RPS, p95 106 ms, p99 206 ms, max 548 ms (script tính trên **toàn bộ** mẫu).

> **Lưu ý khi đọc HTML dashboard:** bảng Statistics ghi p95 = **222 ms**, p99 = 337 ms. Đó **không phải** phân vị của cả lần chạy. Report generator của JMeter tính phân vị trên **20.000 mẫu cuối cùng** (thuộc tính mặc định `jmeter.reportgenerator.statistic_window = 20000`). Tính lại trên 20.000 mẫu cuối của `.jtl` ra đúng p90 167 / p95 222 / p99 337 ms, trùng dashboard. Vì vậy dashboard phản ánh phút cuối (lúc đã suy giảm), không phải cả 12 phút. Cùng lý do, dashboard Stress ghi p95 1.756 ms trong khi toàn lần chạy là 1.146 ms. Load (3.933 mẫu) và Spike (9.162 mẫu) dưới 20.000 nên không lệch.

## Kết luận theo tiêu chí (Workload_Model mục 5)

| Tiêu chí Soak | Kết quả |
|---|---|
| Error rate ≤ 1% | ✅ **0%** trên 555.341 mẫu |
| p95 ba phút cuối ≤ ba phút đầu + 20% (không trôi) | ❌ **Trôi mạnh:** ba phút đầu (phút 2–4) p95 44–60 ms; ba phút cuối (phút 10–12) p95 103–253 ms, tức **tăng khoảng 4 lần** |
| Thông lượng giữ được ở tải cố định | ❌ **Giảm 46%:** 974 → 525 RPS, cùng 100 VU |
| Trần RAM | Working set **tối đa 122 MB**, ổn định khoảng 121 MB từ phút 3. Private bytes tăng chậm 133 → 140 MB trong 9 phút (khoảng 0,8 MB/phút) |

## Ngưỡng chịu tải (endurance threshold) trên LAPTOP-N09EAKDO

| Chỉ số | Giá trị |
|---|---|
| **RPS ổn định ngắn hạn** (Stress, 60 s) | khoảng **1.290 RPS** (300 VU, p95 239 ms) |
| **RPS duy trì được 5 phút** mà p95 < 65 ms | khoảng **900 RPS** (phút 2–6 của Soak) |
| **RPS duy trì 12 phút** | **Không giữ được 900 RPS**: hệ thống tự hạ xuống khoảng **525 RPS** (p95 khoảng 250 ms) ở phút 12 và vẫn đang giảm. Ngưỡng bền vững cho > 12 phút **thấp hơn 525 RPS** |
| **Trần RAM** | khoảng **122 MB** working set / 140 MB private bytes ở 100 VU (1.200 VU ở Stress: 177 MB) |
| **CPU** | `node.exe` dùng **khoảng 105–119% của 1 nhân** suốt lần chạy, tức luồng sự kiện bão hòa. Trên Task Manager hiển thị khoảng 6–7% của 16 luồng |
| **Lỗi** | 0. Hệ thống gãy bằng độ trễ và throughput, không bằng lỗi |

## Phân tích nguyên nhân suy giảm

1. **Mọi endpoint đều chậm dần cùng tỉ lệ**, kể cả `04 POST /api/cart` vốn không chạm SQLite (p95 11 → 94 ms). Như vậy nguyên nhân không nằm riêng trong một truy vấn, mà ở chỗ **toàn bộ tiến trình Node bị nghẽn**: CPU ở mức khoảng 1 nhân suốt lần chạy, và hàng đợi request dài dần.
2. **`05 apply-coupon` luôn chậm nhất và tăng nhiều nhất** (p95 43 → 379 ms). Truy vấn `COUNT(*) FROM coupon_usage WHERE coupon_id = ? AND user_id = ?` quét toàn bảng (không có index). Bảng tăng thêm **khoảng 67.000 dòng** trong 12 phút (mỗi vòng thành công ghi một dòng ở `07`).
   - Cả backend dùng **một kết nối SQLite duy nhất** (`database.js`), và module `sqlite3` thực thi các truy vấn trên kết nối đó **tuần tự**. Vì vậy mỗi lần quét `coupon_usage` lâu hơn sẽ giữ chậm mọi truy vấn khác (`login`, `search`, `checkout`).
   - Các request phải chờ DB chiếm chỗ trong hàng đợi, kéo cả `cart` chậm theo.
   - Đây là giả thuyết **khớp với dữ liệu**: độ trễ tăng đều theo kích thước bảng chứ không theo RAM, vì RAM đi ngang từ phút 3. Muốn khẳng định cần chạy lại sau khi thêm index (Task 2 / P1).
3. **Bước nhảy ở phút 11** (p95 103 → 239 ms trong 1 phút) lớn hơn xu hướng chung. Dữ liệu hiện có **không đủ để giải thích chắc chắn**. Có thể là GC của Node hoặc JMeter (chạy chung máy), hoặc ngưỡng cache của SQLite khi bảng vượt bộ nhớ đệm trang. Ghi nhận là điểm cần điều tra, không kết luận.
4. **RAM không rò đáng kể trong 12 phút.** Giỏ hàng (`userCarts`, #14) chỉ thêm các object nhỏ, khoảng 0,8 MB/phút private bytes. Với chạy nhiều giờ thì sẽ thành vấn đề, nhưng không phải nguyên nhân của suy giảm ở đây.

## Hệ quả

- Kết luận "chịu khoảng 1.290 RPS" của Stress (mỗi bậc 60 s) **quá lạc quan** nếu áp dụng cho vận hành lâu dài. Đây chính là lý do đề yêu cầu soak.
- Ngưỡng thực tế để vận hành: **dưới khoảng 500 RPS** cho workflow W2 trên máy này, và vẫn sẽ giảm tiếp khi `coupon_usage` lớn lên.
- Thêm index `coupon_usage(coupon_id, user_id)` là đề xuất tối ưu **được dữ liệu ủng hộ** (Task 2). Issue P1 cập nhật bằng số liệu Soak.
