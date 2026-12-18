# PowerShell 7
$ErrorActionPreference = 'Stop'
$folder = Join-Path $PSScriptRoot '../cache/cc'
New-Item -ItemType Directory -Force $folder | Out-Null
$site = 'https://conjectures.claude.com/genome-gazing'
$index = Join-Path $folder 'index.html'
if (!(Test-Path $index)) { Invoke-WebRequest $site -OutFile $index }
[regex]::Matches((Get-Content $index -Raw),'href="/genome-gazing/(\d+)"') |
ForEach-Object { $_.Groups[1].Value } | ForEach-Object -Parallel {
    $file = Join-Path $using:folder "$_.html"
    if (!(Test-Path $file)) {
        Start-Sleep -Milliseconds 550
        Invoke-WebRequest "$using:site/$_" -OutFile $file -TimeoutSec 40 -MaximumRetryCount 2 -RetryIntervalSec 8
    }
} -ThrottleLimit 3
