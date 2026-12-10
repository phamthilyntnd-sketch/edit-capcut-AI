# Bộ cài TỰ ĐỘNG skill edit-capcut-AI cho máy mới (Windows 10/11, PowerShell 5.1+).
# Nhân sự chỉ cần chạy 1 lệnh (xem README) — script tự tải và cài mọi thứ theo cai-dat\lien-ket.json:
#   Git, Python, Node.js, ffmpeg, Chrome (nếu thiếu, qua winget) · skill từ GitHub · thư viện Python · capcut-cli
#   · mô hình tách người u2net · mô hình nghe tiếng Việt Whisper · bộ tiếng nhấn · kiểm máy.
# Chạy lại bất cứ lúc nào để CẬP NHẬT skill (git pull) — không mất cấu hình máy (may.json).
# Tham số: -KiemTra  = chỉ kiểm, không cài gì.   -ThuMuc <đường dẫn> = nơi đặt skill (mặc định ~\.claude\skills\edit-capcut-ai)
param([switch]$KiemTra, [string]$ThuMuc = "")

$ErrorActionPreference = "Stop"
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
function Buoc($t) { Write-Host ""; Write-Host "== $t" -ForegroundColor Cyan }
function Ok($t) { Write-Host "   [OK] $t" -ForegroundColor Green }
function Canh($t) { Write-Host "   [!] $t" -ForegroundColor Yellow }
function CoLenh($n) { return [bool](Get-Command $n -ErrorAction SilentlyContinue) }
function LamMoiPath {
    $env:Path = [Environment]::GetEnvironmentVariable("Path", "Machine") + ";" + [Environment]::GetEnvironmentVariable("Path", "User")
}

# --- danh sách link: lấy từ bản đi kèm (nếu chạy từ repo đã tải) hoặc mặc định
$LK = $null
$lkFile = Join-Path $PSScriptRoot "lien-ket.json"
if ($PSScriptRoot -and (Test-Path $lkFile)) { $LK = Get-Content $lkFile -Raw -Encoding UTF8 | ConvertFrom-Json }
$REPO = if ($LK) { $LK.skill_repo } else { "https://github.com/phamthilyntnd-sketch/edit-capcut-AI.git" }
$U2NET_URL = if ($LK) { $LK.mo_hinh.u2net_human_seg.url } else { "https://github.com/danielgatis/rembg/releases/download/v0.0.0/u2net_human_seg.onnx" }
if (-not $ThuMuc) { $ThuMuc = Join-Path $env:USERPROFILE ".claude\skills\edit-capcut-ai" }

function CaiWinget($id, $ten) {
    if ($KiemTra) { Canh "Thiếu $ten (chế độ kiểm: không cài)"; return }
    if (-not (CoLenh winget)) { throw "Máy không có winget (App Installer). Cài 'App Installer' từ Microsoft Store rồi chạy lại." }
    Write-Host "   Đang cài $ten ($id)..."
    winget install -e --id $id --silent --accept-package-agreements --accept-source-agreements | Out-Host
    LamMoiPath
}

Buoc "1. Phần mềm nền"
# Claude (app desktop có tab Code) hoặc Claude Code dòng lệnh — skill chạy trong đó
$coClaude = (CoLenh claude) -or [bool](Get-AppxPackage -Name "*Claude*" -ErrorAction SilentlyContinue) -or (Test-Path "$env:LOCALAPPDATA\AnthropicClaude")
if ($coClaude) { Ok "Claude (desktop / Claude Code)" } else {
    $claudeId = if ($LK -and $LK.winget.claude) { $LK.winget.claude } else { "Anthropic.Claude" }
    CaiWinget $claudeId "Claude desktop (có tab Code)"
    if (-not $KiemTra) { Canh "Mở app Claude, đăng nhập tài khoản công ty, rồi vào tab Code" }
}
if (CoLenh git) { Ok "Git" } else { CaiWinget "Git.Git" "Git" }
# Python THẬT: bỏ qua lối tắt "python" của Microsoft Store (WindowsApps) — nó không chạy được, chỉ mở Store.
function TimPython {
    $ds = @("py", "python", (Join-Path $env:LOCALAPPDATA "Programs\Python\Python312\python.exe"),
            (Join-Path $env:ProgramFiles "Python312\python.exe"))
    foreach ($c in $ds) {
        $g = Get-Command $c -ErrorAction SilentlyContinue
        if (-not $g -or $g.Source -like "*WindowsApps*") { continue }
        try { $v = if ($c -eq "py") { & py -3 -c "import sys;print(sys.version_info[0])" 2>$null } else { & $g.Source -c "import sys;print(sys.version_info[0])" 2>$null } } catch { $v = $null }
        if ("$v".Trim() -eq "3") { if ($c -eq "py") { return "py" } else { return $g.Source } }
    }
    return $null
}
$py = TimPython
if ($py) { Ok "Python ($py)" } else {
    CaiWinget "Python.Python.3.12" "Python 3.12"; LamMoiPath; $py = TimPython
    if ($py) { Ok "Python ($py)" } else { throw "Đã cài Python nhưng chưa dùng được. Đóng cửa sổ này, mở lại rồi chạy lại bộ cài." }
}
if (CoLenh node) { Ok "Node.js" } else { CaiWinget "OpenJS.NodeJS.LTS" "Node.js" }
if (CoLenh ffmpeg) { Ok "ffmpeg" } else { CaiWinget "Gyan.FFmpeg" "ffmpeg" }
$coChrome = (Test-Path "$env:ProgramFiles\Google\Chrome\Application\chrome.exe") -or (Test-Path "${env:ProgramFiles(x86)}\Microsoft\Edge\Application\msedge.exe") -or (Test-Path "$env:LOCALAPPDATA\Google\Chrome\Application\chrome.exe")
if ($coChrome) { Ok "Chrome/Edge" } else { CaiWinget "Google.Chrome" "Google Chrome" }
$capcutDrafts = Join-Path $env:LOCALAPPDATA "CapCut\User Data\Projects\com.lveditor.draft"
if (Test-Path $capcutDrafts) { Ok "CapCut desktop" } elseif ($KiemTra) { Canh "Chưa có CapCut desktop" } else {
    CaiWinget "ByteDance.CapCut" "CapCut desktop"
    # mở CapCut 1 lần để nó tạo thư mục project (không tự tắt — người dùng tự đóng)
    $ccApp = Get-StartApps | Where-Object { $_.Name -eq "CapCut" } | Select-Object -First 1
    if ($ccApp) { Start-Process "explorer.exe" "shell:AppsFolder\$($ccApp.AppID)" }
    Write-Host "   Đang chờ CapCut mở lần đầu (tối đa 2 phút)..."
    for ($i = 0; $i -lt 60 -and -not (Test-Path $capcutDrafts); $i++) { Start-Sleep 2 }
    if (Test-Path $capcutDrafts) { Ok "CapCut desktop (đã mở lần đầu — đăng nhập/đóng tuỳ bạn)" }
    else { Canh "CapCut chưa tạo thư mục project: mở CapCut, tạo 1 project trống, đóng, rồi chạy lại bộ cài"; Start-Process "https://www.capcut.com/download" }
}

Buoc "2. Skill từ GitHub -> $ThuMuc"
if ($KiemTra) {
    if (Test-Path (Join-Path $ThuMuc "SKILL.md")) { Ok "Đã có skill" } else { Canh "Chưa có skill" }
} elseif (Test-Path (Join-Path $ThuMuc ".git")) {
    git -C $ThuMuc pull --ff-only | Out-Host; Ok "Đã cập nhật bản mới nhất"
} else {
    New-Item -ItemType Directory -Force (Split-Path $ThuMuc) | Out-Null
    Write-Host "   (repo riêng tư: nếu hiện cửa sổ đăng nhập GitHub, đăng nhập bằng tài khoản đã được mời vào repo)"
    git clone $REPO $ThuMuc | Out-Host; Ok "Đã tải skill"
}
if (-not (Test-Path (Join-Path $ThuMuc "SKILL.md"))) { if ($KiemTra) { exit 1 } else { throw "Không tải được skill" } }

Buoc "3. Thư viện Python (môi trường riêng .venv)"
$venvPy = Join-Path $ThuMuc ".venv\Scripts\python.exe"
if (-not $KiemTra) {
    if (-not (Test-Path $venvPy)) {
        if ($py -eq "py") { & py -3 -m venv (Join-Path $ThuMuc ".venv") } else { & $py -m venv (Join-Path $ThuMuc ".venv") }
    }
    if (-not (Test-Path $venvPy)) { throw "Không tạo được môi trường Python (.venv). Chụp màn hình gửi quản lý." }
    & $venvPy -m pip install --upgrade pip -q
    & $venvPy -m pip install -r (Join-Path $ThuMuc "requirements.txt") -q
}
if (Test-Path $venvPy) { Ok "Python của skill: $venvPy" } else { Canh "Chưa có .venv" }

Buoc "4. capcut-cli"
if (CoLenh capcut) { Ok "capcut-cli" } elseif (-not $KiemTra) { npm i -g capcut-cli | Out-Host; LamMoiPath; Ok "Đã cài capcut-cli" } else { Canh "Thiếu capcut-cli" }

Buoc "5. Mô hình (tải sẵn)"
$models = Join-Path $ThuMuc "models"
$u2 = Join-Path $models "u2net_human_seg.onnx"
if (Test-Path $u2) { Ok "u2net_human_seg.onnx" } elseif (-not $KiemTra) {
    New-Item -ItemType Directory -Force $models | Out-Null
    Write-Host "   Đang tải mô hình tách người (~170 MB)..."
    $ProgressPreference = "SilentlyContinue"
    Invoke-WebRequest -Uri $U2NET_URL -OutFile $u2 -UseBasicParsing
    Ok "Đã tải u2net_human_seg.onnx"
} else { Canh "Thiếu u2net_human_seg.onnx" }
# may.json: ghi đường dẫn mô hình (giữ các khoá người dùng đã sửa)
$mayFile = Join-Path $ThuMuc "may.json"
$may = @{}
if (Test-Path $mayFile) { (Get-Content $mayFile -Raw -Encoding UTF8 | ConvertFrom-Json).PSObject.Properties | ForEach-Object { $may[$_.Name] = $_.Value } }
if ((Test-Path $u2) -and -not $may["u2net"]) { $may["u2net"] = $u2 }
if (-not $KiemTra) { ($may | ConvertTo-Json) | Set-Content -Path $mayFile -Encoding UTF8 }
if ((Test-Path $venvPy) -and -not $KiemTra) {
    Write-Host "   Đang tải mô hình nghe tiếng Việt Whisper large-v3-turbo (~1,6 GB, chỉ lần đầu)..."
    & $venvPy -c "from faster_whisper import WhisperModel; WhisperModel('large-v3-turbo', device='cpu', compute_type='int8'); print('   [OK] Whisper large-v3-turbo')"
}

Buoc "6. Bộ tiếng nhấn + kiểm máy"
if (Test-Path $venvPy) {
    if (-not $KiemTra) { & $venvPy -I (Join-Path $ThuMuc "scripts\tao_sfx.py") }
    & $venvPy -I (Join-Path $ThuMuc "scripts\kiem_may.py")
    $kq = $LASTEXITCODE
} else { $kq = 1 }
Buoc "6b. Mike (/edit-video-mike-2) - tuỳ chọn, bản quyền riêng của bạn"
# edit-capcut-ai GỌI Mike khi có (chế độ Mike: điểm nhấn / mượn nhịp cắt / trọn video -> CapCut). Mike KHÔNG đi kèm skill:
# giấy phép Mike là 1 người dùng, cấm chia sẻ file. Mỗi máy cài từ file ZIP Mike của chính người dùng máy đó.
$mikeDir = Join-Path $env:USERPROFILE ".claude\skills\edit-video-mike-2"
if (Test-Path (Join-Path $mikeDir "SKILL.md")) {
    Ok "Đã có Mike"
    if (-not $KiemTra) { & py -3 (Join-Path $mikeDir "scripts\setup.py") | Out-Host }
} elseif ($KiemTra) { Canh "Chưa có Mike (tuỳ chọn: skill vẫn chạy, chỉ không có chế độ Mike)" }
else {
    Write-Host "   Mike KHÔNG đi kèm skill (giấy phép Mike: 1 người dùng). Đã mua Mike thì chọn file ZIP Mike của bạn; không có thì bấm Cancel."
    Add-Type -AssemblyName System.Windows.Forms
    $dlg = New-Object System.Windows.Forms.OpenFileDialog
    $dlg.Filter = "ZIP Mike (*.zip)|*.zip"; $dlg.Title = "Chọn file ZIP edit-video-mike-2 bạn đã mua"
    if ($dlg.ShowDialog() -eq "OK") {
        $tmp = Join-Path $env:TEMP ("mike-" + [guid]::NewGuid())
        Expand-Archive $dlg.FileName $tmp -Force
        $sk = Get-ChildItem $tmp -Recurse -Filter SKILL.md | Where-Object { (Get-Content $_.FullName -TotalCount 3) -match "edit-video-mike-2" } | Select-Object -First 1
        if ($sk) {
            New-Item -ItemType Directory -Force (Split-Path $mikeDir) | Out-Null
            Move-Item $sk.DirectoryName $mikeDir
            Ok "Đã cài Mike"
            & py -3 (Join-Path $mikeDir "scripts\setup.py") | Out-Host
        } else { Canh "File ZIP này không phải Mike" }
        Remove-Item $tmp -Recurse -Force -ErrorAction SilentlyContinue
    } else { Canh "Bỏ qua Mike: skill vẫn chạy, chỉ không có chế độ Mike" }
}

Buoc "7. Lối tắt cập nhật trên Desktop"
$cmdFile = Join-Path $ThuMuc "cai-dat\CAI-DAT.cmd"
if (-not $KiemTra -and (Test-Path $cmdFile)) {
    try {
        $lnk = Join-Path ([Environment]::GetFolderPath("Desktop")) "Cap nhat skill edit-capcut-AI.lnk"
        $ws = New-Object -ComObject WScript.Shell
        $sc = $ws.CreateShortcut($lnk); $sc.TargetPath = $cmdFile; $sc.WorkingDirectory = $ThuMuc; $sc.Save()
        Ok "Desktop: 'Cap nhat skill edit-capcut-AI' (bấm đúp khi có bản mới)"
    } catch { Canh "Không tạo được lối tắt (không ảnh hưởng)" }
    # TỰ CẬP NHẬT: mỗi lần đăng nhập Windows + mỗi 2 giờ, máy tự kéo bản skill mới nhất từ GitHub (im lặng, không cần bấm)
    try {
        $git = (Get-Command git -ErrorAction Stop).Source
        $act = New-ScheduledTaskAction -Execute $git -Argument "-C `"$ThuMuc`" pull --ff-only -q"
        $trg = @((New-ScheduledTaskTrigger -AtLogOn -User $env:USERNAME),
                 (New-ScheduledTaskTrigger -Once -At (Get-Date) -RepetitionInterval (New-TimeSpan -Hours 2)))
        $set = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable -Hidden
        Register-ScheduledTask -TaskName "Cap nhat skill edit-capcut-AI" -Action $act -Trigger $trg -Settings $set -Force | Out-Null
        Ok "Tự cập nhật skill: khi mở máy + mỗi 2 giờ (Task Scheduler: 'Cap nhat skill edit-capcut-AI')"
    } catch { Canh "Không đặt được tự cập nhật (vẫn cập nhật bằng lối tắt Desktop)" }
}

Buoc "8. Chuẩn bị EDIT THỬ"
$lam = Join-Path ([Environment]::GetFolderPath("MyDocuments")) "Edit-CapCut-AI"
$thu = Join-Path $lam "footage\video-thu"
$cau = "Dựng video trong thư mục `"$thu`" cho thương hiệu santav thành project CapCut. Đây là video edit thử."
if (-not $KiemTra) {
    New-Item -ItemType Directory -Force $thu | Out-Null
    $hd = @"
EDIT THỬ VIDEO ĐẦU TIÊN — 3 bước
=================================
1. Chép vào thư mục footage\video-thu (ngay cạnh file này):
   - 1 clip người nói (quay dọc, nói hết kịch bản)
   - vài clip cảnh trám sản phẩm (mỗi clip từ 5 giây)
2. Mở app AI (Claude) -> tab Code -> chọn thư mục làm việc:
   $lam
3. Dán câu dưới (đã chép sẵn vào bộ nhớ, chỉ cần Ctrl+V) rồi Enter:

   $cau

AI hỏi những gì còn thiếu 1 lần, rồi tự dựng tới xong. Khi AI nhắc "đóng CapCut" thì tắt hẳn CapCut.
Khách khác: đổi "santav" thành tên hồ sơ thương hiệu của khách.
"@
    Set-Content -Path (Join-Path $lam "BAT-DAU-EDIT-THU.txt") -Value $hd -Encoding UTF8
    try { Set-Clipboard -Value $cau } catch {}
    Ok "Thư mục làm việc: $lam (bỏ footage vào footage\video-thu)"
    # Lớp bảo đảm thứ 2: skill cũng nằm TRONG thư mục làm việc (.claude\skills) — mở thư mục này trong tab Code là
    # có skill, kể cả khi máy đọc skill cá nhân ở chỗ khác (tên máy/người dùng khác nhau, OneDrive, hồ sơ Windows lạ).
    $projSkills = Join-Path $lam ".claude\skills"
    $lienKet = Join-Path $projSkills "edit-capcut-ai"
    New-Item -ItemType Directory -Force $projSkills | Out-Null
    if (-not (Test-Path (Join-Path $lienKet "SKILL.md"))) {
        if (Test-Path $lienKet) { Remove-Item $lienKet -Force -Recurse -ErrorAction SilentlyContinue }
        cmd /c mklink /J "$lienKet" "$ThuMuc" | Out-Null
    }
    if (Test-Path (Join-Path $lienKet "SKILL.md")) { Ok "Skill trong thư mục làm việc: $lienKet" }
    else { Canh "Không tạo được liên kết skill trong thư mục làm việc (vẫn dùng skill cá nhân)" }
}

Buoc "9. Kiểm skill hiện được"
$skillMd = Join-Path $ThuMuc "SKILL.md"
$dauFile = if (Test-Path $skillMd) { (Get-Content $skillMd -TotalCount 3 -Encoding UTF8) -join " " } else { "" }
Write-Host "   Tài khoản Windows : $env:USERNAME"
Write-Host "   Skill cá nhân     : $ThuMuc"
if ($dauFile -match "name:\s*edit-capcut-ai") { Ok "SKILL.md đúng chuẩn (name: edit-capcut-ai)" } else { Canh "THIẾU hoặc hỏng SKILL.md ở $ThuMuc"; $kq = 1 }
$chuan = Join-Path $env:USERPROFILE ".claude\skills\edit-capcut-ai"
if ($ThuMuc -ne $chuan -and -not (Test-Path (Join-Path $chuan "SKILL.md"))) {
    Canh "Skill không nằm ở chỗ app AI tự tìm ($chuan) -> tạo liên kết"
    if (-not $KiemTra) { New-Item -ItemType Directory -Force (Split-Path $chuan) | Out-Null; cmd /c mklink /J "$chuan" "$ThuMuc" | Out-Null }
}
if ($env:CLAUDE_CONFIG_DIR) {   # máy đặt thư mục cấu hình riêng cho app AI -> skill cũng phải nằm ở đó
    $cfgSk = Join-Path $env:CLAUDE_CONFIG_DIR "skills\edit-capcut-ai"
    if (-not (Test-Path (Join-Path $cfgSk "SKILL.md")) -and -not $KiemTra) {
        New-Item -ItemType Directory -Force (Split-Path $cfgSk) | Out-Null; cmd /c mklink /J "$cfgSk" "$ThuMuc" | Out-Null
    }
    Ok "Máy dùng CLAUDE_CONFIG_DIR: $env:CLAUDE_CONFIG_DIR (đã đặt skill vào đó)"
}
# Skill phụ đi kèm: /video-text-design-2026 (thiết kế chữ 2026) = thư mục skill-chu-2026 trong skill này (tự cập nhật cùng)
$chuSrc = Join-Path $ThuMuc "skill-chu-2026"
$chuDst = Join-Path $env:USERPROFILE ".claude\skills\video-text-design-2026"
if ((Test-Path (Join-Path $chuSrc "SKILL.md")) -and -not (Test-Path (Join-Path $chuDst "SKILL.md"))) {
    if (-not $KiemTra) { cmd /c mklink /J "$chuDst" "$chuSrc" | Out-Null }
}
if (Test-Path (Join-Path $chuDst "SKILL.md")) { Ok "Có skill thiết kế chữ /video-text-design-2026" } else { Canh "Chưa có /video-text-design-2026 (chạy lại bộ cài)" }

Write-Host ""
if ($kq -eq 0) {
    Write-Host "XONG. TẮT HẲN app AI (Claude): chuột phải biểu tượng cạnh đồng hồ -> Quit, rồi mở lại." -ForegroundColor Green
    Write-Host "Vào tab Code -> TẠO PHIÊN MỚI chạy trên MÁY NÀY (không chọn đám mây) -> chọn thư mục $lam -> gõ /edit-capcut-ai" -ForegroundColor Green
    Write-Host "EDIT THỬ: bỏ footage vào $thu, mở app AI -> tab Code -> chọn thư mục $lam, dán câu (đã chép sẵn, Ctrl+V):" -ForegroundColor Green
    Write-Host "   $cau" -ForegroundColor Green
    if (-not $KiemTra) {
        Start-Process "explorer.exe" "`"$lam`""
        Start-Process "notepad.exe" "`"$(Join-Path $lam 'BAT-DAU-EDIT-THU.txt')`""
        $claudeApp = Get-StartApps | Where-Object { $_.Name -eq "Claude" } | Select-Object -First 1
        if ($claudeApp) { Start-Process "explorer.exe" "shell:AppsFolder\$($claudeApp.AppID)" }
    }
} else {
    Write-Host "Còn thiếu mục bắt buộc ở trên — sửa theo gợi ý rồi chạy lại bộ cài." -ForegroundColor Yellow
}
exit $kq
