[CmdletBinding()]
param(
    [switch]$SkipTests
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

function Write-Step {
    param(
        [Parameter(Mandatory)]
        [string]$Message
    )

    Write-Host ""
    Write-Host "==> $Message" -ForegroundColor Cyan
}

function Invoke-CheckedCommand {
    param(
        [Parameter(Mandatory)]
        [string]$FilePath,

        [Parameter(Mandatory)]
        [string[]]$Arguments,

        [Parameter(Mandatory)]
        [string]$Description
    )

    Write-Step $Description
    & $FilePath @Arguments

    if ($LASTEXITCODE -ne 0) {
        throw "$Description falló con el código de salida $LASTEXITCODE."
    }
}

function Remove-SafeGeneratedDirectory {
    param(
        [Parameter(Mandatory)]
        [string]$Path,

        [Parameter(Mandatory)]
        [string]$ProjectRoot
    )

    $resolvedProjectRoot = [System.IO.Path]::GetFullPath($ProjectRoot)
    $resolvedPath = [System.IO.Path]::GetFullPath($Path)
    $projectPrefix = $resolvedProjectRoot.TrimEnd(
        [System.IO.Path]::DirectorySeparatorChar
    ) + [System.IO.Path]::DirectorySeparatorChar

    if (-not $resolvedPath.StartsWith(
            $projectPrefix,
            [System.StringComparison]::OrdinalIgnoreCase
        )) {
        throw "Se rechazó limpiar una ruta fuera del proyecto: $resolvedPath"
    }

    $expectedPath = [System.IO.Path]::GetFullPath(
        (Join-Path $resolvedProjectRoot "release\SupportFlowAI")
    )

    if (-not $resolvedPath.Equals(
            $expectedPath,
            [System.StringComparison]::OrdinalIgnoreCase
        )) {
        throw "Se rechazó limpiar una ruta no autorizada: $resolvedPath"
    }

    if (Test-Path -LiteralPath $resolvedPath) {
        Remove-Item -LiteralPath $resolvedPath -Recurse -Force
    }
}

function Find-InnoSetupCompiler {
    $candidatePaths = [System.Collections.Generic.List[string]]::new()

    $programFiles = [Environment]::GetFolderPath("ProgramFiles")
    $programFilesX86 = [Environment]::GetFolderPath("ProgramFilesX86")

    foreach ($baseDirectory in @($programFiles, $programFilesX86)) {
        if ([string]::IsNullOrWhiteSpace($baseDirectory)) {
            continue
        }

        $candidatePaths.Add(
            (Join-Path $baseDirectory "Inno Setup 7\ISCC.exe")
        )
        $candidatePaths.Add(
            (Join-Path $baseDirectory "Inno Setup 6\ISCC.exe")
        )
    }

    foreach ($candidatePath in $candidatePaths) {
        if (Test-Path -LiteralPath $candidatePath) {
            return $candidatePath
        }
    }

    $command = Get-Command "ISCC.exe" -ErrorAction SilentlyContinue

    if ($null -ne $command) {
        return $command.Source
    }

    throw (
        "No se encontró ISCC.exe. Instala Inno Setup 7 " +
        "o agrega su carpeta al PATH."
    )
}

$projectRoot = [System.IO.Path]::GetFullPath(
    (Join-Path $PSScriptRoot "..")
)
$pythonExecutable = Join-Path $projectRoot ".venv\Scripts\python.exe"
$iconPath = Join-Path $projectRoot "assets\SupportFlowAI.ico"
$backendEntryPoint = Join-Path $projectRoot "backend\run_server.py"
$desktopEntryPoint = Join-Path $projectRoot "desktop\app\main.py"
$launcherEntryPoint = Join-Path $projectRoot "launcher\run_supportflow.py"
$installerScript = Join-Path $projectRoot "installer\SupportFlowAI.iss"

$backendDistRoot = Join-Path $projectRoot "dist\backend"
$desktopDistRoot = Join-Path $projectRoot "dist\desktop"
$launcherDistRoot = Join-Path $projectRoot "dist\launcher"

$backendBuildRoot = Join-Path $projectRoot "build\backend"
$desktopBuildRoot = Join-Path $projectRoot "build\desktop"
$launcherBuildRoot = Join-Path $projectRoot "build\launcher"

$backendSpecRoot = Join-Path $projectRoot "build\specs\backend"
$desktopSpecRoot = Join-Path $projectRoot "build\specs\desktop"
$launcherSpecRoot = Join-Path $projectRoot "build\specs\launcher"

$releaseRoot = Join-Path $projectRoot "release\SupportFlowAI"
$releaseBackendRoot = Join-Path $releaseRoot "backend"
$releaseDesktopRoot = Join-Path $releaseRoot "desktop"

$requiredFiles = @(
    $pythonExecutable,
    $iconPath,
    $backendEntryPoint,
    $desktopEntryPoint,
    $launcherEntryPoint,
    $installerScript
)

foreach ($requiredFile in $requiredFiles) {
    if (-not (Test-Path -LiteralPath $requiredFile -PathType Leaf)) {
        throw "No se encontró el archivo requerido: $requiredFile"
    }
}

$runningProcesses = Get-Process -Name @(
    "SupportFlowAI",
    "SupportFlowBackend"
) -ErrorAction SilentlyContinue

if ($null -ne $runningProcesses) {
    $processNames = $runningProcesses.Name | Sort-Object -Unique
    throw (
        "Cierra SupportFlow AI antes de compilar. " +
        "Procesos abiertos: $($processNames -join ', ')."
    )
}

$innoCompiler = Find-InnoSetupCompiler
$previousLocation = Get-Location

try {
    Set-Location -LiteralPath $projectRoot

    if ($SkipTests) {
        Write-Step "Pruebas omitidas mediante -SkipTests"
    }
    else {
        Invoke-CheckedCommand `
            -FilePath $pythonExecutable `
            -Arguments @("-m", "pytest") `
            -Description "Ejecutando pruebas automáticas"
    }

    New-Item -ItemType Directory -Force -Path @(
        $backendSpecRoot,
        $desktopSpecRoot,
        $launcherSpecRoot
    ) | Out-Null

    Invoke-CheckedCommand `
        -FilePath $pythonExecutable `
        -Arguments @(
            "-m", "PyInstaller",
            "--noconfirm",
            "--clean",
            "--onedir",
            "--console",
            "--name", "SupportFlowBackend",
            "--paths", (Join-Path $projectRoot "backend"),
            "--collect-all", "uvicorn",
            "--hidden-import", "sqlalchemy.dialects.sqlite.pysqlite",
            "--specpath", $backendSpecRoot,
            "--workpath", $backendBuildRoot,
            "--distpath", $backendDistRoot,
            $backendEntryPoint
        ) `
        -Description "Construyendo backend"

    Invoke-CheckedCommand `
        -FilePath $pythonExecutable `
        -Arguments @(
            "-m", "PyInstaller",
            "--noconfirm",
            "--clean",
            "--onedir",
            "--windowed",
            "--name", "SupportFlowAI",
            "--icon", $iconPath,
            "--add-data", "$iconPath;assets",
            "--paths", (Join-Path $projectRoot "desktop"),
            "--specpath", $desktopSpecRoot,
            "--workpath", $desktopBuildRoot,
            "--distpath", $desktopDistRoot,
            $desktopEntryPoint
        ) `
        -Description "Construyendo aplicación de escritorio"

    Invoke-CheckedCommand `
        -FilePath $pythonExecutable `
        -Arguments @(
            "-m", "PyInstaller",
            "--noconfirm",
            "--clean",
            "--onefile",
            "--windowed",
            "--name", "SupportFlowAI",
            "--icon", $iconPath,
            "--specpath", $launcherSpecRoot,
            "--workpath", $launcherBuildRoot,
            "--distpath", $launcherDistRoot,
            $launcherEntryPoint
        ) `
        -Description "Construyendo lanzador"

    Write-Step "Preparando carpeta release"
    Remove-SafeGeneratedDirectory `
        -Path $releaseRoot `
        -ProjectRoot $projectRoot

    New-Item -ItemType Directory -Force -Path @(
        $releaseBackendRoot,
        $releaseDesktopRoot
    ) | Out-Null

    $backendSource = Join-Path $backendDistRoot "SupportFlowBackend"
    $desktopSource = Join-Path $desktopDistRoot "SupportFlowAI"
    $launcherSource = Join-Path $launcherDistRoot "SupportFlowAI.exe"

    Copy-Item `
        -Path (Join-Path $backendSource "*") `
        -Destination $releaseBackendRoot `
        -Recurse `
        -Force

    Copy-Item `
        -Path (Join-Path $desktopSource "*") `
        -Destination $releaseDesktopRoot `
        -Recurse `
        -Force

    Copy-Item `
        -LiteralPath $launcherSource `
        -Destination (Join-Path $releaseRoot "SupportFlowAI.exe") `
        -Force

    $releaseFiles = @(
        (Join-Path $releaseRoot "SupportFlowAI.exe"),
        (Join-Path $releaseBackendRoot "SupportFlowBackend.exe"),
        (Join-Path $releaseDesktopRoot "SupportFlowAI.exe"),
        (Join-Path $releaseDesktopRoot "_internal\assets\SupportFlowAI.ico")
    )

    foreach ($releaseFile in $releaseFiles) {
        if (-not (Test-Path -LiteralPath $releaseFile -PathType Leaf)) {
            throw "La compilación no produjo el archivo esperado: $releaseFile"
        }
    }

    Invoke-CheckedCommand `
        -FilePath $innoCompiler `
        -Arguments @($installerScript) `
        -Description "Compilando instalador de Windows"

    $versionMatch = Select-String `
        -LiteralPath $installerScript `
        -Pattern '#define MyAppVersion "([^"]+)"'

    if ($null -eq $versionMatch) {
        throw "No se pudo determinar la versión del instalador."
    }

    $version = $versionMatch.Matches[0].Groups[1].Value
    $installerPath = Join-Path `
        $projectRoot `
        "installer\output\SupportFlowAI-Setup-$version.exe"

    if (-not (Test-Path -LiteralPath $installerPath -PathType Leaf)) {
        throw "No se encontró el instalador esperado: $installerPath"
    }

    Write-Host ""
    Write-Host "Compilación completada correctamente." -ForegroundColor Green
    Write-Host "Instalador: $installerPath" -ForegroundColor Green
}
finally {
    Set-Location -LiteralPath $previousLocation
}
