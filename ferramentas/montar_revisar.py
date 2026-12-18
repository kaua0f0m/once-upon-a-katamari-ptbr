"""Monta REVISAR_LINHAS.md a partir de revisar/NNN.md (só o que sobrou sem solução)."""
import glob, os, re

B = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
BS = chr(92)
head = [
    "# REVISAR_LINHAS — Once Upon A KATAMARI",
    "",
    "Só o que o Claude NÃO conseguiu traduzir ou identificar depois de pesquisar. Formato: idx (ID) · motivo · tradução usada. "
    "O idx é o número do texto único em `lotes/lote_NNN.tsv` (e em `lotes/_indice.json`). Responda por idx.",
    "",
    "Antes desta lista, as notas foram geradas pelos agentes durante a tradução.",
    "",
]
out = list(head)
total = 0
for f in sorted(glob.glob(B + "/revisar/*.md")):
    name = os.path.basename(f)
    if not re.fullmatch(r"\d{3}\.md", name):
        continue
    items = [l for l in open(f, encoding="utf8").read().splitlines() if l.startswith("- ")]
    if not items:
        continue
    out.append("## Lote " + name[:3])
    out += items
    out.append("")
    total += len(items)
open(B + "/REVISAR_LINHAS.md", "w", encoding="utf8").write("\n".join(out))
print(total, "itens restantes")
