# Reflective AI Use Statement — HW05

> Mẫu AI-04 (FIT@HCMUS – AI Policy Templates 2026 v1.0), chuyển sang Markdown. Nộp kèm vì bài khai **AI Category 4**.

## 1. Project & Author Info

| Field | Value |
|---|---|
| Course | CS423 / CSC13003 – Software Testing |
| Project / Capstone title | HW05 – Performance Testing on EShop |
| Team members (if group) | Bài cá nhân (workflow W2, phân công trong nhóm 3 người) |
| Student name | Trần Thanh An |
| Student ID | 23120017 |
| Submission date | 02/12/2026 |

## 2. Reflection Questions

**1. How did AI support your work?**
Tôi dùng Claude Code cho từng bước của quy trình perf test, mỗi bước một prompt:
- phân tích mã backend để chia nhóm endpoint;
- lập workload model;
- sinh CSV;
- sinh 3 test plan JMeter, rồi review và sửa theo checklist;
- soạn script chạy và reset khóa tài khoản;
- phân tích `.jtl`;
- soạn bug report, đề xuất Continuous Performance Testing, Agent Skill và bản nháp tài liệu.

**2. What did you accept, reject, or revise from AI outputs?**
- **Giữ:** workload model, dữ liệu CSV (sau khi kiểm bằng request thật), script chạy và phân tích.
- **Sửa:** 3 plan qua các commit `[review]`, gồm 10 thay đổi C1–C10 (Ignore Status, phạm vi timer, Module Controller, assertion login, xử lý lỗi dây chuyền, alias listener).
- **Loại:** bậc Stress 20 → 200 VU do AI đoán. Thay bằng bậc 50 → 1.200 VU sau khi đo năng lực thật.
- Ở Task 2, tôi đối chiếu từng con số AI nêu với `.jtl` raw và phân loại đề xuất tối ưu.

**3. What errors, biases, or limitations did you notice in the AI outputs?**
- Không mô phỏng được hành vi runtime của JMeter: mã ≥ 400 bị tính Fail trước assertion.
- Đoán năng lực hệ thống thay vì đo.
- Nhớ sai tên lớp (`StatsVisualizer`).
- Viết assertion "cho đủ bộ" mà chưa chứng minh nó bắt được lỗi.
- Có xu hướng kết luận từ số trung bình toàn lần chạy.
- Giới hạn môi trường: AI chạy thử trên cùng máy với SUT, nên AI không được chạy các lần chính thức.

**4. How did you verify information, sources, or claims provided by AI?**
- Tự chạy chính thức 4 kịch bản và xem trực tiếp terminal cùng Task Manager.
- Mở plan bằng GUI JMeter.
- Đối chiếu số liệu của `analyze_jtl.py` với Aggregate Report và HTML dashboard của JMeter (p95/p99 khớp ±1 ms).
- Kiểm dữ liệu CSV bằng request thật.
- Đọc mã `server.js` / `database.js` để xác nhận nguyên nhân (`coupon_usage` không có index, khóa tài khoản +2).
- Xem diff của từng commit review.

**5. What did you learn through this project that you could not have learned by simply accepting AI output?**
- Một hệ thống có thể "0% lỗi" mà vẫn đã gãy: p95 vượt 1,5 s. Vì vậy ngưỡng phải đặt trên phân vị theo từng endpoint, không chỉ trên error rate.
- Năng lực của hệ thống phải được đo, không đoán được.
- Assertion chỉ có giá trị khi đã thấy nó Fail với dữ liệu sai.
- Mỗi lỗi AI đã mắc được tôi đưa thành một quy tắc trong checklist của Agent Skill `jmeter-perf-workflow`.

## 3. AI Categories Used

[ ] Cat. 1 – No AI
[ ] Cat. 2 – AI for preparation only
[x] Cat. 3 – AI for feedback / revision
[x] Cat. 4 – AI-assisted production
[ ] Cat. 5 – AI-integrated work

## 4. Author Signature

By signing below, I confirm that this reflective statement is honest and accurately represents how AI was used in this project. I take full intellectual responsibility for the final submission.

| Field | Value |
|---|---|
| Student name (printed) | Trần Thanh An |
| Student ID | 23120017 |
| Class / Cohort | CSC13003 – Software Testing 2026 |
| Course | CS423 / CSC13003 – Software Testing |
| Instructor | Dr. Lam Quang Vu / Dr. Tran Duy Hoang / MSc. Tran Thi Bich Hanh / MSc. Truong Phuoc Loc / MSc. Ho Tuan Thanh |
| Date | 02/12/2026 |
| Signature | An |
