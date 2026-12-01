# Bước 5 — Review và sửa 3 test plan do AI sinh

- Bản AI sinh (nguyên văn): commit `cf53fc2` [Load][plan], `4f0c506` [Stress][plan], `2387071` [Spike][plan].
- Bản đã sửa: các commit `[Load][review]`, `[Stress][review]`, `[Spike][review]`. Xem diff bằng `git diff cf53fc2 -- plans/23120017_Load_20261130.jmx`.
- Cách review: Claude Code chạy thử và đối chiếu theo checklist ở Bước 5 của kế hoạch do sinh viên đặt ra. Sinh viên Trần Thanh An (23120017) duyệt từng thay đổi và chịu trách nhiệm về plan cuối cùng.

## 1. Bằng chứng: chạy thử trước và sau khi sửa

Chạy thử rút gọn trên EShop `85af3ba`, backend vừa khởi động. Kết quả lưu ở `results-trial/` (không commit, vì không phải lần chạy chính thức).

| Plan | Cấu hình chạy thử | Bản AI: lỗi | Bản sửa: lỗi | Ghi chú |
|---|---|---|---|---|
| Load | 2 VU, 30 s | 4 / 243 (1,65%) | **0 / 248 (0%)** | Bản AI: L1 trả 401 bị tính Fail |
| Stress | 5 bậc × 8 s, mỗi bậc 1 VU | 9 / 337 (2,7%) | **0 / 358 (0%)** | Bản sửa: apply-coupon trả 200 ×16, 400 ×3, 404 ×1, đều Pass |
| Spike | 30 s, nền 1, đỉnh 3 | 6 / 255 (2,4%) | **0 / 261 (0%)** | Bản AI: `SETUP create perf coupon` 500 UNIQUE bị tính Fail |
| Load, **dữ liệu sai cố ý** | `keywords.csv` có `expected_count` + 1 | — | **9 / 9 mẫu `03` Fail** | Thông báo: `Value in json path '$.length()' expected to be '2', but found '1'`. Bước 04–07 của vòng đó bị bỏ qua (start next loop) |

Lỗi của bản AI đều là **lỗi giả**. Cột `failureMessage` trống: mọi assertion đều Pass, mẫu chỉ bị đánh lỗi vì mã HTTP ≥ 400. Sau khi sửa, error rate về 0%, và dữ liệu sai thì bị bắt. Vậy plan sửa phân biệt được đúng với sai.

## 2. Kết quả theo checklist

| # | Mục checklist | Bản AI | Kết luận |
|---|---|---|---|
| 1 | Ramp-up | Load 60 s (1 VU / 3 s); Stress 20 s mỗi bậc; Spike 5 s; probe 1 s | Đạt, giữ nguyên |
| 2 | Think-time | Uniform Random đúng khoảng, nhưng **đặt sai phạm vi** | Sửa (C2) |
| 3 | Số thread | 20 / 20→200 / 10 + 150, khớp Workload_Model | Đạt |
| 4 | Độ mạnh assertion | Có mã phản hồi, JSON và nội dung, nhưng **mã 4xx kỳ vọng bị tính Fail**, login chỉ kiểm có token, `expected_count` chưa chứng minh bắt được lỗi | Sửa (C1, C5, C6) |
| 5 | Xử lý khóa tài khoản | Tài khoản probe tách riêng khỏi VU chính. Probe chạy thử trả 401 → 403. Các VU chính không lần nào nhận 401/403 | Đạt về thiết kế, nhưng assertion probe dính C1 |
| 6 | Giới hạn lượt dùng mã | Mã `PERFW2` 1.000.000 lượt; chạy thử không có phản hồi "đạt giới hạn" | Đạt |
| 7 | Trích token | Đúng `$.token`, `$.user.id`. Nhưng nếu login lỗi thì vẫn chạy tiếp với `Bearer NOT_FOUND`, gây lỗi dây chuyền | Sửa (C7) |
| 8 | Listener | Summary Report / Aggregate Report / View Results Tree (chỉ lỗi): 3 loại khác nhau | Đạt |
| 9 | Tên file | `23120017_{Load,Stress,Spike}_20261130.jmx`, đúng `{StudentID}_{ScenarioType}_{YYYYMMDD}` | Đạt |
| 10 | Cột `.jtl` | CSV mặc định JMeter 5.6.3 có đủ `timeStamp, elapsed, label, responseCode, success, failureMessage, bytes, sentBytes, grpThreads, allThreads, URL, Latency, IdleTime, Connect` | Đạt. Nhưng mẫu setUp lẫn vào (C3) |
| 11 | Cấu trúc plan | Stress **chép workflow 5 lần** (40 sampler) | Sửa (C4) |
| 12 | Duration Assertion | 2000 ms ở cả 3 plan | Sửa cho Stress / Spike (C8) |

## 3. Thay đổi so với bản AI

Loại nguyên nhân: **P** = prompt chưa đủ rõ; **M** = giới hạn của model (không chạy thử, không mô phỏng được hành vi runtime của JMeter); **E** = đặc điểm của endpoint EShop.

| # | Plan | Lỗi của bản AI | Vì sao AI sai | Cách sửa | Bằng chứng sau sửa |
|---|---|---|---|---|---|
| C1 | Cả 3 | Assertion kỳ vọng 400/401/404/500 nhưng **không bật *Ignore Status***. JMeter tự đánh Fail mọi phản hồi ≥ 400 trước khi xét assertion. Bị ảnh hưởng: `05 apply-coupon` (4/20 dòng là từ chối đúng lý do), `L1` (401/403), `SETUP create perf coupon` (500 UNIQUE). Nếu không sửa, Load và Stress có khoảng 20% lỗi ảo, và không xác định được điểm gãy | **M + E.** AI viết đúng cú pháp assertion nhưng không mô phỏng được thứ tự xử lý của JMeter (đánh lỗi theo mã HTTP, rồi mới chạy assertion). EShop dùng mã 4xx cho nhánh nghiệp vụ hợp lệ (mã hết hạn, sai mật khẩu), nên lỗi này chỉ lộ ra khi chạy thật | Bật `Assertion.assume_success = true` (Ignore Status) **chỉ** cho 3 assertion đó. Assertion mã phản hồi vẫn so đúng `expected_status`: nếu backend trả 500 thật, mẫu vẫn Fail | Lỗi về 0% ở cả 3 plan; apply-coupon trả 400 ×3, 404 ×1, đều Pass |
| C2 | Cả 3 | Uniform Random Timer đặt ở cấp Thread Group, nên chạy trước **mọi** request, kể cả login. Thành ra 7 khoảng nghĩ mỗi vòng, thay vì 6 như Workload_Model. Vòng lặp dài thêm khoảng 2 s, tải thật thấp hơn tính toán khoảng 15% | **M + P.** Prompt chỉ nói "Uniform Random Timer", không nói đặt ở đâu. AI không tính đến quy tắc phạm vi timer của JMeter | Đặt timer làm **con của từng sampler 02–07**: nghĩ sau khi đăng nhập, trước mỗi thao tác kế tiếp | Load: 6 timer; Spike: 12 (2 thread group × 6) |
| C3 | Cả 3 | 212 mẫu `SETUP` (đăng ký, tạo mã) ghi chung `.jtl` với tải chính. Chúng làm lệch HTML dashboard (throughput, phân vị) và phân tích ở Task 2 | **P.** Prompt yêu cầu có setUp nhưng không nói cách tách kết quả | **Giữ** chúng trong `.jtl`, vì đề yêu cầu file raw đầy đủ. Khi sinh HTML report thì lọc bằng `-Jjmeter.reportgenerator.sample_filter="^(0[1-7]\|L1) .*"`. Script phân tích bỏ label `SETUP*`. Ghi vào lệnh chạy (Bước 6) | HTML thử nghiệm chỉ còn 8 label `01`–`07`, `L1` |
| C4 | Stress | Workflow **chép 5 lần** cho 5 bậc (40 sampler). Sửa một assertion phải sửa 5 chỗ, rất dễ sót | **M.** AI chọn cách sinh đơn giản nhất, không ưu tiên khả năng bảo trì | Viết workflow **một lần** trong Test Fragment; mỗi bậc gọi qua **Module Controller** | 12 sampler; chạy CLI đủ 7 label, 0 lỗi |
| C5 | Cả 3 | Login chỉ kiểm "có `$.token`". Backend trả token của user khác vẫn Pass | **P.** Assertion "cho đủ" nhưng không phân biệt được đúng/sai (cùng kiểu lỗi đã gặp ở HW04) | Thêm JSON Assertion `$.user.email == ${email}` | Pass 100% ở chạy thử |
| C6 | Cả 3 | Đường dẫn CSV cố định `../data/`, không thử được plan với dữ liệu sai, nên chưa chứng minh `expected_count` bắt được lỗi | **P.** Không yêu cầu khả năng kiểm thử ngược cho chính plan | Đường dẫn dùng `${__P(data_dir,../data)}`. Lần chạy chính thức không cần thêm tham số | Chạy với `keywords.csv` sai: 9/9 mẫu `03` Fail, thông báo rõ |
| C7 | Cả 3 | `on_sample_error = continue`. Login lỗi thì 04–07 vẫn chạy với `Bearer NOT_FOUND`, sinh một chuỗi lỗi 403 không phải lỗi gốc, làm phồng error rate | **M.** AI dùng giá trị mặc định, không suy ra hậu quả dây chuyền | Thread group chính dùng **Start Next Thread Loop** khi có lỗi | Chạy dữ liệu sai: sau mẫu `03` Fail, các bước 04–07 không bị gửi |
| C8 | Stress, Spike | Duration Assertion 2000 ms đổi mẫu chậm thành lỗi. Khi đó tiêu chí điểm gãy "lỗi > 5% **hoặc** p95 > 2000 ms" bị tính trùng: độ trễ cao vừa làm tăng p95, vừa làm tăng error rate | **P + M.** Workload_Model đặt ngưỡng p95 và error rate tách riêng; AI áp cùng một khuôn cho cả 3 plan | Bỏ Duration Assertion ở Stress / Spike; đánh giá độ trễ bằng phân vị từ `.jtl`. **Giữ** ở Load như mức trần SLA cho tải dự kiến | — |
| C9 | Stress | Các bậc 20 → 200 VU, think-time 0,5–1,5 s. Lần chạy chính thức đầu tiên (30/11, 19:14) chỉ đạt 230 RPS, p95 4 ms, 0 lỗi: **không tìm được điểm gãy**, Stress không đạt mục tiêu | **M + E.** AI ước lượng năng lực backend theo "cảm giác" (Node + SQLite trên laptop), không đo trước. Mỗi endpoint EShop rất nhẹ (bảng 5 sản phẩm, JSON nhỏ), backend xử lý mỗi request khoảng 1–2 ms | Chạy **lượt dò hiệu chỉnh** để đo đường cong bão hòa (100 → 1.500 VU): bão hòa khoảng 1.700 RPS từ khoảng 300 VU. Đặt lại các bậc **50 / 150 / 300 / 600 / 1.200 VU**, mỗi bậc 60 s, think-time 0–0,2 s (lý do ở Workload_Model mục 4) | Lượt dò: p95 tăng từ 11 ms lên 1.358 ms khi RPS đứng yên khoảng 1.700. Plan mới chạy thử 0 lỗi |
| C10 | Stress | Listener Aggregate Report khai báo `guiclass="StatsVisualizer"`. Tên alias đúng trong `saveservice.properties` của JMeter là `StatVisualizer`. Ở GUI, JMeter báo `ClassNotFoundException: StatsVisualizer` và **bỏ listener khỏi cây**. Ở CLI, JMeter không dựng GUI nên lỗi không lộ ra | **M.** AI nhớ sai tên lớp ("Stats" thay vì "Stat"). Chạy thử ở CLI không phát hiện được. Chỉ lộ ra khi sinh viên mở plan bằng GUI để chụp report view (02/12) | Sửa thành `StatVisualizer`. Kiểm tra lại toàn bộ `guiclass` của 3 plan với `saveservice.properties`: 22/22 hợp lệ | Lần chạy Stress chính thức không bị ảnh hưởng (listener không ghi file; CLI bỏ qua GUI). Không cần chạy lại |

## 4. Giữ nguyên có chủ ý

- **Lockout probe** (2 thread, 10 tài khoản, mỗi lần cách 10 s): sau khoảng 1 phút, probe chủ yếu nhận 403. Đây là **mục đích**: chứng minh cơ chế khóa có kích hoạt dưới tải, và không lan sang VU chính. Chạy thử Stress cho 401 ×4, sau đó 403 ×2. Đường đăng nhập đúng (200) đã được 100% VU chính đo ở mọi vòng.
- **Ngày trong tên file** `20261130`: ngày sinh plan. Quy ước của đề chỉ yêu cầu dạng `YYYYMMDD`.
- **Hàm `__jexl3`** để chọn tổng tiền và điều kiện If Controller: có sẵn trong JMeter, không cần Groovy, chạy được trên Java 25.
