param(
    [string]$Version = "3.3.0"
)
$ErrorActionPreference = "Stop"

$Root = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$CacheDir = Join-Path $Root "build_cache"
$StageDir = Join-Path $CacheDir "stage_payload"
$ReleaseDir = Join-Path $Root "release"
$PyZip = Join-Path $CacheDir "python-3.12.10-embed-amd64.zip"
$PyCacheDir = Join-Path $CacheDir "python-embed"
$DesktopProj = Join-Path $Root "desktop\LocalCodeDesktop\LocalCodeDesktop.csproj"
$PublishDir = Join-Path $Root "desktop\LocalCodeDesktop\publish"
$PayloadZip = Join-Path $CacheDir "payload.zip"
$SetupExe = Join-Path $ReleaseDir "LocalCode-Setup-v$Version-win-x64.exe"
$PortableZip = Join-Path $ReleaseDir "LocalCode-Portable-v$Version-win-x64.zip"

New-Item -ItemType Directory -Force -Path $CacheDir, $ReleaseDir | Out-Null

# 1. Ensure portable Python 3.12 embeddable package
if (-not (Test-Path $PyZip)) {
    Write-Host "[1/5] Downloading official Python 3.12.10 embeddable runtime..."
    Invoke-WebRequest -Uri "https://www.python.org/ftp/python/3.12.10/python-3.12.10-embed-amd64.zip" -OutFile $PyZip -UseBasicParsing
}
if (-not (Test-Path (Join-Path $PyCacheDir "python.exe"))) {
    if (Test-Path $PyCacheDir) { Remove-Item $PyCacheDir -Recurse -Force }
    Expand-Archive -Path $PyZip -DestinationPath $PyCacheDir -Force
}

# 2. Publish self-contained .NET 9 LocalCode desktop host (win-x64, zero .NET prerequisite)
Write-Host "[2/5] Publishing self-contained LocalCode.exe (.NET 9 win-x64)..."
if (Test-Path $PublishDir) { Remove-Item $PublishDir -Recurse -Force }
dotnet publish $DesktopProj -c Release -r win-x64 --self-contained true -o $PublishDir --nologo
if ($LASTEXITCODE -ne 0) { throw "dotnet publish failed" }

# Also keep dev dist/ up to date if not currently locked by a running instance
$DistDir = Join-Path $Root "desktop\LocalCodeDesktop\dist"
if (-not (Get-Process LocalCode -ErrorAction SilentlyContinue)) {
    dotnet build $DesktopProj -c Release -o $DistDir --nologo | Out-Null
}

# 3. Assemble spotless release payload (clean built-in 38 problems, zero personal progress/drills)
Write-Host "[3/5] Staging clean LocalCode payload..."
if (Test-Path $StageDir) { Remove-Item $StageDir -Recurse -Force }
New-Item -ItemType Directory -Force -Path $StageDir | Out-Null

# Copy self-contained desktop host files directly to payload root
Copy-Item -Path (Join-Path $PublishDir "*") -Destination $StageDir -Recurse -Force
# Remove debug symbols (.pdb) to save ~15MB
Get-ChildItem $StageDir -Filter "*.pdb" -Recurse | Remove-Item -Force -ErrorAction SilentlyContinue

# Copy portable Python runtime
$StagePy = Join-Path $StageDir "python-embed"
Copy-Item -Path $PyCacheDir -Destination $StagePy -Recurse -Force
# Add parent dir (..) to python312._pth so local modules resolve cleanly
$PthFile = Join-Path $StagePy "python312._pth"
if (Test-Path $PthFile) {
    $pthTxt = Get-Content $PthFile -Raw
    if ($pthTxt -notmatch "(?m)^\.\.$") {
        Add-Content -Path $PthFile -Value "`n.."
    }
}

# Copy core app files
foreach ($f in @("server.py", "index.html", "ai_dock.py", "launcher.pyw", "localcode.ico", "LICENSE", "README.md")) {
    Copy-Item -Path (Join-Path $Root $f) -Destination (Join-Path $StageDir $f) -Force
}

# Copy docs, slides, slides_cache
Copy-Item -Path (Join-Path $Root "docs") -Destination (Join-Path $StageDir "docs") -Recurse -Force
Copy-Item -Path (Join-Path $Root "slides") -Destination (Join-Path $StageDir "slides") -Recurse -Force
Copy-Item -Path (Join-Path $Root "slides_cache") -Destination (Join-Path $StageDir "slides_cache") -Recurse -Force

# Export CLEAN built-in problems.json (strip any local custom drills) & regenerate clean 48 built-in problem_specs/
$CleanScript = @'
import json, sys
from pathlib import Path

root = Path(sys.argv[1])
stage = Path(sys.argv[2])
sys.path.insert(0, str(root))
import server

bank = json.loads((root / "problems.json").read_text(encoding="utf-8"))
clean_problems = [p for p in bank.get("problems", []) if not p.get("custom")]
bank["problems"] = clean_problems
(stage / "problems.json").write_text(json.dumps(bank, ensure_ascii=False, indent=2), encoding="utf-8")

specs_dir = stage / "problem_specs"
specs_dir.mkdir(parents=True, exist_ok=True)
for d in bank.get("days", []):
    (specs_dir / f"day{int(d['day']):02d}.md").write_text(server.render_day_spec_md(bank, int(d["day"])), encoding="utf-8")
for p in clean_problems:
    (specs_dir / server.safe_spec_filename(p["id"])).write_text(server.render_problem_spec_md(bank, p), encoding="utf-8")
print(f"CLEAN_PAYLOAD_EXPORTED: problems={len(clean_problems)} specs={len(list(specs_dir.glob('*.md')))}")
'@
$CleanScript | python - $Root $StageDir
if ($LASTEXITCODE -ne 0) { throw "Clean payload export failed" }

# 4. Compress payload.zip + portable zip
Write-Host "[4/5] Compressing payload.zip & LocalCode-Portable.zip..."
if (Test-Path $PayloadZip) { Remove-Item $PayloadZip -Force }
if (Test-Path $PortableZip) { Remove-Item $PortableZip -Force }

Add-Type -AssemblyName System.IO.Compression.FileSystem
[System.IO.Compression.ZipFile]::CreateFromDirectory($StageDir, $PayloadZip, [System.IO.Compression.CompressionLevel]::Optimal, $false)
Copy-Item -Path $PayloadZip -Destination $PortableZip -Force

# 5. Compile zero-dependency native Windows GUI installer LocalCode-Setup.exe (.NET Framework 4.8)
Write-Host "[5/5] Compiling native Windows GUI Installer ($SetupExe)..."
$Csc = "C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe"
if (-not (Test-Path $Csc)) { throw "csc.exe not found at $Csc" }

$InstallerCs = Join-Path $PSScriptRoot "InstallerApp.cs"
$Manifest = Join-Path $PSScriptRoot "app.manifest"
$Ico = Join-Path $Root "localcode.ico"
if (Test-Path $SetupExe) { Remove-Item $SetupExe -Force }

& $Csc /nologo /optimize+ /target:winexe /platform:x64 `
    /out:"$SetupExe" `
    /win32icon:"$Ico" `
    /win32manifest:"$Manifest" `
    /resource:"$PayloadZip,LocalCode.payload.zip" `
    /r:System.dll `
    /r:System.Core.dll `
    /r:System.Drawing.dll `
    /r:System.Windows.Forms.dll `
    /r:System.IO.Compression.dll `
    /r:System.IO.Compression.FileSystem.dll `
    /r:Microsoft.CSharp.dll `
    "$InstallerCs"
if ($LASTEXITCODE -ne 0) { throw "csc.exe installer compilation failed" }

$setupMb = [math]::Round((Get-Item $SetupExe).Length / 1MB, 2)
$portMb = [math]::Round((Get-Item $PortableZip).Length / 1MB, 2)
Write-Host "BUILD_COMPLETE: Setup=$SetupExe (${setupMb} MB) | Portable=$PortableZip (${portMb} MB)"
