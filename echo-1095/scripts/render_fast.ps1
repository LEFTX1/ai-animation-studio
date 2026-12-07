param(
    [Parameter(Mandatory = $true)]
    [string]$Output,

    [ValidateSet("draft", "looks", "high", "delivery")]
    [string]$Quality = "",

    [int]$Fps = 0,
    [int]$Workers = 6,
    [double]$Start = -1,
    [double]$End = -1,
    [string]$Composition = "",

    [ValidateSet("beginframe", "screenshot")]
    [string]$Mode = "beginframe",

    [switch]$Preview,
    [switch]$CpuEncode,
    [switch]$DryRun
)

$ErrorActionPreference = "Stop"
$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$pyScript = Join-Path $scriptDir "render_fast.py"

$pyArgs = @($pyScript, "--output", $Output, "--workers", "$Workers", "--mode", $Mode)
if ($Quality -ne "") { $pyArgs += @("--quality", $Quality) }
if ($Fps -gt 0) { $pyArgs += @("--fps", "$Fps") }
if ($Start -ge 0) { $pyArgs += @("--start", "$Start") }
if ($End -ge 0) { $pyArgs += @("--end", "$End") }
if ($Composition -ne "") { $pyArgs += @("--composition", $Composition) }
if ($Preview) { $pyArgs += "--preview" }
if ($CpuEncode) { $pyArgs += "--cpu-encode" }
if ($DryRun) { $pyArgs += "--dry-run" }

& python @pyArgs
exit $LASTEXITCODE
