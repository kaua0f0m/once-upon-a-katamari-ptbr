import glob, json, os, sys, collections, UnityPy
G = "C:/Program Files (x86)/Steam/steamapps/common/OnceUponaKATAMARI/OnceUponaKATAMARI_Data/StreamingAssets/aa/StandaloneWindows64/"
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "extraido")
os.makedirs(OUT, exist_ok=True)
nomes = sys.argv[1:] or ["scriptableobject_localizetext_assets_all", "scriptableobject_assets_all"]
for n in nomes:
    f = glob.glob(G + n + "*.bundle")[0]
    # nomes dos CABs do bundle alvo (para filtrar objetos dos bundles auxiliares)
    cabs = {a.name for a in UnityPy.load(f).assets}
    extra = glob.glob(G + "*monoscripts*.bundle") + glob.glob(G + "*unitybuiltinassets*.bundle")
    env = UnityPy.load(*([f] + extra))
    cont = collections.Counter()
    exemplo = {}
    for o in env.objects:
        if o.assets_file.name not in cabs:
            continue
        t = o.type.name
        if t == "MonoBehaviour":
            try:
                d = o.parse_as_object()
                cls = d.m_Script.deref().parse_as_object().m_ClassName
            except Exception as e:
                cls = "ERRO:" + str(e)[:40]
            key = (t, cls)
        else:
            key = (t, "")
        cont[key] += 1
        exemplo.setdefault(key, o)
    print("=====", n)
    for k, v in cont.most_common():
        print(v, k)
    for k, o in exemplo.items():
        if k[0] != "MonoBehaviour":
            continue
        try:
            tt = o.parse_as_dict()
            s = json.dumps(tt, ensure_ascii=False, default=str)[:700]
        except Exception as e:
            s = "ERRO " + str(e)
        print("--", k[1], o.path_id, s)
