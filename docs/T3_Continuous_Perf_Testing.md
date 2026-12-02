# Task 3 — Đề xuất Continuous Performance Testing cho EShop (G9.6 Disrupt)

**Mục tiêu:** mỗi commit vào EShop được theo dõi tự động. Một bộ **quyết định có cần chạy perf test không**, chạy ở mức phù hợp, rồi **đánh dấu p95 tụt hiệu năng** so với baseline, và tránh báo động giả. Mô hình dùng lại đúng tài sản của HW05:
- workflow W2;
- test plan JMeter tham số hóa bằng `-J`;
- `scripts/analyze_jtl.py`, cho p95 theo label tính từ `.jtl` raw.

## 1. Bài học từ HW05 dùng làm căn cứ thiết kế

| Quan sát thật (HW05) | Hệ quả cho pipeline |
|---|---|
| Ở tải dự kiến (Load 20 VU), p95 chỉ 2–7 ms. Chênh lệch thật nằm ở mức **ms** | Ở tải nhẹ, nhiễu máy (±1–3 ms) lớn ngang tín hiệu. Phải so sánh **tương đối + tuyệt đối**, và chạy ở mức tải đủ cao để tín hiệu vượt nhiễu |
| Regression thật (`apply-coupon` thiếu index) **chỉ lộ ra ở tải cao** (p95 2.028 ms ở 1.200 VU so với 3 ms ở Load) | Một smoke test nhẹ sẽ bỏ sót. Cần mức "gần bão hòa" (khoảng 150–300 VU, khoảng 1.200 RPS) cho các thay đổi đụng DB |
| Backend gãy bằng **độ trễ**, không bằng lỗi (0 lỗi ở 1.200 VU) | Chỉ theo dõi error rate là không đủ. Cổng chính là **p95 theo label** |
| Lỗi của test plan (thiếu Ignore Status) từng tạo 20% "lỗi" giả | Kiểm tra chính plan (sanity run 30 s) trước khi so sánh, để không đổ lỗi cho commit |
| JMeter chạy chung máy với SUT gây sai lệch ở tải cao | Runner perf phải **cố định, riêng, không chạy job khác**. Ghi `hostname` và phiên bản vào kết quả |

## 2. Flow chart

```mermaid
flowchart TD
    A[Commit / Pull request vào eshop-sut] --> B{Có thay đổi trong<br/>backend/** ?}
    B -- Không: chỉ frontend, docs, mobile --> Z1[Bỏ qua perf test<br/>ghi 'skipped: no backend change']
    B -- Có --> C{Phân loại thay đổi<br/>từ diff}
    C -- Chỉ đổi text, comment, log --> Z1
    C -- Route / handler<br/>server.js --> D1[Mức 1: Smoke perf<br/>W2 Load 20 VU, 2 phút]
    C -- SQL / schema / database.js<br/>hoặc package.json dependency --> D2[Mức 2: Smoke + Capacity<br/>W2 Load 2 phút + Stress rút gọn<br/>150 & 300 VU, mỗi bậc 60 s]
    C -- Commit gắn nhãn perf<br/>hoặc nightly --> D3[Mức 3: Đầy đủ<br/>Load + Stress 5 bậc + Spike + Soak 12 phút]
    D1 --> E[Sanity: plan chạy 30 s, 2 VU<br/>0 lỗi assertion?]
    D2 --> E
    D3 --> E
    E -- Có lỗi --> Z2[Đánh dấu 'test infra broken'<br/>không kết luận về commit]
    E -- OK --> F[Restart backend, reseed DB<br/>chạy JMeter CLI trên runner cố định]
    F --> G[analyze_jtl.py → p95, p99,<br/>error rate theo label]
    G --> H{So với baseline<br/>= median 5 lần chạy gần nhất trên main}
    H -- "p95 > baseline × 1,20<br/>VÀ chênh > 5 ms (Load) / > 50 ms (Stress)" --> I[Chạy lại 1 lần<br/>cùng commit]
    H -- Trong ngưỡng --> J[PASS: cập nhật baseline<br/>nếu commit vào main]
    H -- error rate > 1% --> K
    I -- Vẫn vượt ngưỡng --> K[FLAG: p95 regression<br/>comment PR: label, baseline, p95 mới,<br/>link HTML dashboard + .jtl]
    I -- Không lặp lại --> L[WARN: nhiễu<br/>ghi lại, không chặn merge]
    K --> M{Mức 2 hoặc 3?}
    M -- Có --> N[Chặn merge cho tới khi<br/>người review chấp nhận / sửa]
    M -- Không --> O[Cảnh báo, không chặn]
```

Flow chart viết bằng Mermaid: GitHub hiển thị trực tiếp; bản PDF (`pdf/T3_Continuous_Perf_Testing.pdf`) được render bằng Mermaid trong Chromium (`scripts/export-pdf.mjs`).

## 3. Các thành phần

| Thành phần | Cách làm cụ thể với EShop |
|---|---|
| **Theo dõi commit** | GitHub Actions `on: [push, pull_request]` trên repo `eshop-sut`. Bộ lọc `paths: ['backend/**']` |
| **Bộ quyết định** | Script đọc `git diff --name-only` và nội dung diff: `database.js` hay chuỗi SQL (`SELECT`/`INSERT`/`CREATE`) trong `server.js` → mức 2; `package.json`/`package-lock.json` (đổi `sqlite3`, `express`) → mức 2; chỉ handler → mức 1. Nhãn PR `perf-full` hoặc lịch nightly → mức 3 |
| **Môi trường** | Self-hosted runner **cố định**, chỉ chạy perf, cùng cấu hình mỗi lần. Backend restart và reseed DB trước mỗi lần chạy (EShop tự reseed khi khởi động). JMeter chạy CLI với `-q report.properties` |
| **Đo** | `analyze_jtl.py` ra p50/p95/p99 và error rate **theo label** (7 bước W2). Lưu `stats.json`, `.jtl.gz`, HTML dashboard làm artifact |
| **Baseline** | Median của p95 trong **5 lần chạy gần nhất trên `main`** cho từng label và từng mức. Lưu trong artifact / nhánh `perf-baseline`. Median chống được 1 lần chạy nhiễu |
| **Phát hiện regression** | Cờ khi **cả hai** điều kiện đúng: p95 mới > baseline × 1,20 **và** chênh tuyệt đối > ngưỡng nhiễu (Load: 5 ms vì p95 chỉ vài ms; Stress: 50 ms). Hoặc error rate > 1%. **Lặp lại 1 lần** trước khi FLAG |
| **Báo cáo** | Comment vào PR: bảng label / baseline / p95 mới / % thay đổi, link dashboard. Mức 2–3 chặn merge (required check), mức 1 chỉ cảnh báo |

**Ví dụ chạy trên dữ liệu thật của HW05.** Giả sử một commit làm `apply-coupon` chậm như hiện tại:
- Mức 1 (Load 20 VU): p95 = 3 ms so với baseline khoảng 2–3 ms. Chênh < 5 ms nên **không cờ**. Đúng là smoke test bỏ sót loại lỗi này.
- Mức 2 (Stress 300 VU): p95 `05` = 300 ms so với p95 các label khác khoảng 195 ms. Nếu baseline (có index) khoảng 200 ms thì chênh 50% và chênh 100 ms, nên **FLAG**.

Vì vậy, đổi `database.js` hoặc SQL **phải** đi mức 2.

## 4. Đánh đổi

| Khía cạnh | Lựa chọn | Được | Mất |
|---|---|---|---|
| **Chi phí runner** | Mức 1 khoảng 3 phút / commit backend; mức 2 khoảng 6 phút; mức 3 khoảng 30 phút chỉ chạy nightly | Đa số commit chỉ tốn 3 phút; commit không đụng backend tốn 0 | Cần một máy riêng luôn bật (self-hosted). Runner cloud dùng chung cho kết quả dao động lớn |
| **Báo động giả** (false positive) | Ngưỡng kép (tương đối + tuyệt đối), baseline median 5 lần, lặp lại 1 lần trước khi cờ | Nhiễu ±1–3 ms ở Load không gây cờ. Một lần chạy xấu không chặn merge | Thêm khoảng 3–6 phút khi nghi ngờ. Regression nhỏ (< 20%) bị bỏ qua |
| **Bỏ sót** (false negative) | Bộ phân loại theo đường dẫn / nội dung diff | Tiết kiệm chi phí | Thay đổi gián tiếp (ví dụ đổi cấu hình Node, OS của runner) không bị phân loại đúng. Bù bằng nightly mức 3 |
| **Độ dài smoke** | 2 phút | Nhanh | Không thấy lỗi trôi theo thời gian (rò RAM, bảng lớn dần). Chỉ Soak nightly thấy |
| **Chặn merge** | Chỉ mức 2–3 | Lỗi hiệu năng DB nghiêm trọng không lọt | Có thể làm chậm nhóm khi runner bận. Cần người có quyền "chấp nhận regression có chủ ý" |
| **Môi trường** | JMeter và SUT trên cùng runner (giống HW05) hay tách 2 máy | Cùng máy: rẻ, đơn giản | Ở tải cao, JMeter tranh CPU nên số đo lệch (đã thấy ở Stress bậc 600). Tách máy chính xác hơn nhưng gấp đôi chi phí |

## 5. Vì sao đây là "Disrupt" (G9.6)

Hiện tại perf test của EShop (và của bài HW05) là việc làm **thủ công, một lần**, sau khi mọi thứ đã xong. Mô hình này đổi nó thành **tín hiệu tự động theo từng commit**. Lỗi như thiếu index trên `coupon_usage` sẽ bị chặn ngay ở PR thêm truy vấn `COUNT(*)`, thay vì đợi đến lúc chạy Stress mới phát hiện như trong HW05.

Phần dùng AI (tùy chọn, ở bước báo cáo): AI tóm tắt diff và bảng p95 thành lời giải thích trong comment PR. **Quyết định cờ / chặn vẫn dựa trên ngưỡng số**, không dựa trên AI. Task 2 cho thấy AI có thể đọc sai số liệu.
