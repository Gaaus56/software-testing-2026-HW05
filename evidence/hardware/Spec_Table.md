# Hardware report và môi trường chạy

Tất cả kịch bản (Load, Stress, Spike, Soak) chạy trên **một máy**. Backend EShop và JMeter chạy chung máy này.

- Nguồn số liệu: lệnh `Get-CimInstance` (Win32_ComputerSystem, Win32_Processor, Win32_PhysicalMemory, Win32_OperatingSystem), `Get-PhysicalDisk`, `powercfg` (lấy ngày 30/11/2026).
- Đối chiếu với `dxdiag.txt` và ảnh `dxdiag_system.png` do sinh viên tự chụp trong thư mục này.

## Phần cứng

| Thành phần | Giá trị |
|---|---|
| Hostname | **LAPTOP-N09EAKDO** (khớp các bài HW02, HW04) |
| Máy | ASUSTeK ASUS TUF Gaming F15 FX507VV, BIOS FX507VV.332 |
| CPU | Intel Core i7-13620H (13th Gen), 10 nhân (6P + 4E) / 16 luồng |
| RAM | 16 GB DDR5 4800 MHz (Windows nhận 15,6 GB); lúc đo còn trống khoảng 4,2 GB |
| Ổ đĩa | NVMe SSD WD PC SN560 1 TB (chứa file SQLite `database.sqlite`) |
| GPU | NVIDIA GeForce RTX 4060 Laptop + Intel UHD (không ảnh hưởng bài test) |
| Chế độ nguồn | Power plan "Performance", **cắm sạc khi chạy** |

## Đối chiếu với dxdiag (sinh viên tự chạy lúc 17:16:12 30/11/2026)

Ảnh: [`dxdiag_system.png`](dxdiag_system.png), có đồng hồ hệ thống. Toàn văn: [`dxdiag.txt`](dxdiag.txt).

| Trường dxdiag | Giá trị | Khớp bảng trên |
|---|---|---|
| Machine name | LAPTOP-N09EAKDO | ✔ |
| Operating System | Windows 11 Home Single Language 64-bit (10.0, Build 26300) | ✔ |
| System Manufacturer / Model | ASUSTeK COMPUTER INC. / ASUS TUF Gaming F15 FX507VV_FX507VV | ✔ |
| BIOS | FX507VV.332 (UEFI) | ✔ |
| Processor | 13th Gen Intel Core i7-13620H (16 CPUs), ~2.4GHz | ✔ (16 CPUs = 16 luồng logic) |
| Memory / Available OS Memory | 16384MB RAM / 16010MB RAM | ✔ |
| Page File | 17855MB used, 12490MB available | Lúc chụp |
| DirectX / DxDiag | DirectX 12 / 10.00.26100.10068 | — |

## Phần mềm

| Thành phần | Phiên bản |
|---|---|
| OS | Windows 11 Home Single Language 64-bit, 10.0.26300 |
| SUT | EShop commit `85af3ba` (15/05/2026), chỉ chạy backend `node server.js` cổng 3000 |
| Node.js | v22.23.2 (Express 5.2.1, sqlite3 6.0.1) |
| JMeter | Apache JMeter 5.6.3, chạy CLI mode (`-n`) cho lần chính thức, heap mặc định 1 GB |
| Java | JDK 25.0.2 |
| Resource monitor | Windows Task Manager, tab Details, lọc tiến trình `node.exe` (backend) và `java.exe` (JMeter) |

## Giới hạn của môi trường (ghi vào report)

1. **JMeter và backend chung máy**, nên tranh CPU/RAM của nhau. Ở mức tải cao, một phần độ trễ đo được có thể do chính JMeter. Để giảm ảnh hưởng: chạy CLI mode, không mở listener nặng khi chạy, đóng trình duyệt và các ứng dụng khác.
2. Code JavaScript của backend chạy trên **một luồng** (event loop). Truy vấn SQLite chạy trên thread pool của libuv (mặc định 4 luồng). Vì vậy `node.exe` thường không vượt quá khoảng 1–2 nhân, dù máy có 16 luồng. Khi đọc % CPU trong Task Manager (tính trên 16 luồng), khoảng 6–7% đã tương đương 1 nhân bão hòa.
3. Gọi qua `localhost`, không có độ trễ mạng thật. Kết quả lạc quan hơn môi trường triển khai thật.
4. RAM trống trước khi chạy chỉ khoảng 4 GB. Phải đóng ứng dụng không cần thiết để tránh swap làm sai số liệu.
