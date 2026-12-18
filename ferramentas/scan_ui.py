"""Procura texto fixo (m_text de TextMeshPro) em prefabs/cenas fora das tabelas.
Saída: ../extraido/ui_estatico.json e ../extraido/_ui_resumo.txt. Só lê, não grava nada no jogo.
Uso: python -I -X utf8 scan_ui.py [prefixo_bundle ...]
"""
import glob, json, os, re, sys, collections, UnityPy
G = "C:/Program Files (x86)/Steam/steamapps/common/OnceUponaKATAMARI/OnceUponaKATAMARI_Data/StreamingAssets/aa/StandaloneWindows64/"
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "extraido")
alvos = sys.argv[1:] or ["prefabs_assets_all", "prefabs-core", "prefabs-tutorialui", "prefabs-multiroom", "scenes_scenes_all",
                         "defaultlocalgroup_assets_all", "defaultlocalgroup_scenes_all", "multiplay_assets_all", "multiplay_scenes_all", "eula_assets_all"]
achados = []
with open(os.path.join(OUT, "_ui_resumo.txt"), "w", encoding="utf8") as r:
    for n in alvos:
        fs = glob.glob(G + n + "_*.bundle")
        if not fs:
            r.write(f"{n}: nao encontrado\n"); r.flush(); continue
        f = fs[0]
        try:
            env = UnityPy.load(f)
        except Exception as e:
            r.write(f"{n}: ERRO {e}\n"); r.flush(); continue
        cont = collections.Counter()
        for o in env.objects:
            if o.type.name != "MonoBehaviour":
                continue
            try:
                d = o.parse_as_dict()
            except Exception:
                continue
            t = d.get("m_text")
            if isinstance(t, str) and re.search(r"[A-Za-z]{2,}", t):
                cont["tmp_com_texto"] += 1
                achados.append({"bundle": n, "path_id": o.path_id, "texto": t})
        r.write(f"{n}: {dict(cont)}\n"); r.flush()
json.dump(achados, open(os.path.join(OUT, "ui_estatico.json"), "w", encoding="utf8"), ensure_ascii=False, indent=1)
print("fim", len(achados))
