import pathlib, re, json, csv, urllib.parse
ROOT=pathlib.Path(__file__).resolve().parents[1]
ARCH=ROOT.parent/"hidden_files"/"site-archive-2026-11-09"
NAV={"Skip to Content","Open Menu","Close Menu","Pete Hazzard","About Me","Speaker","The Conductor's Circle","Books","Leadership Wired Blog","Music","Testimonials","0","Made with Squarespace","Amazon Author Page","View fullsize"}
def clean(txtp, title):
    lines=txtp.read_text(errors='ignore').splitlines()
    # drop URL/TITLE/FINAL_URL header + blank
    lines=[l for l in lines if not l.startswith(("URL: ","TITLE: ","FINAL_URL: "))]
    out=[]
    for l in lines:
        s=l.strip()
        if not s or s in NAV or s==title: continue
        if out and out[-1]==s: continue
        out.append(s)
    # drop trailing Squarespace footer remnants
    return out
try:
    IMG_MAP=json.loads((ROOT/"scripts"/"image-map.json").read_text())
except FileNotFoundError:
    IMG_MAP={}
def localize(u):
    # Map a Squarespace/Amazon CDN URL to its self-hosted copy in public/images/
    # (see scripts/image-manifest.json; built by the image self-hosting pass).
    p=urllib.parse.urlsplit(u)
    key=p.netloc+urllib.parse.unquote(p.path)
    if key in IMG_MAP: return IMG_MAP[key]
    print("WARNING: no local copy for image URL:", u)
    return u
def hero(imgp):
    if not imgp.exists(): return ""
    for l in imgp.read_text(errors='ignore').splitlines():
        u=l.strip().split('?')[0]
        if u and 'favicon' not in u: return localize(u)
    return ""
def esc(s): return s.replace('"','\\"')
data={"blog":[],"music":[],"pages":{},"cats":[],"tags":[]}
ledger=list(csv.DictReader(open(ARCH/"ledger.csv")))
for row in ledger:
    url=row['url']; sec=row['section']; title=row['title'].replace(" | Pete Hazzard","").strip()
    fp=ARCH/row['file_path']; txtp=fp.with_suffix('.txt'); imgp=fp.parent/(fp.stem+'.images.txt')
    if sec=='blog-posts':
        slug=url.rstrip('/').split('/')[-1]
        body=clean(txtp,title)
        # drop title/date/byline lines at top if present
        body=[b for b in body if b not in (title,) and not b.startswith("Written by Pete Hazzard")]
        data["blog"].append({"slug":urllib.parse.unquote(slug),"title":title,"hero":hero(imgp),"body":body,"originalUrl":url})
    elif sec=='music-products':
        slug=url.rstrip('/').split('/')[-1]
        body=clean(txtp,title)
        price=next((b for b in body if b.startswith("$")), "")
        data["music"].append({"slug":slug,"title":title,"hero":hero(imgp),"price":price,"body":body,"originalUrl":url})
    elif sec=='core-pages':
        slug=url.rstrip('/').split('/')[-1]
        data["pages"][slug]={"slug":slug,"title":title,"hero":hero(imgp),"body":clean(txtp,title),"originalUrl":url}
    elif sec=='music-categories':
        slug=url.rstrip('/').split('/')[-1] if url.rstrip('/')!='https://www.petehazzard.com/music' else 'index'
        data["cats"].append({"slug":slug,"title":title,"hero":hero(imgp),"body":clean(txtp,title),"originalUrl":url})
    elif sec=='blog-tags':
        raw=url.split('/blog/tag/')[-1]
        slug=urllib.parse.unquote(raw)
        data["tags"].append({"slug":slug,"title":title,"body":clean(txtp,title)[:40],"originalUrl":url})
    elif sec=='blog-index':
        data["pages"]["blog-index"]={"slug":"blog","title":title,"hero":hero(imgp),"body":[],"originalUrl":url}
(ROOT/"src/data").mkdir(parents=True,exist_ok=True)
(ROOT/"src/data/content.json").write_text(json.dumps(data,indent=1))
print({k:(len(v) if isinstance(v,list) else list(v.keys())) for k,v in data.items()})
