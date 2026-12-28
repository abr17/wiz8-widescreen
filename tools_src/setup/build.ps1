# Builds Wiz8WideSetup.exe (x86, MSVC) into build\setup\. The compiler's own runtime and the C++
# library are linked in; the C runtime is the Universal CRT that is part of Windows (Microsoft's
# "hybrid CRT", as OpenSSL's 50-win-hybridcrt.conf builds it; docs\building.md, "Installer and package").
# The version comes from VERSION in the repository root (window title, manifest list, file properties).
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot '..\..\Tools\msvcenv.ps1')
$root = Resolve-Path (Join-Path $PSScriptRoot '..\..')
$out = Join-Path $root 'build\setup'
New-Item -ItemType Directory -Force $out | Out-Null
$version = (Get-Content -LiteralPath (Join-Path $root 'VERSION') -TotalCount 1).Trim()
if ($version -notmatch '^\d+\.\d+\.\d+$') { throw "VERSION must look like 1.2.3, got '$version'" }
$numbers = "$version.0" -replace '\.', ','
$utf8 = New-Object System.Text.UTF8Encoding $false

[IO.File]::WriteAllText((Join-Path $out 'setup_version.h'), "#define WIZ8WIDE_VERSION L`"$version`"`r`n", $utf8)
$manifest = Join-Path $out 'setup.manifest'
$template = [IO.File]::ReadAllText((Join-Path $PSScriptRoot 'setup.manifest'))
[IO.File]::WriteAllText($manifest, $template.Replace('@VERSION@', "$version.0"), $utf8)

$rc = Join-Path $out 'setup.rc'
@"
1 24 "$($manifest -replace '\\','/')"
1 VERSIONINFO
FILEVERSION $numbers
PRODUCTVERSION $numbers
FILEFLAGSMASK 0x3f
FILEFLAGS 0
FILEOS 0x40004
FILETYPE 1
FILESUBTYPE 0
BEGIN
  BLOCK "StringFileInfo"
  BEGIN
    BLOCK "040904B0"
    BEGIN
      VALUE "CompanyName", "abr17"
      VALUE "FileDescription", "Wizardry 8 Widescreen installer"
      VALUE "FileVersion", "$version"
      VALUE "InternalName", "Wiz8WideSetup"
      VALUE "LegalCopyright", "Copyright (c) 2026 abr (https://github.com/abr17). MIT License."
      VALUE "OriginalFilename", "Wiz8WideSetup.exe"
      VALUE "ProductName", "Wizardry 8 Widescreen"
      VALUE "ProductVersion", "$version"
    END
  END
  BLOCK "VarFileInfo"
  BEGIN
    VALUE "Translation", 0x409, 1200
  END
END
"@ | Set-Content -Encoding ascii $rc
$res = Join-Path $out 'setup.res'
& rc.exe /nologo /fo $res $rc
if ($LASTEXITCODE) { throw 'rc failed' }
# setup.cpp and wine_find.cpp (finding the game under Wine) are compiled and linked together
$exe = Join-Path $out 'Wiz8WideSetup.exe'
& cl.exe /nologo /std:c++17 /permissive- /utf-8 /W3 /O2 /MT /EHsc /guard:cf /DUNICODE /D_UNICODE /DNOMINMAX `
    "/I$out" "/Fo$out\\" "/Fe$exe" `
    (Join-Path $PSScriptRoot 'setup.cpp') (Join-Path $PSScriptRoot 'wine_find.cpp') $res `
    /link /SUBSYSTEM:WINDOWS /DYNAMICBASE /NXCOMPAT /GUARD:CF /RELEASE `
    /NODEFAULTLIB:libucrt.lib /DEFAULTLIB:ucrt.lib `
    bcrypt.lib comctl32.lib shell32.lib ole32.lib user32.lib gdi32.lib advapi32.lib
if ($LASTEXITCODE) { throw 'compile failed' }
Get-Item $exe
