# Desfaz a tradução PT-BR de Once Upon A KATAMARI, devolvendo os originais guardados pelo Instalar.ps1.
# Se não houver backup, use "Verificar integridade dos arquivos" na Steam.
param([string]$GameDir = '')

$ErrorActionPreference = 'Stop'
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$manifesto = Get-Content (Join-Path $here 'manifesto.json') -Raw -Encoding UTF8 | ConvertFrom-Json

function Find-GameDir {
    $cands = @()
    $steam = $null
    foreach ($k in 'HKLM:\SOFTWARE\WOW6432Node\Valve\Steam','HKLM:\SOFTWARE\Valve\Steam','HKCU:\Software\Valve\Steam') {
        $p = (Get-ItemProperty $k -ErrorAction SilentlyContinue)
        if ($p) { $steam = if ($p.InstallPath) { $p.InstallPath } else { $p.SteamPath }; if ($steam) { break } }
    }
    if ($steam) {
        $cands += (Join-Path $steam 'steamapps\common\OnceUponaKATAMARI')
        $vdf = Join-Path $steam 'steamapps\libraryfolders.vdf'
        if (Test-Path $vdf) {
            foreach ($m in (Select-String -Path $vdf -Pattern '"path"\s+"([^"]+)"')) {
                $lib = $m.Matches[0].Groups[1].Value -replace '\\\\','\'
                $cands += (Join-Path $lib 'steamapps\common\OnceUponaKATAMARI')
            }
        }
    }
    foreach ($c in $cands) { if (Test-Path (Join-Path $c 'OnceUponaKATAMARI.exe')) { return $c } }
    return $null
}

if (-not $GameDir) { $GameDir = Find-GameDir }
if (-not $GameDir -or -not (Test-Path (Join-Path $GameDir 'OnceUponaKATAMARI.exe'))) {
    throw 'Não achei o jogo. Rode de novo com -GameDir "<pasta do OnceUponaKATAMARI>".'
}
if (Get-Process OnceUponaKATAMARI -ErrorAction SilentlyContinue) { throw 'Feche o jogo (OnceUponaKATAMARI.exe) antes de restaurar.' }
$aa  = Join-Path $GameDir 'OnceUponaKATAMARI_Data\StreamingAssets\aa\StandaloneWindows64'
$bkd = Join-Path $here 'backup_original'

foreach ($a in $manifesto.arquivos) {
    $bkp = Join-Path $bkd $a.nome
    if (-not (Test-Path $bkp) -or (Get-FileHash $bkp -Algorithm SHA256).Hash -ne $a.sha256_original) {
        throw 'Backup ausente ou inválido. Use "Verificar integridade dos arquivos" na Steam.'
    }
}
foreach ($a in $manifesto.arquivos) {
    Copy-Item (Join-Path $bkd $a.nome) (Join-Path $aa $a.nome) -Force
    Write-Host "Restaurado: $($a.nome)"
}
