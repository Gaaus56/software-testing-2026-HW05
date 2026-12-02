# HW05 – Performance Testing on EShop — Trần Thanh An (23120017)

| | |
|---|---|
| Môn | CS423 / CSC13003 – Software Testing 2026 |
| SUT | [EShop](https://github.com/ttbhanh/eshop-sut) commit `85af3ba`, chỉ backend `:3000` |
| Workflow | **W2 – Tìm kiếm và dùng mã giảm giá** (mức Nặng; nhóm: Hương W6, Ngọc W3) |
| Công cụ | Apache JMeter 5.6.3 (CLI) trên Java 25; Task Manager; AI: Claude Code (Opus 5.5) |
| Máy | LAPTOP-N09EAKDO — i7-13620H, 16 GB, NVMe ([hardware](evidence/hardware/Spec_Table.md)) |
| Repo public | https://github.com/Gaaus56/software-testing-2026-HW05 |

## Self-assessment

| No. | Criteria | Grade | Self-Assessed Grade |
|---|---|---|---|
| 1 | Task 1 — Load testing | 30 | 24 |
| 2 | Task 1 — Stress testing | 20 | 17 |
| 3 | Task 1 — Spike testing | 20 | 15 |
| 4 | Task 2 — AI analysis + misinterpretation hunt (with correct values from raw logs) | 10 | 9 |
| 5 | Task 3 — Continuous Performance Testing proposal (G9.6) | 10 | 9 |
| 6 | Agent Skills | 10 | 6 |
| | **Total** | **100** | **80** |

Lý do trừ điểm:
- **Không có video demo** (Task 1, đề mục 6) và **không có video demo Agent Skill** (đề mục 7), do hết thời gian trước hạn nộp. Mỗi kịch bản Task 1 trừ khoảng 15–20%; Skill trừ 4/10.
- **Spike:** đỉnh chỉ khoảng 10% năng lực bão hòa nên không gây áp lực thật (đã tự nêu trong [Spike.md](docs/results/Spike.md)).
- **Stress:** lần chạy 1 không chạm điểm gãy, phải hiệu chỉnh và chạy lại (C9). Không có lỗi 5xx nào, nên điểm gãy xác định bằng độ trễ.
- **Task 2 / Task 3:** chưa chạy lại để kiểm chứng đề xuất index sau khi sửa.

## Test summary

| Kịch bản | Plan | Tải | Mẫu (không tính SETUP) | Lỗi | RPS | p95 | Kết luận |
|---|---|---|---|---|---|---|---|
| Load | [`23120017_Load_20261130.jmx`](plans/23120017_Load_20261130.jmx) | 20 VU, 6 phút | 3.933 | 0 | 10,9 | 6 ms | Đạt mọi ngưỡng |
| Stress | [`23120017_Stress_20261130.jmx`](plans/23120017_Stress_20261130.jmx) | 50 → 1.200 VU, 5 bậc × 60 s | 315.646 | 0 | tối đa 1.292 | 239 ms ở 300 VU; 1.610 ms ở 1.200 VU | Bão hòa ở 150 → 300 VU |
| Spike | [`23120017_Spike_20261130.jmx`](plans/23120017_Spike_20261130.jmx) | 10 VU + đột biến 150 VU trong 5 s | 9.162 | 0 | 8 → 126 → 8 | 4–6 ms | Hấp thụ trọn, hồi phục ngay |
| Soak | [`23120017_Soak_20261202.jmx`](plans/23120017_Soak_20261202.jmx) | 100 VU, 12 phút | 555.341 | 0 | 974 → 525 (TB 771) | 44 → 253 ms theo phút (toàn lần 106 ms) | ❌ Suy giảm theo thời gian ở tải cố định |

- **Nhóm endpoint đã phủ:**
  - auth-heavy: `POST /api/login` mỗi vòng, cộng Lockout probe sai mật khẩu;
  - read-heavy: `GET /api/categories`, `GET /api/products?search=`;
  - transactional: `POST /api/cart`, `/api/apply-coupon`, `/api/checkout`, `/api/coupon-usage`.
- **Ngưỡng chịu tải (endurance threshold) trên LAPTOP-N09EAKDO** ([Soak.md](docs/results/Soak.md)):
  - ngắn hạn khoảng **1.290 RPS** (Stress 300 VU, p95 239 ms);
  - duy trì khoảng **900 RPS** được khoảng 5 phút (p95 < 65 ms);
  - **không giữ được 12 phút**: hệ thống tự hạ xuống khoảng **525 RPS** (p95 khoảng 250 ms) và vẫn đang giảm, nên ngưỡng bền vững thấp hơn 525 RPS;
  - **trần RAM khoảng 122 MB** working set (140 MB private), CPU `node.exe` khoảng 1,1 nhân bão hòa;
  - **0 lỗi** ở mọi kịch bản.
- **Bug / issue hiệu năng:** 2 issue mới ([#122](https://github.com/angquoc/software-testing-2026-HW02-group/issues/122) hiệu năng, [#123](https://github.com/angquoc/software-testing-2026-HW02-group/issues/123) chức năng) + bình luận vào 5 issue cũ #90, #91, #96, #100, #14 ([Bug_Report.md](docs/Bug_Report.md)). 0 lỗi 5xx / crash do tải.
- **Video demo:** không có (xem Self-assessment).

## Tài liệu nộp (đề mục 14)

| Yêu cầu | File |
|---|---|
| Report chính (MD + PDF) gồm performance report và critique phân tích AI | [`docs/HW05_Report.md`](docs/HW05_Report.md); chi tiết: [Workload_Model](docs/Workload_Model.md), [Plan_Review](docs/Plan_Review.md), [Lockout_Reset](docs/Lockout_Reset.md), [results/](docs/results/), [Task 2](docs/T2_AI_Analysis.md), [Task 3](docs/T3_Continuous_Perf_Testing.md); PDF trong `pdf/` |
| 3 test plan (+ Soak), đúng quy ước tên | [`plans/`](plans/) |
| Dữ liệu CSV | [`data/`](data/README.md) |
| 3 file `.jtl` raw + 3 thư mục HTML report | `results/<Load\|Stress\|Spike>/*.jtl`, `results/<…>/html/index.html`; Soak: `results/Soak/23120017_Soak_20261202.jtl.gz` (gzip của `.jtl` raw, đủ 555.553 dòng; giải nén bằng 7-Zip / `gzip -d`). Repo và zip đều lưu bản `.gz`, vì file gốc 92,7 MB vượt giới hạn 100 MB/file của GitHub và 20 MB của Moodle |
| Ảnh resource monitor (tool + Task Manager cùng khung) và hardware | [`evidence/screenshots/`](evidence/screenshots/), [`evidence/hardware/`](evidence/hardware/) (dxdiag + bảng cấu hình) |
| AI Critique + AI Audit Report (MD + PDF) | [`ai/AI_Critique.md`](ai/AI_Critique.md), [`ai/AI_Audit_Report.md`](ai/AI_Audit_Report.md), form [AI-03](ai/forms/AI-03_Disclosure_Form.md), [AI-04](ai/forms/AI-04_Reflective_Statement.md) (AI Category 4); prompt log `ai/prompt_logs/` (chỉ có trong zip) |
| Git commit log | [`git_log.txt`](git_log.txt) |
| Bug report + ảnh trang Issues | [`docs/Bug_Report.md`](docs/Bug_Report.md), `evidence/issues/` |
| Agent Skill | [`.claude/skills/jmeter-perf-workflow/`](.claude/skills/jmeter-perf-workflow/SKILL.md), mô tả [`docs/Agent_Skill.md`](docs/Agent_Skill.md) |

## Chạy lại

```powershell
# Terminal 1: backend EShop (DB reseed mỗi lần khởi động)
cd ..\eshop-sut\backend ; node server.js
# Terminal 2: repo này (JMeter 5.6.3 trong PATH hoặc JMETER_HOME)
.\scripts\run.ps1 -Scenario Load          # Load | Stress | Spike | Soak; -Trial để chạy thử rút gọn
.\scripts\reset-lockout.ps1               # giữa các kịch bản
python -I scripts/analyze_jtl.py results/Load/23120017_Load_20261130.jtl --window 60
```
