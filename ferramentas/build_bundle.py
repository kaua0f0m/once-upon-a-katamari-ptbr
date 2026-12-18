"""Grava o PT-BR no slot 'english' de todas as entradas multilíngues dos 2 bundles e salva em saida/.

Parte SEMPRE do original em backup_original/ (nunca do bundle já instalado). Não toca na pasta do jogo.
Uso: python -I -X utf8 build_bundle.py
"""
import glob, json, os, time
import UnityPy

B = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
os.makedirs(B + "/saida", exist_ok=True)
ind = json.load(open(B + "/lotes/_indice.json", encoding="utf8"))
tr = json.load(open(B + "/traduzido.json", encoding="utf8"))
pt_by_en = {en: tr[str(i)] for i, en in ind if str(i) in tr}
print("mapeamentos:", len(pt_by_en))


def aplicar(node, cont):
    """troca english por PT em todo dict que tenha 'english'+'japanese' (e nos overrideTexts)"""
    if isinstance(node, dict):
        if "english" in node and "japanese" in node:
            en = node["english"]
            if en.strip():
                if en in pt_by_en:
                    node["english"] = pt_by_en[en]; cont["ok"] += 1
                else:
                    cont["sem"] += 1; cont["amostra"].append(en[:50]) if len(cont["amostra"]) < 5 else None
            for ov in node.get("overrideTexts") or []:
                if isinstance(ov, dict) and ov.get("english", "").strip() in pt_by_en:
                    ov["english"] = pt_by_en[ov["english"]]; cont["ov"] += 1
            return True
        mod = False
        for v in node.values():
            mod |= aplicar(v, cont)
        return mod
    if isinstance(node, list):
        mod = False
        for v in node:
            mod |= aplicar(v, cont)
        return mod
    return False


for n in ["scriptableobject_localizetext_assets_all", "scriptableobject_assets_all"]:
    src = glob.glob(B + "/backup_original/" + n + "_*.bundle")[0]
    env = UnityPy.load(src)
    cont = {"ok": 0, "sem": 0, "ov": 0, "amostra": []}
    for o in env.objects:
        if o.type.name != "MonoBehaviour":
            continue
        tree = o.parse_as_dict()
        if aplicar(tree, cont):
            o.save_typetree(tree)
    print(n, {k: v for k, v in cont.items()})
    out = B + "/saida/" + os.path.basename(src)
    t = time.time()
    with open(out, "wb") as fh:
        fh.write(env.file.save(packer="lz4"))
    print("salvo", out, os.path.getsize(out), "bytes (original", os.path.getsize(src), ")", round(time.time() - t), "s")
