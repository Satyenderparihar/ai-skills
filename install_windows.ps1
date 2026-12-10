param(
  [switch]$CreatorOnly,
  [switch]$ProjectLocal
)

$ErrorActionPreference = "Stop"
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$SrcDir = Join-Path $ScriptDir "skills"

$CreatorSkills = @(
  "building-data-apps", "canva-brand-check", "canva-bulk-create", "canva-cli", "canva-design-feedback", "canva-edit-design", "canva-implement-feedback", "canva-resize-for-social-media", "chatgpt-apps", "data-autocleaning", "figma", "figma-implement-design", "gepeto", "gravitas", "gravitas-highstakes", "gravitas-python", "gravitas-typescript", "imagegen", "managing-python-dependencies", "ml-best-practices", "motion-graphics-director", "notebook-guidance", "openai-docs", "pinokio", "plugin-creator", "rea-analysis-optimization", "rea-changelog-update", "rea-ci-tests-audit", "rea-tool-design", "reanimate", "reverse-engineer-anything", "review-agent", "schema-mapping", "security-best-practices", "security-threat-model", "skill-creator", "skill-installer", "skill-repair", "sora", "thumbnail-director"
)

if ($ProjectLocal) {
  $Targets = @(
    (Join-Path (Get-Location) ".claude\skills"),
    (Join-Path (Get-Location) ".agents\skills")
  )
} else {
  $Targets = @(
    (Join-Path $env:USERPROFILE ".claude\skills"),
    (Join-Path $env:USERPROFILE ".gemini\config\skills"),
    (Join-Path $env:USERPROFILE ".agents\skills"),
    (Join-Path $env:USERPROFILE ".codex\skills")
  )
}

$Items = if ($CreatorOnly) {
  $CreatorSkills | ForEach-Object { Get-Item (Join-Path $SrcDir $_) -ErrorAction SilentlyContinue }
} else {
  Get-ChildItem $SrcDir -Directory
}

$Count = 0
foreach ($Item in $Items) {
  foreach ($T in $Targets) {
    New-Item -ItemType Directory -Force -Path $T | Out-Null
    $Dest = Join-Path $T $Item.Name
    if (Test-Path $Dest) { Remove-Item -Recurse -Force $Dest }
    Copy-Item -Recurse -Force $Item.FullName $Dest
  }
  $Count++
}

Write-Host "Installed $Count skills into:" -ForegroundColor Green
$Targets | ForEach-Object { Write-Host "  - $_" }
