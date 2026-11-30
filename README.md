# HW05 – Performance Testing on EShop

| | |
|---|---|
| Sinh viên | Trần Thanh An – 23120017 |
| Môn | CS423 / CSC13003 – Software Testing 2026 |
| SUT | [EShop](https://github.com/ttbhanh/eshop-sut), commit `85af3ba`, chỉ chạy backend (`:3000`) |
| Công cụ | Apache JMeter 5.6.3 (Java 25); k6 2.4.0 (bonus) |
| Workflow | **W2 – Tìm kiếm và dùng mã giảm giá** (mức Nặng, đã chốt với nhóm 30/11/2026) |

## Workflow W2 (1 vòng lặp)

Đăng nhập → Xem danh mục → Tìm sản phẩm theo từ khóa → Thêm vào giỏ → Áp mã giảm giá → Thanh toán → Ghi lượt dùng mã

| Nhóm endpoint | Endpoint |
|---|---|
| Auth-heavy | `POST /api/login` |
| Read-heavy | `GET /api/categories`, `GET /api/products?search=` |
| Transactional | `POST /api/cart`, `POST /api/apply-coupon`, `POST /api/checkout`, `POST /api/coupon-usage` |

## Cấu trúc repo

| Thư mục | Nội dung |
|---|---|
| `plans/` | Test plan JMeter `23120017_{Load,Stress,Spike,Soak}_YYYYMMDD.jmx` |
| `data/` | File CSV dữ liệu (tài khoản, từ khóa, mã giảm giá, sản phẩm) |
| `results/` | File `.jtl` raw và thư mục HTML dashboard của từng lần chạy chính thức |
| `evidence/` | Ảnh JMeter + resource monitor, hardware report (dxdiag), bảng cấu hình máy |
| `docs/` | Report chính, Task 2 (phân tích AI), Task 3 (continuous performance testing), Bug report, Agent Skill |
| `ai/` | AI Audit Report, AI Critique, form AI-03/AI-04 |
| `.claude/skills/` | Agent Skill |

## Test summary

_Điền sau khi chạy xong: kịch bản, nhóm endpoint, ngưỡng chịu tải (soak), bug, link video._

## Tự đánh giá

_Điền khi nộp._
