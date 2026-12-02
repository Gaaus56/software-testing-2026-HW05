"""Phân tích file .jtl (CSV) của JMeter thành bảng Markdown. Chỉ dùng thư viện chuẩn.

Cách chạy:
  python -I scripts/analyze_jtl.py results/Load/23120017_Load_20261130.jtl --window 60 > docs/results/Load_stats.md

- Bỏ mẫu có label bắt đầu bằng "SETUP" (đăng ký tài khoản, tạo mã perf), giống bộ lọc của HTML dashboard.
- Phân vị tính theo nearest-rank: giá trị thứ ceil(p × n) trong danh sách elapsed đã sắp xếp.
  Aggregate Report (GUI) của JMeter tính trên toàn bộ mẫu: khớp script ±1 ms. HTML dashboard thì tính phân vị chỉ trên
  20.000 mẫu CUỐI (jmeter.reportgenerator.statistic_window = 20000), nên lệch lớn khi lần chạy có > 20.000 mẫu
  (Stress, Soak). Dùng script này để trích "giá trị đúng" ở Task 2.
- RPS = số mẫu / (thời điểm kết thúc mẫu cuối − thời điểm bắt đầu mẫu đầu), tính trên mẫu đã lọc.
- Nếu có file backend_resources.csv cùng thư mục (do run.ps1 ghi), in thêm bảng RAM/CPU của tiến trình backend.
"""
import argparse
import csv
import math
import sys
from collections import Counter, OrderedDict, defaultdict
from datetime import datetime
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")


def pct(sorted_vals, p):
    if not sorted_vals:
        return 0
    return sorted_vals[max(0, math.ceil(p * len(sorted_vals)) - 1)]


def stats(vals):
    v = sorted(vals)
    n = len(v)
    return n, (sum(v) / n if n else 0), (v[0] if n else 0), pct(v, .5), pct(v, .9), pct(v, .95), pct(v, .99), (v[-1] if n else 0)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("jtl")
    ap.add_argument("--window", type=int, default=60, help="độ dài cửa sổ timeline (giây)")
    a = ap.parse_args()

    rows = [r for r in csv.DictReader(open(a.jtl, encoding="utf-8")) if not r["label"].startswith("SETUP")]
    if not rows:
        sys.exit("Không có mẫu nào sau khi lọc SETUP")
    t_start = min(int(r["timeStamp"]) for r in rows)
    t_end = max(int(r["timeStamp"]) + int(r["elapsed"]) for r in rows)
    dur = (t_end - t_start) / 1000
    fmt = lambda ms: datetime.fromtimestamp(ms / 1000).strftime("%Y-%m-%d %H:%M:%S")

    print(f"Nguồn: `{Path(a.jtl).as_posix()}` — {len(rows):,} mẫu (đã bỏ SETUP), "
          f"từ {fmt(t_start)} đến {fmt(t_end)} ({dur:.0f} s)\n")

    # 1. Theo label
    by = OrderedDict()
    for r in sorted(rows, key=lambda r: r["label"]):
        by.setdefault(r["label"], []).append(r)
    print("| Label | Mẫu | Lỗi | Lỗi % | Avg | Min | p50 | p90 | p95 | p99 | Max | RPS |")
    print("|---|---|---|---|---|---|---|---|---|---|---|---|")
    for label, rs in list(by.items()) + [("**TOTAL**", rows)]:
        n, avg, mn, p50, p90, p95, p99, mx = stats([int(r["elapsed"]) for r in rs])
        err = sum(r["success"] != "true" for r in rs)
        print(f"| {label} | {n:,} | {err} | {100 * err / n:.2f}% | {avg:.1f} | {mn} | {p50} | {p90} | {p95} | {p99} | {mx} | {n / dur:.1f} |")
    print("\nĐơn vị thời gian: ms (cột `elapsed` của .jtl).\n")

    # 2. Timeline
    win = defaultdict(list)
    thr = Counter()
    errw = Counter()
    for r in rows:
        k = (int(r["timeStamp"]) - t_start) // (a.window * 1000)
        win[k].append(int(r["elapsed"]))
        thr[k] = max(thr[k], int(r["allThreads"]))
        errw[k] += r["success"] != "true"
    print(f"Timeline (cửa sổ {a.window} s; `Thread` = allThreads lớn nhất trong cửa sổ, gồm 2 thread Lockout probe):\n")
    print("| Từ giây | Thread | Mẫu | RPS | p50 | p95 | p99 | Max | Lỗi |")
    print("|---|---|---|---|---|---|---|---|---|")
    for k in sorted(win):
        n, avg, mn, p50, p90, p95, p99, mx = stats(win[k])
        span = min(a.window, dur - k * a.window)
        print(f"| {k * a.window} | {thr[k]} | {n:,} | {n / max(span, 1):.1f} | {p50} | {p95} | {p99} | {mx} | {errw[k]} |")

    # 3. Lỗi
    errs = Counter((r["label"], r["responseCode"], r["failureMessage"][:100]) for r in rows if r["success"] != "true")
    print("\nLỗi theo label / mã phản hồi:\n")
    if errs:
        print("| Label | Mã | Thông báo | Số lần |\n|---|---|---|---|")
        for (lb, code, msg), c in errs.most_common():
            print(f"| {lb} | {code} | {msg} | {c} |")
    else:
        print("Không có mẫu lỗi.")

    # 4. Mã phản hồi (để thấy các nhánh 400/401/403/404 được assertion chấp nhận)
    codes = Counter((r["label"], r["responseCode"]) for r in rows)
    print("\nPhân bố mã phản hồi:\n\n| Label | Mã | Số lần |\n|---|---|---|")
    for (lb, code), c in sorted(codes.items()):
        print(f"| {lb} | {code} | {c:,} |")

    # 5. Tài nguyên backend
    res = Path(a.jtl).with_name("backend_resources.csv")
    if res.exists():
        rr = list(csv.DictReader(open(res, encoding="utf-8")))
        ws = [float(r["working_set_mb"]) for r in rr]
        pv = [float(r["private_mb"]) for r in rr]
        cpu = [float(r["cpu_percent_one_core"]) for r in rr if r["cpu_percent_one_core"]]
        print(f"\nTài nguyên tiến trình backend (`{res.name}`, {len(rr)} lần đo):\n")
        print("| Chỉ số | Đầu | Cuối | Max | Trung bình |\n|---|---|---|---|---|")
        print(f"| Working set (MB) | {ws[0]:.1f} | {ws[-1]:.1f} | {max(ws):.1f} | {sum(ws) / len(ws):.1f} |")
        print(f"| Private bytes (MB) | {pv[0]:.1f} | {pv[-1]:.1f} | {max(pv):.1f} | {sum(pv) / len(pv):.1f} |")
        if cpu:
            print(f"| CPU (% của 1 nhân) | {cpu[0]:.0f} | {cpu[-1]:.0f} | {max(cpu):.0f} | {sum(cpu) / len(cpu):.0f} |")


if __name__ == "__main__":
    main()
