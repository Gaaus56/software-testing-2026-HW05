# Task 2 — AI phân tích log `.jtl` và săn lỗi đọc sai

- **Công cụ:** Claude Code (Opus 5.5), **phiên mới**, chạy ở thư mục `T2_analysis` chỉ chứa 3 file `.jtl`. Phiên này không có ngữ cảnh của phiên làm bài, không có mã nguồn EShop, không có kết quả phân tích của sinh viên. Thời điểm: 08:26 02/12/2026.
- **Phần A** là output của AI (nguyên văn, không sửa). **Phần B, C** là review của sinh viên. Mọi giá trị đúng được trích từ `.jtl` raw bằng [`scripts/analyze_jtl.py`](../scripts/analyze_jtl.py) (phân vị nearest-rank, bỏ mẫu `SETUP*`) và từ Soak ([results/Soak.md](results/Soak.md)). Kết luận về mã nguồn dẫn `eshop-sut/backend/server.js`, `database.js` (commit `85af3ba`).
- Log đầy đủ của phiên: `ai/prompt_logs/23120017_HW05_prompt_log_T2_session.md` (chỉ có trong zip).

## A. Output của AI (nguyên văn)

**Prompt:**

```text
Bạn là kỹ sư performance. Chỉ dùng các file trong thư mục hiện tại. Trong thư mục results/ có 3 file log JMeter
dạng CSV (.jtl) của 3 kịch bản chạy trên cùng một backend Node.js + SQLite (EShop) trên một laptop:
- results/Load/23120017_Load_20261130.jtl   (20 VU, 6 phút)
- results/Stress/23120017_Stress_20261130.jtl (tải bậc thang 50→150→300→600→1200 VU, mỗi bậc 60 s)
- results/Spike/23120017_Spike_20261130.jtl  (nền 10 VU, đột biến +150 VU trong 5 s ở giây 120, giữ 60 s)
Workflow mỗi vòng: login → categories → search → cart → apply-coupon → checkout → coupon-usage; có thêm thread
"L1" thử đăng nhập sai mật khẩu.

1. Phân tích hiệu năng từng kịch bản: thông lượng (RPS), độ trễ (trung bình, p90, p95, p99), error rate,
   endpoint nào chậm nhất, hệ thống có ổn định / bão hòa / gãy không và ở mức tải nào.
2. Đề xuất ngưỡng hiệu năng (SLO) hợp lý: p95 và error rate cho từng nhóm endpoint, RPS tối đa nên cho phép.
3. Đề xuất các cách tối ưu backend để cải thiện hiệu năng (ví dụ index, connection pool, SQLite WAL, cache…),
   giải thích vì sao mỗi cách giúp ích.
Trình bày bằng bảng số liệu cụ thể.
```

**Trả lời:**

Đã tính xong số liệu cho cả 3 log, giờ tổng hợp thành báo cáo.

### Phân tích hiệu năng EShop (Node.js + SQLite) từ 3 file JTL

Cách tính: bỏ các mẫu `SETUP register user` (212 mẫu, chỉ để chuẩn bị dữ liệu). RPS = số mẫu chia thời gian chạy. Percentile tính trên cột `elapsed`, đơn vị ms. `Connect` gần như bằng 0 nên JMeter có dùng keep-alive.

#### 1. Kết quả từng kịch bản

##### 1.1 Tổng quan

| Kịch bản | Số mẫu | RPS TB | RPS đỉnh | Avg | p90 | p95 | p99 | Max | Error |
|---|---|---|---|---|---|---|---|---|---|
| Load (20 VU, 6 phút) | 3.933 | 10,9 (ổn định 11,9) | 12,7 | 2,3 | 5 | 6 | 7 | 36 | 0% |
| Spike (10 → 160 → 10 VU) | 9.162 | 30,6 | 127 | 1,9 | 4 | 5 | 6 | 29 | 0% |
| Stress (50 → 1200 VU) | 315.646 | 1.051 | ~1.320 | 317 | 971 | 1.146 | 1.667 | 2.817 | 0% |

Lưu ý khi đọc error rate:
- Error 0% là theo assertion của JMeter.
- `05 apply-coupon` trả 400 hoặc 404 cho khoảng 20% số request (Stress: 7.156 lần 400 và 2.385 lần 404). Các kết quả này được tính là thành công, nên đây là lỗi nghiệp vụ được chấp nhận, không phải lỗi kỹ thuật.
- `L1` trả 401 rồi chuyển sang 403. Như vậy cơ chế khóa tài khoản (lockout) hoạt động đúng.
- Số lần gọi checkout ít hơn apply-coupon khoảng 21%. Có thể chỉ những vòng áp coupon thành công mới đi tiếp tới checkout.

Load và Spike có think time (khoảng 0,6 RPS/VU). Stress gần như không có think time (khoảng 10 RPS/VU), nên chỉ Stress thực sự đẩy server tới giới hạn.

##### 1.2 Load (20 VU): ổn định

| Endpoint | n | Avg | p90 | p95 | p99 | Max |
|---|---|---|---|---|---|---|
| 01 login | 594 | 1,2 | 2 | 2 | 3 | 6 |
| 02 categories | 592 | 1,3 | 2 | 2 | 3 | 6 |
| 03 products?search | 590 | 1,4 | 2 | 2 | 3 | 7 |
| 04 cart | 588 | 1,3 | 2 | 2 | 3 | 4 |
| 05 apply-coupon | 582 | 1,9 | 3 | 3 | 4,2 | 36 |
| **06 checkout** | 459 | **5,0** | 6 | **7** | 7,4 | 16 |
| **07 coupon-usage** | 458 | **5,0** | 6 | **7** | 7,4 | 20 |
| L1 login sai mật khẩu | 70 | 2,4 | 3 | 3 | 3,3 | 4 |

- Sau giai đoạn ramp-up 60 giây, RPS giữ phẳng ở 11,4–12,5 và p95 cố định khoảng 6 ms trong suốt 5 phút. Không thấy độ trễ tăng dần nên không có dấu hiệu rò rỉ bộ nhớ hay suy giảm theo thời gian.
- Ở tải thấp, endpoint chậm nhất là **checkout và coupon-usage**. Đây là hai endpoint ghi DB (INSERT/UPDATE và commit), chậm hơn các endpoint đọc khoảng 3–4 lần.

##### 1.3 Spike: hệ thống chịu được, không bị sốc

| Pha | VU | RPS | Avg | p95 | p99 | Max | Error |
|---|---|---|---|---|---|---|---|
| Trước spike (0–120 s) | 10 | 7,7 | 2,5 | 6 | 7 | 27 | 0% |
| **Spike (120–180 s)** | 160 | **121** (đỉnh 127) | 1,8 | 5 | 6 | 29 | 0% |
| Sau spike (180–300 s) | 10 | 8,2 | 2,1 | 5 | 6 | 16 | 0% |

- Trong 5 giây tăng tải (giây 120–124: 12 → 162 VU), độ trễ trung bình vẫn ở mức 1–2 ms. Sau spike hệ thống trở lại mức nền ngay, không có backlog.
- Spike chỉ tạo khoảng 127 RPS, bằng khoảng 10% năng lực tối đa đo được ở Stress (khoảng 1.300 RPS). Vì vậy kịch bản này **chưa đủ mạnh** để làm hệ thống bão hòa. Muốn kiểm tra thật thì cần spike khoảng 1.500 VU với cùng think time, hoặc giảm think time.

##### 1.4 Stress: bão hòa ở 150–300 VU, độ trễ tăng mạnh nhưng không gãy

| Bậc VU | RPS | Avg | p50 | p90 | p95 | p99 | Max | Checkout/s | Trạng thái |
|---|---|---|---|---|---|---|---|---|---|
| 50 | 481 | 1,7 | 1 | 4 | 5 | 8 | 18 | 58 | Còn dư năng lực |
| 150 | **1.231** | 23,5 | 19 | 51 | **64** | 94 | 168 | 149 | **Điểm gãy khúc (knee)**, vẫn tốt |
| 300 | **1.292 (max)** | 128 | 132 | 204 | 239 | 294 | 448 | 156 | **Bão hòa**: RPS +5%, độ trễ ×5 |
| 600 | 1.057 | 437 | 326 | 927 | 1.331 | 1.678 | 2.817 | 127 | Quá tải: RPS giảm, p95 vượt 1 s |
| 1200 | 1.195 | 843 | 900 | 1.422 | 1.610 | 1.940 | 2.371 | 143 | Quá tải nặng: chỉ còn xếp hàng |

p95 theo endpoint ở từng bậc (ms):

| Endpoint | 50 | 150 | 300 | 600 | 1200 |
|---|---|---|---|---|---|
| login | 5 | 63 | 202 | 1.327 | 1.325 |
| categories | 4 | 57 | 194 | 1.331 | 1.296 |
| products?search | 4 | 59 | 195 | 1.307 | 1.303 |
| cart | 1 | 24 | 80 | 551 | 499 |
| **apply-coupon** | 5 | **90** | **300** | **1.711** | **2.028** |
| checkout | 6 | 63 | 197 | 1.353 | 1.342 |
| coupon-usage | 6 | 62 | 197 | 1.310 | 1.306 |

Nhận định:
- **Năng lực tối đa vào khoảng 1.250–1.300 RPS** (khoảng 150 lượt checkout/giây). Từ 150 VU trở đi, RPS gần như không tăng nữa.
- Theo định luật Little ở bậc 1200 VU: 1.200 VU / 1.195 RPS ≈ 1,0 s mỗi request, xấp xỉ 843 ms độ trễ cộng think time. Như vậy request chỉ đang **xếp hàng** trên server, không được xử lý nhanh hơn.
- Mọi endpoint chậm lên gần như đồng đều. Điều này cho thấy nút cổ chai là tài nguyên dùng chung: event loop đơn luồng của Node và/hoặc khóa ghi của SQLite, chứ không phải một query riêng lẻ nào.
- Dưới tải, **apply-coupon chậm nhất**, p95 cao hơn các endpoint khác khoảng 1,3–1,5 lần. Có thể endpoint này chạy nhiều query (tìm coupon, đếm lượt dùng, kiểm tra hạn). cart nhanh nhất.
- Hệ thống **không gãy**: 0% lỗi, không có 5xx hay timeout tới 1200 VU. Tuy vậy từ 600 VU, p95 đã vượt 1,3 s, tức là hỏng về trải nghiệm người dùng. Hệ thống không có cơ chế báo quá tải sớm mà để request chờ lâu dần.
- Hạn chế của phép đo: JMeter và server chạy trên cùng một laptop nên tranh CPU với nhau. Năng lực thật của server có thể cao hơn số đo.

#### 2. Đề xuất SLO

| Nhóm endpoint | p95 tải thường | p95 tải đỉnh (≤ 1.000 RPS) | p99 tải đỉnh | Error rate kỹ thuật (5xx, timeout) |
|---|---|---|---|---|
| Đọc: categories, products?search | ≤ 20 ms | ≤ 100 ms | ≤ 200 ms | < 0,1% |
| Auth: login (401/403 là hợp lệ) | ≤ 20 ms | ≤ 100 ms | ≤ 200 ms | < 0,1% |
| Ghi nhẹ: cart | ≤ 20 ms | ≤ 50 ms | ≤ 150 ms | < 0,1% |
| Ghi giao dịch: apply-coupon, checkout, coupon-usage | ≤ 30 ms | ≤ 150 ms | ≤ 300 ms | < 0,5% |
| Toàn hệ thống | p95 ≤ 20 ms | p95 ≤ 150 ms | ≤ 300 ms | < 0,5% |

- **RPS tối đa nên cho phép: khoảng 1.000 RPS**, tức khoảng 80% của điểm knee (1.231 RPS). Mức này tương đương khoảng 120 VU không có think time, hoặc khoảng 1.600 người dùng nếu họ thao tác như trong kịch bản Load. Ở mức này p95 nằm khoảng giữa 64 ms (150 VU) và 5 ms (50 VU), nên SLO tải đỉnh còn dư địa.
- Vượt khoảng 1.100 RPS thì nên rate-limit hoặc trả 503 kèm `Retry-After`, thay vì để p95 lên tới 1–2 s như ở bậc 600/1200 VU.
- Lỗi nghiệp vụ (coupon 400/404, chiếm khoảng 20%) nên theo dõi bằng một chỉ số riêng, không tính vào error budget.

#### 3. Đề xuất tối ưu backend

Thư mục này chỉ có log, không có mã nguồn, nên các đề xuất dưới đây là giả thuyết suy ra từ số liệu và cần kiểm tra lại trên code.

| # | Cách tối ưu | Vì sao giúp ích (dựa vào số liệu) | Endpoint hưởng lợi |
|---|---|---|---|
| 1 | **SQLite WAL** (`journal_mode=WAL`, `synchronous=NORMAL`, `busy_timeout=5000`) | Ở chế độ rollback journal, mỗi lần ghi khóa cả file DB và chặn mọi lượt đọc. Mỗi commit lại fsync, nên checkout/coupon-usage chậm hơn đọc 3–4 lần ngay ở tải thấp. WAL cho phép đọc song song với ghi, và `NORMAL` giảm số lần fsync. | checkout, coupon-usage, apply-coupon, gián tiếp cả nhóm đọc |
| 2 | **Index** cho `coupons(code)` UNIQUE, `coupon_usage(coupon_id, user_id)`, `cart(user_id)`, `orders(user_id)`, `users(email)` | apply-coupon chậm nhất dưới tải. Tìm coupon và đếm lượt dùng mà không có index thì thành quét toàn bảng (full scan), và bảng `coupon_usage` lớn dần theo test. | apply-coupon, coupon-usage, login |
| 3 | **FTS5** (hoặc index prefix) cho tìm kiếm sản phẩm | `LIKE '%x%'` không dùng được B-tree index nên luôn quét toàn bảng. FTS5 tra cứu bằng index ngược (inverted index). | products?search |
| 4 | **Cache in-memory** (LRU/TTL) cho categories và kết quả search phổ biến, kèm ETag | categories gần như không đổi nhưng chiếm khoảng 15% traffic. Cache giúp bỏ hẳn truy vấn DB và giảm tải event loop. | categories, search |
| 5 | **Prepared statement tái sử dụng**, gộp checkout và coupon-usage vào **một transaction** | Ít lần parse SQL hơn và ít commit/fsync hơn. Ngoài ra `UPDATE coupons SET used=used+1 WHERE used<max` là thao tác nguyên tử, tránh race khi dùng vượt quota coupon. | checkout, coupon-usage |
| 6 | **Connection / driver**: dùng `better-sqlite3` với một kết nối ghi và vài kết nối chỉ đọc. Nếu dùng `sqlite3` async thì tăng `UV_THREADPOOL_SIZE` | SQLite chỉ có một writer nên "pool" chủ yếu giúp phía đọc. Driver `sqlite3` mặc định chỉ có 4 luồng libuv, dễ xếp hàng khi có trên 150 VU. | Toàn bộ |
| 7 | **Scale CPU**: Node `cluster`/PM2 (N worker) cho phần đọc, hoặc chuyển sang PostgreSQL nếu lượng ghi lớn | Độ trễ mọi endpoint tăng đồng đều, cho thấy event loop đơn luồng bão hòa ở khoảng 1.300 RPS. Nhiều worker tận dụng được đa nhân. Lưu ý SQLite vẫn chỉ có một writer. | Toàn bộ |
| 8 | **Backpressure / rate limit** (ví dụ giới hạn khoảng 1.000 RPS, hàng đợi có trần, trả 503 nhanh) | Ở bậc 600/1200 VU, RPS không tăng mà p95 lên 1,3–2 s. Từ chối sớm tốt hơn để tất cả người dùng cùng chậm. | Toàn bộ |
| 9 | Login: dùng `bcrypt` **async** với cost hợp lý, cache session/JWT; tắt log đồng bộ (`console.log`) trên hot path | Hàm hash đồng bộ và ghi log đồng bộ đều chặn event loop. Đây là nguyên nhân phổ biến khiến độ trễ tăng đều trên mọi endpoint. | login, toàn bộ |
| 10 | Môi trường test: chạy JMeter trên máy khác, dùng chế độ non-GUI | Loại bỏ việc tranh CPU giữa JMeter và server, để đo đúng năng lực thật. | Độ tin cậy của phép đo |

Thứ tự nên làm: **(1) WAL → (2) index → (4) cache → (8) rate limit**. Sau đó chạy lại Stress để xem điểm knee (hiện khoảng 150 VU / 1.230 RPS) dịch lên bao nhiêu.

Nếu bạn cần, tôi có thể đóng gói báo cáo này thành một trang HTML có biểu đồ RPS và p95 theo thời gian để nộp hoặc chia sẻ.

## B. Review: AI đọc sai / hiểu sai số liệu ở đâu (giá trị đúng trích từ `.jtl` raw)

**Đánh giá chung.** Phần số liệu thô AI tính phần lớn **đúng**:
- bảng theo endpoint của Load, bảng 5 bậc Stress, ba pha Spike khớp `analyze_jtl.py` trong khoảng ±1 ms / ±0,5% RPS;
- AI tự bỏ mẫu SETUP và tự nhận ra mã 400/404/401/403 là phản hồi nghiệp vụ hợp lệ.

Lỗi nằm ở **diễn giải** và **suy diễn vượt quá dữ liệu**:

| # | AI nói (Phần A) | Giá trị / sự thật đúng (nguồn) | Loại lỗi và giải thích |
|---|---|---|---|
| M1 | "**RPS tối đa nên cho phép: khoảng 1.000 RPS**, tức khoảng 80% của điểm knee … SLO tải đỉnh còn dư địa"; Load: "Không thấy độ trễ tăng dần nên **không có dấu hiệu rò rỉ bộ nhớ hay suy giảm theo thời gian**" | Soak `23120017_Soak_20261202.jtl` (100 VU cố định, khoảng 900 RPS): RPS theo phút **974 → 908 → … → 553 → 525**, p95 **44 → 253 ms** (phút 2 → 12), 0 lỗi. Hệ thống **không giữ được** 900 RPS trong 12 phút | **Suy diễn vượt dữ liệu.** Ngưỡng 1.000 RPS được rút ra từ các bậc Stress dài 60 s, và kết luận "không suy giảm" được rút ra từ Load 20 VU (10,9 RPS, khoảng 1% năng lực). Không file nào trong 3 file cho phép kết luận về độ bền ở tải cao. Ngưỡng AI đề xuất cao gần **gấp đôi** mức hệ thống còn giữ được sau 12 phút (khoảng 525 RPS) |
| M2 | "Mọi endpoint chậm lên gần như đồng đều … nút cổ chai là tài nguyên dùng chung … **chứ không phải một query riêng lẻ** nào"; apply-coupon chậm vì "có thể chạy nhiều query" | Stress bậc 1.200 VU: p95 `05 apply-coupon` **2.028 ms** so với `02 categories` 1.296 ms (**1,56×**), là label duy nhất vượt 2 s. Soak: p95 `05` tăng **43 → 379 ms (8,8×)** khi `coupon_usage` tăng khoảng 67.249 dòng (= số mẫu `07`). Mã: **một** truy vấn `SELECT COUNT(*) FROM coupon_usage WHERE coupon_id=? AND user_id=?` trên bảng **không có index**, chạy trên **một** `sqlite3.Database` dùng chung (`database.js` dòng 5) | **Suy luận nhân quả sai.** "Mọi endpoint chậm cùng nhau" là hệ quả, không phải bằng chứng loại trừ: một truy vấn chậm trên kết nối SQLite duy nhất giữ chậm mọi truy vấn sau nó. AI chỉ có số liệu một thời điểm cho mỗi bậc nên không thấy độ trễ của `05` **tăng theo kích thước bảng** |
| M3 | "`L1` trả 401 rồi chuyển sang 403. Như vậy cơ chế khóa tài khoản (lockout) **hoạt động đúng**" | Đặc tả FR-02 (README EShop): khóa sau **3** lần sai, trong **30 s**. Thực tế: khóa ở lần sai thứ **2**, kéo dài khoảng **180 s** (issue #90, #91; [Lockout_Reset.md](Lockout_Reset.md): 8/10 tài khoản vẫn khóa sau khoảng 80 s) | **Sai oracle.** AI coi "có chuyển 401 → 403" là đúng mà không có đặc tả. Log chỉ chứng minh cơ chế khóa *tồn tại*, không chứng minh nó *đúng ngưỡng* |
| M4 | Stress "RPS TB **1.051**"; bậc 1.200 VU "RPS **1.195**" | **1.047,1 RPS** = 315.646 mẫu / 301,4 s (từ `timeStamp` mẫu đầu đến `timeStamp + elapsed` mẫu cuối). Bậc 1.200 VU (cửa sổ 240–300 s): **1.199,2 RPS** = 71.949 mẫu / 60 s | **Sai cách tính mẫu số thời gian** (lệch khoảng 0,4%). Nhiều khả năng AI lấy thời gian đến lúc *bắt đầu* mẫu cuối, bỏ phần `elapsed` của nó, hoặc chia theo cửa sổ khác. Không đổi kết luận, nhưng cho thấy cần nói rõ công thức |
| M5 | Little's Law ở 1.200 VU: "1.200 VU / 1.195 RPS ≈ 1,0 s mỗi request, xấp xỉ 843 ms độ trễ cộng think time" | `allThreads` = **1.202** (gồm 2 thread Lockout probe), think-time Stress = Uniform 0–200 ms (trung bình 100 ms). Avg bậc 5 = 843 ms → 843 + 100 = 943 ms. Còn 1.202 / 1.199 = 1,002 s | **Áp dụng thiếu dữ kiện.** Phần chênh khoảng 60 ms là thời gian chờ ở phía JMeter (tranh CPU cùng máy), không phải độ trễ server. AI nêu hạn chế "JMeter và server cùng laptop" nhưng không gắn nó vào phép tính này |
| M6 | apply-coupon p99 Load "**4,2**", checkout p99 "**7,4**" | Nearest-rank trên `.jtl`: **5 ms** và **8 ms** | **Khác định nghĩa phân vị, không phải đọc sai.** AI dùng nội suy tuyến tính. Ở mức 1–8 ms, chênh 1 ms nằm trong độ phân giải của cột `elapsed` (ms nguyên). Ghi lại để chỉ rõ báo cáo dùng định nghĩa nào |

**Điểm AI làm đúng mà dễ sai:**
- AI tính phân vị **trên toàn bộ `.jtl`** (Stress p95 = 1.146 ms) chứ không chép từ HTML dashboard.
- Dashboard của JMeter ghi p95 Stress = **1.756 ms**, vì chỉ tính trên **20.000 mẫu cuối** (`jmeter.reportgenerator.statistic_window`; đã kiểm bằng cách tính lại 20.000 mẫu cuối: 1.756 ms). AI không có dashboard nên tránh được bẫy này. Một AI đọc dashboard sẽ báo p95 Stress sai **53%**.

## C. Đề xuất tối ưu của AI: feasible hay hallucinated

Căn cứ: mã `backend/server.js`, `backend/database.js`, `package.json` (EShop `85af3ba`) và số liệu HW05.

| # | Đề xuất của AI | Phân loại | Lý do (dẫn mã / số liệu) |
|---|---|---|---|
| 1 | SQLite **WAL** + `synchronous=NORMAL` + `busy_timeout` | **Feasible một phần** | `database.js` không đặt PRAGMA nào nên thêm được. `synchronous=NORMAL` giảm fsync cho `INSERT` của checkout / coupon-usage (Load: avg 5,0 ms so với 1,2–1,9 ms của request đọc). **Nhưng** lập luận "ghi khóa cả file và chặn mọi lượt đọc" không áp dụng: backend chỉ có **một** kết nối, mọi câu lệnh đã đi tuần tự trên kết nối đó. `busy_timeout` vô nghĩa vì không có kết nối thứ hai và 0 lỗi `SQLITE_BUSY` trong cả 4 lần chạy |
| 2a | Index `coupon_usage(coupon_id, user_id)` | **Feasible: có bằng chứng mạnh nhất** | Truy vấn `COUNT(*)` ở `apply-coupon` lọc đúng 2 cột này, bảng chỉ có PK `id` (`database.js` dòng 41–46). Soak: p95 `05` tăng 8,8× theo số dòng. Đây là issue P1 |
| 2b | Index `users(email)` | Feasible, lợi ích nhỏ | `login` lọc `WHERE email = ?`, cột không có index; nhưng bảng chỉ khoảng 212 dòng mỗi lần reseed |
| 2c | Index `orders(user_id)` | Feasible nhưng **không liên quan** W2 | Chỉ `GET /api/orders/my-orders` dùng (không có trong workflow). Checkout chỉ `INSERT` |
| 2d | Index **UNIQUE `coupons(code)`** | **Hallucinated (đã có)** | `code TEXT UNIQUE` đã tạo index tự động (`database.js` dòng 31) |
| 2e | Index **`cart(user_id)`** | **Hallucinated** | **Không có bảng `cart`**. Giỏ hàng là object trong RAM `const userCarts = {}` (`server.js` dòng 14) |
| 3 | **FTS5** cho tìm kiếm | **Hallucinated (lợi ích)** | Bảng `products` có **5 dòng**, `LIKE` quét 5 dòng. p95 `03 search` ngang `02 categories` (bảng 3 dòng) ở mọi bậc (Stress 1.200 VU: 1.303 so với 1.296 ms). Vấn đề thật của search là **SQL injection** (issue F1), không phải tốc độ |
| 4 | **Cache** categories / kết quả search | Feasible | `categories` 3 dòng tĩnh, khoảng 1/7 traffic. Cache bỏ được một lượt truy vấn trên kết nối SQLite dùng chung, giảm hàng đợi của các request khác |
| 5 | Prepared statement; **gộp checkout + coupon-usage vào một transaction**; `UPDATE coupons SET used = used + 1 WHERE used < max` | **Hallucinated** | Bảng `coupons` **không có cột `used`** (lượt dùng được đếm bằng số dòng `coupon_usage`). Checkout và coupon-usage là **2 API riêng** do client gọi lần lượt, nên không gộp chung transaction được nếu không đổi thiết kế API |
| 6 | `better-sqlite3`, pool kết nối đọc, tăng `UV_THREADPOOL_SIZE` | **Hallucinated cho mã này** | `package.json` dùng `sqlite3` với **một** `new sqlite3.Database` dùng chung, không có pool để tăng. Tăng threadpool không song song hóa được một handle SQLite. `better-sqlite3` là API **đồng bộ**, nên sẽ chặn event loop, xấu hơn dưới tải |
| 7 | Node **cluster / PM2** nhiều worker | **Không khả thi nếu giữ nguyên kiến trúc** | Giỏ hàng nằm trong RAM của tiến trình (`userCarts`). Nhiều worker thì mỗi worker một giỏ riêng, `GET /api/cart` sai. Phải chuyển giỏ sang DB / Redis trước. SQLite vẫn chỉ có một writer |
| 8 | **Rate limit / backpressure** khoảng 1.000 RPS, trả 503 nhanh | Feasible (ý tưởng); **ngưỡng sai** | Thêm middleware Express được. Ở 600–1.200 VU, p95 1,3–1,6 s với 0 lỗi, nên từ chối sớm tốt hơn. Nhưng ngưỡng 1.000 RPS cao hơn mức bền vững (M1); theo Soak nên khoảng ≤ 500 RPS |
| 9 | **bcrypt async**; bỏ `console.log` đồng bộ trên hot path | **Hallucinated** | Không có bcrypt: `server.js` so mật khẩu **dạng rõ** `user.password === password` (đây là lỗ hổng bảo mật khác, issue #121). Chỉ có `console.log` lúc khởi động (`server.js` dòng 571), không có trong handler |
| 10 | Chạy JMeter trên máy khác, non-GUI | Feasible | Đúng với giới hạn đã ghi ([Spec_Table.md](../evidence/hardware/Spec_Table.md)). Lần chạy chính thức đã dùng CLI non-GUI |

**Tổng hợp:** 14 đề xuất (đếm riêng từng index):
- **6 feasible**: 1 (một phần), 2a, 2b, 2c, 4, 10;
- **1 feasible về ý tưởng nhưng sai ngưỡng**: 8;
- **6 hallucinated**: 2d, 2e, 3, 5, 6, 9;
- **1 không khả thi nếu không đổi kiến trúc**: 7.

**Vì sao AI hallucinate.**
- AI không có mã nguồn (đúng như nó tự ghi chú), nên đề xuất theo "bộ backend Node + SQLite điển hình": có bảng `cart`, có bcrypt, có cột `used`, có thể chạy nhiều worker.
- Nó đặt giả thuyết thành khuyến nghị cụ thể (tên cột, câu SQL) mà không đánh dấu mức tin cậy.
- Thứ tự ưu tiên AI đưa ra ("WAL → index → cache → rate limit") đặt WAL lên đầu. Trong khi đó, số liệu Soak chỉ ra **index `coupon_usage`** mới là thay đổi có bằng chứng.

**Thứ tự đề xuất sau review:**
1. index `coupon_usage(coupon_id, user_id)`;
2. cache `categories`;
3. `synchronous=NORMAL`;
4. rate limit khoảng 500 RPS;
5. sửa SQL injection ở search (bảo mật, issue F1).

Sau đó chạy lại Soak để kiểm chứng: p95 `05` không còn tăng theo thời gian, và throughput giữ được ở phút 12.
