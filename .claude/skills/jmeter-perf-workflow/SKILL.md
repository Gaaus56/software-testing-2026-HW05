---
name: jmeter-perf-workflow
description: Kiểm thử hiệu năng một nhóm endpoint REST bằng JMeter theo từng bước (workload model → CSV → sinh plan Load/Stress/Spike/Soak → review theo checklist → người dùng tự chạy CLI → phân tích .jtl → săn lỗi đọc số liệu của AI) và dừng cho người dùng duyệt sau mỗi bước. Dùng khi được yêu cầu "perf test", "load test", "stress test", "JMeter", "phân tích file .jtl", "tìm điểm gãy / ngưỡng chịu tải".
---

# Quy trình kiểm thử hiệu năng với JMeter (rút ra từ HW05)

Nguyên tắc chung:
- **Mỗi bước một lượt.** Làm xong một bước thì trình bày theo khuôn *Input / Output / Giải thích*, rồi **dừng chờ người dùng duyệt**.
- **Mỗi bước một commit** `[<Scenario|T1|T2>][<bước>] …`. Không thêm trailer AI vào commit.
- **Lần chạy chính thức do người dùng tự chạy** (file `.jtl`, ảnh, video là bằng chứng chống gian lận). AI chỉ chạy thử ngắn vào `results-trial/`.

Thư mục `templates/` có sẵn công cụ đã qua review: `build_jmx.py`, `run.ps1`, `reset-lockout.ps1`, `report.properties`, `analyze_jtl.py`. Chép sang `scripts/` của repo đích rồi chỉnh.

## B0. Đọc SUT và chia nhóm endpoint
1. Đọc mã route của backend (ví dụ `server.js`). Lập bảng: endpoint, nhóm (auth-heavy / read-heavy / transactional), cần JWT không, ghi DB hay RAM, có truy vấn nào quét bảng không.
2. Liệt kê **đặc điểm ảnh hưởng tới tải**: khóa tài khoản, giới hạn lượt dùng, dữ liệu reseed khi khởi động, chuỗi SQL ghép, bảng không index.
3. **Kiểm chứng bằng request thật** trên backend vừa khởi động trước khi tin đặc tả. Ví dụ HW05: đặc tả ghi "khóa sau 3 lần sai", nhưng thực tế khóa sau 2 lần.

## B1. Workload model (`[T1][design]`)
- Bảng request của một vòng: dữ liệu vào, giá trị trích ra, assertion.
- Think-time của người thật (1–3 s). Tính tải mục tiêu bằng Little's Law.
- Ngưỡng đạt: p95 theo **từng label**, error rate. Với Stress, định nghĩa cả **điểm bão hòa**: RPS tăng < 10% trong khi p95 tăng > 2 lần.
- **Đo năng lực trước khi chốt các bậc Stress** (lượt dò 60–90 s, think-time 0–0,2 s, 100 → 1.500 VU). Không đoán. Ở HW05, bản đoán 20 → 200 VU không làm backend gãy (C9).

## B2. Dữ liệu CSV (`[T1][data]`)
- Sinh bằng script (chạy lại ra đúng nội dung cũ). UTF-8 **không BOM**, `.gitattributes` đặt `-text` cho `*.csv` và `*.jtl`.
- Mỗi dòng có cột kỳ vọng (`expected_status`, `expected_count`), để assertion so với dữ liệu thay vì chỉ kiểm 200.
- Tài khoản cho kịch bản âm (sai mật khẩu) **tách riêng** khỏi tài khoản tải chính.
- Loại khỏi dữ liệu tải những giá trị kích hoạt bug chức năng đã biết (ví dụ từ khóa có `'`). Báo các bug đó riêng.
- Kiểm `expected_*` bằng request thật.

## B3. Sinh plan (`[<Scenario>][plan]`): commit **nguyên văn** bản AI sinh trước khi sửa
`python -I templates/build_jmx.py Load plans/<MSSV>_Load_<YYYYMMDD>.jmx` (tương tự cho Stress, Spike, Soak). Mỗi kịch bản dùng một listener **khác loại**: Summary Report / Aggregate Report (`StatVisualizer`) / View Results Tree (chỉ lỗi) / Simple Data Writer.

Chạy thử 2 VU trong 30 s: `run.ps1 -Scenario <S> -Trial`.

## B4. Review (`[<Scenario>][review]`): checklist, mỗi mục là một lỗi thật đã gặp
| # | Kiểm | Lỗi đã gặp |
|---|---|---|
| 1 | Assertion kỳ vọng 4xx có bật **Ignore Status** không | Thiếu thì JMeter tính Fail mọi mã ≥ 400 → error rate ảo khoảng 20% |
| 2 | Timer là **con của sampler**, không đặt ở cấp Thread Group | Thừa 1 khoảng nghĩ mỗi vòng, tải thấp hơn tính toán khoảng 15% |
| 3 | Mẫu setUp có bị lẫn vào báo cáo không | Lọc bằng `jmeter.reportgenerator.sample_filter`, giữ trong `.jtl` raw |
| 4 | Workflow có bị chép nhiều lần không | Dùng Test Fragment + Module Controller |
| 5 | Assertion có phân biệt đúng/sai không (ví dụ login kiểm đúng email) | "Có token" vẫn Pass khi trả nhầm user |
| 6 | Đã thử plan với **dữ liệu sai cố ý** chưa (`-Jdata_dir=…`) | Assertion chưa từng Fail thì chưa chứng minh được gì |
| 7 | Lỗi ở bước đầu có làm phát sinh lỗi dây chuyền không | Dùng `on_sample_error = startnextloop` |
| 8 | Duration Assertion có tính trùng với tiêu chí p95 không | Bỏ ở Stress/Spike |
| 9 | Stress có thật sự chạm bão hòa không | Đo trước (B1) |
| 10 | Mở plan bằng **GUI** một lần: listener có hiện không, có cảnh báo ⚠ không | Alias sai (`StatsVisualizer`) chỉ lộ ra ở GUI, CLI không báo |

Mỗi plan có bảng **"Thay đổi so với bản AI"**: lỗi → vì sao AI sai (prompt / giới hạn model / đặc điểm endpoint) → cách sửa → bằng chứng chạy thử.

## B5. Người dùng chạy chính thức (`[<Scenario>][run]`)
Đưa thứ tự lệnh ngắn gọn (một bảng):
1. Restart backend.
2. `run.ps1 -Scenario Load`.
3. `reset-lockout.ps1` (chụp 403 → 200).
4. Stress, rồi reset, rồi Spike.
5. Soak (restart backend trước).

Ảnh chụp: terminal JMeter + Task Manager (tab Details, lọc **PID backend** do `run.ps1` in ra, cột *Working set (memory)*, **không phải** *Working set delta*). Sau khi chạy, chụp listener (Browse `.jtl`) và HTML dashboard (phần đầu trang có "run by", Statistics, Response Times Over Time).

## B6. Kết quả (`[<Scenario>][result]`)
`python -I templates/analyze_jtl.py results/<S>/<plan>.jtl --window 60` cho ra bảng theo label, timeline, lỗi, phân bố mã phản hồi, và RAM/CPU từ `backend_resources.csv`. Đối chiếu từng ngưỡng; tìm **label gãy riêng** (ở HW05, `apply-coupon` gãy trước vì bảng không index).

`.jtl` > 100 MB: commit bản `.jtl.gz`, file gốc đưa vào zip nộp bài.

## B7. Săn lỗi đọc số liệu của AI (Task 2)
1. Cho **một phiên AI khác**, chưa biết kết quả, đọc `.jtl` và đề xuất ngưỡng + tối ưu. Lưu nguyên văn.
2. Đối chiếu từng con số với `analyze_jtl.py`. Lỗi hay gặp:
   - lẫn avg với p95;
   - tính RPS chia sai thời gian (có tính thời gian setUp, ramp-up);
   - gộp các mẫu SETUP;
   - coi 400 "từ chối đúng" là lỗi;
   - nhầm `elapsed` với `Latency`;
   - kết luận "ổn định" từ số trung bình toàn lần chạy mà bỏ qua timeline theo bậc.
3. Phân loại đề xuất tối ưu **feasible / hallucinated** bằng cách dẫn mã thật. Ví dụ ở HW05:
   - index `coupon_usage(coupon_id, user_id)` là **feasible**, có số liệu ủng hộ;
   - "connection pool" cho SQLite một file là **hallucinated** (không có pool để tăng).
