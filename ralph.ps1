# Ralph loop: a fresh Claude Code session per improvement, on the dev branch.
# Usage: powershell -ExecutionPolicy Bypass -File .\ralph.ps1 5
param([int]$Max = 5)
Set-Location $PSScriptRoot
git config core.hooksPath .githooks
for ($i = 1; $i -le $Max; $i++) {
    git checkout dev
    if ($LASTEXITCODE -ne 0) { break }
    Write-Host "=== Ralph iteration $i of $Max ==="
    $out = Get-Content RALPH_PROMPT.md -Raw | claude -p --permission-mode acceptEdits | Out-String
    Write-Host $out
    if ($LASTEXITCODE -ne 0) { Write-Host "Claude stopped with an error."; break }
    if ($out -match "<promise>KASHEF DONE</promise>") { break }
}
