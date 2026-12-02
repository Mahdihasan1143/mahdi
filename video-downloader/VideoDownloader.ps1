# Video Downloader — YouTube / Facebook / Instagram / TikTok
# yt-dlp + ffmpeg দিয়ে চলে। চালাতে "Video Downloader.bat" ফাইলে ডাবল-ক্লিক করুন।

Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing
[System.Windows.Forms.Application]::EnableVisualStyles()

# winget দিয়ে সদ্য ইনস্টল করা টুলগুলো যেন খুঁজে পায়
$env:Path = [Environment]::GetEnvironmentVariable('Path', 'Machine') + ';' + [Environment]::GetEnvironmentVariable('Path', 'User')

function Get-ToolPath([string]$name) {
    $cmd = Get-Command $name -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($cmd) { return $cmd.Source }
    return $null
}

$YtDlp  = Get-ToolPath 'yt-dlp'
$Ffmpeg = Get-ToolPath 'ffmpeg'
$Deno   = Get-ToolPath 'deno'

if (-not $YtDlp -or -not $Ffmpeg) {
    $missing = @()
    if (-not $YtDlp)  { $missing += 'winget install yt-dlp.yt-dlp --scope machine' }
    if (-not $Ffmpeg) { $missing += 'winget install Gyan.FFmpeg --scope machine' }
    $msg = "দরকারি টুল পাওয়া যায়নি। PowerShell-এ এগুলো চালান:`n`n" + ($missing -join "`n")
    [System.Windows.Forms.MessageBox]::Show($msg, 'Video Downloader', 'OK', 'Error') | Out-Null
    exit 1
}

$Modes = @(
    @{ Label = '1080p — After Effects-ready MP4 (দ্রুত, প্রস্তাবিত)'
       Args = '-S "vcodec:h264,res:1080,acodec:m4a" --merge-output-format mp4'; Suffix = ''; Convert = $false },
    @{ Label = '4K / সেরা কোয়ালিটি — After Effects-ready MP4 (ধীর, কনভার্ট হবে)'
       Args = '-f "bv*+ba/b" --merge-output-format mkv'; Suffix = '_src'; Convert = $true },
    @{ Label = '720p — ছোট ফাইল MP4'
       Args = '-S "vcodec:h264,res:720,acodec:m4a" --merge-output-format mp4'; Suffix = ''; Convert = $false },
    @{ Label = 'শুধু অডিও — MP3'
       Args = '-x --audio-format mp3 --audio-quality 0'; Suffix = ''; Convert = $false }
)

# ---------------- UI ----------------
$font     = New-Object System.Drawing.Font('Nirmala UI', 10)
$fontBold = New-Object System.Drawing.Font('Nirmala UI', 11, [System.Drawing.FontStyle]::Bold)

$form = New-Object System.Windows.Forms.Form
$form.Text = 'Video Downloader'
$form.ClientSize = New-Object System.Drawing.Size(630, 490)
$form.StartPosition = 'CenterScreen'
$form.FormBorderStyle = 'FixedSingle'
$form.MaximizeBox = $false
$form.Font = $font

function New-Label($text, $x, $y, $w = 600) {
    $l = New-Object System.Windows.Forms.Label
    $l.Text = $text; $l.Location = New-Object System.Drawing.Point($x, $y)
    $l.Size = New-Object System.Drawing.Size($w, 22)
    $form.Controls.Add($l); return $l
}
function New-Button($text, $x, $y, $w, $h = 32) {
    $b = New-Object System.Windows.Forms.Button
    $b.Text = $text; $b.Location = New-Object System.Drawing.Point($x, $y)
    $b.Size = New-Object System.Drawing.Size($w, $h)
    $form.Controls.Add($b); return $b
}

New-Label 'ভিডিওর লিংক (YouTube / Facebook / Instagram / TikTok):' 15 12 | Out-Null
$txtUrl = New-Object System.Windows.Forms.TextBox
$txtUrl.Location = New-Object System.Drawing.Point(15, 38)
$txtUrl.Size = New-Object System.Drawing.Size(500, 28)
$form.Controls.Add($txtUrl)
$btnPaste = New-Button 'Paste' 525 36 90 30

New-Label 'কোয়ালিটি:' 15 74 | Out-Null
$cmbQuality = New-Object System.Windows.Forms.ComboBox
$cmbQuality.DropDownStyle = 'DropDownList'
$cmbQuality.Location = New-Object System.Drawing.Point(15, 98)
$cmbQuality.Size = New-Object System.Drawing.Size(600, 28)
foreach ($m in $Modes) { [void]$cmbQuality.Items.Add($m.Label) }
$cmbQuality.SelectedIndex = 0
$form.Controls.Add($cmbQuality)

New-Label 'সেভ হবে এই ফোল্ডারে:' 15 134 | Out-Null
$txtFolder = New-Object System.Windows.Forms.TextBox
$txtFolder.Location = New-Object System.Drawing.Point(15, 158)
$txtFolder.Size = New-Object System.Drawing.Size(500, 28)
$txtFolder.Text = 'C:\yt'
$form.Controls.Add($txtFolder)
$btnBrowse = New-Button 'Browse...' 525 156 90 30

$btnDownload = New-Button '⬇  Download' 15 200 200 38
$btnDownload.Font = $fontBold
$btnDownload.BackColor = [System.Drawing.Color]::FromArgb(46, 160, 67)
$btnDownload.ForeColor = [System.Drawing.Color]::White
$btnDownload.FlatStyle = 'Flat'
$btnStop   = New-Button 'থামান' 225 203 90
$btnOpen   = New-Button 'ফোল্ডার খুলুন' 325 203 135
$btnUpdate = New-Button 'yt-dlp আপডেট' 470 203 145
$btnStop.Enabled = $false

$progress = New-Object System.Windows.Forms.ProgressBar
$progress.Location = New-Object System.Drawing.Point(15, 252)
$progress.Size = New-Object System.Drawing.Size(600, 20)
$form.Controls.Add($progress)

$status = New-Label 'লিংক দিয়ে Download চাপুন।' 15 278

$log = New-Object System.Windows.Forms.TextBox
$log.Multiline = $true; $log.ReadOnly = $true; $log.ScrollBars = 'Vertical'
$log.Location = New-Object System.Drawing.Point(15, 305)
$log.Size = New-Object System.Drawing.Size(600, 170)
$log.Font = New-Object System.Drawing.Font('Nirmala UI', 9)
$form.Controls.Add($log)

# ---------------- কাজের অংশ ----------------
$script:Proc = $null
$script:Readers = @()
$script:Stage = 'idle'
$script:Mode = $null
$script:OutFile = $null
$script:SrcFile = $null
$script:Folder = $null
$script:Cancelled = $false

function Add-Log([string]$t) { $log.AppendText($t + [Environment]::NewLine) }

function Set-Busy([bool]$busy) {
    $btnDownload.Enabled = -not $busy
    $btnUpdate.Enabled = -not $busy
    $cmbQuality.Enabled = -not $busy
    $txtUrl.Enabled = -not $busy
    $txtFolder.Enabled = -not $busy
    $btnBrowse.Enabled = -not $busy
    $btnStop.Enabled = $busy
}

function Start-Tool([string]$exe, [string]$arguments, [string]$workDir) {
    $psi = New-Object System.Diagnostics.ProcessStartInfo
    $psi.FileName = $exe
    $psi.Arguments = $arguments
    $psi.WorkingDirectory = $workDir
    $psi.UseShellExecute = $false
    $psi.CreateNoWindow = $true
    $psi.RedirectStandardOutput = $true
    $psi.RedirectStandardError = $true
    $psi.StandardOutputEncoding = [System.Text.Encoding]::UTF8
    $psi.StandardErrorEncoding = [System.Text.Encoding]::UTF8
    $psi.EnvironmentVariables['PYTHONIOENCODING'] = 'utf-8'
    $script:Proc = [System.Diagnostics.Process]::Start($psi)
    $script:Readers = @(
        [pscustomobject]@{ Stream = $script:Proc.StandardOutput; Task = $script:Proc.StandardOutput.ReadLineAsync(); Done = $false },
        [pscustomobject]@{ Stream = $script:Proc.StandardError;  Task = $script:Proc.StandardError.ReadLineAsync();  Done = $false }
    )
}

function Handle-Line([string]$line) {
    if ($line -match '^\[download\]\s+([\d\.]+)%') {
        $pct = [int][math]::Floor([double]$Matches[1])
        $progress.Value = [math]::Max(0, [math]::Min(100, $pct))
        $status.Text = $line.Replace('[download]', 'ডাউনলোড:').Trim()
        return
    }
    if ($line -match '^\s*(frame=|size=)') {
        $status.Text = 'কনভার্ট হচ্ছে: ' + $line.Trim()
        return
    }
    if ($line.StartsWith('FILE:')) {
        $script:OutFile = $line.Substring(5).Trim()
        return
    }
    Add-Log $line
}

function Finish([bool]$ok, [string]$msg) {
    $script:Stage = 'idle'
    $progress.Style = 'Continuous'
    if ($ok) { $progress.Value = 100 } else { $progress.Value = 0 }
    $status.Text = $msg
    Add-Log $msg
    Set-Busy $false
    if ($ok -and $script:OutFile -and (Test-Path -LiteralPath $script:OutFile)) {
        Start-Process explorer.exe "/select,`"$($script:OutFile)`""
    }
}

function On-ProcessExit([int]$code) {
    $stage = $script:Stage
    $script:Proc.Dispose()
    $script:Proc = $null

    if ($script:Cancelled) {
        if ($script:SrcFile -and $script:OutFile -and (Test-Path -LiteralPath $script:OutFile)) { Remove-Item -LiteralPath $script:OutFile -ErrorAction SilentlyContinue }
        $script:OutFile = $null
        Finish $false 'থামানো হয়েছে।'
        return
    }

    switch ($stage) {
        'download' {
            if ($code -ne 0 -or -not $script:OutFile -or -not (Test-Path -LiteralPath $script:OutFile)) {
                $script:OutFile = $null
                Finish $false 'ডাউনলোড হয়নি। উপরের লেখা দেখুন। (লিংক ঠিক আছে? ভিডিও Public? "yt-dlp আপডেট" চাপে দেখুন।)'
                return
            }
            if ($script:Mode.Convert) {
                $src = $script:OutFile
                $base = [System.IO.Path]::GetFileNameWithoutExtension($src) -replace '_src$', ''
                $dst = [System.IO.Path]::Combine([System.IO.Path]::GetDirectoryName($src), $base + '_AE.mp4')
                $script:SrcFile = $src
                $script:OutFile = $dst
                $script:Stage = 'convert'
                $progress.Style = 'Marquee'
                $status.Text = 'After Effects-এর জন্য H.264-এ কনভার্ট হচ্ছে... (কয়েক মিনিট লাগতে পারে)'
                Add-Log "কনভার্ট হচ্ছে → $dst"
                $ffArgs = "-hide_banner -v error -stats -y -i `"$src`" -c:v libx264 -preset medium -crf 16 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart `"$dst`""
                Start-Tool $Ffmpeg $ffArgs $script:Folder
                return
            }
            Finish $true "হয়ে গেছে! ফাইল: $($script:OutFile)"
        }
        'convert' {
            if ($code -eq 0 -and (Test-Path -LiteralPath $script:OutFile)) {
                Remove-Item -LiteralPath $script:SrcFile -ErrorAction SilentlyContinue
                Finish $true "হয়ে গেছে! ফাইল: $($script:OutFile)"
            } else {
                $script:OutFile = $null
                Finish $false 'কনভার্ট করা যায়নি। উপরের লেখা দেখুন।'
            }
        }
        'update' {
            Finish ($code -eq 0) 'আপডেট চেক শেষ।'
        }
    }
}

$timer = New-Object System.Windows.Forms.Timer
$timer.Interval = 150
$timer.Add_Tick({
    if ($script:Stage -eq 'idle' -or -not $script:Proc) { return }
    foreach ($r in $script:Readers) {
        while (-not $r.Done -and $r.Task.IsCompleted) {
            $l = $r.Task.Result
            if ($null -eq $l) { $r.Done = $true }
            else { Handle-Line $l; $r.Task = $r.Stream.ReadLineAsync() }
        }
    }
    $pending = @($script:Readers | Where-Object { -not $_.Done })
    if ($pending.Count -eq 0 -and $script:Proc.HasExited) {
        On-ProcessExit $script:Proc.ExitCode
    }
})
$timer.Start()

# ---------------- বাটনগুলো ----------------
$btnPaste.Add_Click({
    $clip = [System.Windows.Forms.Clipboard]::GetText()
    if ($clip) { $txtUrl.Text = $clip.Trim() }
})

$btnBrowse.Add_Click({
    $dlg = New-Object System.Windows.Forms.FolderBrowserDialog
    $dlg.SelectedPath = $txtFolder.Text
    if ($dlg.ShowDialog() -eq 'OK') { $txtFolder.Text = $dlg.SelectedPath }
})

$btnOpen.Add_Click({
    $f = $txtFolder.Text.Trim()
    if (-not (Test-Path -LiteralPath $f)) { New-Item -ItemType Directory -Force -Path $f | Out-Null }
    Start-Process explorer.exe "`"$f`""
})

$btnStop.Add_Click({
    if ($script:Proc -and -not $script:Proc.HasExited) {
        $script:Cancelled = $true
        Start-Process taskkill.exe -ArgumentList "/T /F /PID $($script:Proc.Id)" -WindowStyle Hidden -Wait
    }
})

$btnUpdate.Add_Click({
    $log.Clear()
    $script:Cancelled = $false
    $script:OutFile = $null; $script:SrcFile = $null
    $progress.Style = 'Marquee'
    $status.Text = 'yt-dlp আপডেট চেক হচ্ছে...'
    Set-Busy $true
    $script:Stage = 'update'
    Start-Tool $YtDlp '-U' $env:TEMP
})

$btnDownload.Add_Click({
    $url = $txtUrl.Text.Trim().Trim('"')
    if ($url -notmatch '^https?://') {
        [System.Windows.Forms.MessageBox]::Show('সঠিক লিংক দিন (https:// দিয়ে শুরু হতে হবে)।', 'Video Downloader') | Out-Null
        return
    }
    $folder = $txtFolder.Text.Trim().TrimEnd('\')
    if ($folder.Length -le 2) { $folder = $folder + '\.' }
    try { New-Item -ItemType Directory -Force -Path $folder -ErrorAction Stop | Out-Null }
    catch {
        [System.Windows.Forms.MessageBox]::Show("ফোল্ডার বানানো যায়নি: $folder", 'Video Downloader') | Out-Null
        return
    }

    $script:Folder = $folder
    $script:Mode = $Modes[$cmbQuality.SelectedIndex]
    $script:OutFile = $null
    $script:SrcFile = $null
    $script:Cancelled = $false
    $log.Clear()
    $progress.Style = 'Continuous'
    $progress.Value = 0

    $name = '%(extractor_key)s_%(id)s' + $script:Mode.Suffix + '.%(ext)s'
    $ytArgs = "--newline --progress --no-playlist --encoding utf-8 --windows-filenames " +
              "-P `"$folder`" -o `"$name`" --print `"after_move:FILE:%(filepath)s`" " +
              "$($script:Mode.Args) `"$url`""

    Add-Log "শুরু হচ্ছে: $url"
    if (-not $Deno -and $url -match 'youtu') { Add-Log 'সতর্কতা: Deno পাওয়া যায়নি, YouTube নামাতে সমস্যা হতে পারে (winget install DenoLand.Deno --scope machine)।' }
    $status.Text = 'লিংক চেক হচ্ছে...'
    Set-Busy $true
    $script:Stage = 'download'
    try { Start-Tool $YtDlp $ytArgs $folder }
    catch { Finish $false "yt-dlp চালানো যায়নি: $_" }
})

$form.Add_Shown({
    $clip = [System.Windows.Forms.Clipboard]::GetText()
    if ($clip -and $clip.Trim() -match '^https?://') { $txtUrl.Text = $clip.Trim() }
    $txtUrl.Focus()
})

$form.Add_FormClosing({
    if ($script:Proc -and -not $script:Proc.HasExited) {
        Start-Process taskkill.exe -ArgumentList "/T /F /PID $($script:Proc.Id)" -WindowStyle Hidden -Wait
    }
    $timer.Stop()
})

[void]$form.ShowDialog()
