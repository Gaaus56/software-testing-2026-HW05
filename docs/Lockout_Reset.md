# Reset khóa tài khoản giữa các lần chạy

Đề Task 1: *"When Stress/Spike runs trigger the 3-fail login lockout, reset it between runs and document the steps."*

## Vì sao phải reset

- Thread group **Lockout probe** (2 thread, 10 tài khoản `lock01`–`lock10@eshop.test`) cố ý đăng nhập sai mật khẩu mỗi 10 giây.
- Trong EShop `85af3ba`, mỗi lần sai, `login_attempts` tăng **+2**, nên **lần sai thứ 2 đã khóa** 180 giây. Đây là bug #90, #91; đặc tả ghi sai 3 lần, khóa 30 giây.
- Nếu không reset, kịch bản sau bắt đầu với các tài khoản probe **đang bị khóa** hoặc **còn bộ đếm dở dang**:
  - probe chỉ nhận 403 ngay từ đầu, không đo được đường xử lý 401;
  - kết quả các lần chạy không so sánh được với nhau.
- Tài khoản của VU chính (`perf001`–`perf200`) không bao giờ đăng nhập sai, nên không bị ảnh hưởng.

## Cách reset đã chọn

Chọn cách 3 trong README nhóm (mục 7.5): **chỉ xóa trạng thái khóa, giữ nguyên dữ liệu**, không restart backend.
- Lý do: restart cũng xóa khóa, nhưng sẽ xóa luôn bằng chứng, nên không chứng minh được trước và sau.
- Script [`scripts/reset-lockout.ps1`](../scripts/reset-lockout.ps1) làm 4 bước và in ra để chụp:

1. Đếm số tài khoản **đang** bị khóa (`locked_until` > hiện tại) trong `eshop-sut/backend/database.sqlite`.
2. Đăng nhập **đúng** mật khẩu bằng `lock01@eshop.test`. Kỳ vọng **403** nếu đang bị khóa.
3. `UPDATE users SET login_attempts = 0, locked_until = NULL WHERE login_attempts > 0 OR locked_until IS NOT NULL`.
4. Đếm lại (kỳ vọng 0) và đăng nhập lại. Kỳ vọng **200**.

## Lần chạy chính thức (02/12/2026, máy LAPTOP-N09EAKDO, backend PID 5656)

| Thời điểm | Giữa | Tài khoản đang khóa | Login `lock01` trước | Số dòng reset | Login sau | Ảnh |
|---|---|---|---|---|---|---|
| 00:39:02 | Load → Stress | **0** | **200** | **9** | 200 | [Reset_01_before_Stress.png](../evidence/screenshots/Reset_01_before_Stress.png) |
| 00:46:12 | Stress → Spike | **8** | **403** | **10** | **200** | [Reset_02_before_Spike.png](../evidence/screenshots/Reset_02_before_Spike.png) |

**Giải thích lần reset thứ nhất (0 tài khoản khóa nhưng 9 dòng được reset):**
- Load kết thúc lúc 00:36:27. Lần reset chạy lúc 00:39:02, tức hơn 150 giây sau lần thử sai cuối của probe, nên các khóa 180 giây đã **tự hết hạn**. Vì vậy `lock01` đăng nhập được 200.
- Tuy vậy, **9 tài khoản vẫn còn `login_attempts` > 0**. Với bug "+2 mỗi lần sai", tài khoản có `login_attempts = 2` sẽ bị **khóa ngay ở lần sai đầu tiên** của kịch bản sau.
- Reset đưa bộ đếm về 0 để Stress bắt đầu từ trạng thái giống Load.
- Đây là một phát hiện phụ: hết thời gian khóa **không** xóa bộ đếm. Chỉ đăng nhập đúng mới xóa (`server.js`, nhánh đăng nhập thành công).

**Lần reset thứ hai** là trường hợp đầy đủ:
- Stress kết thúc lúc 00:44:48, chỉ khoảng 1,5 phút trước khi reset, nên 8/10 tài khoản probe **đang bị khóa**. `lock01` trả 403.
- Sau reset: còn 0 tài khoản khóa, `lock01` trả 200.

Sau Spike không reset, vì Soak (Bước 8) sẽ restart backend.
