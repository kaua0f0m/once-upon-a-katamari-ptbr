"""Divide os textos únicos (english) em lotes para os agentes traduzirem.

Entrada: extraido/textos_en.json (gerado por dump_textos.py)
Saída:   lotes/lote_NNN.tsv   (idx<TAB>tag<TAB>id<TAB>texto; barras dobradas, quebras reais)
         lotes/_indice.json   ([[idx, english], ...])
Uso: python -I -X utf8 build_lotes.py
"""
import json, os, collections

B = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
os.makedirs(B + "/lotes", exist_ok=True)
ent = json.load(open(B + "/extraido/textos_en.json", encoding="utf8"))

uniq = {}  # english -> [tag, id]
for e in ent:
    en = e["english"]
    if not en.strip():
        continue
    tag = f'{e["cls"].replace("TextCommonTable", "C").replace("TextKingMessageTable", "M")}_{e["obj"]}'
    uniq.setdefault(en, [tag, e["id"]])

items = sorted(uniq.items(), key=lambda kv: (kv[1][0], kv[1][1], kv[0]))
esc = lambda s: s.replace("\\", "\\\\")  # quebras de linha ficam reais

LIM = 2400
chunks, cur, w, curtag = [], [], 0, None
for i, (en, (t, idd)) in enumerate(items):
    n = len(en.split()) + 3
    grupo = t.split("_")[0] + "_" + (t.split("_")[1] if "_" in t else "")
    if cur and (w + n > LIM or (grupo != curtag and w > 1200)):
        chunks.append(cur)
        cur, w = [], 0
    cur.append((i, t, idd, en))
    w += n
    curtag = grupo
if cur:
    chunks.append(cur)

for k, c in enumerate(chunks, 1):
    with open(f"{B}/lotes/lote_{k:03d}.tsv", "w", encoding="utf8", newline="\n") as fh:
        for i, t, idd, en in c:
            fh.write(f"{i}\t{t}\t{idd}\t{esc(en)}\n")
json.dump([[i, en] for i, (en, _) in enumerate(items)], open(B + "/lotes/_indice.json", "w", encoding="utf8"), ensure_ascii=False)
print(len(items), "unicos", len(chunks), "lotes")
cnt = collections.Counter(t.split("_")[0] for _, (t, _) in items)
print(cnt.most_common(12))
