# Agent Skills — HW05

Skill cho **Claude Code**, đặt trong [`.claude/skills/`](../.claude/skills/). Mở Claude Code ở thư mục gốc repo thì skill được nhận tự động; gọi bằng `/jmeter-perf-workflow` hoặc mô tả yêu cầu bằng lời ("perf test nhóm endpoint …").

| Skill | Làm gì |
|---|---|
| [`jmeter-perf-workflow`](../.claude/skills/jmeter-perf-workflow/SKILL.md) | Kiểm thử hiệu năng một nhóm endpoint REST bằng JMeter: đọc SUT → workload model → CSV → sinh plan Load/Stress/Spike/Soak → review theo checklist 10 mục → người dùng tự chạy CLI → `analyze_jtl.py` → săn lỗi đọc số liệu của AI. Dừng chờ duyệt sau mỗi bước |
| [`ai-audit-log`](../.claude/skills/ai-audit-log/SKILL.md) | Xuất transcript Claude Code thành prompt log Markdown cho AI Audit Report (`--since` lọc theo bài; bỏ bản tóm tắt tự sinh khi phiên bị nén ngữ cảnh) |

## Thành phần đi kèm `jmeter-perf-workflow/templates/`

| File | Vai trò | Đã dùng thật ở HW05 |
|---|---|---|
| `build_jmx.py` | Sinh `.jmx` cho 4 kịch bản từ các khối dựng sẵn (HTTP, CSV, JSON Extractor/Assertion, Ignore Status, timer con, Module Controller, Lockout probe). Thay `w2_workflow()` cho nhóm endpoint mới | Sinh cả 4 plan trong `plans/` |
| `run.ps1` | Chạy CLI `-n -l -e -o`, kiểm backend, in PID backend để lọc Task Manager, ghi RAM/CPU backend mỗi 5 s, tóm tắt cuối | 4 lần chạy chính thức |
| `reset-lockout.ps1` | Reset khóa tài khoản giữa các lần chạy, in bằng chứng 403 → 200 | 2 lần reset |
| `report.properties` | Lọc mẫu SETUP khỏi dashboard, đồ thị gom 5 s, Apdex 500/2000 ms | Cả 4 dashboard |
| `analyze_jtl.py` | Bảng theo label / timeline / lỗi / mã phản hồi / RAM-CPU từ `.jtl` raw, phân vị nearest-rank | `docs/results/*_stats.md`, Task 2 |

## Thiết kế: mỗi quy tắc lấy từ một lỗi thật trong HW05

| Lỗi đã gặp (Plan_Review) | Quy tắc trong skill |
|---|---|
| C1: thiếu Ignore Status → error rate ảo | B4 checklist 1; `build_jmx.py` bật sẵn |
| C2: timer sai phạm vi | B4 checklist 2; timer luôn là con của sampler |
| C3: mẫu SETUP lẫn vào báo cáo | `report.properties`, `analyze_jtl.py` bỏ `SETUP*` |
| C4: chép workflow 5 lần | Module Controller trong Stress |
| C5, C6: assertion yếu, chưa từng Fail | B4 checklist 5–6; `-Jdata_dir` để chạy dữ liệu sai cố ý |
| C7: lỗi dây chuyền | `startnextloop` |
| C9: Stress không gãy vì đoán năng lực | B1: lượt dò trước khi chốt bậc |
| C10: alias listener sai, chỉ lộ ở GUI | B4 checklist 10 |
| Cột Task Manager sai (Working set delta) ở lần chạy 1 | B5: hướng dẫn cột đúng; `run.ps1` ghi RAM tự động |
| `.jtl` Stress/Soak lớn | B6: quy tắc `.jtl.gz` |

## Demo trên một nhóm endpoint hoàn chỉnh

Đề mục 7 yêu cầu video YouTube dùng skill end-to-end trên một nhóm endpoint. **Chưa thực hiện** do hết thời gian trước hạn nộp (02/12/2026 13:00). Sinh viên chấp nhận mất phần điểm video của mục này. Kịch bản demo dự kiến là nhóm read-heavy (`GET /api/products`, `/api/products/:id`, `/api/categories`) trên nhánh `skill-demo`: B0 → B6, mỗi bước dừng duyệt.

Các công cụ của skill đã được dùng thật trên workflow W2 (bảng trên). Đây là bằng chứng skill chạy được, nhưng không thay được yêu cầu video.
