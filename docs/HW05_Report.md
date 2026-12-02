# HW05 — Performance Testing trên EShop: Report chính

| | |
|---|---|
| Sinh viên | Trần Thanh An — 23120017 |
| Môn | CS423 / CSC13003 – Software Testing 2026 |
| SUT | EShop `85af3ba` (https://github.com/ttbhanh/eshop-sut), chỉ backend `:3000` (Node.js + Express + SQLite) |
| Workflow | **W2 – Tìm kiếm và dùng mã giảm giá** (mức Nặng, không trùng nhóm: Hương W6, Ngọc W3) |
| Công cụ | Apache JMeter 5.6.3 (CLI), Java 25; Task Manager; AI: Claude Code (Opus 5.5) |
| Máy | LAPTOP-N09EAKDO: i7-13620H 10 nhân/16 luồng, 16 GB DDR5, NVMe ([Spec_Table.md](../evidence/hardware/Spec_Table.md), dxdiag) |
| Repo public | https://github.com/Gaaus56/software-testing-2026-HW05 |

## 1. Phạm vi và workflow

Một vòng của virtual user: `01 POST /api/login` → `02 GET /api/categories` → `03 GET /api/products?search=` → `04 POST /api/cart` → `05 POST /api/apply-coupon` → (nếu áp mã thành công) `06 POST /api/checkout` → `07 POST /api/coupon-usage`.

| Nhóm endpoint | Request | Vì sao thuộc nhóm |
|---|---|---|
| Auth-heavy | `01` (đăng nhập **mỗi vòng**) + thread group **Lockout probe** `L1` (sai mật khẩu, tài khoản riêng) | JWT không hết hạn, nên đăng nhập 1 lần sẽ không tạo tải auth. Probe đo đường khóa tài khoản dưới tải |
| Read-heavy | `02`, `03` | `03` chạy `LIKE '%…%'` quét toàn bảng |
| Transactional | `04` (ghi RAM), `05` (`COUNT(*)` trên `coupon_usage`), `06`, `07` (`INSERT` SQLite) | 2 lệnh ghi DB mỗi vòng thành công |

- **Data-driven** bằng 6 file CSV trong [`data/`](../data/README.md):
  - 200 tài khoản VU, 10 tài khoản probe, 12 từ khóa kèm `expected_count`, 10 dòng sản phẩm;
  - 20 dòng mã giảm giá kèm `expected_status` (80% thành công / 20% từ chối đúng lý do), định nghĩa mã perf.
- Mọi kỳ vọng đã kiểm bằng request thật trước khi dùng.

Chi tiết thiết kế: [Workload_Model.md](Workload_Model.md).

## 2. Ba test plan (+ Soak)

| Kịch bản | File | Tải | Think-time | Listener (không lặp loại) |
|---|---|---|---|---|
| Load | `plans/23120017_Load_20261130.jmx` | 20 VU, ramp-up 60 s, 6 phút | 1–3 s | **Summary Report** |
| Stress | `plans/23120017_Stress_20261130.jmx` | Bậc 50 → 150 → 300 → 600 → 1.200 VU, mỗi bậc 60 s | 0–0,2 s | **Aggregate Report** |
| Spike | `plans/23120017_Spike_20261130.jmx` | Nền 10 VU + đột biến 150 VU trong 5 s (giây 120–180) | 1–2 s | **View Results Tree** (chỉ lỗi) |
| Soak | `plans/23120017_Soak_20261202.jmx` | 100 VU (khoảng 70% RPS ổn định tối đa), 12 phút | 0–0,2 s | Simple Data Writer |

- Mọi plan có:
  - setUp Thread Group (đăng ký lại tài khoản vì DB reseed khi khởi động; tạo mã perf);
  - JSON Extractor (`token`, `user_id`, `coupon_id`, `final_amount`, `orderId`);
  - If Controller trước checkout;
  - assertion mã phản hồi theo CSV, JSON và nội dung.
- Không dùng Groovy.

## 3. AI sinh plan → review và sửa (human review)

AI (Claude Code) sinh từng plan theo prompt riêng. Bản gốc được commit nguyên văn (`[Load][plan]` `cf53fc2`, `[Stress][plan]` `4f0c506`, `[Spike][plan]` `2387071`), rồi mới review theo checklist 12 mục. Chi tiết và bằng chứng trước/sau: [Plan_Review.md](Plan_Review.md).

| # | AI sai / sót | Vì sao | Sửa |
|---|---|---|---|
| C1 | Assertion kỳ vọng 400/401/404 nhưng **không bật Ignore Status**. JMeter tự đánh Fail mọi mã ≥ 400 → khoảng 20% lỗi ảo | Giới hạn model (không mô phỏng thứ tự xử lý của JMeter) + đặc điểm endpoint (EShop dùng 4xx cho nhánh hợp lệ) | Bật cho đúng 3 assertion; chạy thử lại 0% lỗi |
| C2 | **Think-time** đặt ở cấp Thread Group nên chạy trước cả login: 7 khoảng nghĩ thay vì 6, tải thấp hơn khoảng 15% | Prompt không nói vị trí; model bỏ qua quy tắc phạm vi timer | Timer làm con của sampler 02–07 |
| C3 | 212 mẫu SETUP lẫn vào báo cáo | Prompt | Lọc khỏi dashboard, giữ trong `.jtl` raw |
| C4 | Stress chép workflow 5 lần (40 sampler) | Model chọn cách sinh dễ nhất | Test Fragment + Module Controller |
| C5 | **Assertion yếu:** login chỉ kiểm "có token" | Prompt | Kiểm `$.user.email == ${email}` |
| C6 | Assertion `expected_count` chưa từng được chứng minh bắt lỗi | Prompt | Chạy với dữ liệu sai cố ý: 9/9 Fail |
| C7 | Login lỗi → các bước sau gửi `Bearer NOT_FOUND`, sinh lỗi dây chuyền | Model dùng giá trị mặc định | `startnextloop` |
| C8 | Duration Assertion tính trùng với tiêu chí p95 ở Stress/Spike | Prompt + model | Bỏ ở Stress/Spike |
| C9 | **Số thread Stress sai:** 20 → 200 VU không làm backend gãy (lần chạy 1: 230 RPS, p95 4 ms) | Model **đoán** năng lực, không đo | Lượt dò hiệu chỉnh → bậc 50–1.200 VU |
| C10 | Alias listener sai (`StatsVisualizer`), chỉ lộ ra khi mở GUI | Model nhớ sai tên lớp | `StatVisualizer`; kiểm 22/22 alias |

**Xử lý khóa tài khoản** (đề nêu rõ):
- Tài khoản probe tách riêng, nên VU chính không bao giờ bị khóa.
- Giữa các lần chạy reset bằng SQL kèm bằng chứng 403 → 200 ([Lockout_Reset.md](Lockout_Reset.md)).

## 4. Kết quả chạy chính thức (02/12/2026, do sinh viên tự chạy)

| Kịch bản | Thời gian | Mẫu (không tính SETUP) | Lỗi | RPS | p95 | Kết luận |
|---|---|---|---|---|---|---|
| Load | 00:30–00:36 | 3.933 | **0** | 10,9 | **6 ms** (label cao nhất 7 ms) | ✅ Đạt mọi ngưỡng ([Load.md](results/Load.md)) |
| Stress | 00:39–00:44 | 315.646 | **0** | 1.047 (TB) | 1.146 ms (toàn lần chạy) | Bão hòa ở 150 → 300 VU; **RPS ổn định tối đa khoảng 1.290** ([Stress.md](results/Stress.md)) |
| Spike | 00:47–00:52 | 9.162 | **0** | 8 → **126** → 8 | 4–6 ms | ✅ Hấp thụ trọn, hồi phục ngay ([Spike.md](results/Spike.md)) |
| Soak | 07:59–08:11 | 555.341 | **0** | 974 → **525** (TB 771) | 44 → 253 ms theo phút | ❌ Suy giảm theo thời gian ([Soak.md](results/Soak.md)) |

**Stress theo bậc** (trích từ `.jtl` bằng `scripts/analyze_jtl.py`):

| VU | 50 | 150 | 300 | 600 | 1.200 |
|---|---|---|---|---|---|
| RPS | 481 | 1.231 | **1.292** | 1.057 | 1.199 |
| p95 (ms) | 5 | 64 | **239** | 1.331 | 1.610 |
| p95 `05 apply-coupon` (ms) | 5 | 90 | 300 | 1.711 | **2.028** |

- **Hệ thống gãy bằng độ trễ, không bằng lỗi** (0 lỗi ở 1.200 VU, vì Node xếp hàng request).
- `apply-coupon` là label duy nhất vượt ngưỡng gãy 2 s. Nguyên nhân: `COUNT(*)` trên bảng `coupon_usage` không có index, bảng lớn dần.
- RAM `node.exe`: 57 MB (Load) → 177 MB (Stress 1.200 VU).

**Ngưỡng chịu tải (endurance threshold) trên LAPTOP-N09EAKDO** (Soak 100 VU, 12 phút, backend restart trước khi chạy):

| Chỉ số | Giá trị |
|---|---|
| RPS ổn định ngắn hạn (60 s) | khoảng **1.290 RPS** (Stress, 300 VU) |
| RPS duy trì khoảng 5 phút, p95 < 65 ms | khoảng **900 RPS** |
| RPS duy trì 12 phút | **không giữ được 900**: còn khoảng **525 RPS** ở phút 12 (p95 253 ms), vẫn đang giảm → ngưỡng bền vững < 525 RPS |
| Trần RAM `node.exe` | khoảng **122 MB** working set / 140 MB private bytes (đi ngang từ phút 3) |
| CPU `node.exe` | khoảng **105–119% của 1 nhân** (luồng sự kiện bão hòa) |
| Lỗi | **0** / 555.341 mẫu |

- Mọi endpoint chậm dần cùng tỉ lệ, kể cả `04 cart` vốn không chạm DB. `05 apply-coupon` tăng nhiều nhất (p95 43 → 379 ms).
- Giả thuyết khớp với dữ liệu: bảng `coupon_usage` tăng khoảng 67.000 dòng, không có index. Truy vấn `COUNT(*)` quét toàn bảng trên **một kết nối SQLite duy nhất**, nên giữ chậm mọi truy vấn khác.
- RAM không rò đáng kể trong 12 phút.

**Lưu ý đọc HTML dashboard:**
- Phân vị trong bảng Statistics chỉ tính trên **20.000 mẫu cuối** (`jmeter.reportgenerator.statistic_window`). Ví dụ dashboard Stress ghi p95 1.756 ms, trong khi toàn lần chạy là 1.146 ms.
- Mọi số trong report này trích từ `.jtl` raw bằng `scripts/analyze_jtl.py`, tính trên toàn bộ mẫu.

**Bằng chứng:**
- `results/<Kịch bản>/*.jtl` (raw đầy đủ) và `results/<Kịch bản>/html/` (dashboard có tiêu đề "run by 23120017 on LAPTOP-N09EAKDO");
- ảnh terminal JMeter + Task Manager (`node.exe`) cùng khung, ảnh listener, ảnh dashboard: `evidence/screenshots/`;
- hardware: `evidence/hardware/`.

## 5. Bug và issue

Xem [Bug_Report.md](Bug_Report.md):
- **2 issue mới:**
  - P1 hiệu năng (#122): `apply-coupon` thiếu index;
  - F1 chức năng (#123): từ khóa có `'` gây 500 và lộ lỗi SQL.
- **Bình luận "HW05"** vào #90, #91, #96, #100, #14.
- **Không có** lỗi 5xx hay crash nào do tải trên khoảng 329.000 mẫu.

## 6. Task 2 — AI phân tích log và săn lỗi đọc sai

Một **phiên Claude Code mới**, ở thư mục chỉ chứa 3 file `.jtl` (không có mã nguồn, không có kết quả của sinh viên), được yêu cầu phân tích log, đề xuất SLO và cách tối ưu. Output lưu nguyên văn. Chi tiết: [T2_AI_Analysis.md](T2_AI_Analysis.md).

**AI đọc sai / hiểu sai** (giá trị đúng trích từ `.jtl` raw):

| # | AI nói | Giá trị đúng | Loại lỗi |
|---|---|---|---|
| M1 | Cho phép tối đa khoảng 1.000 RPS; Load "không có dấu hiệu suy giảm theo thời gian" | Soak 100 VU: RPS 974 → **525**, p95 44 → **253 ms** sau 12 phút | Suy diễn độ bền từ các bậc 60 s và từ tải 1% |
| M2 | "Mọi endpoint chậm đồng đều → không phải một query riêng lẻ" | p95 `apply-coupon` 2.028 ms (1,56× label khác) ở 1.200 VU; Soak tăng 43 → 379 ms theo số dòng `coupon_usage` | Suy luận nhân quả sai (một truy vấn chậm trên kết nối SQLite duy nhất kéo chậm tất cả) |
| M3 | Lockout "hoạt động đúng" | Đặc tả: khóa sau 3 lần / 30 s; thực tế: lần 2 / khoảng 180 s (#90, #91) | Sai oracle |
| M4 | Stress RPS TB 1.051, bậc 1.200 VU 1.195 | **1.047,1** (315.646 / 301,4 s); **1.199,2** (71.949 / 60 s) | Sai mẫu số thời gian |
| M5 | Little's Law: 1.200 / 1.195 ≈ 843 ms + think | 1.202 thread (có 2 probe); 843 + 100 = 943 ms, còn khoảng 60 ms là chờ phía JMeter | Thiếu dữ kiện môi trường |
| M6 | p99 apply-coupon Load 4,2 ms | 5 ms (nearest-rank) | Khác định nghĩa phân vị |

- AI **không** mắc bẫy dashboard: HTML dashboard tính phân vị trên 20.000 mẫu cuối (p95 Stress 1.756 so với 1.146 ms thật).
- **Đề xuất tối ưu** (14 mục, kiểm bằng mã nguồn):
  - **6 feasible**: index `coupon_usage(coupon_id, user_id)` có bằng chứng mạnh nhất; cache categories; `synchronous=NORMAL`; index `users(email)`; …
  - **6 hallucinated**: bảng `cart` không tồn tại; cột `coupons.used` không tồn tại; bcrypt không có; FTS5 cho bảng 5 dòng; pool / `better-sqlite3`; index `coupons(code)` đã có sẵn do UNIQUE;
  - **1 sai ngưỡng**: rate limit 1.000 RPS;
  - **1 không khả thi** nếu không đổi kiến trúc: cluster, vì giỏ hàng nằm trong RAM.

## 7. Task 3 — Continuous Performance Testing

Tóm tắt [T3_Continuous_Perf_Testing.md](T3_Continuous_Perf_Testing.md):
- Mỗi commit vào `backend/**` đi qua **bộ quyết định 3 mức**:
  1. đổi handler → smoke Load 2 phút;
  2. đổi SQL / schema / dependency → smoke + Stress rút gọn 150/300 VU;
  3. nhãn `perf-full` / nightly → đủ 4 kịch bản.
- So **p95 theo label** với baseline (median 5 lần chạy gần nhất trên `main`). Cờ khi vượt **cả** +20% **và** ngưỡng tuyệt đối (5 ms ở Load, 50 ms ở Stress), lặp lại 1 lần trước khi báo để giảm báo động giả.
- Căn cứ từ chính HW05: regression thiếu index **chỉ lộ ở tải gần bão hòa** (3 ms ở Load so với 300 ms ở 300 VU). Vì vậy thay đổi SQL bắt buộc đi mức 2.
- Có flow chart và bảng đánh đổi (chi phí runner, báo động giả, bỏ sót, độ dài smoke, chặn merge, môi trường chung hay riêng).

## 8. Giới hạn

1. **JMeter và backend chạy chung máy.** Ở 600–1.200 VU, một phần độ trễ là do JMeter tranh CPU.
2. Gọi qua `localhost`, không có độ trễ mạng thật.
3. Gọi thẳng `POST /api/cart`, trong khi Web frontend giữ giỏ ở trình duyệt và gửi `total_amount` từ client. Plan gọi đúng endpoint backend có, nhưng không giống hệt luồng của Web.
4. Ngưỡng 500 ms / 2.000 ms là giả định, vì đặc tả EShop không có yêu cầu hiệu năng.
5. **Chưa có video demo** (đề mục 6, mục 7) do hết thời gian trước hạn nộp. Thiếu phần này sẽ bị trừ điểm.

## 9. AI Critique

Xem [AI_Critique.md](../ai/AI_Critique.md) và [AI_Audit_Report.md](../ai/AI_Audit_Report.md).
