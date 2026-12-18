# Once Upon A KATAMARI — tradução PT-BR (não oficial)

Tradução (v1.0) para português brasileiro dos textos de **Once Upon A KATAMARI** (Steam, app 1880620). Ela ocupa o slot **English** do jogo: depois de instalar, escolha *English* nas opções de idioma.

- 14.173 textos únicos (48.008 entradas) em 2 bundles de texto.
- Títulos de músicas, álbuns e artistas ficam em inglês, como no jogo.
- O menu de idioma ("Language", "English", "日本語") não é texto editável nos bundles e continua como está.

## Instalar

1. Baixe o ZIP em [Releases](https://github.com/kaua0f0m/once-upon-a-katamari-ptbr/releases), extraia e **feche o jogo**.
2. Clique com o botão direito em `Instalar.ps1` → *Executar com o PowerShell* (ou rode no PowerShell).
3. O script acha o jogo sozinho. Se não achar: `.\Instalar.ps1 -GameDir 'D:\...\OnceUponaKATAMARI'`.
4. No jogo, escolha **English**.

O instalador confere o SHA-256 dos arquivos do jogo e só copia se forem os originais da versão traduzida; os originais ficam em `backup_original\`. Se uma atualização do jogo mudar os arquivos, ele não altera nada.

## Desinstalar

Rode `Restaurar.ps1` ou use *Verificar integridade dos arquivos* na Steam.

## O que há aqui

- `traduzido.json`: texto traduzido por índice.
- `validacao.txt`: relatório da validação.
- `ferramentas/`: scripts Python (UnityPy) para extrair, validar e reconstruir os bundles.
- `manifesto.json`: hashes dos arquivos.

Os bundles modificados do jogo só vão no ZIP da release. Projeto de fã, sem relação com Bandai Namco.
