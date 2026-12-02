<#
Reset trạng thái khóa tài khoản của EShop giữa các lần chạy (đề: "reset it between runs and document the steps").
Không restart backend, nên giữ nguyên tài khoản đã đăng ký, đơn hàng và giỏ hàng trong RAM.

  .\scripts\reset-lockout.ps1

Các bước script in ra (chụp màn hình toàn bộ output làm bằng chứng):
  1. Đếm số tài khoản đang bị khóa trong database.sqlite.
  2. Đăng nhập ĐÚNG mật khẩu bằng tài khoản probe lock01 → kỳ vọng 403 (đang bị khóa).
  3. UPDATE users SET login_attempts = 0, locked_until = NULL.
  4. Đếm lại (kỳ vọng 0) và đăng nhập lại → kỳ vọng 200.
#>
param(
    [string]$Email = 'lock01@eshop.test',
    [string]$Password = 'Lock@1234'
)
$ErrorActionPreference = 'Stop'
$Repo = Split-Path $PSScriptRoot -Parent
$Db = (Resolve-Path (Join-Path $Repo '..\eshop-sut\backend\database.sqlite')).Path

function Invoke-Login {
    $body = @{ email = $Email; password = $Password } | ConvertTo-Json -Compress
    try {
        $r = Invoke-WebRequest -UseBasicParsing -Method Post -Uri 'http://localhost:3000/api/login' -ContentType 'application/json' -Body $body
        return [int]$r.StatusCode
    } catch {
        if ($_.Exception.Response) { return [int]$_.Exception.Response.StatusCode } else { throw }
    }
}

function Invoke-Sql([string]$Mode) {
    $py = @'
import sqlite3, sys
c = sqlite3.connect(sys.argv[1])
if sys.argv[2] == "reset":
    n = c.execute("UPDATE users SET login_attempts = 0, locked_until = NULL WHERE login_attempts > 0 OR locked_until IS NOT NULL").rowcount
    c.commit()
    print(n)
else:
    print(c.execute("SELECT COUNT(*) FROM users WHERE locked_until IS NOT NULL AND locked_until > strftime('%Y-%m-%dT%H:%M:%fZ','now')").fetchone()[0])
'@
    return ($py | python - $Db $Mode).Trim()
}

Write-Host ''
Write-Host '======== Reset khóa tài khoản EShop (HW05) ========' -ForegroundColor Cyan
Write-Host ("Thời điểm : {0:yyyy-MM-dd HH:mm:ss}   Host: {1}" -f (Get-Date), $env:COMPUTERNAME)
Write-Host ("Database  : {0}" -f $Db)
Write-Host ("[1] Tài khoản đang bị khóa         : {0}" -f (Invoke-Sql 'count'))
Write-Host ("[2] Login đúng mật khẩu {0} : HTTP {1}  (403 = đang bị khóa)" -f $Email, (Invoke-Login))
Write-Host ("[3] UPDATE users ... reset          : {0} dòng được reset" -f (Invoke-Sql 'reset'))
Write-Host ("[4] Tài khoản đang bị khóa         : {0}" -f (Invoke-Sql 'count'))
Write-Host ("    Login đúng mật khẩu {0} : HTTP {1}  (200 = đã mở khóa)" -f $Email, (Invoke-Login))
Write-Host '===================================================' -ForegroundColor Cyan
