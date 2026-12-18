import glob, UnityPy, sys, io
G="C:/Program Files (x86)/Steam/steamapps/common/OnceUponaKATAMARI/OnceUponaKATAMARI_Data/StreamingAssets/aa/StandaloneWindows64/"
need="ãõâêôáéíóúàçÃÕÂÊÔÁÉÍÓÚÀÇ"
f=glob.glob(G+"font_assets_all*.bundle")[0]
env=UnityPy.load(f)
out=[]
for o in env.objects:
    if o.type.name!="MonoBehaviour": continue
    try: d=o.parse_as_dict()
    except Exception: continue
    if "m_CharacterTable" not in d: continue
    uni={c["m_Unicode"] for c in d["m_CharacterTable"]}
    miss="".join(ch for ch in need if ord(ch) not in uni)
    src=d.get("m_SourceFontFile")
    out.append(f"{d.get('m_Name')}: pop={d.get('m_AtlasPopulationMode')} chars={len(uni)} faltam={miss or '-'} fallbacks={len(d.get('m_FallbackFontAssetTable',[]))} src_pathid={src.get('m_PathID') if isinstance(src,dict) else src}")
open("../fontes_check.txt","w",encoding="utf8").write("\n".join(out))
