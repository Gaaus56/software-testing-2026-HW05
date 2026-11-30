<#
Chạy CHÍNH THỨC một kịch bản JMeter của HW05 (CLI mode) và sinh HTML dashboard.

  .\scripts\run.ps1 -Scenario Load      # Load | Stress | Spike | Soak
  .\scripts\run.ps1 -Scenario Load -Force   # ghi đè kết quả cũ của kịch bản đó
  .\scripts\run.ps1 -Scenario Load -Trial   # chạy thử rút gọn vào results-trial\ (không phải bằng chứng nộp)

Yêu cầu: backend EShop đang chạy ở cổng 3000 (cd eshop-sut\backend; node server.js).
Kết quả:  results\<Scenario>\<tên plan>.jtl   (file raw đầy đủ, kể cả mẫu SETUP)
          results\<Scenario>\html\index.html (dashboard, đã lọc bỏ SETUP)
          results\<Scenario>\jmeter.log      (log công cụ, không commit)
#>
param(
    [Parameter(Mandatory = $true)][ValidateSet('Load', 'Stress', 'Spike', 'Soak')][string]$Scenario,
    [switch]$Force,
    [switch]$Trial
)
$ErrorActionPreference = 'Stop'
$Repo = Split-Path $PSScriptRoot -Parent

# 1. Tìm JMeter và test plan
$JMeter = if ($env:JMETER_HOME) { Join-Path $env:JMETER_HOME 'bin\jmeter.bat' } else { 'D:\DevTools\apache-jmeter-5.6.3\bin\jmeter.bat' }
if (-not (Test-Path $JMeter)) { throw "Không thấy JMeter tại $JMeter" }
$plan = Get-ChildItem (Join-Path $Repo "plans\23120017_${Scenario}_*.jmx") -ErrorAction SilentlyContinue | Sort-Object Name | Select-Object -Last 1
if (-not $plan) { throw "Không thấy plans\23120017_${Scenario}_*.jmx" }

# 2. Thư mục kết quả
$root = if ($Trial) { 'results-trial' } else { 'results' }
$out = Join-Path $Repo "$root\$Scenario"
if (Test-Path $out) {
    if (-not $Force -and -not $Trial) { throw "Đã có $out. Dùng -Force nếu thật sự muốn chạy lại và ghi đè." }
    Remove-Item $out -Recurse -Force
}
New-Item -ItemType Directory -Path $out | Out-Null
$jtl = Join-Path $out ($plan.BaseName + '.jtl')
$html = Join-Path $out 'html'

# 3. Kiểm tra backend và tìm PID của tiến trình backend (để lọc trong Task Manager)
try { Invoke-WebRequest -UseBasicParsing -TimeoutSec 3 'http://localhost:3000/api/categories' | Out-Null }
catch { throw 'Backend chưa chạy ở cổng 3000. Mở terminal khác: cd ..\eshop-sut\backend ; node server.js' }
$backendPid = (Get-NetTCPConnection -LocalPort 3000 -State Listen | Select-Object -First 1).OwningProcess
$proc = Get-Process -Id $backendPid

# 4. Tham số rút gọn khi chạy thử
$extra = @()
if ($Trial) {
    $extra = switch ($Scenario) {
        'Load'   { '-Jthreads=2', '-Jrampup=2', '-Jduration=20' }
        'Stress' { '-Jstep=5', '-Jt1=1', '-Jt2=1', '-Jt3=1', '-Jt4=1', '-Jt5=1', '-Jrampup=1' }
        'Spike'  { '-Jtotal=20', '-Jbase_threads=1', '-Jspike_threads=2', '-Jspike_ramp=1', '-Jspike_at=8', '-Jspike_hold=6' }
        'Soak'   { '-Jthreads=2', '-Jrampup=2', '-Jduration=20' }
    }
}

$start = Get-Date
Write-Host ''
Write-Host '================ HW05 – JMeter run ================' -ForegroundColor Cyan
Write-Host ("Student   : 23120017 – Trần Thanh An")
Write-Host ("Host/User : {0} / {1}" -f $env:COMPUTERNAME, $env:USERNAME)
Write-Host ("Scenario  : {0}{1}" -f $Scenario, $(if ($Trial) { ' (TRIAL – không phải bằng chứng nộp)' } else { '' }))
Write-Host ("Plan      : plans\{0}" -f $plan.Name)
Write-Host ("Backend   : node.exe PID {0}, RAM lúc bắt đầu {1:N0} MB" -f $backendPid, ($proc.WorkingSet64 / 1MB))
Write-Host ("Start     : {0:yyyy-MM-dd HH:mm:ss}" -f $start)
Write-Host ("Output    : {0}" -f $out)
Write-Host '===================================================' -ForegroundColor Cyan
Write-Host ">>> Trong Task Manager (tab Details), gõ $backendPid vào ô tìm kiếm để thấy đúng tiến trình backend." -ForegroundColor Yellow
Write-Host ''

$title = "{0} - run by 23120017 on {1} - {2:yyyy-MM-dd HH:mm}" -f $plan.BaseName, $env:COMPUTERNAME, $start
$jmArgs = @('-n', '-t', $plan.FullName, '-l', $jtl, '-e', '-o', $html, '-j', (Join-Path $out 'jmeter.log'),
    '-q', (Join-Path $PSScriptRoot 'report.properties'), "-Jjmeter.reportgenerator.report_title=$title") + $extra
& $JMeter @jmArgs
$code = $LASTEXITCODE

# 5. Tóm tắt sau khi chạy
$end = Get-Date
$proc.Refresh()
$rows = Import-Csv $jtl
$main = $rows | Where-Object { $_.label -notlike 'SETUP*' }
$err = ($main | Where-Object { $_.success -ne 'true' }).Count
Write-Host ''
Write-Host '================ Kết thúc ================' -ForegroundColor Cyan
Write-Host ("End       : {0:yyyy-MM-dd HH:mm:ss}  (thời gian chạy {1:mm\:ss})" -f $end, ($end - $start))
Write-Host ("Mẫu       : {0} tổng, {1} của workflow + probe (không tính SETUP), lỗi {2}" -f $rows.Count, $main.Count, $err)
Write-Host ("Backend   : RAM lúc kết thúc {0:N0} MB, đỉnh {1:N0} MB" -f ($proc.WorkingSet64 / 1MB), ($proc.PeakWorkingSet64 / 1MB))
Write-Host ("JTL       : {0}" -f $jtl)
Write-Host ("Dashboard : {0}" -f (Join-Path $html 'index.html'))
Write-Host '==========================================' -ForegroundColor Cyan
exit $code
