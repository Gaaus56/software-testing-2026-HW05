# AI Use Disclosure Form — HW05

> Mẫu AI-03 (FIT@HCMUS – AI Policy Templates 2026 v1.0), chuyển sang Markdown.

## 1. Course & Student Info

| Field | Value |
|---|---|
| Course | CS423 / CSC13003 – Software Testing |
| Assignment ID | HW05 |
| Assignment Title | Performance Testing on EShop |
| AI Use Category (1–5) | Category 4 — AI-assisted production (kèm AI-04 Reflective Statement) |
| Date | 02/12/2026 |
| Student name | Trần Thanh An |
| Student ID | 23120017 |

## 2. Disclosure Questions

**1. AI tool(s) used:**
Claude Code (VS Code extension / CLI), model Claude Opus 5.5. Task 2 dùng thêm một phiên Claude Code riêng, không có ngữ cảnh của phiên chính, để phân tích file `.jtl`. Không dùng công cụ AI nào khác.

**2. Stage(s) of the assignment where AI was used:**
[x] brainstorming  [x] outlining  [x] drafting  [x] feedback  [x] revision  [x] coding  [x] data analysis  [ ] visual design  [x] other: chạy thử ngắn các test plan (`results-trial/`, không nộp), lượt dò năng lực backend để hiệu chỉnh Stress.

**3. Main prompts or tasks given to the AI** (nguyên văn; toàn bộ ở `ai/prompt_logs/`):
- "Làm bước 4 cho kịch bản Load: sinh plans/23120017_Load_<YYYYMMDD>.jmx đúng tham số Load trong Workload_Model.md … Commit nguyên văn bản bạn sinh là [Load][plan], chưa sửa gì. Chạy thử 2 thread trong 30 giây vào results-trial/ và báo lỗi nếu có."
- "Làm bước 5 review và sửa cả 3 plan: review plan theo checklist … Lập bảng "Thay đổi so với bản AI" …"
- "Làm Stress mở rộng. Rồi tôi sẽ chạy lại cả 3"

**4. Specific parts of the work AI contributed to:**
- **AI sinh:** workload model, file CSV và script sinh dữ liệu, 4 test plan (bản gốc commit nguyên văn), các script `run.ps1`, `reset-lockout.ps1`, `analyze_jtl.py`, bản nháp các tài liệu (report, bug report, Task 3, Agent Skill, AI Audit, AI Critique).
- **AI review và sửa** plan theo checklist do sinh viên đặt ra (C1–C10). AI chạy thử ngắn và lượt dò năng lực.
- **AI phân tích `.jtl`** (Task 2, phiên riêng).
- **Sinh viên làm:**
  - chọn workflow W2 với nhóm;
  - gõ prompt cho từng bước, duyệt và chấp nhận từng bước (CSV, plan, review);
  - **tự chạy toàn bộ lần chạy chính thức** (Load, Stress, Spike, Soak), tự reset khóa tài khoản và chụp ảnh tool + Task Manager;
  - chụp dxdiag;
  - phát hiện lỗi listener Aggregate Report khi mở GUI;
  - đăng issue / bình luận trên GitHub;
  - đọc lại và chốt AI Critique, tự chấm điểm.
