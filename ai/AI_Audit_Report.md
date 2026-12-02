# AI Audit Report — HW05 Performance Testing on EShop

> Mẫu AI-02 (FIT@HCMUS – AI Policy Templates 2026 v1.0), chuyển sang Markdown.

## 1. Student Information

| Field | Value |
|---|---|
| Student name | Trần Thanh An |
| Student ID | 23120017 |
| Class / Cohort | CSC13003 – Software Testing 2026 |
| Assignment ID | HW05 (HW05-AI) |
| Assignment date | 30/11/2026 – 02/12/2026 |
| AI tool(s) used | Claude Code (VS Code extension / CLI), model Claude Opus 5.5 (`claude-opus-5-5`); một phiên Claude Code riêng cho Task 2 |
| AI used? | [x] Yes  [ ] No |

**Khai báo:** *I use AI tools for the following tasks,* liệt kê ở bảng dưới. Nhật ký đầy đủ của từng lần tương tác (tên tool, ngày giờ, prompt nguyên văn, output dạng chữ) nằm trong phụ lục `ai/prompt_logs/23120017_HW05_prompt_log.md`. File này được xuất tự động từ transcript bằng skill `ai-audit-log`. Phụ lục có trong file zip nộp Moodle nhưng **không đẩy lên repo public**, vì đề cấm chép prompt giữa sinh viên.

### Các lần tương tác (phiên chính)

| # | Thời gian | Prompt (tóm tắt — nguyên văn trong log) | AI làm gì |
|---|---|---|---|
| 1 | 16:07 30/11 | Phân tích đề W05 và sheet chọn workflow; nên đặt repo ở đâu | Tóm tắt đề, đọc file Excel, đề xuất W2 và cấu trúc repo |
| 2 | 16:26 30/11 | Khởi tạo repo, kiểm repo nhóm, cài công cụ, xuất prompt log, lập kế hoạch | Khung repo, cài JMeter 5.6.3 + k6, kế hoạch 14 bước |
| 3 | 17:09 30/11 | Bước 1 (hardware), Bước 2 (workload model), thêm prompt mẫu | `Spec_Table.md`, `Workload_Model.md` |
| 4 | 17:22 30/11 | Đã chụp dxdiag, kiểm tra | Đối chiếu dxdiag với bảng cấu hình |
| 5 | 17:37 30/11 | Bước 3: sinh CSV | 6 CSV + `gen_data.py`, kiểm bằng request thật |
| 6 | 17:44 30/11 | Duyệt Bước 3; Bước 4: sinh plan Load, commit nguyên văn, chạy thử | Plan Load (commit `cf53fc2`), phát hiện lỗi 401 bị tính Fail |
| 7 | 17:55 30/11 | Lệnh `jmeter` không chạy | Giải thích PATH |
| 8 | 18:12 30/11 | Bước 4 cho Stress, Spike | 2 plan (commit `4f0c506`, `2387071`), chạy thử |
| 9 | 18:35 30/11 | Bước 5: review và sửa 3 plan theo checklist | `Plan_Review.md` C1–C8, 3 commit `[review]` |
| 10–11 | 18:42–18:52 30/11 | Bước 6: script chạy, hướng dẫn; giải thích thứ tự lệnh | `run.ps1`, `reset-lockout.ps1`, hướng dẫn |
| 12 | 19:36 30/11 | Kiểm ảnh lần chạy 1 | Phát hiện cột RAM sai, Stress không gãy |
| 13 | 19:43 30/11 | Stress mở rộng | Lượt dò năng lực, bậc mới 50 → 1.200 VU (C9) |
| 14–19 | 00:11–01:08 02/12 | Sửa kế hoạch; kiểm ảnh Load; `-Force`; Aggregate Report không hiện; lưu ảnh dashboard | Sửa alias listener (C10), kiểm ảnh |
| 20 | 01:15 02/12 | Kiểm ảnh lần chạy 2 và commit | 3 commit `[run]`, `Lockout_Reset.md` |
| 21 | 01:21 02/12 | Result và plan Soak | `analyze_jtl.py`, 3 commit `[result]`, plan Soak |
| 22 | 07:59 02/12 | Làm các phần còn lại khi chạy Soak; bỏ video | Bug report, Task 3, Agent Skill, report, các form AI |
| 23 | 08:17 02/12 | Đã chạy Soak; đổi tên ảnh; thư mục chạy Task 2; file issue | Soak result (ngưỡng chịu tải), phát hiện dashboard tính phân vị trên 20.000 mẫu cuối, thư mục `T2_analysis` tách biệt, file issue điền sẵn |
| 24 | 02/12 | Đã xong Task 2; cần link issue điền sẵn | Lưu nguyên văn phân tích, review M1–M6, phân loại 14 đề xuất; link form issue điền sẵn |

### Phiên phân tích Task 2 (phiên Claude Code riêng, không có ngữ cảnh phiên chính)

| # | Thời gian | Prompt | AI làm gì |
|---|---|---|---|
| 1 | 08:26 02/12 | Phân tích 3 file `.jtl`, đề xuất ngưỡng và tối ưu (nguyên văn trong `docs/T2_AI_Analysis.md`, log `ai/prompt_logs/23120017_HW05_prompt_log_T2_session.md`) | Bảng số liệu Load / Stress / Spike, SLO, 10 nhóm đề xuất tối ưu |

## 2. Instructions (read before filling)

- Mỗi dòng ở mục 3 ứng với **một artifact** do AI tạo.
- Prompt và output nguyên văn nằm trong prompt log. Output là file hoặc commit trong repo `Gaaus56/software-testing-2026-HW05`.
- Verdict gồm 3 mức: VALID / INVALID / INCOMPLETE.
- Cột Reasoning dẫn ISTQB FL v4.0 hoặc tài liệu JMeter:
  - §2.2 (non-functional / performance testing);
  - §6.2 (công cụ hỗ trợ);
  - §1.4 (test oracle);
  - §5.5 (defect report).

## 3. Audit Table — one row per artifact

| # | (1) Prompt + Tool | (2) AI Output | (3) Verdict | (4) Reasoning | (5) Student Fix |
|---|---|---|---|---|---|
| 1 | Claude Code, Prompt 1 | Phân tích đề + đề xuất W2 | VALID | W2 khác W3/W6 ở cả 3 nhóm endpoint; khớp FR-02/FR-09 đã làm | Chọn W2 trong sheet nhóm, tự commit repo nhóm |
| 2 | Prompt 3 | `docs/Workload_Model.md` | INCOMPLETE | Little's Law, think-time, ngưỡng hợp lý (§2.2), nhưng bậc Stress **đoán** sai năng lực | Hiệu chỉnh lần 2 sau lượt dò (C9) |
| 3 | Prompt 5 | 6 CSV + `scripts/gen_data.py` | VALID | Kỳ vọng `expected_status` / `expected_count` khớp 100% khi kiểm bằng request thật (§1.4 oracle) | Duyệt tỷ lệ 80/20 |
| 4 | Prompt 6, 8 | 3 test plan bản gốc | INVALID | Thiếu Ignore Status → 20% lỗi ảo; timer sai phạm vi; workflow Stress chép 5 lần; alias listener sai | 10 thay đổi C1–C10, commit `[review]` |
| 5 | Prompt 9 | `docs/Plan_Review.md` + plan đã sửa | VALID | Chạy thử 0% lỗi; dữ liệu sai cố ý bị bắt 9/9 | Duyệt từng thay đổi |
| 6 | Prompt 10 | `run.ps1`, `reset-lockout.ps1`, `report.properties` | VALID | Chạy được cả 4 kịch bản; reset in bằng chứng 403 → 200 | **Sinh viên tự chạy** các lần chính thức |
| 7 | Prompt 13 | Plan Stress hiệu chỉnh (50 → 1.200 VU) | VALID | Lần chạy 2 thấy đủ vùng tuyến tính → bão hòa → quá tải | Chạy lại cả 3 kịch bản |
| 8 | Prompt 18 | Phát hiện alias `StatsVisualizer` sai | VALID | Đối chiếu `saveservice.properties`: 22/22 alias | Sinh viên phát hiện khi mở GUI |
| 9 | Prompt 21 | `scripts/analyze_jtl.py`, `docs/results/*` | VALID | p95/p99 khớp Aggregate Report của JMeter (±1 ms) | — |
| 10 | Prompt 22 | `docs/Bug_Report.md` | VALID | Mỗi bug có tái hiện, nguyên nhân trong mã, severity theo quy tắc nhóm (§5.5) | Sinh viên tự đăng issue / bình luận |
| 11 | Prompt 22 | `docs/T3_Continuous_Perf_Testing.md` | VALID | Căn cứ trên số liệu thật của HW05; có flow chart, đánh đổi | — |
| 12 | Prompt 22 | Skill `jmeter-perf-workflow` | INCOMPLETE | Quy tắc lấy từ lỗi thật; chưa có video demo | Chấp nhận thiếu video |
| 13 | Phiên Task 2, 08:26 02/12 | `docs/T2_AI_Analysis.md` phần A (phân tích `.jtl`) | INCOMPLETE | Số liệu thô đúng ±1 ms; nhưng suy diễn độ bền sai (M1), nhân quả sai (M2), oracle sai (M3); 6/14 đề xuất tối ưu hallucinated so với mã thật | Review M1–M6 bằng `analyze_jtl.py` + Soak; phân loại feasible / hallucinated bằng mã nguồn |

## 4. Summary of AI Accuracy

| Metric | Count | Percentage |
|---|---|---|
| Total AI-generated artifacts audited | 13 | 100 % |
| VALID (correct, accepted as-is) | 9 | 69 % |
| INVALID (wrong; rejected / sửa toàn bộ) | 1 | 8 % |
| INCOMPLETE (acceptable after edits) | 3 | 23 % |

Ở mức test plan: 3 plan AI sinh có **10 chỗ phải sửa** (C1–C10), sửa cả 10. Ở mức phân tích log (Task 2): 6 chỗ đọc sai hoặc hiểu sai (M1–M6), **6/14 đề xuất tối ưu là hallucinated**.

## 5. Conclusion — When should AI be used (or not)?

- AI làm nhanh và đúng phần **có khuôn mẫu**: XML test plan, CSV, script chạy và phân tích, khung tài liệu.
- AI sai ở chỗ **cần số đo hoặc hành vi runtime**:
  - đoán năng lực backend;
  - không biết JMeter đánh lỗi mã 4xx trước assertion;
  - nhớ sai tên lớp chỉ lộ ra ở GUI.
- Khuyến nghị:
  - AI sinh, người chạy và đo;
  - mọi con số phải đến từ `.jtl` raw qua script kiểm chứng được;
  - mọi assertion phải được thấy Fail với dữ liệu sai;
  - lần chạy lấy bằng chứng do người làm bài tự chạy.
