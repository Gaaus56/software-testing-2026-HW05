# Bug report — HW05 Performance Testing (workflow W2)

- **SUT:** EShop `85af3ba`, backend `:3000`.
- **Máy:** LAPTOP-N09EAKDO.
- **Nơi báo:** GitHub Issues của repo nhóm `angquoc/software-testing-2026-HW02-group`, theo quy ước README nhóm mục 7.4: tiêu đề `[MSSV][FR-xx][API][Scenario]`, label `hw: HW05`, `platform: api`, `scenario: *`, `severity: *`, `pool: *`.
- **Bug đã có issue từ HW02:** không tạo issue mới, chỉ **bình luận "HW05"** kèm số liệu.
- Ảnh trang Issues và từng issue / bình luận: [`evidence/issues/`](../evidence/issues/):
  - `Issues_list_HW05.png` (danh sách);
  - `P1_issue_122.png`, `F1_issue_123.png`;
  - `C1_comment_90.png`, `C1_comment_91.png`, `C2_comment_96.png`, `C3_comment_100.png`, `C4_comment_14.png`;
  - ảnh tái hiện `F1_search_quote_500.png`, `C2_percent_coupon.png`.

## Tổng hợp

| # | Loại | Endpoint | Kịch bản lộ ra | Severity | Issue |
|---|---|---|---|---|---|
| P1 | **Hiệu năng (mới)** | `POST /api/apply-coupon` | Stress, Soak | medium | [#122](https://github.com/angquoc/software-testing-2026-HW02-group/issues/122) |
| F1 | **Chức năng (mới)** | `GET /api/products?search=` | Load (dữ liệu), tái hiện bằng 1 request | high | [#123](https://github.com/angquoc/software-testing-2026-HW02-group/issues/123) |
| C1 | Bình luận | `POST /api/login` (khóa tài khoản) | Load / Stress / Spike (Lockout probe) | — | #90, #91 |
| C2 | Bình luận | `POST /api/apply-coupon` (mã percent) | Bị loại khỏi tải (C9 không liên quan); tái hiện 1 request | — | #96 |
| C3 | Bình luận | `POST /api/apply-coupon` (tin `total_amount`, `user_id` của client) | Load (dòng CSV `cart_total_override`) | — | #98, #100 |
| C4 | Bình luận | `POST /api/cart` / `POST /api/checkout` (giỏ không xóa) | Stress, Soak (RAM tăng) | — | #14 |

Số bug: **2 issue mới** (1 hiệu năng, 1 chức năng) + **4 bình luận** vào issue cũ (6 issue). Không có lỗi 5xx hay crash nào do tải gây ra: **0 mẫu lỗi** trên 329.000 mẫu của Load, Stress và Spike.

---

## P1 — [#122](https://github.com/angquoc/software-testing-2026-HW02-group/issues/122) `POST /api/apply-coupon` chậm nhất và gãy riêng ở 1.200 VU; bảng `coupon_usage` không có index

**Tiêu đề:** `[23120017][FR-09][API][Stress][Soak] POST /api/apply-coupon chậm dần theo số lượt dùng mã (COUNT(*) trên coupon_usage không có index), p95 vượt 2 s ở 1.200 VU`
**Label:** `severity: medium`, `pool: B`, `platform: api`, `scenario: stress`, `scenario: soak`, `kind: performance`, `hw: HW05`

**Bằng chứng** (`results/Stress/23120017_Stress_20261130.jtl`, chạy 02/12/2026 00:39:48–00:44:50; số trích bằng `scripts/analyze_jtl.py`). p95 (ms) theo bậc:

| Label | 50 VU | 150 VU | 300 VU | 600 VU | 1.200 VU |
|---|---|---|---|---|---|
| `05 POST /api/apply-coupon` | 5 | 90 | 300 | 1.711 | **2.028** |
| `06 POST /api/checkout` | 6 | 63 | 197 | 1.353 | 1.342 |
| `02 GET /api/categories` | 4 | 57 | 194 | 1.331 | 1.295 |

- Toàn lần chạy: `apply-coupon` có p95 **1.690 ms**, p99 2.129 ms, max 2.817 ms. Các label khác có p95 khoảng 1.050–1.130 ms (Aggregate Report, ảnh `Stress_06_AggregateReport.png`).

**Nguyên nhân (đọc mã `backend/server.js`, `database.js`):**
- `apply-coupon` chạy `SELECT COUNT(*) as usage_count FROM coupon_usage WHERE coupon_id = ? AND user_id = ?`.
- Bảng `coupon_usage` chỉ có khóa chính `id`, **không có index** trên `(coupon_id, user_id)`. Mỗi vòng mua thành công ghi thêm 1 dòng (`POST /api/coupon-usage`), nên bảng tăng khoảng 37.800 dòng trong 5 phút Stress.
- Truy vấn quét toàn bảng nên chậm dần theo thời gian chạy.
- **Soak xác nhận** (100 VU cố định, 12 phút, backend restart trước): p95 của `apply-coupon` tăng **43 → 379 ms** khi bảng tăng khoảng 67.000 dòng. Throughput của cả hệ thống giảm **974 → 525 RPS**, và mọi endpoint chậm theo. Lý do: backend dùng một kết nối SQLite nên truy vấn chậm giữ chậm các truy vấn khác ([Soak.md](results/Soak.md), ảnh `Soak_08_html_response_times.png`).

**Kỳ vọng:** độ trễ không phụ thuộc số lượt dùng mã tích lũy của toàn hệ thống.
**Đề xuất:** `CREATE INDEX idx_coupon_usage_coupon_user ON coupon_usage(coupon_id, user_id);`

**Severity medium:** chỉ vượt ngưỡng khi vượt tải dự kiến (README nhóm 7.4, câu 3). Ở Load, p95 = 3 ms.

---

## F1 — [#123](https://github.com/angquoc/software-testing-2026-HW02-group/issues/123) Từ khóa tìm kiếm có dấu `'` làm `GET /api/products?search=` trả 500 kèm lỗi SQL thô

**Tiêu đề:** `[23120017][FR-05][API][Load] GET /api/products?search= trả 500 và lộ thông báo lỗi SQLite khi từ khóa chứa dấu nháy đơn`
**Label:** `severity: high`, `pool: A`, `platform: api`, `scenario: load`, `hw: HW05`

**Tái hiện bằng 1 request** (README nhóm 7.4: bug thấy dưới tải nên tái hiện đơn lẻ):
```powershell
curl.exe -i "http://localhost:3000/api/products?search=a%27b"
```
- **Thực tế:** `HTTP/1.1 500`, body HTML `<h1>Database Error</h1><p>SQLITE_ERROR: ...</p>`. Đã kiểm 30/11/2026 khi xác thực dữ liệu CSV ([data/README.md](../data/README.md)).
- **Kỳ vọng** (đặc tả FR-05): trả `200` và mảng rỗng (không có sản phẩm khớp). Không lộ lỗi DB.

**Nguyên nhân:** `server.js` ghép chuỗi `SELECT * FROM products WHERE name LIKE '%${searchQuery}%'`. Đây là SQL injection. Dấu `'` làm câu lệnh sai cú pháp.

**Ảnh hưởng tới perf test:** từ khóa có `'` bị **loại khỏi `keywords.csv`**. Nếu giữ lại, error rate của mọi kịch bản sẽ phản ánh bug chức năng này thay vì phản ánh tải (Workload_Model mục 6).

**Severity high:** sai chức năng xảy ra ngay ở tải dự kiến (câu 2). Lỗi không phụ thuộc tải.

---

## Bình luận vào issue cũ (ghi rõ "HW05")

**C1 → [#90](https://github.com/angquoc/software-testing-2026-HW02-group/issues/90) và [#91](https://github.com/angquoc/software-testing-2026-HW02-group/issues/91) (khóa tài khoản), đã bình luận 02/12:**
- Lockout probe (2 thread, 10 tài khoản riêng, 1 lần sai mỗi 10 s) cho kết quả: Load 401 ×30 / 403 ×40, Spike 401 ×28 / 403 ×30. Lần sai thứ 2 đã khóa, đúng như #90, và khóa kéo dài khoảng 180 s (#91).
- **Phát hiện thêm:** khi khóa tự hết hạn, `login_attempts` **không** về 0. Lúc reset sau Load (00:39:02), 0 tài khoản đang khóa nhưng 9 tài khoản còn bộ đếm > 0. Hệ quả: tài khoản bị khóa ngay ở lần sai **đầu tiên** sau khi hết hạn khóa. Ảnh `Reset_01_before_Stress.png`, [docs/Lockout_Reset.md](Lockout_Reset.md).
- Không VU chính nào (200 tài khoản, luôn đúng mật khẩu) nhận 401/403 trong 329.000 mẫu.

**C2 → [#96](https://github.com/angquoc/software-testing-2026-HW02-group/issues/96) (mã percent tính sai), đã bình luận:** HW05 đã **loại mã percent khỏi CSV tải**. Lý do: `final_amount` âm sẽ khiến khoảng 5% vòng lặp lỗi ở mọi mức tải và che mất lỗi do tải (Workload_Model mục 6). Tái hiện đơn lẻ:
```powershell
curl.exe -s -X POST http://localhost:3000/api/apply-coupon -H "Content-Type: application/json" -d '{\"code\":\"SAVE10\",\"total_amount\":6000000}'
```
Kết quả trả `discount_amount` âm (`floor(6000000 × (1 − 10))`).

**C3 → [#100](https://github.com/angquoc/software-testing-2026-HW02-group/issues/100) (liên quan #98), đã bình luận:**
- Perf test xác nhận `apply-coupon` **không cần JWT**, và điều kiện tối thiểu dùng `total_amount` do client gửi.
- Dòng CSV `PERFW2, cart_total_override = 50000` đi vào nhánh "chưa đủ giá trị tối thiểu" dù giỏ thật trị giá ≥ 4 triệu.
- Ngược lại, client có thể gửi tổng tiền lớn để qua ngưỡng.

**C4 → [#14](https://github.com/angquoc/software-testing-2026-HW02-group/issues/14) (giỏ không xóa sau thanh toán), đã bình luận:**
- RAM `node.exe` tăng từ 57 MB (Load) lên **177 MB** ở Stress 1.200 VU (ảnh `Stress_04_1200VU.png`). Mỗi vòng thêm 1 phần tử vào `userCarts[userId]`, không bao giờ xóa.
- Số liệu Soak 12 phút: xem `docs/results/Soak.md` và `results/Soak/backend_resources.csv`.

---

## Không phải bug (đã loại)

| Hiện tượng | Lý do không báo |
|---|---|
| Lỗi 400/401/404 ở bản plan đầu tiên | Do test plan thiếu *Ignore Status* (C1 trong [Plan_Review.md](Plan_Review.md)), không phải lỗi SUT |
| Throughput giảm ở bậc 600 VU của Stress | JMeter và backend chạy chung máy, tranh CPU (giới hạn môi trường, [Spec_Table.md](../evidence/hardware/Spec_Table.md)) |
| Đỉnh 36 ms đầu Load ở `apply-coupon` | Truy vấn đầu tiên sau khởi động, chỉ 1 mẫu |
