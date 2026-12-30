#requires -Version 5.1
[CmdletBinding()]
param(
    [Parameter(Mandatory)][string]$WorkRoot,
    [string]$Until = '1836.1.5',
    [string]$InstallRoot = 'D:\SteamLibrary\steamapps\common\Victoria 3',
    [string]$ModRoot = (Join-Path $PSScriptRoot '..\..\..'),
    [switch]$ScriptedTests,
    [string]$TestModRoot,
    [switch]$DebugMode,
    [ValidateRange(1,86400)][int]$TimeoutSeconds = 900,
    [ValidateRange(1,86400)][int]$StallSeconds = 180,
    [switch]$CheckOnly
)
$ErrorActionPreference = 'Stop'
$utf8 = [Text.UTF8Encoding]::new($false)
$hash = 'E7FE351A1428A6FC402C3C3369E682671A3483C76CEBC1969DF50C84E8056A25'

function Get-PlainDirectory([string]$Path) {
    if ($Path -notmatch '^[a-z]:[\\/]') { throw "로컬 절대 경로가 필요합니다. $Path" }
    $item = Get-Item -LiteralPath ([IO.Path]::GetFullPath($Path)) -Force
    if (!$item.PSIsContainer) { throw "폴더가 아닙니다. $Path" }
    for ($d = $item; $null -ne $d; $d = $d.Parent) {
        if ($d.Attributes -band [IO.FileAttributes]::ReparsePoint) { throw "링크 대신 실제 폴더를 지정하세요. $d" }
    }
    return $item.FullName
}

function Assert-Ready {
    $games = @(Get-Process -Name victoria3,victoria3-grain16,victoria3_win_console -ErrorAction SilentlyContinue)
    if ($games.Count) { throw "게임이 실행 중입니다. PID $($games.Id -join ', ')" }
    $available = $memory.AvailablePhysicalMemory
    if ($available -lt 9GB) { throw "가용 메모리 $([math]::Floor($available / 1MB)) MiB, 최소 9216 MiB" }
    foreach ($drive in $drives) {
        if ($drive.AvailableFreeSpace -lt 3GB) { throw "$drive 여유 공간이 3 GiB보다 적습니다." }
    }
    return [math]::Floor($available / 1MB)
}

function Get-LastTick([switch]$AfterExit) {
    foreach ($name in 'dedicated_server.log','dedicated_server.1.log') {
        $file = Join-Path $logs $name
        if (!(Test-Path -LiteralPath $file -PathType Leaf)) { continue }
        if ($AfterExit) {
            $lines = [IO.File]::ReadAllLines($file)
        } else {
            $lines = @(Get-Content -LiteralPath $file -Tail 32 -Encoding UTF8 -ErrorAction SilentlyContinue)
        }
        for ($i = $lines.Count - 1; $i -ge 0; $i--) {
            if ($lines[$i] -match 'Processing Tick: (\d+\.\d+\.\d+(?:\.\d+)?)\s*$') { return $Matches[1] }
        }
    }
}

function Get-ModMount([string]$Path, [string[]]$Lines) {
    $pattern = 'Mounted Data:\s*' + [regex]::Escape($Path.Replace('\','/').TrimEnd('/')) + '/?\s*$'
    foreach ($line in $Lines) {
        if ($line.Replace('\','/') -match $pattern) { return $line }
    }
}

function Get-MountLines {
    Get-ChildItem -LiteralPath $logs -Filter 'debug*.log' -File -ErrorAction SilentlyContinue |
        Select-String -Pattern 'Mounted Data:' -SimpleMatch -Encoding UTF8 -ErrorAction SilentlyContinue |
        Select-Object -ExpandProperty Line
}

# 한 번 만든 실행 폴더 밖의 게임 파일과 플레이셋에는 쓰지 않는다.
$WorkRoot = Get-PlainDirectory $WorkRoot
$InstallRoot = Get-PlainDirectory $InstallRoot
$ModRoot = Get-PlainDirectory $ModRoot
$documents = Join-Path ([Environment]::GetFolderPath('MyDocuments')) 'Paradox Interactive\Victoria 3'
$mods = @([ordered]@{path=$ModRoot})
if ((Get-Content -LiteralPath "$ModRoot\.metadata\metadata.json" -Raw -Encoding UTF8 | ConvertFrom-Json).name -cne 'East Asia Flavor Pack') {
    throw '동아시아 플레이버 팩의 저장소 뿌리를 지정하세요.'
}
if ($TestModRoot) {
    if (!$ScriptedTests) { throw '별도 시험 모드는 -ScriptedTests와 함께 지정하세요.' }
    $TestModRoot = Get-PlainDirectory $TestModRoot
    if ($TestModRoot -eq $ModRoot -or !(Test-Path -LiteralPath "$TestModRoot\.metadata\metadata.json" -PathType Leaf) -or
        !(Get-ChildItem -LiteralPath "$TestModRoot\tools\scripted_tests" -File -Filter '*.txt')) { throw '시험 모드 폴더를 확인하세요.' }
    $mods += [ordered]@{path=$TestModRoot}
}
foreach ($protected in $documents,$InstallRoot,$ModRoot,$TestModRoot) {
    if ($protected -and ($WorkRoot.TrimEnd('\') + '\').StartsWith($protected.TrimEnd('\') + '\', [StringComparison]::OrdinalIgnoreCase)) {
        throw "실행 폴더를 이 경로 밖에 두세요. $protected"
    }
}
$date = [datetime]::ParseExact($Until, 'yyyy.M.d', [Globalization.CultureInfo]::InvariantCulture)
if ($Until -cne $date.ToString('yyyy.M.d', [Globalization.CultureInfo]::InvariantCulture) -or
    $date -le [datetime]::new(1836,1,1) -or $date -gt [datetime]::new(1936,1,1) -or $Until.EndsWith('.2.29')) {
    throw '1836.1.2부터 1936.1.1까지의 날짜를 지정하세요. 앞자리 0과 2월 29일은 제외합니다.'
}
$stock = Join-Path $InstallRoot 'binaries\victoria3.exe'
if ((Get-FileHash -LiteralPath $stock -Algorithm SHA256).Hash -ne $hash) { throw '확인한 1.15.3 원본과 해시가 다릅니다.' }
Add-Type -AssemblyName Microsoft.VisualBasic
$memory = [Microsoft.VisualBasic.Devices.ComputerInfo]::new()
$drives = @($env:SystemDrive,$WorkRoot,$InstallRoot | ForEach-Object { [IO.Path]::GetPathRoot($_).Substring(0,2) } |
    Sort-Object -Unique | ForEach-Object { [IO.DriveInfo]::new($_) })
$lock = [Threading.Mutex]::new($false, 'Local\EAFP_Victoria3Harness')
$held = $false
$links = @()
$copies = @()
$mapped = $null
$proc = $null
try {
    try { $held = $lock.WaitOne(0) } catch [Threading.AbandonedMutexException] { $held = $true }
    if (!$held) { throw '같은 세션에서 하네스가 실행 중입니다.' }
    $free = Assert-Ready
    if ($CheckOnly) {
        [pscustomobject]@{ exe=$stock; work=$WorkRoot; mods=$mods.path; until=$Until; availableMiB=$free; drives=$drives.Name }
        return
    }
    $run = (New-Item -ItemType Directory -Path (Join-Path $WorkRoot ('v3-' + [guid]::NewGuid().ToString('N').Substring(0,12)))).FullName
    Write-Host "실행 폴더 $run"
    $userDir = (New-Item -ItemType Directory -Path "$run\userdir").FullName
    $logs = Join-Path $userDir 'logs'
    $tmp = (New-Item -ItemType Directory -Path "$run\tmp").FullName
    $settings = '{"game":{"autosave":"yearly","save_on_exit":false,"save_to_cloud":false}}'
    $playset = [ordered]@{enabledMods=$mods; disabledDLC=@(); enabledUGC=@()} | ConvertTo-Json -Depth 5
    [IO.File]::WriteAllText("$run\settings-input.json", $settings, $utf8)
    [IO.File]::WriteAllText("$userDir\pdx_settings.json", $settings, $utf8)
    [IO.File]::WriteAllText("$userDir\content_load.json", $playset, $utf8)
    $cli = '-userdir="' + $userDir + '" -nographics -nosounds -handsoff -run_until=' + $Until + ' -no_notifications -no_crash_reporter'
    $exe = $stock
    if ($ScriptedTests) {
        # 시험 XML은 binaries에 생길 수 있다. 이 실행 전용 복사본에서만 시험한다.
        $bin = (New-Item -ItemType Directory -Path "$run\binaries").FullName
        $source = Split-Path -Parent $stock
        $files = @(Get-ChildItem -LiteralPath $source -File -Filter '*.dll') + @(Get-Item -LiteralPath $stock,"$stock.manifest","$source\checksum.txt")
        foreach ($file in $files) {
            $copy = Join-Path $bin $file.Name
            [IO.File]::Copy($file.FullName, $copy, $false)
            $copies += $copy
        }
        # 1.15.3은 250자가 넘는 자산 경로를 거부했다. 긴 실행 경로에는 빈 드라이브 문자를 잠시 쓴다.
        $stage = $run
        if ($stage.Length -gt 64) {
            $subst = Join-Path $env:SystemRoot 'System32\subst.exe'
            $used = [IO.Directory]::GetLogicalDrives()
            $letter = 90..68 | ForEach-Object { [char]$_ + ':' } | Where-Object { $used -notcontains "$_\" } | Select-Object -First 1
            if (!$letter) { throw '빈 드라이브 문자가 없습니다. 더 짧은 -WorkRoot를 지정하세요.' }
            & $subst $letter $run | Out-Null
            if ($LASTEXITCODE -ne 0) { throw '임시 드라이브를 연결하지 못했습니다. 더 짧은 -WorkRoot를 지정하세요.' }
            $mapped = $letter
            $stage = $mapped
        }
        $exe = "$stage\binaries\victoria3.exe"
        if ((Get-FileHash -LiteralPath "$bin\victoria3.exe" -Algorithm SHA256).Hash -ne $hash) { throw '실행 파일 복사본이 다릅니다.' }
        foreach ($name in 'clausewitz','jomini','platform_specific_game_data','game') {
            $link = New-Item -ItemType Junction -Path (Join-Path $run $name) -Target (Join-Path $InstallRoot $name)
            $links += $link.FullName
        }
        $cli += ' -scripted_tests'
    }
    if ($DebugMode) { $cli += ' -debug_mode' }
    [IO.File]::WriteAllText("$run\args.txt", $cli, $utf8)
    $info = [Diagnostics.ProcessStartInfo]::new()
    $info.FileName = $exe
    $info.Arguments = $cli
    $info.WorkingDirectory = [IO.Path]::GetDirectoryName($exe)
    $info.UseShellExecute = $false
    $info.CreateNoWindow = $true
    $info.WindowStyle = 'Hidden'
    $info.EnvironmentVariables['TMP'] = $tmp
    $info.EnvironmentVariables['TEMP'] = $tmp
    $last = $null
    $reason = ''
    $progress = Join-Path $run 'progress.csv'
    'seconds,lastTick' | Set-Content -LiteralPath $progress -Encoding ASCII
    $free = Assert-Ready
    $watch = [Diagnostics.Stopwatch]::StartNew()
    $proc = [Diagnostics.Process]::Start($info)
    try {
        $proc.Id | Set-Content -LiteralPath "$run\run.pid" -Encoding ASCII
        while (!$proc.WaitForExit(1000)) {
            $seconds = [int][math]::Floor($watch.Elapsed.TotalSeconds)
            if ($seconds -ge $TimeoutSeconds) { $reason = 'timeout'; break }
            if ($drives | Where-Object { $_.AvailableFreeSpace -lt 1GB }) { $reason = 'disk'; break }
            $tick = Get-LastTick
            if ($tick -and $last -ne $tick) { $last = $tick; $changed = $seconds }
            "$seconds,$last" | Add-Content -LiteralPath $progress -Encoding ASCII
            if ($last -and $seconds - $changed -ge $StallSeconds) { $reason = 'stall'; break }
            if (!$last -and !(Test-Path -LiteralPath "$run\startup.log") -and (Test-Path -LiteralPath $logs)) {
                $head = @(Get-MountLines)
                if ((Get-ModMount $ModRoot $head) -and (!$TestModRoot -or (Get-ModMount $TestModRoot $head))) {
                    $head | Set-Content -LiteralPath "$run\startup.log" -Encoding UTF8
                }
            }
        }
    } catch {
        $reason = $_.Exception.Message
    } finally {
        if (!$proc.HasExited) {
            try { $proc.Kill() } catch { if (!$proc.HasExited) { throw } }
            if (!$proc.WaitForExit(30000)) { throw "종료 미확인. PID $($proc.Id), 폴더를 보존하세요. $run" }
        }
        $watch.Stop()
    }
    $code = $proc.ExitCode
    $lastTick = Get-LastTick -AfterExit
    $reached = $false
    $target = 'Processing Tick: ' + [regex]::Escape($Until) + '\s*$'
    $mountLines = @(Get-Content -LiteralPath "$run\startup.log" -Encoding UTF8 -ErrorAction SilentlyContinue)
    if (Test-Path -LiteralPath $logs) {
        $mountLines += @(Get-MountLines)
        foreach ($log in Get-ChildItem -LiteralPath $logs -Filter 'dedicated_server*.log' -File) {
            if (Select-String -LiteralPath $log.FullName -Pattern $target -Quiet -Encoding UTF8) { $reached = $true; break }
        }
    }
    $mount = Get-ModMount $ModRoot $mountLines
    $probe = if ($TestModRoot) { Get-ModMount $TestModRoot $mountLines }
    # 시작 기록과 교체된 로그에 같은 경로가 남을 수 있다. DLC 목록에만 나온 항목은 세지 않는다.
    $dlcMounts = @($mountLines | ForEach-Object {
        if ($_.Replace('\','/') -match 'Mounted Data:\s*.*/game/dlc/([^/]+?)/?\s*$') { $Matches[1] }
    } | Sort-Object -Unique)
    $saves = @(if (Test-Path -LiteralPath "$userDir\save games") {
        foreach ($save in Get-ChildItem -LiteralPath "$userDir\save games" -File -Filter '*.v3') {
            [ordered]@{ name=$save.Name; bytes=$save.Length; sha256=(Get-FileHash -LiteralPath $save.FullName -Algorithm SHA256).Hash }
        }
    })
    $ok = !$reason -and ($code -eq 0) -and $reached -and $mount -and (!$TestModRoot -or $probe)
    $result = [ordered]@{
        run=$run; exe=$exe; sha256=$hash; args=$cli; availableMiB=$free; pid=$proc.Id
        until=$Until; lastTick=$lastTick; reached=$reached; exitCode=$code; elapsedSeconds=[math]::Round($watch.Elapsed.TotalSeconds,2)
        modMount=$mount; testModMount=$probe; dlcMounts=$dlcMounts
        scriptedTestsRequested=[bool]$ScriptedTests; saves=$saves; stopReason=$reason; completed=$ok
    }
    [IO.File]::WriteAllText("$run\result.json", ($result | ConvertTo-Json -Depth 5), $utf8)
    if (!$dlcMounts.Count) { Write-Warning '로그에 연결된 DLC가 없습니다. DLC가 필요한 동작은 이 실행으로 검증할 수 없습니다.' }
    [pscustomobject]$result
    if (!$ok) { throw "관전 완료 조건을 충족하지 못했습니다. $run\result.json" }
} finally {
    # 정션은 대상에 들어가지 않고 연결만 끊는다. 다른 파일과 결과 XML은 남긴다.
    try {
        if (!$proc -or $proc.HasExited) {
            if ($mapped) {
                if (@(& $subst) -contains "$mapped\: => $run") {
                    & $subst $mapped /D | Out-Null
                    if ($LASTEXITCODE -ne 0) { Write-Warning "임시 드라이브 연결 해제를 확인하세요. $mapped $run" }
                } else { Write-Warning "연결 대상이 달라 드라이브를 해제하지 않았습니다. $mapped" }
            }
            foreach ($path in $links) {
                if ([IO.Path]::GetDirectoryName($path) -eq $run -and ([IO.File]::GetAttributes($path) -band [IO.FileAttributes]::ReparsePoint)) {
                    [IO.Directory]::Delete($path, $false)
                }
            }
            foreach ($path in $copies) {
                if ([IO.Path]::GetDirectoryName($path) -eq "$run\binaries") { [IO.File]::Delete($path) }
            }
        }
    } finally {
        if ($proc) { $proc.Dispose() }
        if ($held) { $lock.ReleaseMutex() }
        $lock.Dispose()
    }
}
