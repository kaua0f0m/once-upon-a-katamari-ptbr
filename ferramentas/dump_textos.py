"""Varre os bundles de scriptables e coleta toda entrada multilíngue (dict com 'japanese' e 'english').
Saída: ../extraido/textos_en.json (lista de entradas) e ../extraido/_resumo.txt
Uso: python -I -X utf8 dump_textos.py
"""
import glob, json, os, re, collections, UnityPy
G = "C:/Program Files (x86)/Steam/steamapps/common/OnceUponaKATAMARI/OnceUponaKATAMARI_Data/StreamingAssets/aa/StandaloneWindows64/"
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "extraido")
os.makedirs(OUT, exist_ok=True)
BUNDLES = ["scriptableobject_localizetext_assets_all", "scriptableobject_assets_all"]
LANGS = ["japanese", "english", "french", "german", "italian", "spanish", "korean", "traditional", "simplified"]


def achar(node, caminho, saida):
    """percorre o typetree e coleta dicts que têm 'english' + 'japanese'"""
    if isinstance(node, dict):
        if "english" in node and "japanese" in node:
            saida.append((caminho, node))
            # overrideTexts também têm english próprio
            for i, ov in enumerate(node.get("overrideTexts") or []):
                if isinstance(ov, dict) and "english" in ov:
                    saida.append((caminho + f".overrideTexts[{i}]", ov))
            return
        for k, v in node.items():
            achar(v, f"{caminho}.{k}" if caminho else k, saida)
    elif isinstance(node, list):
        for i, v in enumerate(node):
            achar(v, f"{caminho}[{i}]", saida)


entradas = []
for n in BUNDLES:
    f = glob.glob(G + n + "*.bundle")[0]
    cabs = {a.name for a in UnityPy.load(f).assets}
    extra = glob.glob(G + "*monoscripts*.bundle") + glob.glob(G + "*unitybuiltinassets*.bundle")
    env = UnityPy.load(*([f] + extra))
    for o in env.objects:
        if o.assets_file.name not in cabs or o.type.name != "MonoBehaviour":
            continue
        try:
            d = o.parse_as_object()
            cls = d.m_Script.deref().parse_as_object().m_ClassName
        except Exception:
            continue
        tt = o.parse_as_dict()
        achados = []
        achar(tt, "", achados)
        for caminho, nd in achados:
            entradas.append({
                "bundle": n, "cls": cls, "obj": tt.get("m_Name", ""), "path_id": o.path_id,
                "caminho": caminho, "id": nd.get("id", ""),
                "english": nd.get("english", ""), "japanese": nd.get("japanese", ""),
                "tem_pt": any(k in nd for k in ("portuguese", "brazilian")),
            })
json.dump(entradas, open(os.path.join(OUT, "textos_en.json"), "w", encoding="utf8"), ensure_ascii=False, indent=1)

unicos = {}
por_cls = collections.Counter()
palavras_cls = collections.Counter()
for e in entradas:
    por_cls[(e["bundle"][:28], e["cls"])] += 1
    unicos.setdefault(e["english"], e)
for t in unicos:
    pass
tot_pal = sum(len(re.findall(r"\S+", t)) for t in unicos)
with open(os.path.join(OUT, "_resumo.txt"), "w", encoding="utf8") as r:
    r.write(f"entradas: {len(entradas)}\nunicos (english): {len(unicos)}\npalavras (unicos): {tot_pal}\n")
    r.write(f"entradas com slot portugues: {sum(e['tem_pt'] for e in entradas)}\n\n")
    for k, v in por_cls.most_common():
        r.write(f"{v}\t{k}\n")
    r.write("\n--- objetos por classe (amostra de nomes) ---\n")
    nomes = collections.defaultdict(set)
    for e in entradas:
        nomes[e["cls"]].add(e["obj"])
    for c, s in nomes.items():
        r.write(f"{c}: {len(s)} objs: {sorted(s)[:12]}\n")
print(open(os.path.join(OUT, "_resumo.txt"), encoding="utf8").read())
