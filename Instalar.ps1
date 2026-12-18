# Instala a tradução PT-BR de Once Upon A KATAMARI (ocupa o slot "English" do jogo).
# Feche o jogo antes. Acha a pasta do jogo sozinho (registro do Steam + bibliotecas extras).
# Só copia se os arquivos do jogo forem exatamente os originais da versão traduzida (ou a própria tradução).
# Os originais são guardados em "backup_original\" ao lado deste script, para o Restaurar.ps1.
# Para forçar o caminho: .\Instalar.ps1 -GameDir 'D:\...\OnceUponaKATAMARI'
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
Write-Host "Jogo encontrado em: $GameDir"
if (Get-Process OnceUponaKATAMARI -ErrorAction SilentlyContinue) { throw 'Feche o jogo (OnceUponaKATAMARI.exe) antes de instalar.' }
$aa  = Join-Path $GameDir 'OnceUponaKATAMARI_Data\StreamingAssets\aa\StandaloneWindows64'
$bkd = Join-Path $here 'backup_original'

# 1) confere TODOS os arquivos antes de copiar qualquer um
foreach ($a in $manifesto.arquivos) {
    $novo = Join-Path $here ('patch\' + $a.nome)
    $alvo = Join-Path $aa $a.nome
    if (-not (Test-Path $novo)) { throw "Faltando no pacote: patch\$($a.nome)" }
    if ((Get-FileHash $novo -Algorithm SHA256).Hash -ne $a.sha256_traduzido) { throw "Pacote corrompido: $($a.nome). Baixe de novo." }
    if (-not (Test-Path $alvo)) { throw "O jogo não tem $($a.nome). A versão do jogo é diferente da traduzida; nada foi alterado." }
    $h = (Get-FileHash $alvo -Algorithm SHA256).Hash
    if ($h -ne $a.sha256_original -and $h -ne $a.sha256_traduzido) {
        throw "$($a.nome) do jogo difere do original conhecido (outra versão/atualização). Nada foi alterado."
    }
}

# 2) guarda o original (só se o arquivo do jogo ainda for o original) e copia
New-Item -ItemType Directory -Force $bkd | Out-Null
foreach ($a in $manifesto.arquivos) {
    $alvo = Join-Path $aa $a.nome
    $bkp  = Join-Path $bkd $a.nome
    if ((Get-FileHash $alvo -Algorithm SHA256).Hash -eq $a.sha256_original) { Copy-Item $alvo $bkp -Force }
}
foreach ($a in $manifesto.arquivos) {
    Copy-Item (Join-Path $here ('patch\' + $a.nome)) (Join-Path $aa $a.nome) -Force
    Write-Host "Instalado: $($a.nome)"
}
Write-Host 'Tradução instalada. Nas opções do jogo, escolha o idioma English (Inglês).'
Write-Host 'Para desfazer: Restaurar.ps1 (ou "Verificar integridade dos arquivos" na Steam).'
