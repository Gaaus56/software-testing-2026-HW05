# Workload model — Workflow W2 "Tìm kiếm và dùng mã giảm giá"

Bước 2 (`[T1][design]`). AI (Claude Code) đề xuất, sinh viên duyệt. Mọi tham số dưới đây sẽ được kiểm lại bằng một lần chạy thử ngắn ở Bước 4, và được review lại ở Bước 5.

Nguồn: mã backend EShop commit `85af3ba` (`backend/server.js`, `backend/database.js`), cấu hình máy ở [`evidence/hardware/Spec_Table.md`](../evidence/hardware/Spec_Table.md).

## 1. Một vòng lặp của virtual user (VU)

| # | Request (label JMeter) | Nhóm endpoint | Dữ liệu vào (CSV / biến) | Trích ra | Assertion chính |
|---|---|---|---|---|---|
| 1 | `01 POST /api/login` | **Auth-heavy** | `email`, `password` (users.csv) | `token`, `user_id` | 200 + `$.token` tồn tại |
| 2 | `02 GET /api/categories` | **Read-heavy** | — | — | 200 + mảng có 3 phần tử |
| 3 | `03 GET /api/products?search=` | **Read-heavy** | `keyword`, `expected_count` (keywords.csv) | — | 200 + JSON mảng + số phần tử = `expected_count` |
| 4 | `04 POST /api/cart` | **Transactional** (ghi RAM) | `product_id`, `quantity` (products.csv) | — | 200 + `"Added to cart"` |
| 5 | `05 POST /api/apply-coupon` | **Transactional** (đọc DB, đếm lượt dùng) | `code`, tổng tiền (`line_total` của products.csv, hoặc `cart_total_override` của coupons.csv), `user_id` | `coupon_id`, `final_amount` | Mã phản hồi = `expected_status` của dòng CSV; nếu 200 thì `final_amount` ≥ 0 |
| 6 | `06 POST /api/checkout` | **Transactional** (ghi DB) | `final_amount`, địa chỉ | `orderId` | 200 + `$.orderId` |
| 7 | `07 POST /api/coupon-usage` | **Transactional** (ghi DB) | `coupon_id` | — | 200 + `"Usage recorded"` |

Bước 6–7 chỉ chạy khi bước 5 trả 200 (If Controller). Dòng mã bị từ chối đúng lý do (hết hạn, sai mã, dưới mức tối thiểu) dừng vòng lặp sau bước 5. Như vậy các dòng này là **phản hồi đúng**, không bị tính là lỗi hệ thống.

### Vì sao workflow phủ đủ 3 nhóm endpoint
- **Auth-heavy:** VU **đăng nhập lại mỗi vòng lặp**, không dùng token cố định suốt lượt chạy. Lý do: JWT không hết hạn (E10), nên nếu chỉ đăng nhập một lần thì `/api/login` gần như không chịu tải. Ngoài ra có thread group nhỏ **"Lockout probe"** thử sai mật khẩu trên tài khoản riêng, để đo đường xử lý khóa tài khoản dưới tải (mục 4).
- **Read-heavy:** 2 request đọc mỗi vòng. `?search=` chạy `LIKE '%…%'` quét toàn bảng (không dùng được index), là truy vấn đọc tốn nhất của luồng mua hàng.
- **Transactional:** 4 request, gồm ghi RAM (`userCarts`) và **2 lệnh INSERT SQLite** mỗi vòng (`orders`, `coupon_usage`), cùng một truy vấn `COUNT(*)` trên `coupon_usage` (bảng này lớn dần theo thời gian chạy).

## 2. Think-time và độ dài một vòng lặp

| Kịch bản | Think-time sau mỗi request | Thời gian nghĩ / vòng (6 khoảng) | Ước lượng thời gian 1 vòng* |
|---|---|---|---|
| Load, Soak | Uniform Random 1–3 s (trung bình 2 s) | khoảng 12 s | khoảng 12,5 s |
| Stress | Uniform Random **0–0,2 s** (trung bình 0,1 s; hiệu chỉnh lần 2, xem mục 4) | khoảng 0,6 s | phụ thuộc độ trễ khi bão hòa |
| Spike | Uniform Random 1–2 s (trung bình 1,5 s) | khoảng 9 s | khoảng 9,5 s |

\* Cộng khoảng 0,5 s thời gian phản hồi của 7 request khi chưa bão hòa. Con số này sẽ đo lại ở lần chạy thử.

Lý do chọn: người dùng thật cần 1–3 s để đọc danh mục, chọn kết quả tìm kiếm, nhập mã. **Không để think-time = 0**: khi đó mỗi VU thành một vòng lặp dồn dập, số "user" không còn ý nghĩa và tải bị phóng đại. Stress giảm think-time để đẩy tải nhanh hơn nhưng vẫn giữ nhịp người dùng.

## 3. Tải mục tiêu (Little's Law: Thông lượng = Số VU / Thời gian 1 vòng)

| Kịch bản | VU | Vòng/s | Request/s (× 7, nhân với tỷ lệ đi hết vòng khoảng 0,8) | Ghi SQLite/s |
|---|---|---|---|---|
| Load | 20 | khoảng 1,6 | **khoảng 10 RPS** | khoảng 2,6 |
| Stress, bậc cuối | 200 | khoảng 31 | **khoảng 170 RPS** (nếu backend chưa gãy) | khoảng 50 |
| Spike, đỉnh | 10 + 150 | khoảng 17 | **khoảng 95 RPS** | khoảng 27 |
| Soak | khoảng 70% mức ổn định tối đa tìm được ở Stress | — | — | — |

Load = 20 VU: EShop là cửa hàng nhỏ, giả định giờ cao điểm có khoảng 20 người mua đồng thời. Đây là **tải dự kiến**, là căn cứ để chọn severity (README nhóm mục 7.4). Nếu sau lần chạy thử thấy 170 RPS chưa làm backend gãy, Stress sẽ thêm bậc 250 và 300 (ghi lại trong bảng review).

## 4. Tham số từng kịch bản (chỉ dùng Thread Group có sẵn của JMeter, không cần plugin)

### Load — `23120017_Load_YYYYMMDD.jmx`
| Tham số | Giá trị |
|---|---|
| Thread Group chính | 20 thread, ramp-up **60 s** (1 VU / 3 s), duration **360 s** (1 phút tăng + 5 phút giữ tải) |
| Lockout probe | 2 thread, mỗi thread 1 tài khoản riêng, Constant Timer 10 s |
| Listener | **Summary Report** |

### Stress — `23120017_Stress_YYYYMMDD.jmx` (tải bậc thang, 5 thread group xếp chồng) — **đã hiệu chỉnh lần 2**

> **Vì sao đổi.** Lần chạy chính thức đầu tiên (30/11, 19:14–19:24) dùng bản 20 → 200 VU, think-time 0,5–1,5 s. Kết quả: 200 VU đạt 230 RPS, p95 4 ms, 0 lỗi, nên **không tìm được điểm gãy**. Đúng như mục 3 đã dự phòng ("chưa gãy thì thêm bậc").
> Lượt dò hiệu chỉnh (think-time 0–0,2 s, mỗi bậc 15 s, không tính là bằng chứng):
>
> | VU | RPS | p50 | p95 |
> |---|---|---|---|
> | 100 | 940 | 3 ms | 11 ms |
> | 300 | **1.724** | 76 ms | 138 ms |
> | 670 | 1.613 | 242 ms | 651 ms |
> | 1.060 | 1.474 | 520 ms | 1.267 ms |
> | 1.500 | 1.687 | 813 ms | 1.358 ms |
>
> Cả lượt dò có 0 lỗi. Backend bão hòa ở khoảng **1.700 RPS**. Sau đó Node xếp hàng request: độ trễ tăng tuyến tính theo số VU, nhưng không trả lỗi.

| Thread Group | Số thread thêm | Bắt đầu sau | Ramp-up | Duration | Tổng VU sau bậc | Mục đích |
|---|---|---|---|---|---|---|
| Bậc 1 | 50 | 0 s | 20 s | 300 s | 50 | Vùng tuyến tính |
| Bậc 2 | 100 | 60 s | 20 s | 240 s | 150 | Gần bão hòa |
| Bậc 3 | 150 | 120 s | 20 s | 180 s | 300 | **Điểm bão hòa** (khoảng 1.700 RPS) |
| Bậc 4 | 300 | 180 s | 20 s | 120 s | 600 | Quá tải: độ trễ tăng, throughput đứng yên |
| Bậc 5 | 600 | 240 s | 20 s | 60 s | 1.200 | Quá tải nặng: tiến tới ngưỡng p95 2.000 ms |

- **Think-time 0–0,2 s** (thay vì 0,5–1,5 s): Stress mô phỏng lưu lượng dồn dập (bot, đợt khuyến mãi). Lý do: với nhịp người dùng thật, muốn đạt 1.700 RPS cần khoảng 2.000 thread. Khi đó JMeter, chạy chung máy, sẽ thành nút cổ chai trước backend.
- Mỗi bậc **60 s**, tổng 5 phút. Lý do: file `.jtl` ở khoảng 1.400 RPS × 300 s là khoảng 400 nghìn dòng (khoảng 65 MB). Bậc 120 s sẽ vượt 100 MB, quá giới hạn file của GitHub.
- Tham số đổi được: `-Jstep`, `-Jt1…t5`, `-Jthink_min`, `-Jthink_range`.
- Mọi bậc kết thúc cùng lúc. Workflow viết một lần trong Test Fragment, gọi qua Module Controller.
- Lockout probe: 2 thread, giống Load.
- Listener: **Aggregate Report**.

### Spike — `23120017_Spike_YYYYMMDD.jmx`
| Thread Group | Thread | Bắt đầu sau | Ramp-up | Duration |
|---|---|---|---|---|
| Nền | 10 | 0 s | 10 s | 300 s |
| Đột biến | 150 | 120 s | **5 s** | 60 s |
| Lockout probe | 2 | 0 s | 0 s | 300 s |

- Hai phút đầu là nền, giây 120–180 là đỉnh, 2 phút cuối là pha hồi phục.
- Listener: **View Results Tree**, chế độ *Log/Display Only: Errors* để không làm chậm JMeter.

### Soak — `23120017_Soak_20261202.jmx` (chốt sau khi chạy Stress, 02/12)
| Tham số | Giá trị |
|---|---|
| Mức tải | **khoảng 70% RPS ổn định tối đa** của Stress: 0,7 × khoảng 1.290 ≈ **900 RPS** |
| Thread | **100 VU**, think-time 0–0,2 s, giống Stress. Nội suy từ Stress: 50 VU khoảng 480 RPS, 150 VU khoảng 1.230 RPS |
| Ramp-up / duration | 60 s / **720 s** (12 phút) |
| Lockout probe | 2 thread, giống các kịch bản khác |
| Listener | Simple Data Writer (chỉ ghi kết quả, không hiển thị) |
| Theo dõi tài nguyên | `run.ps1` ghi RAM (working set, private bytes), CPU và số luồng của `node.exe` mỗi 5 s vào `results/Soak/backend_resources.csv`, kèm ảnh Task Manager mỗi khoảng 4 phút |
| Backend | **Restart trước khi chạy** để đo RAM từ mức sạch |

Điều cần kiểm chứng: ở tải cố định, (1) p95 có trôi theo thời gian không, đặc biệt `05 apply-coupon` (bảng `coupon_usage` lớn dần, không có index); (2) RAM `node.exe` có tăng liên tục không (giỏ hàng trong RAM không bao giờ xóa, #14).

## 5. Ngưỡng đạt / không đạt

| Kịch bản | Tiêu chí |
|---|---|
| Load | p95 **mỗi label** ≤ 500 ms; error rate ≤ 1%; thông lượng ≥ 90% mục tiêu (khoảng 9 RPS) |
| Stress | **Điểm gãy** = bậc đầu tiên có error rate > 5% **hoặc** p95 > 2000 ms. **Điểm bão hòa** = bậc mà RPS tăng < 10% so với bậc trước trong khi p95 tăng > 2 lần. **RPS ổn định tối đa** = RPS của bậc cao nhất còn p95 ≤ 500 ms và lỗi ≤ 1% |
| Spike | Trong đỉnh: error rate ≤ 10%, không crash. **Hồi phục**: trong 60 s sau đỉnh, p95 về trong khoảng +20% so với pha nền |
| Soak | Error rate ≤ 1%. p95 ba phút cuối không quá +20% so với ba phút đầu (không trôi). Báo cáo **trần RAM `node.exe`** (MB) và tốc độ tăng (MB/phút) |

Ngưỡng 500 ms / 2000 ms lấy theo mức chấp nhận thường dùng cho API web, vì đặc tả EShop không ghi yêu cầu hiệu năng. Đây là **giả định** và được nêu rõ trong report.

## 6. Dữ liệu và chuẩn bị trạng thái (đầu vào cho Bước 3)

| File / bước | Mục đích |
|---|---|
| `users.csv` (200 dòng, có cột `address` cho checkout) | Đủ cho 200 VU của Stress. Đọc chế độ *All threads, recycle*, mỗi vòng lấy dòng kế tiếp |
| `lockout_users.csv` (khoảng 10 dòng) | Tài khoản riêng cho probe. **Không trùng** users.csv, nên VU chính không bao giờ bị khóa |
| `keywords.csv` (12 dòng) | Từ khóa có / không có kết quả, có dấu tiếng Việt (URL-encode), kèm `expected_count` chính xác (DB reseed nên cố định). **Không** chứa `'` (E3, ghi bug riêng) |
| `products.csv` | product_id 1–5, giá seed, số lượng |
| `coupons.csv` (20 dòng) | 16 dòng mã perf `PERFW2` thành công (80%) + 4 dòng từ chối đúng lý do (20%): `EXPIRED` → 400, mã không tồn tại → 404, mã rỗng → 400, dưới mức tối thiểu → 400. Bỏ mã percent: bug E6 làm `final_amount` âm, sẽ khiến error rate luôn khoảng 5% và che mất lỗi do tải. E6 được tái hiện riêng bằng 1 request trong bug report |
| `perf_coupons.csv` (1 dòng) | Định nghĩa mã `PERFW2` (fixed 50.000 ₫, tối thiểu 100.000 ₫, 1.000.000 lượt/người) để setUp tạo |
| setUp Thread Group | Đăng ký lại toàn bộ tài khoản trong 2 file users (DB reseed mỗi lần khởi động, E1); admin đăng nhập, tạo mã perf `max_uses_per_user` lớn qua `POST /api/admin/coupons`, để giới hạn 1–2 lượt (E5) không làm hỏng đường thành công |

## 7. Rủi ro đã biết và cách xử lý

| Rủi ro | Xử lý |
|---|---|
| Khóa tài khoản lan sang VU chính | Tách tài khoản probe. Reset `login_attempts` giữa các lần chạy (Bước 7) |
| Mã seed chỉ dùng được 1–2 lần, từ vòng 2–3 bị từ chối | Mã perf giới hạn lớn; mã seed chỉ có ở các dòng kỳ vọng từ chối |
| Giỏ hàng không bao giờ xóa (E7), RAM tăng | Không xử lý trong plan: đây là hành vi cần đo (Soak) |
| JMeter tranh tài nguyên với backend | CLI mode, listener nhẹ, ghi giới hạn vào report |
| `SQLITE_BUSY` khi ghi đồng thời | Kỳ vọng xuất hiện ở Stress. Ghi nhận là phát hiện, dùng cho Task 2 (WAL) |
