"""Junta lotes/trad_NNN.tsv, normaliza escapes e valida contra o inglês original.

Saída: traduzido.json {idx: pt}, validacao.txt (problemas). Uso: python merge_validate.py
Convenção do lote (build_lotes.py): barras invertidas dobradas (\\col) e quebras reais.
Alguns agentes gravaram '\n' literal (barra simples + n) no lugar de quebra real.
"""
import json, os, re, glob, collections
B = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
idx = json.load(open(B + "/lotes/_indice.json", encoding="utf8"))
orig = {i: en for i, en in idx}

REC = re.compile(r"^(\d+)\t", re.M)

def parse(path):
    s = open(path, encoding="utf8").read()
    bom = s.startswith("\ufeff")
    s = s.lstrip("\ufeff").replace("\r\n", "\n")
    ms = list(REC.finditer(s))
    out = {}
    for k, m in enumerate(ms):
        end = ms[k + 1].start() if k + 1 < len(ms) else len(s)
        body = s[m.end():end]
        if body.endswith("\n"):
            body = body[:-1]
        out[int(m.group(1))] = body
    return out, bom

def decode(t):
    t = t.replace("\\\\", "\x00")        # \\ -> marcador
    t = t.replace("\\n", "\n")           # \n literal -> quebra real
    return t.replace("\x00", "\\")       # \\ -> \

CODE = re.compile(r"\\[A-Za-z]+\[[^\]]*\]|\\[A-Za-z]+|<[^>]+>|\{[^}]*\}|@\d|♥")
def codes(t):
    return collections.Counter(CODE.findall(t))

result, problems, boms = {}, [], []
for f in sorted(glob.glob(B + "/lotes/trad_*.tsv")):
    n = os.path.basename(f)[5:8]
    recs, bom = parse(f)
    if bom:
        boms.append(n)
    exp = [int(m.group(1)) for m in REC.finditer(open(B + f"/lotes/lote_{n}.tsv", encoding="utf8").read())]
    miss = [i for i in exp if i not in recs]
    if miss:
        problems.append(f"lote {n}: faltam {len(miss)} idx (ex.: {miss[:5]})")
    for i, raw in recs.items():
        if i not in orig:
            problems.append(f"lote {n}: idx {i} desconhecido"); continue
        pt = decode(raw)
        en = orig[i]
        result[i] = pt
        if not pt.strip():
            problems.append(f"lote {n} idx {i}: vazio"); continue
        if codes(en) != codes(pt):
            problems.append(f"lote {n} idx {i}: CÓDIGOS diferem  EN={dict(codes(en))} PT={dict(codes(pt))}")
        if en.count("\n") != pt.count("\n"):
            problems.append(f"lote {n} idx {i}: linhas EN={en.count(chr(10))+1} PT={pt.count(chr(10))+1} (aviso)")
        if "\t" in pt:
            problems.append(f"lote {n} idx {i}: tab no texto")
        if re.search(r"[A-Za-z]{3,} " , pt) is None and en.strip() and pt.strip() == en.strip() and len(en) > 3:
            problems.append(f"lote {n} idx {i}: igual ao inglês (aviso)")

json.dump(result, open(B + "/traduzido.json", "w", encoding="utf8"), ensure_ascii=False)
total = len(orig)
with open(B + "/validacao.txt", "w", encoding="utf8") as fh:
    fh.write(f"traduzidos {len(result)}/{total}; BOM em {boms}\n")
    fh.write("\n".join(problems))
crit = [p for p in problems if "(aviso)" not in p]
print(f"traduzidos {len(result)}/{total}; BOM: {boms}; problemas críticos {len(crit)}; avisos {len(problems)-len(crit)}")
